# Publishing rules (vidIQ)

**Language and format (Founder, 1 Jan 2027): Hindi.** Every Short, Reel and long video is in Hindi with the Sarvam voice `shubh`, in the format of the attendance Short of 14 Dec 2026, no cartoons (see WRITER.md). Captions, pinned comments and polls of Hindi videos are in the same Hindi-English mix. This replaces the English-only rule of 27 Dec 2026.

## Standing approval: auto-publish (Jitendra, 23 Dec 2026)
Jitendra said: "Mere se date ka wait mat karna" — Instagram must get something every day, and he chose **Instagram + YouTube both** for auto-publish. So from 23 Dec 2026:
- **Daily Short:** after the draft is made, the daily task publishes (schedules) it itself for `<date>T18:15:00+05:30` on YouTube + Instagram (+ Facebook Page if `canPublish`), **only if** the release's `qa-report.json` verdict is `GO`. Missing report or NO-GO → no publish, notify Jitendra with what must be fixed.
- Before publishing, read the draft back (`vidiq_social_post_draft_get`): every destination must show the planned time. If one is missing, set it with `vidiq_social_post_draft_update` first, so nothing goes out early.
- **Carousels (Tue + Fri):** published on Instagram for 1:00 PM IST after the carousel QA pass (every slide opened and checked).
- After scheduling, message Jitendra with the links and: "Rokna ho to likho: `<date> rok do`". On that message: `vidiq_social_post_draft_update` with `replaceScheduled: true` for each destination (this cancels it), set status "cancelled" in the drafts file.
- He can switch this off any time ("auto band karo"): then go back to the OK flow below.

## Pinned comment (Jitendra, 24 Dec 2026)
Jitendra wants a comment on every Short, Reel and carousel, pinned at the top. No connected tool can do this: vidIQ can only reply to someone else's YouTube comment and send Instagram DMs, and as far as we know neither YouTube's nor Instagram's API offers pinning at all. So:
- Every producer writes `pinnedComment` into the drafts file (`studio/drafts/<date>.json` or `carousel-<date>.json`): 2 short lines in the video's Hindi-English mix: line 1 `📥 Free Excel templates: https://excelkeys.in` (or the exact template page when one exists), line 2 one question tied to the topic that people can answer in a word ("आप VLOOKUP use करते हो या XLOOKUP? Comment करो 👇"). No invented facts, no promise of a file that does not exist.
- The producer's schedule message shows it, and the "Instagram Story reminder" task sends it again the moment the post is live, with the steps:
  - YouTube app: Short kholo → 💬 Comments → comment paste karo → Post → apne comment ke ⋮ → Pin.
  - Instagram app: post kholo → 💬 → comment paste karo → Post → apne comment ko left swipe (iPhone) ya long-press (Android) → 📌 Pin.
- If a tool for posting or pinning comments shows up later (vidIQ, Metricool, Zapier), switch to it and tell Jitendra. Metricool can post an automatic Instagram first comment (not pinned) only if Instagram is connected there; on 24 Dec 2026 no network was connected in Metricool.

## OK flow (used only if auto-publish is switched off)

## Daily draft (done by the scheduled writer task, after the Short is rendered)
0. Release Gate first: the release `short-<date>` exists only if the QA + Release Gate said GO. Read its `qa-report.json`; if it is missing or the verdict is not "GO", make no draft and tell Jitendra what the job summary says must be fixed.
0b. **Visual check (Jitendra, 25 Dec 2026: "haa"):** a GO verdict is not enough. Before any draft, download `short.mp4` and look at it yourself: a contact sheet at 1 frame per second (`ffmpeg -i short.mp4 -vf "fps=1,scale=216:-1,tile=8x4" -frames:v 1 sheet.jpg`) plus single frames at the payoff moments, opened with Read. Check that (1) the trick is clearly shown working on screen, not only said (the result the hook promises is visible), (2) the camera shows the cells the voice talks about, (3) no text is cut off or overlapping, (4) the end card and CTA show, (5) the look is the clean premium style: no cartoon or stickman (Founder, 28 Dec 2026) and no gold key, lock or 3D floor anywhere; frame 1 shows the sheet with the hook above it (Founder, 29 Dec 2026). If any check fails, fix the queue script (or add the missing feature to `studio/render/engine.html`, test it with `python3 studio/render/render.py studio/queue/<date>.json --dry --preview`, and add the new event to `studio/qa/check_script.py` and the WRITER.md events table), push, wait for the new release, and check again. Publish only the version that passes. Example: 26 Dec 2026 Freeze Panes v1 could not show the header staying pinned, so the engine got `freeze`/`unfreeze` events and the reel was rebuilt.
1. `vidiq_social_account_list`: YouTube channel `UCasWsOojKrB7Teoic36zNRQ`; add Instagram and Facebook Page destinations only if `canPublish` is true.
2. `vidiq_video_upload` with `url` = the release's `short.mp4` download link; `vidiq_upload_image` with the release's `cover.png`.
3. `vidiq_social_post_draft_create`, one draft for all platforms:
   - YOUTUBE: `title`, `text` = description, `tags`, `categoryId` 27 (Education), `privacyStatus` "public", `publishAt` = `<date>T18:15:00+05:30`, `thumbnailImageId` = cover, `containsSyntheticMedia` = the saved answer below.
   - INSTAGRAM (Reel) and FACEBOOK_PAGES: `text` = caption, same `publishAt`.
4. Auto-publish is ON (see top): publish only after the Release Gate GO check. Save `studio/drafts/<date>.json` (postId, revision, publishAt, destinations, release, status "waiting_for_ok"), commit and push.
5. Message Jitendra: video link, title, first line of the description, tags, schedule, the Release Gate line (verdict, confidence, any warnings), and "OK ke liye is project ki chat mein likho: `<date> OK`".

## When Jitendra writes "<date> OK" (any chat in the Excel Keys project)
1. Read `studio/drafts/<date>.json`, then `vidiq_social_post_draft_get` with the postId; show him the final draft once if anything changed.
2. If the publish time has passed, ask for a new time before publishing.
3. `vidiq_social_post_publish` with postId and the current revision. Report each destination's result.
4. Set status "scheduled" in the drafts file, commit and push.
If he asks for changes instead, update the draft with `vidiq_social_post_draft_update` (never a second draft) and show it again. Note: changing the media clears the planned time, so send `publishAt` again after a media change (and re-send `thumbnailImageId` with new media).

## Saved answers
- YouTube "altered or synthetic content" (`containsSyntheticMedia`): **false** (Jitendra answered "No", 20 Dec 2026).
- Default publish time: **6:15 PM IST, one Short a day.** Jitendra left the time to the YouTube data (23 Dec 2026). Data from his last 50 public Shorts: posted at exactly 6:15 PM = 6 Shorts, median about 1,265 views; 6:00-6:10 PM = 12 Shorts, median 264; 7:00 PM = 3 Shorts, median 151. Subscriber activity climbs after 6:30 PM and peaks 9:30-10:30 PM. Small sample, and topic matters too, so it is re-checked monthly.
- One Short per slot: if any `studio/drafts/*.json` with status "scheduled" already has tomorrow 6:15 PM as `publishAt`, make no new Short for tomorrow.
- Keyword research is approved (5 vidIQ credits per video). Proven India phrases (vidIQ, 20 Dec 2026): "ms excel" (high volume, low competition), "excel shortcut keys", "excel shortcut", "excel autosum", "how to sum in excel", "excel tips", "excel for beginners", "learn excel". Put the strongest phrase at the start of the title.

## Instagram Story (daily, posted by Jitendra from the app)
- vidIQ cannot post Instagram Stories (its Instagram drafts take only posts and Reels). So every GO release also carries `story.png` (1080x1920, made by `studio/story/make_story.py` in the Action): hook, framed Reel preview, keys, "पूरी Trick Reel में देखो".
- The daily message gives Jitendra the story.png link and a ready Hindi-English poll line (saved in `studio/stories/polls.json`). He posts it when the Reel goes live: Instagram app → + → Story → pick story.png → add the Link sticker (excelkeys.in) or the Poll sticker → Share. Shortcut: on the live Reel tap the paper-plane → "Add to story".
- Instagram gets something every day: the daily Short as a Reel (6:15 PM IST), carousels on Tuesday and Friday (1:00 PM IST), and the Story with each Reel.

## Monthly growth review (daily task, on the 1st of each month)
Goal from Jitendra: views should grow every day and every month. No promise of views is ever made; the job is to measure and correct.
1. `vidiq_channel_analytics` for the channel: last full month against the month before (views, engagedViews, subscribersGained, averageViewPercentage).
2. `vidiq_user_videos` (public Shorts, 50): median views by posting time (IST) and by topic. Compare only Shorts at least 7 days old.
3. If another time beats 6:15 PM with at least 5 Shorts and a clearly higher median, change the default time above; otherwise keep it.
4. Rewrite "What works on this channel" in WRITER.md with the new top and bottom topics.
5. Send Jitendra a short Hinglish report: views this month against last month, best 3 Shorts, weakest 3, what changes next month. Say it plainly if views fell.
