"""Excel Keys QA Reviewer (EK-23), step 1: checks a queue script before it is rendered.

Usage: python3 studio/qa/check_script.py studio/queue/<date>.json [--json out.json]
Exit code 0 = PASS (warnings allowed), 1 = FAIL.
Rules come from studio/WRITER.md (viral playbook, SEO pack, schema v2).
Since 27 Dec 2026 every Short is in English (Founder's rule): any Devanagari text is a FAIL.
"""
import json, re, sys, pathlib

DEV = re.compile(r"[\u0900-\u097F]")
LATIN_WORD = re.compile(r"[A-Za-z]{2,}")
CELL = re.compile(r"^([A-Z]{1,2})(\d{1,3})$")
EVENTS = {"type", "move", "key", "tag", "select", "deselect", "fill", "clear", "zoom", "card", "freeze", "unfreeze"}
BANNED = ["artificial intelligence", "chatgpt", "claude", "made with ai", "ai generated", "ai-generated",
          "एआई", "guaranteed", "100% guarantee"]
SUB_LINE = "Subscribe"
TPL_LINK = "https://excelkeys.in"


def col_index(letters):
    n = 0
    for ch in letters:
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def parse_cell(ref):
    m = CELL.match(str(ref).strip())
    if not m:
        return None
    return int(m.group(2)) - 1, col_index(m.group(1))


def parse_range(rng):
    parts = str(rng).split(":")
    if len(parts) != 2:
        return None
    a, b = parse_cell(parts[0]), parse_cell(parts[1])
    if not a or not b:
        return None
    return a, b


def num(v):
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).replace(",", "").strip())
    except ValueError:
        return None


class Report:
    def __init__(self):
        self.fails, self.warns, self.passes = [], [], []

    def check(self, ok, msg, warn=False):
        if ok:
            self.passes.append(msg)
        elif warn:
            self.warns.append(msg)
        else:
            self.fails.append(msg)
        return ok


def verify_formulas(job, r):
    """Recalculate every formula the video shows in LibreOffice and compare with the value on screen."""
    import csv, shutil, subprocess, tempfile
    rows = job["sheet"]["rows"]
    grid = {}
    for ri, row in enumerate(rows, 1):
        for ci, v in enumerate(row):
            if v != "":
                grid[f"{chr(65 + ci)}{ri}"] = v
    known, cases = {}, []

    def val(v):
        n = num(v)
        return v if n is None else (int(n) if n == int(n) else n)

    for si, sc in enumerate(job["scenes"], 1):
        for ev in sc.get("events", []):
            d = ev.get("do")
            if d == "type":
                t = str(ev.get("text", ""))
                if t.startswith("="):
                    known[ev["cell"]] = t
                else:
                    known.pop(ev["cell"], None)
                    grid[ev["cell"]] = t
            elif d == "clear":
                grid.pop(ev["cell"], None); known.pop(ev["cell"], None)
            elif d == "fill":
                known.update(ev.get("formulas", {}))
                for ref, v in ev.get("cells", {}).items():
                    if ref in known:
                        snap = {k: val(x) for k, x in grid.items() if k not in known}
                        snap.update(known)
                        cases.append((si, ref, known[ref], str(v), snap))
                    else:
                        grid[ref] = v
    if not cases:
        return
    if not shutil.which("soffice"):
        r.check(False, f"{len(cases)} formula results not recalculated here (LibreOffice missing): the writer must run this check where soffice exists", warn=True)
        return
    try:
        from openpyxl import Workbook
    except ImportError:
        r.check(False, "openpyxl missing, formulas not recalculated", warn=True)
        return
    with tempfile.TemporaryDirectory() as td:
        for i, (si, ref, f, shown, snap) in enumerate(cases):
            wb = Workbook(); ws = wb.active
            for k, v in snap.items():
                ws[k] = v
            wb.save(f"{td}/c{i}.xlsx")
        subprocess.run(["soffice", "--headless", "--convert-to", "csv", "--outdir", td] + [f"{td}/c{i}.xlsx" for i in range(len(cases))],
                       capture_output=True, timeout=240)
        for i, (si, ref, f, shown, snap) in enumerate(cases):
            rr, cc = parse_cell(ref)
            try:
                got = list(csv.reader(open(f"{td}/c{i}.csv", encoding="utf-8")))[rr][cc]
            except Exception:
                got = "?"
            a, b = num(got), num(shown)
            same = (abs(a - b) < 0.006) if a is not None and b is not None else got.strip().lower() == shown.strip().lower()
            r.check(same, f"Scene {si} {ref} {f} shows {shown}, recalculated {got}")


PREMIUM_EVENTS = {"type", "move", "key", "tag", "select", "deselect", "fill", "clear", "zoom", "ring", "step", "explain"}


def check_premium(job):
    """Premium English style (Founder, 28 Dec 2026): no cartoons, book-film look, step-by-step teaching."""
    r = Report()
    long = job.get("format") == "long"
    req = ["date", "slug", "hook", "sheet", "scenes", "end", "title", "description", "tags"] + ([] if long else ["caption"])
    missing = [k for k in req if k not in job]
    if not r.check(not missing, f"Required fields present (missing: {', '.join(missing) or 'none'})"):
        return r
    blob = json.dumps(job, ensure_ascii=False)
    r.check(not DEV.search(blob), "Fully in English, no Hindi/Devanagari")
    r.check(job.get("lang") == "en", 'lang is "en"')
    r.check(job.get("look", "clean") != "3d", "Clean look: no key, lock or 3D floor (Founder, 29 Dec 2026)")
    r.check("coldopen" not in job and not any(sc.get("meme") for sc in job["scenes"]), "No cartoon or stickman (no coldopen, no meme)")
    hook = re.sub(r"[*\n]", " ", job["hook"])
    r.check(len(re.findall(r"[\w']+", hook)) <= 9, f"Hook max 9 words ({hook.strip()})")

    sh = job["sheet"]; rows = sh.get("rows", []); cols = sh.get("cols", [])
    n = len(rows[0]) if rows else 0
    r.check(3 <= n <= (7 if long else 5), f"Sheet has 3-{7 if long else 5} columns (has {n})")
    r.check(len(cols) == n and all(len(x) == n for x in rows), "Column widths and rows match the header")
    r.check(len(rows) <= (13 if long else 10), f"At most {13 if long else 10} rows so text stays big (has {len(rows)})")

    def ok_ref(ref):
        p = parse_cell(ref)
        return bool(p) and p[0] < len(rows) + 6 and p[1] < n

    def ok_range(x):
        if ":" not in str(x):
            return ok_ref(x)
        p = parse_range(x)
        return bool(p) and all(a[1] < n for a in p)

    scenes = job["scenes"]
    lo, hi = (12, 45) if long else (7, 10)
    r.check(lo <= len(scenes) <= hi, f"{lo}-{hi} scenes (has {len(scenes)})")
    r.check(bool(scenes[0].get("open")), "First scene is the opening shot (open: true)")
    r.check(all(sc.get("say") for sc in scenes), "Every scene has a voice line")
    steps = [sc["step"] for sc in scenes if sc.get("step")]
    r.check(len(steps) >= (6 if long else 4), f"On-screen step titles explain each part (has {len(steps)})")
    r.check(all("|" in x for x in steps), 'Step titles look like "STEP 1 | Type the *ID*"')
    words = 0
    explained = False
    for i, sc in enumerate(scenes, 1):
        say = sc.get("say", ""); nw = len(say.split()); words += nw
        r.check(nw <= (42 if long else 22), f"Scene {i} voice line max {42 if long else 22} words (has {nw})")
        r.check(not re.search(r"[=$]|\b[A-Z]{1,2}\d{1,3}\b", say), f"Scene {i} voice line has no raw formula or cell address")
        spoken = re.findall(r"[a-z0-9']+", say.lower())
        body = i > 1 and not sc.get("end") and i < len(scenes)
        evs = sc.get("events", [])
        if body and not any(x.get("end") for x in scenes[:i]):
            r.check(bool(evs), f"Scene {i} shows something on screen while the voice explains it")
        for ev in evs:
            d = ev.get("do")
            r.check(d in PREMIUM_EVENTS, f"Scene {i} event '{d}' is valid")
            if "cell" in ev:
                r.check(ok_range(ev["cell"]), f"Scene {i} {d} cell {ev['cell']} inside the sheet")
            if "range" in ev:
                r.check(ok_range(ev["range"]), f"Scene {i} {d} range {ev['range']} valid")
            ons = [ev.get("on")] + [q.get("on") for q in ev.get("parts", [])]
            for on in [o for o in ons if o]:
                w = re.sub(r"[^a-z0-9']", "", on.split("#")[0].lower())
                r.check(w in spoken, f"Scene {i} cue word '{on}' is spoken in that line")
            if d == "explain":
                explained = True
                for q in ev.get("parts", []):
                    if "range" in q:
                        r.check(ok_range(q["range"]), f"Scene {i} explain range {q['range']} valid")
    r.check(explained or "=" not in json.dumps([sc.get("events", []) for sc in scenes]), "The formula is explained part by part (explain event)")
    if long:
        r.check(sum(1 for sc in scenes if sc.get("chapter")) >= 3, "At least 3 chapters")
    else:
        r.check(words <= 105, f"At most 105 spoken words, about 40 s (has {words})")
        tail = " ".join(sc["say"].lower() for sc in scenes[-2:])
        r.check(bool(scenes[-2].get("end")), "Second-last scene has end: true")
        r.check("save" in tail and any(w in tail for w in ("send", "share", "comment")), "Ending asks to save and send/comment")
    last = " ".join(sc["say"].lower() for sc in scenes[-3:])
    r.check("subscribe" in last, "Ending asks to subscribe")
    r.check("excel keys dot in" in last, "Ending mentions free templates at Excel Keys dot in")
    verify_formulas(job, r)

    title, desc, tags = job["title"], job["description"], job["tags"]
    r.check(len(title) <= 70, f"Title max 70 characters (has {len(title)})")
    r.check(bool(re.search("excel", title, re.I)), "Title contains Excel")
    r.check(long != title.rstrip().endswith("#shorts"), "Title ends with #shorts only for a Short")
    r.check(len(desc.strip().splitlines()[0]) >= 60, "Description's first line answers the question directly")
    r.check("🔔" in desc and "Subscribe" in desc and "📥" in desc and TPL_LINK in desc, "Description has Subscribe and free templates lines")
    r.check(not re.search("[<>]", desc + title), "No < or > in YouTube text")
    r.check(len(re.findall(r"^\s*\d\.", desc, re.M)) >= 3, "Description has 3 numbered points")
    r.check(len(re.findall(r"#\w+", desc)) == 5 and "#excelkeys" in desc, "Description has 5 hashtags incl. #excelkeys")
    r.check(6 <= len(tags) <= 12 and "excel keys" in [t.lower() for t in tags], f"6-12 tags incl. 'excel keys' (has {len(tags)})")
    if not long:
        r.check("#excelkeys" in job["caption"] and len(re.findall(r"#\w+", job["caption"])) == 5, "Caption has 5 hashtags incl. #excelkeys")
    low = blob.lower()
    hits = [b for b in BANNED if b in low]
    r.check(not hits and not re.search(r"\bai\b", low), f"No AI mention or unsafe claims (found: {hits or 'none'})")
    used = pathlib.Path(__file__).resolve().parents[1] / "topics-used.md"
    if used.exists():
        hp = re.sub(r"[*\n\s]", "", job["hook"])
        dup = [l for l in used.read_text(encoding="utf-8").splitlines()
               if l.startswith("- ") and not l.startswith(f"- {job['date']}") and hp in re.sub(r'[*\s"]', "", l)]
        r.check(not dup, "Hook not used before (topics-used.md)")
    return r


def check(job):
    if job.get("style") == "premium":
        return check_premium(job)
    r = Report()
    r.check(False, 'style is "premium" (the cartoon style stopped on 28 Dec 2026)')
    req = ["date", "slug", "hook", "sheet", "scenes", "end", "title", "description", "caption", "tags"]
    missing = [k for k in req if k not in job]
    if not r.check(not missing, f"Required fields present (missing: {', '.join(missing) or 'none'})"):
        return r

    # Language: English only (Founder, 27 Dec 2026). No Devanagari anywhere in the script.
    dev_fields = [k for k in ("hook", "pill", "title", "description", "caption", "save", "coldopen", "end", "scenes", "tags", "sheet")
                  if k in job and DEV.search(json.dumps(job[k], ensure_ascii=False))]
    r.check(not dev_fields, f"Script is fully in English, no Hindi/Devanagari (found in: {', '.join(dev_fields) or 'none'})")
    r.check((job.get("lang") or "en") == "en", f"lang is \"en\" (is {job.get('lang')!r})")

    # Hook
    hook = re.sub(r"[*\n]", " ", job["hook"])
    words = [w for w in hook.split() if re.search(r"\w", w) and w.rstrip(":").upper() != "POV"]
    r.check(len(words) <= 8, f"Hook max 8 words after the POV: label (has {len(words)})")
    r.check(hook.strip().startswith("POV") or "|" in hook or " vs " in hook.lower(),
            "Hook starts with POV: or is a contrast (Fresher | Senior)")
    r.check(not re.search(r"\b(SUM|VLOOKUP|XLOOKUP|INDEX|MATCH|IF|COUNTIF|SUMIFS?)\b", hook),
            "Hook names the pain/result, not a formula")

    # Sheet
    sh = job["sheet"]
    rows, cols = sh.get("rows", []), sh.get("cols", [])
    ncols = len(rows[0]) if rows else 0
    r.check(4 <= ncols <= 6, f"Sheet has 4-6 columns (has {ncols})")
    r.check(len(cols) == ncols, f"cols widths match columns ({len(cols)} vs {ncols})")
    r.check(all(150 <= c.get("w", 0) <= 300 for c in cols), "Column widths 150-300 px")
    r.check(all(len(row) == ncols for row in rows), "Every row has the same number of cells")
    z = sh.get("zoom", 1.6)
    r.check(1.5 <= z <= 1.8, f"Sheet zoom 1.5-1.8 (is {z})")

    def in_sheet(ref):
        p = parse_cell(ref)
        return bool(p) and p[0] < max(len(rows), 1) + 30 and p[1] < ncols

    r.check(in_sheet(sh.get("active", "A1")), f"Active cell {sh.get('active')} is inside the sheet")

    # Funny cold open and meme cutaways (original cartoons drawn by the engine)
    kinds_ok = {"fall", "fly", "crash", "sweat", "freeze", "blown"}
    all_scenes = job["scenes"]
    memes = [sc["meme"] for sc in all_scenes if sc.get("meme") and not sc.get("say")]
    co = job.get("coldopen")
    used_kinds = ([co.get("kind")] if co else []) + [m.get("kind") for m in memes]
    if co:
        r.check(co.get("kind") in kinds_ok, f"Cold open kind '{co.get('kind')}' is valid")
        r.check(float(co.get("dur", 1.8)) <= 2.0, f"Cold open 2 s or less ({co.get('dur', 1.8)} s)")
        r.check(bool(co.get("text")), "Cold open has on-screen text tied to the topic")
    else:
        r.check(False, "No funny cold open (add coldopen for a stronger first 2 seconds)", warn=True)
    r.check(len(memes) <= 2, f"At most 2 meme cutaways (has {len(memes)})")
    for m in memes:
        r.check(m.get("kind") in kinds_ok, f"Meme kind '{m.get('kind')}' is valid")
        r.check(1.0 <= float(m.get("dur", 1.5)) <= 2.0, f"Meme cutaway 1-2 s ({m.get('dur', 1.5)} s)")
        r.check(bool(m.get("text")), "Meme cutaway has on-screen text tied to the topic")
    r.check(len(used_kinds) == len(set(used_kinds)), f"No meme kind repeated inside one Short ({used_kinds})")
    if all_scenes:
        r.check(not (all_scenes[0].get("meme") and not all_scenes[0].get("say")), "First scene is a voice scene (use coldopen for an opening gag)")
        r.check(all(sc.get("say") for sc in all_scenes[-2:]), "Last two scenes are voice CTA scenes, not memes")

    # Scenes (voice scenes only)
    scenes = [sc for sc in all_scenes if sc.get("say")]
    r.check(6 <= len(scenes) <= 8, f"6-8 voice scenes (has {len(scenes)})")
    for i, sc in enumerate(scenes, 1):
        say = sc.get("say", "")
        nw = len(say.split())
        r.check(nw < 14 or (sc.get("end") or i == len(scenes)), f"Scene {i} voice line under 14 words (has {nw})", warn=True)
        r.check(not DEV.search(say) and bool(LATIN_WORD.search(say)), f"Scene {i} voice line is plain English")
        r.check(not re.search(r"[=$]|\b[A-Z]{1,2}\d{1,3}\b", say),
                f"Scene {i} voice line has no raw formula or cell address (write it the way it is spoken)", warn=True)
        for ev in sc.get("events", []):
            d = ev.get("do")
            r.check(d in EVENTS, f"Scene {i} event type '{d}' is valid")
            for key in ("cell",):
                if key in ev:
                    r.check(in_sheet(ev[key]), f"Scene {i} {d} cell {ev[key]} inside sheet")
            if "range" in ev:
                r.check(parse_range(ev["range"]) is not None, f"Scene {i} range {ev['range']} valid")

    # CTA scenes
    if len(scenes) >= 2:
        pen, last = scenes[-2], scenes[-1]
        r.check(bool(pen.get("end")), "Second-last scene is marked end: true")
        ps, ls = pen.get("say", "").lower(), last.get("say", "").lower()
        r.check("save" in ps, "Second-last scene says Save this")
        r.check(any(w in ps for w in ("send", "share", "comment")), "Second-last scene has share/comment CTA")
        r.check("subscribe" in ls, "Last scene asks to Subscribe")
        r.check("excel keys dot in" in ls, "Last scene mentions Excel Keys dot in (free templates)")

    # Numbers: apply fills, then check SUM formulas and Total row/column
    grid = [list(row) for row in rows]

    def get(rc):
        rr, cc = rc
        if rr < len(grid) and cc < len(grid[rr]):
            return grid[rr][cc]
        return ""

    def put(rc, v):
        rr, cc = rc
        while rr >= len(grid):
            grid.append([""] * ncols)
        grid[rr][cc] = v

    formulas = {}
    for sc in scenes:
        for ev in sc.get("events", []):
            if ev.get("do") == "fill":
                for ref, v in ev.get("cells", {}).items():
                    p = parse_cell(ref)
                    if p:
                        put(p, v)
                formulas.update(ev.get("formulas", {}))
            elif ev.get("do") == "clear" and parse_cell(ev.get("cell", "")):
                put(parse_cell(ev["cell"]), "")
    sum_re = re.compile(r"^=SUM\(([A-Z]{1,2}\d+):([A-Z]{1,2}\d+)\)$", re.I)
    for ref, f in formulas.items():
        m = sum_re.match(f.replace(" ", ""))
        p = parse_cell(ref)
        if not m or not p:
            r.check(False, f"Formula {ref} {f} could not be verified automatically", warn=True)
            continue
        (r1, c1), (r2, c2) = parse_cell(m.group(1).upper()), parse_cell(m.group(2).upper())
        total = sum(num(get((a, b))) or 0 for a in range(r1, r2 + 1) for b in range(c1, c2 + 1))
        got = num(get(p))
        r.check(got is not None and abs(got - total) < 1e-6, f"{ref} {f} = {total:g} (shown {get(p)})")
    if rows:
        head = [str(h).strip().lower() for h in rows[0]]
        if "total" in head:
            tc = head.index("total")
            for ri in range(1, len(grid)):
                shown = num(get((ri, tc)))
                if shown is None:
                    continue
                vals = [num(get((ri, c))) for c in range(1, ncols) if c != tc]
                exp = sum(v for v in vals if v is not None)
                r.check(abs(shown - exp) < 1e-6, f"Row {ri + 1} Total = {exp:g} (shown {get((ri, tc))})")
        for ri in range(1, len(grid)):
            if str(get((ri, 0))).strip().lower() == "total":
                for c in range(1, ncols):
                    shown = num(get((ri, c)))
                    if shown is None:
                        continue
                    exp = sum(num(get((k, c))) or 0 for k in range(1, ri))
                    r.check(abs(shown - exp) < 1e-6, f"Column {chr(65 + c)} Total = {exp:g} (shown {get((ri, c))})")

    # SEO pack
    title = job["title"]
    r.check(len(title) <= 70, f"Title under 70 characters (has {len(title)})")
    r.check(title.rstrip().endswith("#shorts"), "Title ends with #shorts")
    r.check(bool(re.search(r"excel", title, re.I)), "Title contains the main keyword (Excel)")
    desc = job["description"]
    first = desc.strip().splitlines()[0] if desc.strip() else ""
    r.check(len(first) >= 60, "Description first line answers the question directly")
    r.check(SUB_LINE in desc and "🔔" in desc, "Description has the Subscribe line")
    r.check(TPL_LINK in desc and "📥" in desc, "Description has the free templates link")
    r.check(len(re.findall(r"^\s*\d\.", desc, re.M)) >= 3, "Description has 3 numbered steps")
    tags_d = re.findall(r"#\w+", desc.split("\n\n")[-1])
    r.check(len(tags_d) == 5 and "#excelkeys" in tags_d, f"Description ends with 5 hashtags incl. #excelkeys (has {tags_d})")
    cap = job["caption"]
    r.check("#excelkeys" in cap and len(re.findall(r"#\w+", cap)) == 5, "Caption has the same 5 hashtags style incl. #excelkeys")
    tags = job["tags"]
    r.check(6 <= len(tags) <= 10, f"6-10 tags (has {len(tags)})")
    r.check(any(t.lower() == "excel keys" for t in tags), "Tags include 'excel keys'")

    # Honesty and brand safety
    blob = json.dumps(job, ensure_ascii=False).lower()
    hits = [b for b in BANNED if b in blob]
    r.check(not hits, f"No AI mention or unsafe claims (found: {hits or 'none'})")
    r.check(not re.search(r"\bai\b", blob), "No standalone 'AI' word anywhere")
    if "free" in job.get("end", {}):
        r.check(False, "End card promises a FREE FILE: confirm the file really exists on excelkeys.in", warn=True)

    # Topic not repeated
    used = pathlib.Path(__file__).resolve().parents[1] / "topics-used.md"
    if used.exists():
        lines = [l for l in used.read_text(encoding="utf-8").splitlines() if l.startswith("- ") and not l.startswith(f"- {job['date']}")]
        hook_plain = re.sub(r"[*\n\s]", "", job["hook"])
        dup = [l for l in lines if hook_plain and hook_plain in re.sub(r"[*\s\"]", "", l)]
        r.check(not dup, "Hook not used before (topics-used.md)")
    return r


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    path = pathlib.Path(sys.argv[1])
    try:
        job = json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"QA FAIL: {path} is not valid JSON ({e})")
        sys.exit(1)
    r = check(job)
    verdict = "FAIL" if r.fails else "PASS"
    out = {"file": str(path), "stage": "script", "verdict": verdict, "fails": r.fails, "warnings": r.warns, "checks_passed": len(r.passes)}
    if "--json" in sys.argv:
        pathlib.Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Script QA {verdict}: {len(r.passes)} checks passed, {len(r.fails)} failed, {len(r.warns)} warnings ({path.name})")
    for f in r.fails:
        print("  FAIL  " + f)
    for w in r.warns:
        print("  WARN  " + w)
    sys.exit(1 if r.fails else 0)


if __name__ == "__main__":
    main()
