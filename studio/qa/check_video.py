"""Excel Keys QA Reviewer (EK-23), step 2: checks a rendered Short in studio/out/<date>/.

Usage: python3 studio/qa/check_video.py studio/out/<date>
Checks: file, format (9:16, H.264, yuv420p, AAC), length, loudness (-14 LUFS target, true peak),
long silences, blank or frozen frames, cover, upload text, voice engine.
Exit code 0 = PASS (warnings allowed), 1 = FAIL.
"""
import json, pathlib, re, subprocess, sys

import numpy as np


def run(*a):
    return subprocess.run([str(x) for x in a], capture_output=True, text=True)


def probe(path):
    p = run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path)
    return json.loads(p.stdout or "{}")


def loudness(path):
    p = run("ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "loudnorm=I=-14:TP=-2:print_format=json", "-f", "null", "-")
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr, re.S)
    return json.loads(m.group(0)) if m else {}


def silences(path, min_len=1.8):
    p = run("ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", f"silencedetect=noise=-45dB:d={min_len}", "-f", "null", "-")
    return [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", p.stderr)]


def gray_frame(path, t, w=108, h=192):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(path), "-frames:v", "1",
                        "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
    if len(p.stdout) != w * h:
        return None
    return np.frombuffer(p.stdout, dtype=np.uint8).reshape(h, w).astype(np.int16)


def check(outdir):
    outdir = pathlib.Path(outdir)
    fails, warns, passes = [], [], []

    def ck(ok, msg, warn=False):
        (passes if ok else (warns if warn else fails)).append(msg)
        return ok

    long = (outdir / "long.mp4").exists()
    mp4, cover, upload = outdir / ("long.mp4" if long else "short.mp4"), outdir / "cover.png", outdir / "upload.md"
    if not ck(mp4.exists() and mp4.stat().st_size > 100_000, f"{mp4.name} exists and is not empty"):
        return fails, warns, passes, {}
    size_mb = mp4.stat().st_size / 1048576
    ck(size_mb <= 200, f"File size reasonable ({size_mb:.1f} MiB)", warn=True)

    info = probe(mp4)
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), {})
    dur = float(info.get("format", {}).get("duration", 0) or 0)
    w, h = int(v.get("width", 0)), int(v.get("height", 0))
    ck(bool(v), "Video stream present")
    ck(bool(a), "Audio stream present")
    ck(v.get("codec_name") == "h264", f"Video codec H.264 (is {v.get('codec_name')})")
    ck(v.get("pix_fmt") in ("yuv420p", "yuvj420p"), f"Pixel format 4:2:0 (is {v.get('pix_fmt')})")
    ck(v.get("pix_fmt") == "yuv420p", f"Pixel format yuv420p for best colour on every player (is {v.get('pix_fmt')})", warn=True)
    ck(a.get("codec_name") == "aac", f"Audio codec AAC (is {a.get('codec_name')})")
    if long:
        ck(h > 0 and abs(w / h - 16 / 9) < 0.01 and h >= 1080, f"Landscape 16:9, at least 1920x1080 ({w}x{h})")
    else:
        ck(h > 0 and abs(w / h - 9 / 16) < 0.01, f"Vertical 9:16 ({w}x{h})")
        ck(h >= 1920, f"At least 1080x1920 ({w}x{h})")
    num, den = (v.get("avg_frame_rate", "0/1").split("/") + ["1"])[:2]
    fps = float(num) / float(den or 1) if float(den or 1) else 0
    ck(fps >= 24, f"Frame rate 24+ fps ({fps:.0f})")
    if long:
        ck(90 <= dur <= 600, f"Tutorial length 1.5-10 minutes ({dur:.0f} s)")
    else:
        ck(0 < dur <= 59, f"Shorts length under 60 s ({dur:.1f} s)")
        ck(18 <= dur <= 42, f"Tutorial Short length about 25-40 s ({dur:.1f} s)", warn=True)

    ln = loudness(mp4)
    if ck(bool(ln), "Loudness measured"):
        i, tp = float(ln["input_i"]), float(ln["input_tp"])
        ck(-16.0 <= i <= -12.0, f"Loudness about -14 LUFS (is {i:.1f})")
        ck(tp <= -1.0, f"True peak at most -1 dBTP (is {tp:.1f})")
        ck(tp <= -1.5, f"True peak near the -2 dBTP target (is {tp:.1f})", warn=True)
    sil = silences(mp4)
    ck(not sil, f"No silence longer than 1.8 s (found {', '.join(f'{s:.1f}s' for s in sil) or 'none'})")

    if dur > 1:
        frames = [gray_frame(mp4, dur * f) for f in (0.05, 0.35, 0.65, 0.95)]
        ok = [f for f in frames if f is not None]
        ck(len(ok) == 4, "Sample frames readable")
        ck(all(f.std() > 6 for f in ok), "No blank frames (start, middle, end)")
        diffs = [np.abs(ok[k] - ok[k + 1]).mean() for k in range(len(ok) - 1)]
        ck(all(d > 0.5 for d in diffs), "Video is not frozen (frames change)")
        f0 = gray_frame(mp4, 0.0)
        ck(f0 is not None and f0.std() > 6, "First frame shows content (hook visible from frame 1)")

    if ck(cover.exists(), "cover.png exists"):
        ci = probe(cover)
        cs = next((s for s in ci.get("streams", []) if s.get("codec_type") == "video"), {})
        want = (1920, 1080) if long else (1080, 1920)
        ck((cs.get("width"), cs.get("height")) == want, f"Cover {want[0]}x{want[1]} ({cs.get('width')}x{cs.get('height')})")

    voice = ""
    if ck(upload.exists(), "upload.md exists"):
        txt = upload.read_text(encoding="utf-8")
        ck(txt.startswith("# ") and len(txt.splitlines()[0]) > 5, "upload.md has the title")
        m = re.search(r"\*\*Voice:\*\* ([^\s(]+)", txt)
        voice = m.group(1) if m else ""
        ck(voice.startswith("sarvam"), f"Founder's chosen Sarvam voice used (engine: {voice or 'unknown'})", warn=True)
    return fails, warns, passes, {"duration_s": round(dur, 1), "size_mib": round(size_mb, 1), "resolution": f"{w}x{h}",
                                  "loudness_lufs": ln.get("input_i"), "true_peak_db": ln.get("input_tp"), "voice": voice}


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    fails, warns, passes, facts = check(sys.argv[1])
    verdict = "FAIL" if fails else "PASS"
    print(f"Video QA {verdict}: {len(passes)} checks passed, {len(fails)} failed, {len(warns)} warnings  {facts}")
    for f in fails:
        print("  FAIL  " + f)
    for w in warns:
        print("  WARN  " + w)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
