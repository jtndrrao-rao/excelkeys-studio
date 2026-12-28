"""Excel Keys: daily Instagram Story image (1080x1920) for the day's Short.

Usage: python studio/story/make_story.py studio/queue/<date>.json studio/out/<date>/cover.png studio/out/<date>/story.png

Instagram Stories cannot be posted through vidIQ, so this makes a ready-to-post Story:
hook + a framed preview of the Reel cover + the keys + "Watch the full trick in the Reel"
(English since 27 Dec 2026; a Hindi script still gets the Hindi lines). Jitendra posts it from the
Instagram app (add the Reel link sticker / a poll sticker there). Key content stays inside the
Story safe area (top 220 px and bottom 300 px are left for Instagram's own buttons).
Fonts: the GitHub Action has fonts-noto-core installed. For a local run, set STORY_FONT_DIR to a
folder with noto-sans-devanagari-devanagari-800-normal.woff2 and -latin-800-normal.woff2.
"""
import html, json, os, pathlib, re, sys

from playwright.sync_api import sync_playwright


def hook_html(hook):
    out = []
    for line in hook.split("\n"):
        esc = html.escape(line)
        esc = re.sub(r"\*(.+?)\*", r"<b>\1</b>", esc)
        out.append(esc)
    return "<br>".join(out)


def font_faces():
    d = os.environ.get("STORY_FONT_DIR")
    if not d:
        return ""
    faces = []
    for sub in ("devanagari", "latin"):
        f = pathlib.Path(d) / f"noto-sans-devanagari-{sub}-800-normal.woff2"
        if f.exists():
            faces.append(f"@font-face{{font-family:'Noto Sans Devanagari';font-weight:800;src:url('{f.as_uri()}') format('woff2')}}")
    return "\n".join(faces)


def is_hindi(job):
    if (job.get("lang") or "").lower() in ("hi", "en"):
        return job["lang"].lower() == "hi"
    says = " ".join(sc.get("say", "") for sc in job.get("scenes", []))
    return any("\u0900" <= ch <= "\u097f" for ch in says)


def build(job, cover_uri):
    hi = is_hindi(job)
    kick = "आज की Excel Trick" if hi else "Today's Excel Trick"
    cta = "पूरी Trick Reel में देखो" if hi else "Watch the full trick in the Reel"
    keys = (job.get("end") or {}).get("keys") or []
    keycaps = "<span class='plus'>+</span>".join(f"<span class='k'>{html.escape(k)}</span>" for k in keys)
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
{font_faces()}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1920px;overflow:hidden;font-family:'Noto Sans','Noto Sans Devanagari','Noto Color Emoji',sans-serif;
 background:radial-gradient(120% 70% at 50% 25%,#2f47d6 0%,#1a2490 40%,#0b1040 100%);position:relative;color:#fff}}
.glow{{position:absolute;width:900px;height:900px;left:90px;top:620px;border-radius:50%;background:radial-gradient(circle,rgba(124,92,255,.55),rgba(124,92,255,0) 65%)}}
.logo{{position:absolute;top:232px;left:0;right:0;display:flex;justify-content:center;align-items:center;gap:14px;font-weight:800;font-size:32px;letter-spacing:5px}}
.logo i{{width:54px;height:54px;border-radius:14px;background:#fff;display:grid;place-items:center}}
.kick{{position:absolute;top:312px;left:50%;transform:translateX(-50%) rotate(-2deg);background:#fcd34d;color:#0b1040;font-weight:800;font-size:38px;padding:10px 30px;border-radius:14px;white-space:nowrap;box-shadow:0 10px 24px rgba(0,0,0,.35)}}
.hook{{position:absolute;top:408px;left:60px;right:60px;text-align:center;font-weight:800;font-size:66px;line-height:1.22;text-shadow:0 4px 18px rgba(0,0,0,.4)}}
.hook b{{color:#fcd34d}}
.card{{position:absolute;top:648px;left:50%;width:500px;height:889px;margin-left:-250px;border-radius:38px;overflow:hidden;border:8px solid #fff;
 transform:rotate(-2.5deg);box-shadow:0 30px 70px rgba(0,0,0,.55);background:#0c1040}}
.card img{{width:100%;height:100%;object-fit:cover;display:block}}
.badge{{position:absolute;top:620px;left:250px;transform:rotate(-8deg);background:#e5332a;color:#fff;font-weight:800;font-size:36px;padding:10px 24px;border-radius:12px;box-shadow:0 10px 22px rgba(0,0,0,.4);display:flex;align-items:center;gap:12px}}
.badge svg{{width:30px;height:30px}}
.keys{{position:absolute;top:1478px;left:0;right:0;display:flex;justify-content:center;align-items:center;gap:14px}}
.k{{background:#fff;color:#16227a;font-weight:800;font-size:50px;padding:14px 30px;border-radius:18px;border-bottom:8px solid #b9c2ff;box-shadow:0 12px 26px rgba(0,0,0,.45)}}
.plus{{font-weight:800;font-size:52px;color:#67e8f9}}
.cta{{position:absolute;top:1598px;left:0;right:0;text-align:center;font-weight:800;font-size:48px}}
.cta small{{display:block;margin-top:10px;font-size:34px;color:#67e8f9;letter-spacing:1px}}
</style></head><body>
<div class="glow"></div>
<div class="logo"><i><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#2438b8" stroke-width="2.8" stroke-linecap="round"><circle cx="8" cy="12" r="4"/><path d="M12 12h9m-3 0v4m3-4v3"/></svg></i>EXCEL KEYS</div>
<div class="kick">{kick}</div>
<div class="hook"{' style="font-size:52px;line-height:1.14;top:400px"' if job["hook"].count(chr(10)) >= 2 else ''}>{hook_html(job["hook"])}</div>
<div class="card"><img src="{cover_uri}"></div>
<div class="badge"><svg viewBox="0 0 24 24" fill="#fff"><path d="M7 4l13 8-13 8z"/></svg>NEW REEL</div>
<div class="keys">{keycaps}</div>
<div class="cta">{cta}<small>@excelkeys &nbsp;|&nbsp; Free Templates: excelkeys.in</small></div>
</body></html>"""


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(2)
    job = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    cover = pathlib.Path(sys.argv[2]).resolve()
    out = pathlib.Path(sys.argv[3]).resolve()
    page_file = out.with_suffix(".html")
    page_file.write_text(build(job, cover.as_uri()), encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        pg.goto(page_file.as_uri())
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(out))
        b.close()
    page_file.unlink()
    print(f"Story image: {out}")


if __name__ == "__main__":
    main()
