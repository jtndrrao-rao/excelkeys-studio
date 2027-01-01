# Daily Short writer: rules for the Claude scheduled task

Every morning the scheduled task writes **one** new file: `studio/queue/<YYYY-MM-DD>.json`, dated **tomorrow (IST)**. Pushing it to `main` starts the GitHub Action, which makes the voice and the video and attaches them to a release named `short-<date>`.

## FORMAT AND LANGUAGE: HINDI, THE ATTENDANCE-SHORT FORMAT (Founder's decision, 1 Jan 2027)
Jitendra: every long video, Short and Reel is in **Hindi** again, with the Sarvam voice already chosen on GitHub (speaker `shubh`, hi-IN), in the same format as the attendance Short of 14 Dec 2026 ("Month बदलो, पूरी Attendance Sheet अपने-आप Update"). This replaces the English rule (27 Dec), the premium style (28 Dec) and the clean look (29 Dec).
- Every script has `"lang": "hi"` and **no** `style` field. Model: `studio/examples/hindi-model.json`.
- The format: logo and a 2-line Hindi hook on top (yellow words), red tilted pill, the real Excel sheet in the middle, word-by-word Hindi captions with a yellow box below, excelkeys.in, end card. Excel action on screen all the time.
- **No cartoon, stickman, meme, gold key or 3D.** Never use `coldopen` or `meme` (QA fails them).
- Teach step by step: say what is in the sheet, what to type, what each part of the formula means (`card`), then the result. Show on screen what the voice is saying at that moment.
- `say` is fully Devanagari (वीलुकअप, कंट्रोल डी, एंटर). On-screen text, title, description and caption are natural Hindi with English Excel words.
- 7 to 9 scenes, about 25 to 38 s. IDs in the sheet are plain numbers (101), never E104, which looks like a cell address.
- Title starts with the English search phrase, then the Hindi promise.
- `check_script.py` recalculates every formula result in LibreOffice and fails a wrong value.

Hooks (research 29 Dec 2026, write them in Hindi):
- Hook formulas that work (pick one, at most 9 words on screen, the first voice line says the same):
  1. "Stop <doing the task> by hand." / "Stop <task> manually in Excel."
  2. "I saw my colleague <doing the task by hand>."
  3. Result first: the finished result in the first 2 s, then "Here's how."
  4. Interview: "Interview question: <task> in 5 seconds."
  5. "<Function> in 30 seconds" only for a function people search by name.

## Steps
1. Read this file, `studio/topics-used.md` and the last 5 queue files, so the topic and hook are new.
2. Pick one topic from the bank below (or a better one of the same kind). Never repeat a topic or hook from `topics-used.md`.
3. Write the JSON (schema below), check every number by working it out, then run the QA Reviewer: `python3 studio/qa/check_script.py studio/queue/<date>.json`. Fix every FAIL and run it again until it says PASS. Never push a script that fails: the GitHub Action runs the same check and stops the render (Release Gate NO-GO).
4. Add one line to `studio/topics-used.md`: `- <date> | <topic> | <hook>`.
5. Commit both files with the message `Short <date>: <topic>` and push to `main`.
6. If tomorrow's file already exists, do nothing.

## Viral playbook (always apply)
- Formula: office POV hook → Excel trick payoff → Save + share-to-a-friend + comment-keyword CTA.
- Hook: max 8 words, Devanagari + English mix, starts with "POV:" or a contrast ("Fresher: 2 घंटे | Senior: 2 सेकंड"). Never a formula name in the hook: name the result or the pain.
- Trick must work in Excel 2010+ (or say "Excel 365" on screen).
- One contrast number (2 घंटे vs 2 सेकंड). Every shortcut gets its own scene with `badge`.
- Length: 7 to 9 scenes, about 25 to 38 seconds. Each `say` line is short (under 14 words).
- `say` lines are **fully in Devanagari Hindi** (English product words written in Devanagari: एक्सेल, कंट्रोल, टोटल). The `screen` text may mix Hindi and English with one emoji.
- CTA in the voice, every video: second-last scene = "सेव कर लो" + share-to-a-friend line (mark it `"end": true`); last scene = "सब्सक्राइब करो" + "फ्री एक्सेल टेम्पलेट्स के लिए एक्सेल कीज़ डॉट इन देखो". The engine also pops up a Subscribe reminder at ~30% and a Free Templates reminder at ~68% of the video by itself (override with a top-level `reminders` list only if needed).
- Description must include the lines "🔔 रोज़ 1 नई Excel trick के लिए Subscribe करो।" and "📥 Free Excel templates download करो: https://excelkeys.in".
- Old CTA rule (still applies to the wording): "सेव कर लो" + "उस दोस्त को भेजो जो..." or "कमेंट करो: SHEET". Only promise a sheet if one exists.
- Data in the grid is dummy, small and realistic (Indian cities, months, names); totals must be correct.

## Viral quality gate (Jitendra, 23 Dec 2026: "reels achi ho, keywords ache ho, topic acha ho")
Shorts now auto-publish, so this gate replaces his manual check. Do all of it before writing the JSON:
1. **Topic by demand, not by guess.** Take 2 candidate topics (topic bank or better). Run vidiq_keyword_research (mode research, country IN) on the first one's main phrase. Keep it if some phrase in the result has estimatedMonthlySearch of at least 1,000 (or a volume score of at least 40) with competition at most 35; otherwise run ONE more call on the second candidate and take the stronger (max 2 calls = 10 credits). Prefer pains every Indian office worker feels (salary, appraisal, attendance, MIS deadline, boss, interview, dirty data) over niche features.
2. **Keywords placed where they rank:** the strongest real phrase starts the title and the description's first line, and is the first tag; the next 2 strong phrases go in the tags and once each in the description. Never invent volumes.
3. **Score the script out of 10 and rewrite until it is at least 8:** hook names a pain or a shocking result in at most 8 words (2); the first step is on screen by about 6 s and every step is explained (2); one clear contrast number (1); total 25 to 38 s (1); relatable office situation in the first line (1); the end loops back to the hook or teases "part 2" so people rewatch or follow (1); a save/share line naming a specific person ("उस दोस्त को भेजो जो...") (1); one comment trigger such as "कमेंट करो: SHEET" only if a file really exists, else a question (1).
4. Write the score and the chosen keyword (phrase, monthly searches, competition) as one line in the commit message body.

## What works on this channel (own Shorts, monthly review 1 Jan 2027)
- **Channel, December vs November 2026:** views 11,213 vs 12,972 (-14%), engaged views 3,831 vs 4,241 (-10%), subscribers +10/-7 vs +11/-3. Views fell although December had 12 Shorts against 4 in November.
- **Winners (all time, views on 1 Jan 2027):** percentages in 30 seconds (2,764), AutoFit rows and columns (2,694), "Are you still doing this manually?" (2,407), formula guide for beginners (2,279), fixing formula errors / trace precedents (2,007), charts (1,845), attendance sheet that updates by month (1,263), serial number that survives row delete (1,237), daily sales report FTD/MTD (994). Pattern: a basic task every office worker does, with one clear result, in Hindi.
- **December daily Shorts:** median 61 views. Best: Ctrl+J line breaks (648), Flash Fill Ctrl+E (146), Christmas tree formula (122), salary hike % (78). Weakest: English SUMIF (7), Freeze Panes (13), AutoSum Alt+= (21), serial number =ROW()-1 (28), English COUNTIF (29). The English premium Shorts did worst, which backs the return to Hindi.
- **Weak (all time):** quizzes (43), free course promotion (40), VBA teaser (37), FILTER in meetings (50), multi-part org chart clips (45-91). Avoid quizzes, promotions, split parts and version-only news.
- **Posting time:** 6:15 PM IST still has the highest median (9 Shorts at least 7 days old, median 648) against 6:00-6:10 PM (12 Shorts, median 264); no other slot has 5 Shorts. Keep 6:15 PM; re-check on 1 Feb.
- Prefer basic, high-demand tasks close to the winners, with a new angle, and formula errors / fixes (a proven winner). Check the older-Shorts list in topics-used.md before choosing a topic.

## Instagram: followers falling, fix the first 3 seconds (data 24 Dec 2026)
- Last 30 days on Instagram (90,392 followers): 338 followers gained, 686 lost (net -348). Only 3 Reels went out in December before 23 Dec, and on days with no post reach was about 20-60 accounts. Daily posting (Reel every day + carousels Tue/Fri) is the first fix and is now running.
- Retention is the second problem: recent Reels have a skip rate of 67-81% and average watch time of 3-6 s, on videos about 31 s long. Most people leave in the first 3 seconds.
- Instagram winners (views): Serial Number on row delete (91,228, 17 Sep), "अभी भी =SUM( टाइप कर रहे हो?" (3,208), wrong mobile numbers out of 1000 (3,067), Serial Number repeat (2,888), 2 lists compare (2,144), attendance sheet by month (2,128). Weak: free course promo (1,039), quiz (871), HR report/dashboard demos (870-882), "Comment DEMO" (1,188 views, 2 likes).
- Rules from 24 Dec 2026, for every Short:
  1. Frame 1 must already show the pain or the result as big text (the hook).
  2. The first voice line is the pain, in 8 words or fewer, as a question or a "POV", starting with a number or "अभी भी" where it fits ("अभी भी एक-एक नाम टाइप करते हो?").
  3. The trick is shown working by about 6 s. Cut any setup scene that does not move to the payoff.
  4. Total 25 to 38 s, every second teaching something.
  5. Caption line 1 = the same pain question as the hook. Last caption line before the hashtags: "Follow @excelkeys: रोज़ 1 नई Excel trick". Put the pain phrase in plain words in line 1 (Instagram search reads captions).
  6. Choose topics from the Instagram winners' pattern: a mistake everyone makes or a pain with a big number (1000 rows, 500 names, 2 घंटे).

## SEO pack (SEO, AEO, GEO, E-E-A-T)
- `title`: under 70 characters, main keyword first in Hindi-English mix, ends with `#shorts`.
- `description`: first line answers the question directly (what to press, what happens, which versions). Then 3 numbered steps, the link https://excelkeys.in, and 5 hashtags (1 topic, 2 audience, 1 situation, #excelkeys).
- `caption`: Instagram/Facebook text: line 1 = hook, 2 to 3 short lines, same 5 hashtags.
- `tags`: 6 to 10 real search phrases (Hindi + English), include "excel keys".
- Never mention AI, never mention Jitendra's employer, no invented facts or statistics.

## Video style (must match the approved Excel Keys tutorial Shorts)
Top: navy band with the logo, the hook (2 short lines, `*stars*` make words yellow) and a red pill. Middle: a real-looking Excel sheet where things happen: letter-by-letter typing, the green active cell, the mouse, keycaps popping up, red/green tags, a numbered popup card, camera zooms. Bottom: word-by-word captions synced to the voice, then an end card with the keys, "+ FOLLOW → FOLLOWED ✓" and a Save line. The engine does all the drawing; you only describe it in JSON.

## JSON schema (v2)
```json
{
  "date": "YYYY-MM-DD",
  "lang": "hi",
  "slug": "kebab-case-topic",
  "hook": "*POV:* Boss ने बोला\n*5 मिनट में Total भेजो* 😰",
  "pill": "और Tricks चैनल पर",
  "sheet": {
    "cols": [{"w": 250}, {"w": 165}],
    "rows": [["Region", "Jan"], ["Mumbai", 120]],
    "active": "B2",
    "zoom": 1.6
  },
  "scenes": [
    {"say": "Devanagari voice line", "events": [ ... ]},
    {"say": "CTA line", "end": true}
  ],
  "end": {"title": "सबका Total\n*2 सेकंड* में", "keys": ["Alt", "="], "example": "3 short lines\nof the result", "badge": "हर Excel में", "sub": "line under the card", "free": "FREE FILE ⬇ (only if a file really exists)"},
  "save": "Save करो, कल काम आएगा",
  "title": "...", "description": "...", "caption": "...", "tags": ["..."]
}
```
Sheet: `rows[0]` is the header row; cell refs are Excel style (A1, E6). Use `""` for empty cells. 4 to 6 columns, widths 150 to 300 px (text columns wider). `zoom` 1.5 to 1.8 (bigger = closer).

Events (inside a scene; `at` = seconds from the scene start, negative = from the scene end; default 0.15):
| do | fields | what it shows |
|---|---|---|
| `type` | `cell`, `text` (use `\n` for a new line inside the cell), optional `cps`, `keep` | letter-by-letter typing in that cell with key clicks |
| `move` | `cell` | the active cell and mouse jump there; the camera follows |
| `key` | `keys` e.g. `["Alt","Enter"]`, optional `dur` | big keycaps pop up near the active cell |
| `tag` | `text`, `kind` error/success/info, optional `cell`, `dur` | red, green or blue label under the cell |
| `select` / `deselect` | `range` e.g. `A1:E6` | green selection over a range |
| `fill` | `cells` {"E2":"405",...}, optional `formulas` {"E2":"=SUM(B2:D2)"} | values appear one by one, highlighted, with a ding |
| `clear` | `cell` | empties the cell |
| `zoom` | `scale`, optional `cell` | smooth camera zoom (1.1 = whole table, 1.75 = close-up) |
| `card` | `title`, `kicker`, `items` [..], optional `example`, `dur` | numbered popup card over the sheet (e.g. "4 तरीके") |
| `freeze` / `unfreeze` | optional `rows` (default 1) | Freeze Panes: the top rows and column letters stay pinned while the camera moves down (a `move` to a low cell works as the scroll); `unfreeze` lets them scroll away again |

Rules: the trick must be **shown** working with these events, not only said: if the engine cannot draw the result (like Freeze Panes before 25 Dec 2026), add the event to the engine first or pick another topic. One clear action per scene, in sync with what the voice says in that scene. Mark the first CTA scene with `"end": true` (the end card shows from there). Every value you `fill` must be worked out and correct. Copy `studio/queue/2026-12-21.json` as the model.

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
