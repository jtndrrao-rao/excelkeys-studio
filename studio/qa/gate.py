"""Excel Keys Release Gate (EK-24): final GO / NO-GO for one Short.

Usage:
  python3 studio/qa/gate.py studio/queue/<date>.json            # after render (script + video)
  python3 studio/qa/gate.py studio/queue/<date>.json --script-only
Writes studio/out/<date>/qa-report.md and qa-report.json, adds the report to the
GitHub job summary, and appends one line to studio/qa/log.md.
Exit code 0 = GO, 1 = NO-GO (the workflow then makes no release, so nothing can be drafted or scheduled).
GO still means: Jitendra watches the video and writes "<date> OK" before anything is published.
"""
import datetime as dt, json, os, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_script  # noqa: E402

ROOT = HERE.parent


def confidence(fails, warns):
    if fails:
        return max(0, 60 - 10 * (len(fails) - 1))
    return max(90, 100 - 3 * len(warns))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    qfile = pathlib.Path(sys.argv[1])
    script_only = "--script-only" in sys.argv
    job = json.loads(qfile.read_text(encoding="utf-8"))
    date = job.get("date") or qfile.stem

    s = check_script.check(job)
    fails = [f"Script: {x}" for x in s.fails]
    warns = [f"Script: {x}" for x in s.warns]
    passed = len(s.passes)
    facts = {}
    outdir = ROOT / "out" / date
    if not script_only:
        import check_video
        vf, vw, vp, facts = check_video.check(outdir)
        fails += [f"Video: {x}" for x in vf]
        warns += [f"Video: {x}" for x in vw]
        passed += len(vp)

    conf = confidence(fails, warns)
    go = not fails and conf >= 90
    verdict = "GO" if go else "NO-GO"
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d %H:%M IST")
    stage = "script" if script_only else "script + video"

    md = [f"## Release Gate: {verdict} | confidence {conf}/100",
          f"Short {date} ({job.get('title', '')})  ",
          f"Checked {stage} at {now}: {passed} checks passed, {len(fails)} failed, {len(warns)} warnings."]
    if facts:
        md.append(f"Length {facts.get('duration_s')} s | {facts.get('resolution')} | loudness {facts.get('loudness_lufs')} LUFS | "
                  f"peak {facts.get('true_peak_db')} dB | voice {facts.get('voice') or 'unknown'} | {facts.get('size_mib')} MiB")
    if fails:
        md.append("\n**Must fix (NO-GO):**")
        md += [f"- {x}" for x in fails]
    if warns:
        md.append("\n**Warnings (check before your OK):**")
        md += [f"- {x}" for x in warns]
    md.append("\nNothing is published until Jitendra watches the Short and writes `" + date + " OK`.")
    report = "\n".join(md) + "\n"

    if not script_only:
        outdir.mkdir(parents=True, exist_ok=True)
        (outdir / "qa-report.md").write_text(report, encoding="utf-8")
        (outdir / "qa-report.json").write_text(json.dumps(
            {"date": date, "verdict": verdict, "confidence": conf, "fails": fails, "warnings": warns,
             "checks_passed": passed, "facts": facts, "checked_at": now}, ensure_ascii=False, indent=1), encoding="utf-8")
        with open(HERE / "log.md", "a", encoding="utf-8") as lg:
            lg.write(f"- {now} | {date} | {verdict} {conf}/100 | fails {len(fails)} | warns {len(warns)} | "
                     f"{facts.get('duration_s', '?')} s | voice {facts.get('voice') or '?'}\n")
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ:
        with open(summ, "a", encoding="utf-8") as f:
            f.write(report + "\n")
    print(report)
    sys.exit(0 if go else 1)


if __name__ == "__main__":
    main()
