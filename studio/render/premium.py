"""Excel Keys premium tutorials (Founder, 28 Dec 2026): the book-film look for Shorts, Reels and long videos.

Used by render.py when a script has "style": "premium". Same voice step (Sarvam, English) and the same
sheet/events idea as the old engine, plus: "step" labels, "ring" highlights, "explain" (formula parts that
light up on the spoken word) and "on": "<word>" to start any event exactly when that word is said.
No cartoon or stick-figure characters. "format": "long" renders 1920x1080, otherwise 1080x1920.
Env: VOICE_DIR (reuse v0.wav, v1.wav ... instead of calling the voice service), SCALE, WORKERS.
"""
import difflib, json, math, os, pathlib, re, shutil, subprocess
from multiprocessing import Pool
import numpy as np
import render as R

HERE = pathlib.Path(__file__).resolve().parent
COL = ["#38bdf8", "#f6c445", "#a78bfa", "#34d399", "#fb7185"]
_W = None


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def spoken_times(text, wav, s0, s1):
    """Word times from the real voice (faster-whisper) matched to the script; estimate if it is not installed."""
    est = R.word_times(text, s0, s1)
    try:
        global _W
        from faster_whisper import WhisperModel
        _W = _W or WhisperModel(os.environ.get("WHISPER", "base.en"), compute_type="int8")
        x = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-ar", "16000", "-ac", "1", "-f", "s16le", "-"], capture_output=True).stdout
        seg, _ = _W.transcribe(np.frombuffer(x, np.int16).astype(np.float32) / 32768, language="en", word_timestamps=True)
        hw = [(norm(w.word), w.start, w.end) for s in seg for w in s.words if norm(w.word)]
    except Exception as e:
        print("Word timing estimated:", str(e)[:80])
        return est
    a, known = [norm(w["w"]) for w in est], {}
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, [h[0] for h in hw], autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                known[i1 + k] = (hw[j1 + k][1], hw[j1 + k][2])
        elif tag == "replace":
            t0, t1, n = hw[j1][1], hw[j2 - 1][2], i2 - i1
            for k in range(n):
                known[i1 + k] = (t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n)
    for i, w in enumerate(est):
        if i in known:
            w["s"], w["e"] = round(float(known[i][0]), 3), round(float(known[i][1]), 3)
        elif i and w["s"] < est[i - 1]["e"]:
            w["s"] = est[i - 1]["e"]
            w["e"] = max(w["e"], w["s"] + .1)
    return est


def when(spec, ws, d, default=.1):
    """Time inside a scene: "on": word (or "word#2" for its second use), else "at" seconds (negative = from the end)."""
    if spec.get("on"):
        w, _, n = str(spec["on"]).partition("#")
        hit = [x for x in ws if norm(x["w"]) == norm(w)]
        if not hit:
            raise SystemExit(f'"on": "{spec["on"]}" is not a word of this voice line')
        return max(0, hit[int(n or 1) - 1]["s"] + float(spec.get("at", 0)))
    at = float(spec.get("at", default))
    return d + at if at < 0 else at


def timeline(job, work, dry):
    long = job.get("format") == "long"
    voices, caps, ev, t, eng, open_end, end_at, chapters = [], [], [], 0.0, "", None, None, []
    vd = os.environ.get("VOICE_DIR")
    for i, sc in enumerate(job["scenes"]):
        raw = work / f"voice{i:02d}.wav"
        if vd:
            R.sh("ffmpeg", "-y", "-loglevel", "error", "-i", pathlib.Path(vd) / f"v{i}.wav", "-ar", R.SR, "-ac", "1", raw)
            eng, s0, s1 = "sarvam (saved voice)", .08, R.duration(raw) - .1
        else:
            eng, s0, s1 = R.make_voice(sc["say"], raw, dry)
        last = i == len(job["scenes"]) - 1
        d = R.duration(raw) + float(sc.get("pause", .45 if long else .22)) + (2.2 if last else 0)
        pad = work / f"pad{i:02d}.wav"
        R.sh("ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", f"apad=whole_dur={d:.3f}", "-ar", R.SR, "-ac", "1", pad)
        voices.append(pad)
        ws = R.word_times(sc["say"], s0, s1) if dry else spoken_times(sc["say"], raw, s0, s1)
        caps += R.chunk([{"w": w["w"], "s": round(t + w["s"], 3), "e": round(t + w["e"], 3)} for w in ws], 6 if long else 4, 38 if long else 22)
        if sc.get("chapter"):
            chapters.append((t, sc["chapter"]))
        if sc.get("open"):
            open_end = t + d
        if sc.get("end") and end_at is None:
            end_at = t
        if sc.get("step"):
            k, _, ti = sc["step"].partition("|")
            ev.append({"do": "step", "kicker": k.strip(), "title": ti.strip(), "t": round(t, 3)})
        for e in sc.get("events", []):
            e = json.loads(json.dumps(e))
            at = when(e, ws, d)
            e.pop("on", None), e.pop("at", None)
            e["t"] = round(t + at, 3)
            if e["do"] == "type":
                e["cps"] = float(e.get("cps") or min(24, max(9, len(e["text"]) / max(.6, d - at - .5))))
            if e["do"] == "explain":
                c = 0
                for p in e["parts"]:
                    if p.get("note"):
                        p["t"] = round(t + when(p, ws, d), 3)
                        p.setdefault("color", COL[c % 5])
                        c += 1
                    else:
                        p["t"] = e["t"]
                e["dur"] = float(e.get("dur") or d - at)
            ev.append(e)
        t += d
    lim = end_at or t
    rem = job.get("reminders") or [{"at": round(lim * (.33 if not long else .3), 2), "kind": "subscribe", "text": "Subscribe for a daily Excel trick"},
                                   {"at": round(lim * (.72 if not long else .66), 2), "kind": "templates", "text": "Free templates: excelkeys.in"}]
    if job.get("reminders") == []:
        rem = []
    return {"voices": voices, "caps": caps, "events": ev, "total": t, "openEnd": open_end or 0.01, "look": job.get("look", "clean"), "endAt": end_at, "engine": eng, "chapters": chapters,
            "reminders": [{"t": float(r["at"]), "kind": r.get("kind"), "text": r["text"]} for r in rem]}


def _work(a):
    html, frames, w, h, scale, out = a
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
        err = []
        pg.on("pageerror", lambda e: err.append(str(e)))
        pg.goto(pathlib.Path(html).as_uri())
        try:
            pg.wait_for_function("window.ready===true", timeout=60000)
        except Exception:
            raise RuntimeError(f"engine did not start: {err}")
        for n, t in frames:
            pg.evaluate("t=>{render(t);return 1}", t)
            pg.screenshot(path=str(out / f"f{n:05d}.jpg"), type="jpeg", quality=92)
        if err:
            raise RuntimeError(err[0])
        b.close()


def frames(job, tl, work, scale, workers, times=None):
    long = job.get("format") == "long"
    data = {k: tl[k] for k in ("events", "caps", "endAt", "openEnd", "total", "reminders", "chapters")}
    data.update({k: job.get(k) for k in ("hook", "sheet", "end", "format", "look")})
    js = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    src = (HERE / "premium" / "engine.html").read_text(encoding="utf-8").replace("__BASE__", (HERE / "premium").as_uri() + "/")
    page = HERE / "premium" / f"_page_{job['date']}.html"
    page.write_text(src.replace('<script type="importmap">', f"<script>window.JOB={js};</script><script type=\"importmap\">", 1), encoding="utf-8")
    fd = work / "frames"
    shutil.rmtree(fd, ignore_errors=True)
    fd.mkdir(parents=True)
    items = [(i, t) for i, t in enumerate(times)] if times else [(i, i / R.FPS) for i in range(math.ceil(tl["total"] * R.FPS))]
    w, h = (1920, 1080) if long else (1080, 1920)
    try:
        with Pool(workers) as pool:
            pool.map(_work, [(str(page), items[k::workers], w, h, scale, fd) for k in range(workers) if items[k::workers]])
    finally:
        page.unlink(missing_ok=True)
    return fd, len(items)


def sounds(tl):
    sr, tot = R.SR, tl["total"]
    out = np.zeros(int(sr * (tot + 1)))
    rng = np.random.default_rng(5)
    key = R.noise(.03, .13, 1400, 5200)
    click = R.mix(R.noise(.03, .2, 1800, 6500), R.tone(210, .05, .12, 60))
    thock = R.mix(R.tone(130, .13, .3, 28), R.noise(.04, .16, 900, 4200))
    chime = R.mix(R.mix(R.tone(1046.5, 1.1, .11, 3.6), R.tone(1568, 1, .07, 4)), R.tone(2093, .8, .04, 5))
    air = R.noise(.7, .13, 300, 2600, "swell")
    low = R.mix(R.sweep(82, 36, 1.4, .5, 2.8), R.noise(.4, .08, 40, 260))
    turn = R.mix(R.noise(.05, .3, 1500, 6000), R.tone(420, .2, .14, 18))
    err = R.mix(R.tone(196, .4, .13, 7), R.tone(185, .4, .11, 7))

    def put(s, at, g=1.0):
        i = int(at * sr)
        if 0 <= i < len(out):
            j = min(len(out), i + len(s))
            out[i:j] += g * s[: j - i]
    oe = tl["openEnd"]
    if oe > 1.5 and tl.get("look") == "3d":
        put(low, .02, .7), put(air, max(0, oe - 1.4)), put(turn, oe - .8), put(turn, oe - .55, .7), put(low, oe - .72), put(chime, oe - .6, 1.2), put(air, oe - .1)
    elif oe > 1.5:  # clean look (Founder, 29 Dec 2026): no key-turn sounds, one soft hit on the hook and a whoosh into the lesson
        put(low, .02, .55), put(air, max(0, oe - .45), .6)
    for e in tl["events"]:
        t, k = e["t"], e["do"]
        if k == "type":
            for n, ch in enumerate(e["text"]):
                if ch.strip():
                    put(key, t + n / e["cps"], .7 + .5 * rng.random())
        elif k == "key":
            put(thock, t + .42, 1.1)
        elif k == "tag":
            put(err if e.get("kind") == "error" else chime, t)
        elif k == "fill":
            put(chime, t + .05)
        elif k in ("ring", "select", "move"):
            put(click, t, .6)
        elif k == "explain":
            for p in e["parts"]:
                if p.get("note"):
                    put(click, p["t"])
        elif k in ("step", "zoom"):
            put(air, max(0, t - .1), .45)
    if tl["endAt"]:
        put(low, tl["endAt"], .7), put(air, tl["endAt"]), put(chime, tl["endAt"] + .3)
    put(click, tot - 1.35, 1.2), put(chime, tot - 1.3)
    return out


def music(tl):
    """Original warm cinematic bed: slow strings-like pad, soft piano notes, a low pulse once the lesson starts."""
    sr, tot = R.SR, tl["total"]
    n = int(sr * (tot + 1))
    out, f = np.zeros(n), lambda m: 440 * 2 ** ((m - 69) / 12)
    prog, bar, k = [[50, 57, 62, 65, 69], [46, 53, 58, 62, 65], [41, 53, 57, 60, 65], [48, 55, 60, 64, 67]], 3.2, 0
    while k * bar < tot:
        a, c = int(k * bar * sr), prog[k % 4]
        L = min(n - a, int((bar + .9) * sr))
        s = np.arange(L) / sr
        e = np.minimum(1, s / 1.1) * np.minimum(1, np.maximum(0, (bar + .9 - s)) / .9)
        for m in c:
            for det in (-.05, .05):
                out[a:a + L] += .010 * e * (np.sin(2 * np.pi * f(m + det) * s) + .35 * np.sin(4 * np.pi * f(m + det) * s))
        for i, (o, m) in enumerate([(0, c[2] + 12), (.8, c[4] + 12), (1.6, c[3] + 12), (2.4, c[4] + 12)]):
            i0 = int((k * bar + o) * sr)
            q = min(n - i0, int(1.6 * sr))
            if q > 0:
                x = np.arange(q) / sr
                out[i0:i0 + q] += .026 * np.exp(-2.6 * x) * np.minimum(1, x * 200) * (np.sin(2 * np.pi * f(m) * x) + .3 * np.sin(4 * np.pi * f(m) * x) * np.exp(-3 * x))
            if k * bar + o >= tl["openEnd"] and q > 0:
                x = np.arange(min(q, int(.3 * sr))) / sr
                out[i0:i0 + len(x)] += .045 * np.sin(2 * np.pi * (46 + 40 * np.exp(-30 * x)) * x) * np.exp(-11 * x)
        k += 1
    t = np.arange(n) / sr
    return out * np.minimum(1, t / .6) * np.minimum(1, np.maximum(0, tot + .1 - t) / 1.6)


def srt(caps):
    def ts(x):
        return f"{int(x // 3600):02d}:{int(x // 60 % 60):02d}:{int(x % 60):02d},{int(x % 1 * 1000):03d}"
    return "\n".join(f"{i}\n{ts(c['words'][0]['s'])} --> {ts(c['words'][-1]['e'] + .1)}\n{' '.join(w['w'] for w in c['words'])}\n" for i, c in enumerate(caps, 1))


def build(job, dry=False, preview=False, times=None):
    R.LANG = "en"
    outdir = R.ROOT / "out" / job["date"]
    work = outdir / "work"
    work.mkdir(parents=True, exist_ok=True)
    long = job.get("format") == "long"
    tl = timeline(job, work, dry)
    (work / "timeline.json").write_text(json.dumps({k: v for k, v in tl.items() if k != "voices"}, ensure_ascii=False))
    print(f"{tl['total']:.1f} s, open ends {tl['openEnd']:.2f}, end card {tl['endAt']}, voice {tl['engine']}")
    workers = int(os.environ.get("WORKERS", "4"))
    if preview:
        times = times or [i * 1.5 for i in range(int(tl["total"] / 1.5) + 1)]
        print("Preview frames in", frames(job, tl, work, 1, workers, times)[0])
        return outdir
    fd, n = frames(job, tl, work, int(os.environ.get("SCALE", "1" if long else "2")), workers)
    (work / "voice.txt").write_text("".join(f"file '{v.name}'\n" for v in tl["voices"]))
    R.sh("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", work / "voice.txt", "-c", "copy", work / "voice.wav")
    R.write_wav(work / "sfx.wav", sounds(tl)), R.write_wav(work / "music.wav", music(tl))
    flt = ("[0:a]highpass=f=75,acompressor=threshold=-20dB:ratio=2.5:attack=6:release=120:makeup=2,loudnorm=I=-16:TP=-3,asplit=2[v1][v2];[2:a]volume=1.6[mm];"
           "[mm][v2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=450[m];[1:a]volume=.8[s];"
           "[v1][s][m]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-2:LRA=11[a]")
    R.sh("ffmpeg", "-y", "-loglevel", "error", "-i", work / "voice.wav", "-i", work / "sfx.wav", "-i", work / "music.wav", "-filter_complex", flt, "-map", "[a]",
         "-t", f"{tl['total']:.3f}", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", work / "audio.m4a")
    final = outdir / ("long.mp4" if long else "short.mp4")
    R.sh("ffmpeg", "-y", "-loglevel", "error", "-framerate", R.FPS, "-i", fd / "f%05d.jpg", "-i", work / "audio.m4a", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "copy", "-shortest", "-movflags", "+faststart", final)
    cov = min(n - 1, int(min(tl["openEnd"] * .45, 1.4) * R.FPS))
    R.sh("ffmpeg", "-y", "-loglevel", "error", "-i", fd / f"f{cov:05d}.jpg", "-vf", "scale=1920:1080" if long else "scale=1080:1920", outdir / "cover.png")
    (outdir / "captions.srt").write_text(srt(tl["caps"]), encoding="utf-8")
    # YouTube shows chapters only when each one is at least 10 s long
    keep = []
    for c in tl["chapters"]:
        if not keep or c[0] - keep[-1][0] >= 10:
            keep.append(c)
    ch = "".join(f"{int(a // 60)}:{int(a % 60):02d} {b}\n" for a, b in keep)
    (outdir / "upload.md").write_text(f"# {job['title']}\n\n**Voice:** {tl['engine']}  \n**Length:** {tl['total']:.1f} s\n\n## Title\n{job['title']}\n\n## Description\n{job['description']}\n\n"
                                      + (f"## Chapters\n{ch}\n" if ch else "") + f"## Tags\n{', '.join(job.get('tags', []))}\n\n## Instagram / Facebook caption\n{job.get('caption', '')}\n", encoding="utf-8")
    print(f"Done: {final} ({tl['total']:.1f} s)")
    return outdir
