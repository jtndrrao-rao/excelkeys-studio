# Daily Short writer: rules for the Claude scheduled task

Every morning the scheduled task writes **one** new file: `studio/queue/<YYYY-MM-DD>.json`, dated **tomorrow (IST)**. Pushing it to `main` starts the GitHub Action, which makes the voice and the video and attaches them to a release named `short-<date>`.

## Steps
1. Read this file, `studio/topics-used.md` and the last 5 queue files, so the topic and hook are new.
2. Pick one topic from the bank below (or a better one of the same kind). Never repeat a topic or hook from `topics-used.md`.
3. Write the JSON (schema below), check every number by working it out, then validate it with `python3 -c "import json;json.load(open('FILE'))"`.
4. Add one line to `studio/topics-used.md`: `- <date> | <topic> | <hook>`.
5. Commit both files with the message `Short <date>: <topic>` and push to `main`.
6. If tomorrow's file already exists, do nothing.

## Viral playbook (always apply)
- Formula: office POV hook → Excel trick payoff → Save + share-to-a-friend + comment-keyword CTA.
- Hook: max 8 words, Devanagari + English mix, starts with "POV:" or a contrast ("Fresher: 2 घंटे | Senior: 2 सेकंड"). Never a formula name in the hook: name the result or the pain.
- Trick must work in Excel 2010+ (or say "Excel 365" on screen).
- One contrast number (2 घंटे vs 2 सेकंड). Every shortcut gets its own scene with `badge`.
- Length: 6 to 8 scenes, about 18 to 30 seconds. Each `say` line is short (under 14 words).
- `say` lines are **fully in Devanagari Hindi** (English product words written in Devanagari: एक्सेल, कंट्रोल, टोटल). The `screen` text may mix Hindi and English with one emoji.
- Last scene = CTA: "सेव कर लो" + "उस दोस्त को भेजो जो..." or "कमेंट करो: SHEET". Only promise a sheet if one exists.
- Data in the grid is dummy, small and realistic (Indian cities, months, names); totals must be correct.

## SEO pack (SEO, AEO, GEO, E-E-A-T)
- `title`: under 70 characters, main keyword first in Hindi-English mix, ends with `#shorts`.
- `description`: first line answers the question directly (what to press, what happens, which versions). Then 3 numbered steps, the link https://excelkeys.in, and 5 hashtags (1 topic, 2 audience, 1 situation, #excelkeys).
- `caption`: Instagram/Facebook text: line 1 = hook, 2 to 3 short lines, same 5 hashtags.
- `tags`: 6 to 10 real search phrases (Hindi + English), include "excel keys".
- Never mention AI, never mention Jitendra's employer, no invented facts or statistics.

## JSON schema
```json
{
  "date": "YYYY-MM-DD",
  "slug": "kebab-case-topic",
  "hook": "on-screen hook text",
  "grid": {"file": "Name.xlsx", "columns": ["Region","Jan","Feb","Mar","Total"],
           "rows": [["Mumbai",120,135,150,null]], "total_row": true},
  "scenes": [
    {"say": "Devanagari voice line", "screen": "optional big text", "badge": "CTRL + A (optional)",
     "grid": "plain | select | done", "formula": "optional formula bar text"}
  ],
  "title": "...", "description": "...", "caption": "...", "tags": ["..."]
}
```
Grid notes: `null` in a row = that row's Total cell (filled only when `grid` is `done`). `total_row: true` adds a Total row. Leave out `grid` (top level) if the trick needs no table; the last scene never shows the grid.

## Topic bank (from the playbook, priority order)
1. Fresher vs Senior: Flash Fill, Ctrl+E (Excel 2013+)
2. Salary hike %: =(B2-A2)/A2 then Ctrl+Shift+%
3. Interview: 5 shortcuts (Ctrl+T, Ctrl+Shift+L, Alt+H+O+I, Ctrl+;, Ctrl+D)
4. Dirty data: Ctrl+H, TRIM, Remove Duplicates
5. Serial numbers that never break: =ROW()-1
6. Month-end MIS: today's date Ctrl+; and fill down Ctrl+D
7. Freeze header row: Alt+W+F+R
8. Select till the end: Ctrl+Shift+Down
9. Insert today's time: Ctrl+Shift+;
10. Wrap text in one go: Alt+H+W
11. Quick chart: Alt+F1
12. Percentage of total with $ lock: =B2/$B$6
