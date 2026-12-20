#!/usr/bin/env python3
"""Excel Keys Short factory.

Reads a queue file (studio/queue/YYYY-MM-DD.json), makes the Hindi voiceover
(Sarvam if SARVAM_API_KEY is set, else the free Microsoft Edge neural voice),
draws one branded 1080x1920 frame per scene with Chromium, and joins them into
an MP4 with ffmpeg. Output: studio/out/<date>/ (short.mp4, cover.png, upload.md).

Usage: python3 studio/render/render.py studio/queue/2026-12-21.json [--dry]
--dry uses silent audio (for testing the visuals without network access).
"""
import asyncio, base64, html, json, os, pathlib, subprocess, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
FPS = 30
EDGE_VOICE = os.environ.get("EDGE_VOICE", "hi-IN-MadhurNeural")
PAD = 0.35  # silence after each line, seconds


def sh(*args):
    subprocess.run([str(a) for a in args], check=True)


def duration(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "csv=p=0", str(path)])
    return float(out.decode().strip())


def tts_sarvam(text, out):
    key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not key:
        return False
    body = json.dumps({
        "text": text,
        "target_language_code": "hi-IN",
        "speaker": os.environ.get("SARVAM_SPEAKER", "abhilash"),
        "model": os.environ.get("SARVAM_MODEL", "bulbul:v2"),
    }).encode()
    req = urllib.request.Request("https://api.sarvam.ai/text-to-speech", data=body,
                                 headers={"api-subscription-key": key, "Content-Type": "application/json"})
    try:
        data = json.load(urllib.request.urlopen(req, timeout=90))
        wav = out.with_suffix(".sarvam.wav")
        wav.write_bytes(base64.b64decode(data["audios"][0]))
        sh("ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ar", "44100", "-ac", "1", out)
        return True
    except Exception as e:  # fall back to the free voice
        print("Sarvam voice failed, using the free voice instead:", e)
        return False


async def tts_edge(text, out):
    import edge_tts
    mp3 = out.with_suffix(".mp3")
    await edge_tts.Communicate(text, EDGE_VOICE, rate="+5%").save(str(mp3))
    sh("ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ar", "44100", "-ac", "1", out)


def make_voice(text, out, dry):
    if dry:
        secs = max(1.6, len(text) * 0.075)
        sh("ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
           "-t", f"{secs:.2f}", out)
        return "silent (dry run)"
    if tts_sarvam(text, out):
        return "sarvam"
    asyncio.run(tts_edge(text, out))
    return "edge:" + EDGE_VOICE


E = html.escape

CSS = """
*{box-sizing:border-box;margin:0}
body{width:1080px;height:1920px;overflow:hidden;font-family:'Noto Sans','Noto Sans Devanagari','Noto Color Emoji',sans-serif;
background:radial-gradient(120% 70% at 50% 0%,#4a3bd6 0%,#1d2474 45%,#0b1026 100%);color:#eef1ff;position:relative}
.top{position:absolute;left:60px;right:120px;top:56px;display:flex;justify-content:space-between;align-items:center;font-weight:800;font-size:34px}
.logo{display:flex;align-items:center;gap:16px}.logo i{width:62px;height:62px;border-radius:16px;background:#fff;display:grid;place-items:center}
.logo b{color:#fcd34d}.site{font-size:30px;color:#c9cff5;font-weight:700}
.hook{position:absolute;left:60px;right:120px;top:170px;background:#fff;color:#111633;border-radius:28px;padding:26px 30px;
font-weight:800;font-size:58px;line-height:1.22;box-shadow:0 18px 40px rgba(0,0,0,.35)}
.hook.big{font-size:70px;top:200px}
.xl{position:absolute;left:60px;right:120px;top:520px;background:#fff;border-radius:22px;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,.45);color:#1b1b1b}
.xl.low{top:600px}
.tb{background:#1e7145;color:#fff;font-size:26px;font-weight:700;padding:14px 22px;display:flex;justify-content:space-between}
.fx{display:flex;gap:14px;align-items:center;border-bottom:2px solid #d9d9d9;font-size:26px;padding:10px 16px;color:#333}
.fx em{font-style:normal;color:#777;border-right:2px solid #d9d9d9;padding-right:14px}
table{border-collapse:collapse;width:100%;font-size:32px}
td,th{border:1.5px solid #d4d4d4;height:66px;padding:0 14px;text-align:right}
th{background:#f1f3f4;color:#555;font-weight:600;font-size:24px;text-align:center;height:40px}
td.h{text-align:left;font-weight:700;background:#f7f9fc}
td.rn{background:#f1f3f4;color:#666;text-align:center;font-size:24px;width:56px}
td.tot{background:#fff7d1;font-weight:800;color:#7a4b00}
.sel td:not(.rn){background:#e8f4ec}
.sel td.tot{background:#d9efe1}
.done td.tot{background:#fde68a;color:#3b2500}
.card{position:absolute;left:60px;right:120px;top:1150px;text-align:center;font-weight:800;font-size:64px;line-height:1.25;
background:rgba(255,255,255,.1);border:2px solid rgba(255,255,255,.25);border-radius:28px;padding:28px}
.keys{position:absolute;left:60px;right:120px;top:1150px;display:flex;justify-content:center;align-items:center;gap:22px;font-weight:800}
.key{min-width:170px;height:150px;padding:0 34px;border-radius:26px;background:linear-gradient(#ffffff,#dfe3f7);color:#111633;
font-size:72px;display:grid;place-items:center;box-shadow:0 12px 0 #8c93c7,0 26px 40px rgba(0,0,0,.45)}
.plus{font-size:80px;color:#67e8f9}
.cap{position:absolute;left:60px;right:120px;top:1430px;text-align:center;font-size:46px;line-height:1.35;font-weight:600;color:#fff}
.cap span{background:rgba(6,10,34,.78);padding:8px 18px;border-radius:14px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.end{position:absolute;left:60px;right:120px;top:620px;text-align:center}
.end .card{position:static;margin-bottom:26px}
.handles{font-size:44px;font-weight:800;color:#fcd34d}
"""

KEY_SVG = ('<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#4a3bd6" stroke-width="2.6" '
           'stroke-linecap="round"><circle cx="8" cy="12" r="4"/><path d="M12 12h9m-3 0v4m3-4v3"/></svg>')


def grid_html(grid, scene):
    if not grid:
        return ""
    state = scene.get("grid", "plain")  # plain | select | done
    cols = grid["columns"]
    rows = grid["rows"]
    show_tot = state == "done"
    letters = "ABCDEFGH"[:len(cols)]
    out = ['<div class="xl">',
           f'<div class="tb"><span>{E(grid.get("file", "Sales.xlsx"))}</span><span>Excel</span></div>',
           f'<div class="fx"><em>fx</em><span>{E(scene.get("formula", ""))}</span></div>',
           '<table><tr><th></th>' + "".join(f"<th>{c}</th>" for c in letters) + "</tr>"]
    cls = ' class="sel"' if state in ("select", "done") else ""
    if state == "done":
        cls = ' class="sel done"'
    out.append('<tr><td class="rn">1</td>' + "".join(f'<td class="h">{E(str(c))}</td>' for c in cols) + "</tr>")
    for i, r in enumerate(rows, start=2):
        cells = []
        for j, v in enumerate(r):
            if j == 0:
                cells.append(f'<td class="h">{E(str(v))}</td>')
            elif v is None:
                cells.append(f'<td class="tot">{"" if not show_tot else E(str(row_total(r)))}</td>')
            else:
                cells.append(f"<td>{E(str(v))}</td>")
        out.append(f'<tr{cls}><td class="rn">{i}</td>' + "".join(cells) + "</tr>")
    if grid.get("total_row"):
        n = len(rows) + 2
        tots = [col_total(rows, j) for j in range(1, len(cols))]
        cells = '<td class="h">Total</td>' + "".join(
            f'<td class="tot">{E(str(t)) if show_tot else ""}</td>' for t in tots)
        out.append(f'<tr{cls}><td class="rn">{n}</td>{cells}</tr>')
    out.append("</table></div>")
    return "".join(out)


def row_total(r):
    return sum(v for v in r[1:] if isinstance(v, (int, float)))


def col_total(rows, j):
    vals = []
    for r in rows:
        v = r[j]
        vals.append(row_total(r) if v is None else v)
    return sum(v for v in vals if isinstance(v, (int, float)))


def scene_html(job, i, scene):
    last = i == len(job["scenes"]) - 1
    parts = [f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>",
             f'<div class="top"><div class="logo"><i>{KEY_SVG}</i><span>EXCEL <b>KEYS</b></span></div>'
             f'<div class="site">excelkeys.in</div></div>',
             f'<div class="hook{" big" if i == 0 else ""}">{E(job["hook"])}</div>']
    if not last:
        parts.append(grid_html(job.get("grid"), scene))
    if scene.get("badge"):
        keys = [k.strip() for k in scene["badge"].split("+")]
        inner = '<span class="plus">+</span>'.join(f'<span class="key">{E(k if k else "+")}</span>' for k in keys)
        parts.append(f'<div class="keys">{inner}</div>')
    elif last:
        parts.append(f'<div class="end"><div class="card">{E(scene.get("screen", ""))}</div>'
                     f'<div class="handles">@excelkeys &nbsp;|&nbsp; excelkeys.in</div></div>')
    elif scene.get("screen"):
        parts.append(f'<div class="card">{E(scene["screen"])}</div>')
    parts.append(f'<div class="cap"><span>{E(scene["say"])}</span></div></body></html>')
    return "".join(parts)


def render_frames(job, outdir):
    from playwright.sync_api import sync_playwright
    paths = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        for i, scene in enumerate(job["scenes"]):
            page.set_content(scene_html(job, i, scene), wait_until="load")
            page.wait_for_timeout(150)
            path = outdir / f"scene{i:02d}.png"
            page.screenshot(path=str(path))
            paths.append(path)
        browser.close()
    return paths


def build(queue_file, dry=False):
    job = json.loads(pathlib.Path(queue_file).read_text(encoding="utf-8"))
    date = job["date"]
    outdir = ROOT / "out" / date
    work = outdir / "work"
    work.mkdir(parents=True, exist_ok=True)

    frames = render_frames(job, work)

    durs, voices, engine = [], [], ""
    for i, scene in enumerate(job["scenes"]):
        raw = work / f"voice{i:02d}.wav"
        engine = make_voice(scene["say"], raw, dry)
        d = duration(raw) + PAD
        padded = work / f"pad{i:02d}.wav"
        sh("ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", f"apad=whole_dur={d:.3f}", "-ar", "44100",
           "-ac", "1", padded)
        durs.append(d)
        voices.append(padded)

    # video: each scene image held for its line, with a short fade in
    clips = []
    for i, (img, d) in enumerate(zip(frames, durs)):
        clip = work / f"clip{i:02d}.mp4"
        sh("ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", FPS, "-t", f"{d:.3f}", "-i", img,
           "-vf", f"fade=t=in:st=0:d=0.15,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-r", FPS, clip)
        clips.append(clip)
    lst = work / "clips.txt"
    lst.write_text("".join(f"file '{c.name}'\n" for c in clips))
    video = work / "video.mp4"
    sh("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video)

    # audio: voice lines in order, a ding on every shortcut badge, mastered to about -14 LUFS
    alst = work / "voice.txt"
    alst.write_text("".join(f"file '{v.name}'\n" for v in voices))
    voice = work / "voice.wav"
    sh("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", alst, "-c", "copy", voice)
    ding = work / "ding.wav"
    sh("ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
       "sine=frequency=1568:duration=0.45,volume=0.35,afade=t=out:st=0.05:d=0.4", "-ar", "44100", "-ac", "1", ding)
    starts, t = [], 0.0
    for scene, d in zip(job["scenes"], durs):
        if scene.get("badge"):
            starts.append(t)
        t += d
    inputs = ["-i", voice] + sum((["-i", ding] for _ in starts), [])
    filt = "".join(f"[{k+1}:a]adelay={int(s*1000)}|{int(s*1000)}[d{k}];" for k, s in enumerate(starts))
    mix_in = "[0:a]" + "".join(f"[d{k}]" for k in range(len(starts)))
    filt += f"{mix_in}amix=inputs={len(starts)+1}:normalize=0,loudnorm=I=-14:TP=-2:LRA=11[a]"
    audio = work / "audio.m4a"
    sh("ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", filt, "-map", "[a]", "-ar", "44100",
       "-c:a", "aac", "-b:a", "160k", audio)

    final = outdir / "short.mp4"
    sh("ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
       "-c:a", "copy", "-shortest", "-movflags", "+faststart", final)
    (outdir / "cover.png").write_bytes(frames[0].read_bytes())

    tags = ", ".join(job.get("tags", []))
    upload = (f"# {job['title']}\n\n**Voice:** {engine}  \n**Length:** {sum(durs):.1f} s\n\n"
              f"## Title\n{job['title']}\n\n## Description\n{job['description']}\n\n"
              f"## Tags\n{tags}\n\n## Instagram / Facebook caption\n{job.get('caption', job['description'])}\n")
    (outdir / "upload.md").write_text(upload, encoding="utf-8")
    print(f"Done: {final} ({sum(durs):.1f} s, voice: {engine})")
    return outdir


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for f in args:
        build(f, dry="--dry" in sys.argv)
