#!/usr/bin/env python3
"""Excel Keys Short factory v2: tutorial-style animated Shorts.

Reads studio/queue/<date>.json (schema: studio/WRITER.md), makes the Hindi
voiceover with word timings (Sarvam if SARVAM_API_KEY is set, else the free
Microsoft Edge neural voice), animates every frame in Chromium with
render/engine.html (Excel sheet, typing, keycaps, tags, popup card, camera
zoom, word-by-word captions, end card), builds click/ding/whoosh sounds and a
soft music bed, and writes studio/out/<date>/short.mp4 (4K 9:16), cover.png
and upload.md.

Usage: python3 studio/render/render.py studio/queue/<date>.json [--dry] [--preview]
  --dry      silent voice with estimated timings (no network needed)
  --preview  1080p and only every 15th frame, for a quick look
Env: SCALE (2 = 4K, 1 = 1080p), WORKERS (parallel browsers, default 4).
"""
import asyncio, base64, json, math, os, pathlib, subprocess, sys, urllib.error, urllib.request, wave
from multiprocessing import Pool

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
FPS = 30
SR = 44100
PAD = 0.3      # pause after each voice line
TAIL = 1.8     # extra seconds at the end for the follow animation
EDGE_VOICE = os.environ.get("EDGE_VOICE", "hi-IN-MadhurNeural")


def sh(*a):
    subprocess.run([str(x) for x in a], check=True)


def duration(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(p)]).decode().strip())


# ---------------- voice ----------------
SARVAM_NOTE = ""


def tts_sarvam(text, out):
    """Returns the voice used ("sarvam:model:speaker") or "" if Sarvam is off or failed."""
    global SARVAM_NOTE
    key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not key:
        return ""
    spk = (os.environ.get("SARVAM_SPEAKER") or "shubh").strip().lower()
    models = []
    for m in [(os.environ.get("SARVAM_MODEL") or "").strip(), "bulbul:v3", "bulbul:v2"]:
        if m and m not in models:
            models.append(m)
    for m in models:
        body = json.dumps({"text": text, "target_language_code": "hi-IN", "speaker": spk, "model": m}).encode()
        req = urllib.request.Request("https://api.sarvam.ai/text-to-speech", data=body,
                                     headers={"api-subscription-key": key, "Content-Type": "application/json"})
        try:
            data = json.load(urllib.request.urlopen(req, timeout=90))
            raw = out.with_suffix(".sarvam.wav")
            raw.write_bytes(base64.b64decode(data["audios"][0]))
            sh("ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-ar", SR, "-ac", "1", out)
            return f"sarvam:{m}:{spk}"
        except urllib.error.HTTPError as e:
            SARVAM_NOTE = f"{m}/{spk}: HTTP {e.code} {e.read()[:300].decode('utf-8', 'replace')}"
        except Exception as e:
            SARVAM_NOTE = f"{m}/{spk}: {e}"
        print("Sarvam failed:", SARVAM_NOTE)
    return ""


async def _edge(text, mp3):
    import edge_tts
    try:
        com = edge_tts.Communicate(text, EDGE_VOICE, rate="+4%", boundary="WordBoundary")
    except TypeError:
        com = edge_tts.Communicate(text, EDGE_VOICE, rate="+4%")
    marks = []
    with open(mp3, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] in ("WordBoundary", "SentenceBoundary"):
                marks.append((ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7))
    return marks


def make_voice(text, out, dry):
    """Returns (engine, speech_start, speech_end) inside the clip."""
    if dry:
        secs = max(1.6, len(text) * 0.072)
        sh("ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", f"{secs:.2f}", out)
        return "silent (dry run)", 0.05, secs - 0.05
    used = tts_sarvam(text, out)
    if used:
        d = duration(out)
        return used, 0.08, d - 0.1
    mp3 = out.with_suffix(".mp3")
    marks = asyncio.run(_edge(text, mp3))
    sh("ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ar", SR, "-ac", "1", out)
    d = duration(out)
    if marks:
        return "edge:" + EDGE_VOICE, max(0.0, marks[0][0]), min(d, marks[-1][1])
    return "edge:" + EDGE_VOICE, 0.08, d - 0.1


def word_times(text, s0, s1):
    words = [w for w in text.replace("\n", " ").split(" ") if w.strip()]
    weights = [max(1, len(w.strip("।,.?!"))) + 1.5 for w in words]
    tot = sum(weights)
    out, t = [], s0
    for w, k in zip(words, weights):
        d = (s1 - s0) * k / tot
        out.append({"w": w, "s": round(t, 3), "e": round(t + d, 3)})
        t += d
    return out


def chunk(words, maxw=3, maxc=17):
    chunks, cur = [], []
    for w in words:
        if cur and (len(cur) >= maxw or sum(len(x["w"]) for x in cur) + len(w["w"]) > maxc):
            chunks.append(cur)
            cur = []
        cur.append(w)
        if w["w"].endswith(("।", "?", "!", ",")):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return [{"start": c[0]["s"], "words": c} for c in chunks]


# ---------------- timeline ----------------
def build_timeline(job, work, dry):
    scenes = job["scenes"]
    voices, t, caps, events, engine = [], 0.0, [], [], ""
    end_at = None
    for i, sc in enumerate(scenes):
        raw = work / f"voice{i:02d}.wav"
        engine, s0, s1 = make_voice(sc["say"], raw, dry)
        d = duration(raw) + PAD + (TAIL if i == len(scenes) - 1 else 0)
        pad = work / f"pad{i:02d}.wav"
        sh("ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", f"apad=whole_dur={d:.3f}", "-ar", SR, "-ac", "1", pad)
        voices.append(pad)
        ws = word_times(sc["say"], t + s0, t + s1)
        caps += chunk(ws)
        if sc.get("end") and end_at is None:
            end_at = t
        for ev in sc.get("events", []):
            e = dict(ev)
            at = float(e.pop("at", 0.15))
            if at < 0:
                at = d + at
            e["t"] = round(t + at, 3)
            if e["do"] == "type":
                room = max(0.6, d - at - 0.35)
                e["cps"] = float(e.get("cps") or min(22.0, max(9.0, len(e["text"]) / room)))
            events.append(e)
        t += d
    rem = job.get("reminders")
    if rem is None:  # default: subscribe reminder at ~30%, templates reminder at ~62% of the video
        lim = end_at if end_at is not None else t
        rem = [{"at": round(lim * 0.30, 2), "kind": "subscribe", "text": "Subscribe करो, रोज़ 1 Excel Trick"},
               {"at": round(lim * 0.68, 2), "kind": "templates", "text": "Free Templates: excelkeys.in"}]
    reminders = [{"t": float(r["at"]), "kind": r.get("kind", "subscribe"), "text": r["text"]} for r in rem]
    return {"voices": voices, "total": t, "caps": caps, "events": events, "endAt": end_at, "engine": engine,
            "reminders": reminders}


# ---------------- frames ----------------
def page_html(job, tl):
    data = {"hook": job["hook"], "pill": job.get("pill"), "sheet": job["sheet"], "events": tl["events"],
            "caps": tl["caps"], "endAt": tl["endAt"], "end": job.get("end", {}), "total": tl["total"],
            "save": job.get("save"), "reminders": tl["reminders"]}
    js = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    src = (HERE / "engine.html").read_text(encoding="utf-8")
    return src.replace("<script>\n{", f"<script>window.JOB={js};</script>\n<script>\n{{", 1)


def _worker(args):
    html_path, frames, scale, outdir = args
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=scale)
        pg.goto(pathlib.Path(html_path).as_uri())
        pg.wait_for_timeout(600)
        for n, t in frames:
            pg.evaluate("t=>render(t)", t)
            pg.screenshot(path=str(outdir / f"f{n:05d}.jpg"), type="jpeg", quality=90)
        b.close()


def render_frames(job, tl, work, scale, step, workers):
    html_path = work / "page.html"
    html_path.write_text(page_html(job, tl), encoding="utf-8")
    fdir = work / "frames"
    fdir.mkdir(exist_ok=True)
    for f in fdir.glob("*.jpg"):
        f.unlink()
    n = int(math.ceil(tl["total"] * FPS))
    items = [(i, i / FPS) for i in range(0, n, step)]
    parts = [items[k::workers] for k in range(workers)]
    with Pool(workers) as pool:
        pool.map(_worker, [(str(html_path), p, scale, fdir) for p in parts if p])
    return fdir, n


# ---------------- sound ----------------
def tone(freq, dur, vol, decay=8.0, kind="sine"):
    t = np.arange(int(SR * dur)) / SR
    if kind == "square":
        w = np.sign(np.sin(2 * np.pi * freq * t))
    else:
        w = np.sin(2 * np.pi * freq * t)
    return vol * w * np.exp(-decay * t)


def mix(a, b):
    n = max(len(a), len(b))
    return np.pad(a, (0, n - len(a))) + np.pad(b, (0, n - len(b)))


def noise(dur, vol, lo=2000, hi=8000, shape="click"):
    rng = np.random.default_rng(7)
    x = rng.standard_normal(int(SR * dur))
    f = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    f[(fr < lo) | (fr > hi)] = 0
    x = np.fft.irfft(f, len(x))
    x /= (np.abs(x).max() or 1)
    t = np.arange(len(x)) / SR
    env = np.exp(-t * 180) if shape == "click" else np.sin(np.pi * t / dur) ** 2
    return vol * x * env


def sfx_track(tl):
    total = tl["total"]
    out = np.zeros(int(SR * (total + 1)))
    lib = {
        "tick": noise(0.03, 0.22, 1800, 7000),
        "pop": mix(tone(880, 0.12, 0.28, 30), tone(1320, 0.1, 0.12, 40)),
        "ding": mix(tone(1568, 0.7, 0.26, 5), tone(2093, 0.6, 0.12, 6)),
        "buzz": tone(150, 0.28, 0.12, 6, "square"),
        "whoosh": noise(0.45, 0.22, 500, 3500, "swell"),
    }

    def put(name, at):
        s = lib[name]
        i = int(at * SR)
        if 0 <= i < len(out):
            j = min(len(out), i + len(s))
            out[i:j] += s[: j - i]

    for e in tl["events"]:
        t, do = e["t"], e["do"]
        if do == "type":
            for k, ch in enumerate(e["text"]):
                if ch.strip():
                    put("tick", t + k / e["cps"])
        elif do == "key":
            for k in range(len(e["keys"])):
                put("pop", t + 0.08 * k)
        elif do == "tag":
            put({"error": "buzz", "success": "ding"}.get(e.get("kind"), "pop"), t)
        elif do == "fill":
            for k in range(len(e["cells"])):
                put("tick", t + 0.07 * k)
            put("ding", t + 0.07 * len(e["cells"]))
        elif do == "card":
            put("whoosh", t)
            for k in range(len(e.get("items", []))):
                put("pop", t + 0.35 + 0.35 * k)
        elif do == "zoom":
            put("whoosh", t)
        elif do == "select":
            put("tick", t)
    for r in tl.get("reminders", []):
        put("pop", r["t"])
        put("ding", r["t"] + 0.12)
    if tl["endAt"] is not None:
        put("whoosh", tl["endAt"])
        put("ding", tl["endAt"] + 0.3)
    put("pop", total - 1.2)
    put("ding", total - 1.15)
    return out


def music_track(total):
    t = np.arange(int(SR * (total + 1))) / SR
    chords = [[261.63, 329.63, 392.00, 493.88], [220.00, 261.63, 329.63, 392.00],
              [174.61, 220.00, 261.63, 329.63], [196.00, 246.94, 293.66, 392.00]]
    bar = 2.0
    out = np.zeros_like(t)
    for k in range(int(total / bar) + 1):
        a, b = int(k * bar * SR), int((k + 1) * bar * SR)
        seg = t[a:b] - k * bar
        env = np.minimum(1, seg / 0.3) * np.minimum(1, (bar - seg) / 0.3)
        for f in chords[k % 4]:
            out[a:b] += 0.018 * env * (np.sin(2 * np.pi * f * seg) + 0.5 * np.sin(2 * np.pi * f * 2.003 * seg))
        for n in range(4):  # soft plucked arpeggio
            st = int((k * bar + n * 0.5) * SR)
            f = chords[k % 4][n] * 2
            m = min(len(out), st + int(0.5 * SR))
            if st < len(out):
                tt = np.arange(m - st) / SR
                out[st:m] += 0.03 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 7)
    fade = np.minimum(1, t / 0.8) * np.minimum(1, np.maximum(0, (total + 0.2 - t)) / 1.2)
    return out * fade


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


# ---------------- build ----------------
def build(queue_file, dry=False, preview=False):
    job = json.loads(pathlib.Path(queue_file).read_text(encoding="utf-8"))
    date = job["date"]
    outdir = ROOT / "out" / date
    work = outdir / "work"
    work.mkdir(parents=True, exist_ok=True)
    tl = build_timeline(job, work, dry)
    scale = 1 if preview else int(os.environ.get("SCALE", "2"))
    step = 15 if preview else 1
    workers = int(os.environ.get("WORKERS", "4"))
    fdir, nframes = render_frames(job, tl, work, scale, step, workers)
    if preview:
        print("Preview frames in", fdir)
        return outdir

    alst = work / "voice.txt"
    alst.write_text("".join(f"file '{v.name}'\n" for v in tl["voices"]))
    voice = work / "voice.wav"
    sh("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", alst, "-c", "copy", voice)
    write_wav(work / "sfx.wav", sfx_track(tl))
    write_wav(work / "music.wav", music_track(tl["total"]))
    audio = work / "audio.m4a"
    filt = ("[0:a]loudnorm=I=-16:TP=-3,asplit=2[v1][v2];"
            "[2:a][v2]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=350[m];"
            "[v1][1:a][m]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-2:LRA=11[a]")
    sh("ffmpeg", "-y", "-loglevel", "error", "-i", voice, "-i", work / "sfx.wav", "-i", work / "music.wav",
       "-filter_complex", filt, "-map", "[a]", "-t", f"{tl['total']:.3f}", "-ar", SR, "-c:a", "aac", "-b:a", "192k", audio)

    final = outdir / "short.mp4"
    sh("ffmpeg", "-y", "-loglevel", "error", "-framerate", FPS, "-i", fdir / "f%05d.jpg", "-i", audio,
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy",
       "-shortest", "-movflags", "+faststart", final)
    cover_frame = fdir / f"f{min(nframes - 1, int(0.6 * FPS)):05d}.jpg"
    sh("ffmpeg", "-y", "-loglevel", "error", "-i", cover_frame, "-vf", "scale=1080:1920", outdir / "cover.png")

    upload = (f"# {job['title']}\n\n**Voice:** {tl['engine']}" + (f" (Sarvam problem: {SARVAM_NOTE})" if SARVAM_NOTE and not tl['engine'].startswith('sarvam') else "") + "  \n" + f"**Length:** {tl['total']:.1f} s\n\n"
              f"## Title\n{job['title']}\n\n## Description\n{job['description']}\n\n"
              f"## Tags\n{', '.join(job.get('tags', []))}\n\n"
              f"## Instagram / Facebook caption\n{job.get('caption', job['description'])}\n")
    (outdir / "upload.md").write_text(upload, encoding="utf-8")
    print(f"Done: {final} ({tl['total']:.1f} s, voice: {tl['engine']})")
    return outdir


if __name__ == "__main__":
    files = [a for a in sys.argv[1:] if not a.startswith("--")]
    for f in files:
        build(f, dry="--dry" in sys.argv, preview="--preview" in sys.argv)
