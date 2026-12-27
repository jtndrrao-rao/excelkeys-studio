# Daily Short writer: rules for the Claude scheduled task

Every morning the scheduled task writes **one** new file: `studio/queue/<YYYY-MM-DD>.json`, dated **tomorrow (IST)**. Pushing it to `main` starts the GitHub Action, which makes the voice and the video and attaches them to a release named `short-<date>`.

## LANGUAGE: ENGLISH ONLY (Founder's decision, 27 Dec 2026)
Every Short is now fully in **English**: hook, voice lines (`say`), on-screen text (tags, cards, memes, end card, save line, pill), title, description, caption, tags, pinned comment and poll. Hindi videos are skipped. Put `"lang": "en"` at the top of every script. The QA check fails any script with Devanagari text, so a Hindi Short can never be released.
- Write plain Indian office English: short lines, easy words, one idea per line, about 2.5 words a second. No slang, no idioms a learner would not know.
- Voice lines are written the way they are spoken: "Control D", "F4", "VLOOKUP", "column three", "Excel Keys dot in". Never put a raw formula or a cell address like "=C2/$C$6" or "E2" in a `say` line (show it on screen with `type` instead).
- Titles start with the search phrase ("How to ... in Excel", "VLOOKUP in Excel: ..."). Use English search phrases from vidIQ (country IN); drop "in hindi" keywords.
- Model script: `studio/examples/english-model.json` (example only, never put it in queue/). Older queue files are Hindi: use them only for the event/scene structure, never for wording.
- Everything below that mentions Hindi, Devanagari or Hindi wording is replaced by this section; the method (pain hook, payoff by 6 s, CTA, memes, SEO) stays.

## Steps
1. Read this file, `studio/topics-used.md` and the last 5 queue files, so the topic and hook are new.
2. Pick one topic from the bank below (or a better one of the same kind). Never repeat a topic or hook from `topics-used.md`.
3. Write the JSON (schema below), check every number by working it out, then run the QA Reviewer: `python3 studio/qa/check_script.py studio/queue/<date>.json`. Fix every FAIL and run it again until it says PASS. Never push a script that fails: the GitHub Action runs the same check and stops the render (Release Gate NO-GO).
4. Add one line to `studio/topics-used.md`: `- <date> | <topic> | <hook>`.
5. Commit both files with the message `Short <date>: <topic>` and push to `main`.
6. If tomorrow's file already exists, do nothing.

## Viral playbook (always apply)
- Formula: office POV hook → Excel trick payoff → Save + share-to-a-friend + comment-keyword CTA.
- Hook: max 8 words, in English, starts with "POV:" or a contrast ("Fresher: 2 hours | Senior: 2 seconds"). Never a formula name in the hook: name the result or the pain.
- Trick must work in Excel 2010+ (or say "Excel 365" on screen).
- One contrast number (2 hours vs 2 seconds). Every shortcut gets its own scene with `badge`.
- Length: 6 to 8 scenes, about 18 to 26 seconds. Each `say` line is short (under 14 words).
- `say` lines are **plain spoken English** (see the language section). On-screen text is English with at most one emoji.
- CTA in the voice, every video: second-last scene = "Save this" + a share-to-a-friend line ("send it to the friend who still ...") (mark it `"end": true`); last scene = "Subscribe for a new trick daily" + "Free templates at Excel Keys dot in". The engine also pops up a Subscribe reminder at ~30% and a Free Templates reminder at ~68% of the video by itself (override with a top-level `reminders` list only if needed).
- Description must include the lines "🔔 Subscribe for 1 new Excel trick every day." and "📥 Download free Excel templates: https://excelkeys.in".
- CTA wording: "Save this" + "send it to the friend who..." or "Comment SHEET". Only promise a sheet if one exists.
- Data in the grid is dummy, small and realistic (Indian cities, months, names); totals must be correct.

## Viral quality gate (Jitendra, 23 Dec 2026: "reels achi ho, keywords ache ho, topic acha ho")
Shorts now auto-publish, so this gate replaces his manual check. Do all of it before writing the JSON:
1. **Topic by demand, not by guess.** Take 2 candidate topics (topic bank or better). Run vidiq_keyword_research (mode research, country IN) on the first one's main phrase. Keep it if some phrase in the result has estimatedMonthlySearch of at least 1,000 (or a volume score of at least 40) with competition at most 35; otherwise run ONE more call on the second candidate and take the stronger (max 2 calls = 10 credits). Prefer pains every Indian office worker feels (salary, appraisal, attendance, MIS deadline, boss, interview, dirty data) over niche features.
2. **Keywords placed where they rank:** the strongest real phrase starts the title and the description's first line, and is the first tag; the next 2 strong phrases go in the tags and once each in the description. Never invent volumes.
3. **Score the script out of 10 and rewrite until it is at least 8:** hook names a pain or a shocking result in at most 8 words (2); payoff (the trick working) shows by about 6 s (2); one clear contrast number (1); total 18 to 26 s, never over 30 s (1); relatable office situation in the first line (1); the end loops back to the hook or teases "part 2" so people rewatch or follow (1); a save/share line naming a specific person ("send it to the friend who...") (1); one comment trigger such as "Comment SHEET" only if a file really exists, else a question (1).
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
  1. Frame 1 must already show the pain or the result as big text (the hook). If you use a `coldopen`, keep it to 1.0-1.2 s and its text must be the hook's pain itself, not a separate joke.
  2. The first voice line is the pain, in 8 words or fewer, as a question or a "POV", starting with a number or "Still" where it fits ("Still typing every name one by one?").
  3. The trick is shown working by about 6 s. Cut any setup scene that does not move to the payoff.
  4. Total 18 to 26 s. Use at most one meme cutaway, placed right after the payoff.
  5. Caption line 1 = the same pain question as the hook. Last caption line before the hashtags: "Follow @excelkeys: 1 new Excel trick every day". Put the pain phrase in plain words in line 1 (Instagram search reads captions).
  6. Choose topics from the Instagram winners' pattern: a mistake everyone makes or a pain with a big number (1000 rows, 500 names, 2 hours).

## SEO pack (SEO, AEO, GEO, E-E-A-T)
- `title`: under 70 characters, English, main search phrase first, ends with `#shorts`.
- `description`: first line answers the question directly (what to press, what happens, which versions). Then 3 numbered steps, the link https://excelkeys.in, and 5 hashtags (1 topic, 2 audience, 1 situation, #excelkeys).
- `caption`: Instagram/Facebook text: line 1 = hook, 2 to 3 short lines, same 5 hashtags.
- `tags`: 6 to 10 real English search phrases, include "excel keys".
- Never mention AI, never mention Jitendra's employer, no invented facts or statistics.

## Video style (must match the approved Excel Keys tutorial Shorts)
Top: navy band with the logo, the hook (2 short lines, `*stars*` make words yellow) and a red pill. Middle: a real-looking Excel sheet where things happen: letter-by-letter typing, the green active cell, the mouse, keycaps popping up, red/green tags, a numbered popup card, camera zooms. Bottom: word-by-word captions synced to the voice, then an end card with the keys, "+ FOLLOW → FOLLOWED ✓" and a Save line. The engine does all the drawing; you only describe it in JSON.

## Funny cold open + meme cutaways (engagement, always original)
Every Short gets one **cold open** gag (top-level `coldopen`, 1.5 to 2 s, before the first voice line) and **1 or 2 meme cutaways** (a scene with `meme` and no `say`, 1 to 2 s each) at the funniest moments: right after the pain line, and right after the payoff. The engine draws them as original Excel Keys cartoons with their own sound effects, so there is no copyright or reused-content risk, and no "altered or synthetic" disclosure is needed (clearly animated).
- Kinds: `fall` (falls off the chair, optional `bubble` text), `fly` (flies away with a cape), `crash` (Excel cells fall apart), `sweat` (calculator panic, clock racing), `freeze` (record scratch, "that's me" circle), `blown` (mind blown, confetti).
- `text`: max 2 short English lines tied to this Short's situation (one emoji). Never a joke that has nothing to do with the topic.
- Never repeat a kind inside one Short; rotate kinds across days so videos never look the same. Never put a meme in the last two scenes (CTA) or as the first scene.
```json
"coldopen": {"kind": "fall", "dur": 1.2, "text": "Boss: I need the\nfull total in 5 min! 😱", "bubble": "5 min!!"},
"scenes": [ {"say": "..."}, {"say": "..."},
  {"meme": {"kind": "sweat", "dur": 1.5, "text": "When every row\nneeds its own SUM 😰"}},
  ... ]
```
Model files: `studio/examples/english-model.json` (English wording) and `studio/examples/demo-funny.json` (meme structure only; its wording is Hindi). Examples only, never put them in queue/. The 6 to 8 scene rule counts voice scenes only.

## JSON schema (v2)
```json
{
  "date": "YYYY-MM-DD",
  "lang": "en",
  "slug": "kebab-case-topic",
  "hook": "*POV:* Boss wants\n*the total in 5 min* 😰",
  "pill": "More tricks on the channel",
  "sheet": {
    "cols": [{"w": 250}, {"w": 165}],
    "rows": [["Region", "Jan"], ["Mumbai", 120]],
    "active": "B2",
    "zoom": 1.6
  },
  "scenes": [
    {"say": "Plain spoken English line", "events": [ ... ]},
    {"say": "CTA line", "end": true}
  ],
  "end": {"title": "Every total\nin *2 seconds*", "keys": ["Alt", "="], "example": "3 short lines\nof the result", "badge": "Every Excel", "sub": "line under the card", "free": "FREE FILE ⬇ (only if a file really exists)"},
  "save": "Save it for tomorrow",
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
| `card` | `title`, `kicker`, `items` [..], optional `example`, `dur` | numbered popup card over the sheet (e.g. "4 parts") |
| `freeze` / `unfreeze` | optional `rows` (default 1) | Freeze Panes: the top rows and column letters stay pinned while the camera moves down (a `move` to a low cell works as the scroll); `unfreeze` lets them scroll away again |

Rules: the trick must be **shown** working with these events, not only said: if the engine cannot draw the result (like Freeze Panes before 25 Dec 2026), add the event to the engine first or pick another topic. One clear action per scene, in sync with what the voice says in that scene. Mark the first CTA scene with `"end": true` (the end card shows from there). Every value you `fill` must be worked out and correct. Copy `studio/examples/english-model.json` as the model.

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
