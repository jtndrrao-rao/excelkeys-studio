# Excel Keys Studio

The cloud video factory for [Excel Keys](https://excelkeys.in). It runs on GitHub's servers, so nothing needs a laptop.

1. Every morning a Claude scheduled task writes tomorrow's Short script to `studio/queue/<date>.json` (rules: `studio/WRITER.md`).
2. That push starts the **Excel Keys Short factory** action: Hindi voiceover (Sarvam if the `SARVAM_API_KEY` secret is set, otherwise a free Microsoft neural voice), branded 1080×1920 frames, MP4.
3. The finished Short, its cover and its upload text (title, description, tags, caption) appear under **Releases** as `short-<date>`.

Open the Releases page on your phone to watch and download each day's Short.
