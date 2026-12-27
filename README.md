# Excel Keys Studio

The cloud video factory for [Excel Keys](https://excelkeys.in). It runs on GitHub's servers, so nothing needs a laptop.

1. Every morning a Claude scheduled task writes tomorrow's Short script to `studio/queue/<date>.json` (rules: `studio/WRITER.md`).
2. That push starts the **Excel Keys Short factory** action: English voiceover since 27 Dec 2026 (Sarvam `en-IN` if the `SARVAM_API_KEY` secret is set, otherwise the free Microsoft voice en-IN-PrateekNeural), branded 1080×1920 frames, MP4.
3. **QA Reviewer + Release Gate** (`studio/qa/`): the script is checked before rendering (viral playbook, CTA, SEO pack, totals, no AI mention), and the finished video after rendering (9:16, length, -14 LUFS loudness, silences, blank or frozen frames, cover, voice). A NO-GO Short gets no release, so it can never be drafted or scheduled. Every run adds a line to `studio/qa/log.md`.
4. The finished Short, its cover, upload text (title, description, tags, caption) and QA report appear under **Releases** as `short-<date>`. Nothing is published until Jitendra watches it and says OK.

Open the Releases page on your phone to watch and download each day's Short.

## Blog drafts
Blog posts also run from here: Guruji pushes a post package to `studio/blog/queue/<slug>/`, the **Excel Keys blog: save WordPress draft** action saves it on excelkeys.in as a draft (media, Rank Math, featured image), and Jitendra clicks Schedule or runs **Excel Keys blog: approve and schedule**. Details and the one-time setup: `studio/blog/README.md`.
