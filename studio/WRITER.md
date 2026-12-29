# Daily Short writer: rules for the Claude scheduled task

Every morning the scheduled task writes **one** new file: `studio/queue/<YYYY-MM-DD>.json`, dated **tomorrow (IST)**. Pushing it to `main` starts the GitHub Action, which makes the voice and the video and attaches them to a release named `short-<date>`.

## LANGUAGE: ENGLISH ONLY (Founder's decision, 27 Dec 2026)
Every Short is now fully in **English**: hook, voice lines (`say`), on-screen text (step titles, labels, tags, end card), title, description, caption, tags, pinned comment and poll. Hindi videos are skipped. Put `"lang": "en"` at the top of every script. The QA check fails any script with Devanagari text, so a Hindi Short can never be released.
- Write plain Indian office English: short lines, easy words, one idea per line, about 2.5 words a second. No slang, no idioms a learner would not know.
- Voice lines are written the way they are spoken: "Control D", "F4", "VLOOKUP", "column three", "Excel Keys dot in". Never put a raw formula or a cell address like "=C2/$C$6" or "E2" in a `say` line (show it on screen with `type` instead).
- Titles start with the search phrase ("How to ... in Excel", "VLOOKUP in Excel: ..."). Use English search phrases from vidIQ (country IN); drop "in hindi" keywords.
- Model scripts: `studio/examples/premium-short.json` and, for a long tutorial, `studio/examples/premium-long.json` (examples only, never put them in queue/). Do not copy older queue files: they are the old cartoon style.

## Steps
1. Read this file, `studio/topics-used.md` and the last 5 queue files, so the topic and hook are new.
2. Pick one topic from the bank below (or a better one of the same kind). Never repeat a topic or hook from `topics-used.md`.
3. Write the JSON (schema below), check every number by working it out, then run the QA Reviewer: `python3 studio/qa/check_script.py studio/queue/<date>.json`. Fix every FAIL and run it again until it says PASS. Never push a script that fails: the GitHub Action runs the same check and stops the render (Release Gate NO-GO).
4. Add one line to `studio/topics-used.md`: `- <date> | <topic> | <hook>`.
5. Commit both files with the message `Short <date>: <topic>` and push to `main`.
6. If tomorrow's file already exists, do nothing.

## CLEAN LOOK: NO KEY, NO 3D, HOOK ON THE SHEET (Founder's decision, 29 Dec 2026)
Jitendra did not like the Shorts with the gold key: "tutorial ke time par key kyu dikha rahe ho... High Quality Professional premium Expert tutorial dena hai, kuch bhi aise add mat karo, dusre ke videos dekho kaise hooks add karte hai". So from 29 Dec 2026:
- The engine's default look is **clean**: flat navy background, the Excel window, step titles, captions. No gold key, no lock, no 3D floor of cells, no dust, no key-turn sounds, no mascot or decoration of any kind. Never set `"look": "3d"` (QA fails it).
- **Frame 1 = the real sheet with the problem on it, and the hook as big text above it** (what the top Excel reels do; research 29 Dec 2026 with vidIQ outliers: @athernaqvi.in "Stop Entering Data Manually in Excel!" 1.3M views, @cheatsheets "I noticed my co-worker filling in blanks manually" 787K, @mashiujamaoffice password reveal shown in the first 3 s 506K, @excel.with.grant "Stop formatting Excel tables manually" 242K, @neha_skill_academy interview "in 5 seconds" 151K).
- Hook formulas that work (pick one, at most 9 words on screen, the first voice line says the same):
  1. "Stop <doing the task> by hand." / "Stop <task> manually in Excel."
  2. "I saw my colleague <doing the task by hand>."
  3. Result first: the finished result in the first 2 s, then "Here's how."
  4. Interview: "Interview question: <task> in 5 seconds."
  5. "<Function> in 30 seconds" only for a function people search by name.
- The trick starts by about 5 s; every scene shows exactly what the voice says.

## STYLE: PREMIUM TUTORIAL, NO CARTOONS (Founder's decision, 28 Dec 2026)
Jitendra: no stickman or cartoon in any video any more; videos must look premium like the film of our book, in perfect English, and must teach so clearly that the viewer always knows what is being shown. He is testing this for one month (28 Dec 2026 to 28 Jan 2027).
- Every script has `"style": "premium"`. Never use `coldopen`, `meme`, `card`, `freeze`: the QA check fails them.
- The engine draws the look by itself: a flat navy background, a real-looking Excel window, step titles, captions on the spoken word, sounds and our own music (clean look, see above).
- **Teach, do not tease.** Each scene shows exactly what the voice is saying at that moment. Say what the data is, what to click or type, what every part of the formula means, then the result, then check the result against the data.

### Shape of a Short (8 to 9 scenes, 28 to 38 s, at most 105 spoken words)
1. Opening (`"open": true`): the sheet is already on screen; the voice says the hook in under 12 words. The hook on screen is at most 9 words, from the hook formulas above ("Stop counting *present days* by hand.").
2. THE DATA: what is in the sheet, one `ring` per column, on the word.
3. STEP 1, STEP 2 ...: one action per scene.
4. What each part means: one `explain` scene for the formula (or a `ring` on each thing for a shortcut trick).
5. Press Enter: `fill` the result, then `ring` the row that proves it is right.
6. The magic: change the input and the result changes, or the before/after.
7. `"end": true`: "Save this ... and send it to ...".
8. "Subscribe for a daily Excel trick. Free templates at Excel Keys dot in."
The trick must be visible on screen by about 12 s. Only promise a sheet if the file really exists.

## Viral quality gate (Jitendra, 23 Dec 2026: "reels achi ho, keywords ache ho, topic acha ho")
Shorts now auto-publish, so this gate replaces his manual check. Do all of it before writing the JSON:
1. **Topic by demand, not by guess.** Take 2 candidate topics (topic bank or better). Run vidiq_keyword_research (mode research, country IN) on the first one's main phrase. Keep it if some phrase in the result has estimatedMonthlySearch of at least 1,000 (or a volume score of at least 40) with competition at most 35; otherwise run ONE more call on the second candidate and take the stronger (max 2 calls = 10 credits). Prefer pains every Indian office worker feels (salary, appraisal, attendance, MIS deadline, boss, interview, dirty data) over niche features.
2. **Keywords placed where they rank:** the strongest real phrase starts the title and the description's first line, and is the first tag; the next 2 strong phrases go in the tags and once each in the description. Never invent volumes.
3. **Score the script out of 10 and rewrite until it is at least 8:** hook names a pain or a shocking result in at most 8 words (2); the trick is visible on screen by about 12 s and every step is explained (2); one clear contrast number (1); total 28 to 38 s, every second teaching something (1); relatable office situation in the first line (1); the end loops back to the hook or teases "part 2" so people rewatch or follow (1); a save/share line naming a specific person ("send it to the friend who...") (1); one comment trigger such as "Comment SHEET" only if a file really exists, else a question (1).
4. Write the score and the chosen keyword (phrase, monthly searches, competition) as one line in the commit message body.

## What works on this channel (own Shorts, 23 Dec 2026)
- **Winners:** AutoFit rows and columns (2,694), percentages in 30 seconds (2,692), formula guide for beginners (2,201), fixing formula errors (1,849), charts (1,845), attendance sheet that updates by month (1,247), serial number that survives row delete (1,237), daily sales report FTD/MTD (931). Pattern: a basic task every office worker does, with one clear result.
- **Weak:** quizzes (43), free course promotion (39), VBA teaser (37), FILTER in meetings (50), multi-part org chart clips (45-91). Avoid quizzes, promotions, split parts and version-only news.
- Prefer basic, high-demand tasks close to the winners, with a new angle. Check the older-Shorts list in topics-used.md before choosing a topic.

## Instagram: followers falling, fix the first 3 seconds (data 24 Dec 2026)
- Last 30 days on Instagram (90,392 followers): 338 followers gained, 686 lost (net -348). Only 3 Reels went out in December before 23 Dec, and on days with no post reach was about 20-60 accounts. Daily posting (Reel every day + carousels Tue/Fri) is the first fix and is now running.
- Retention is the second problem: recent Reels have a skip rate of 67-81% and average watch time of 3-6 s, on videos about 31 s long. Most people leave in the first 3 seconds.
- Instagram winners (views): Serial Number on row delete (91,228, 17 Sep), "अभी भी =SUM( टाइप कर रहे हो?" (3,208), wrong mobile numbers out of 1000 (3,067), Serial Number repeat (2,888), 2 lists compare (2,144), attendance sheet by month (2,128). Weak: free course promo (1,039), quiz (871), HR report/dashboard demos (870-882), "Comment DEMO" (1,188 views, 2 likes).
- Rules from 24 Dec 2026, for every Short:
  1. Frame 1 must already show the pain or the result as big text (the hook).
  2. The first voice line is the pain, in 8 words or fewer, as a question or a "POV", starting with a number or "Still" where it fits ("Still typing every name one by one?").
  3. Show the data and start the first step by about 5 s. Cut any scene that does not teach.
  4. Total 28 to 38 s, no cartoon cutaways.
  5. Caption line 1 = the same pain question as the hook. Last caption line before the hashtags: "Follow @excelkeys: 1 new Excel trick every day". Put the pain phrase in plain words in line 1 (Instagram search reads captions).
  6. Choose topics from the Instagram winners' pattern: a mistake everyone makes or a pain with a big number (1000 rows, 500 names, 2 hours).

## SEO pack (SEO, AEO, GEO, E-E-A-T)
- `title`: under 70 characters, English, main search phrase first, ends with `#shorts`.
- `description`: first line answers the question directly (what to press, what happens, which versions). Then 3 numbered steps, the link https://excelkeys.in, and 5 hashtags (1 topic, 2 audience, 1 situation, #excelkeys).
- `caption`: Instagram/Facebook text: line 1 = hook, 2 to 3 short lines, same 5 hashtags.
- `tags`: 6 to 10 real English search phrases, include "excel keys".
- Never mention AI, never mention Jitendra's employer, no invented facts or statistics.

## JSON schema (premium)
Copy `studio/examples/premium-short.json` and change it. Fields: `date`, `lang` "en", `style` "premium", `slug`, `hook` (three short lines, `*stars*` = gold), `sheet`, `scenes`, `end` {`title`, `steps` [3 short lines]}, `title`, `description`, `caption`, `tags`. Only for a long tutorial: `"format": "long"`.

Sheet: `file` (window name), `cols` widths, `rows` (row 0 = header), `active`, `zoom` 1. A Short has 3 to 5 columns and at most 10 rows, so that text stays big on a phone. Use plain numbers such as 101 for IDs, never IDs like E104 that look like a cell address.

Scene: `say`, `step` ("KICKER | Title with *gold* word"), `events`, optional `pause` (seconds of silence after the line, 0.4 to 0.8 where the viewer must read), `open`, `end`, `chapter` (long only).

Events start at `at` seconds from the scene start, or better `"on": "<word>"`: the moment that word is spoken (`word#2` = the second time it is said). `on` and `at` together = that many seconds after the word. The cue word must be in that scene's `say` line.
| do | fields | what it shows |
|---|---|---|
| `zoom` | `scale`, `cell` (a cell or range to look at) | slow camera move; 1 = whole sheet, 1.35 to 1.5 = close |
| `move` | `cell` | the active cell and mouse go there |
| `type` | `cell`, `text`, `cps`, optional `hold` (seconds the edit box stays) | letter-by-letter typing, formula bar follows, coloured references |
| `key` | `keys` ["Ctrl","D"], `dur` | keycaps |
| `fill` | `cells` {"E2":"51000"}, `formulas` {"E2":"=VLOOKUP(...)"} | results appear with a ding |
| `ring` | `range`, `label`, `color`, `dur` | coloured frame with a label around a column or row |
| `select` / `deselect` | `range` | green selection |
| `tag` | `text`, `kind` error/success/info, `dur` | short label under the cell |
| `clear` | `cell` | empties the cell |
| `explain` | `title`, `parts` [{`x`: piece of formula, `note`, `range`, `label`, `lp` "below", `color`, `on`}] | the formula large, each part lit up with its meaning and its range in the sheet |

Rules: give the formula of every result in `formulas`; `check_script.py` recalculates all of them in LibreOffice and fails a wrong value. After an input changes, `fill` the new result. If the engine cannot show a trick, add the event to `studio/render/premium/engine.html` first or pick another topic.

## Long tutorial (YouTube, 16:9)
File name `studio/queue/<date>-long.json`, `"date": "<date>-long"`, `"format": "long"`, model `studio/examples/premium-long.json`; release `long-<date>` with `long.mp4`. 12 to 45 scenes, 2 to 6 minutes, at least 3 `chapter`s, a title without #shorts. Order: result first, the data, each step, what each part means, using it for many rows, the common mistakes with their fixes, a short recap, the ending. The daily task does not write long tutorials; they are made in the project chat and published only after Jitendra's OK.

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
