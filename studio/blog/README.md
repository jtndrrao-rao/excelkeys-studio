# Excel Keys blog drafts (runs on GitHub, no laptop needed)

Guruji (Claude) builds each blog post package and pushes it to `studio/blog/queue/<slug>/`.
GitHub then saves it on excelkeys.in as a **draft**. Nothing is published without Jitendra.

## How a post moves
1. Guruji adds `studio/blog/queue/<slug>/` with `post.html`, `meta.json`, images (.webp), Excel files (.xlsx) and `publishing-sheet.md`.
2. The action **Excel Keys blog: save WordPress draft** runs by itself:
   - uploads images and Excel files to the Media Library (no duplicates on re-runs), sets alt text,
   - creates or updates the draft with title, slug, date (10:00 IST), category, tags, featured image, excerpt,
   - fills Rank Math: SEO title, meta description, focus keyphrase(s),
   - checks the saved draft and writes the result in `studio/blog/status/<slug>.json` and the run summary.
   The theme adds the Article and FAQ schema from the post's "Frequently asked questions" section, so no schema block is pasted.
3. Jitendra opens the draft link, checks it, and clicks **Schedule**.
   On the phone he can instead run **Excel Keys blog: approve and schedule** (Actions tab > Run workflow > slug).
   It refuses if the date is not in the future, so it can never publish a post at once.
4. WordPress publishes at the set time by itself.

Safety: the draft action never publishes or schedules, and never touches a post that is already scheduled or live.

## One-time setup (Jitendra, 5 minutes)
1. WordPress: Users > Profile > scroll to **Application Passwords** > name `excelkeys-studio` > **Add New Application Password**. Copy the password (it is shown only once).
2. GitHub, this repo: Settings > Secrets and variables > Actions > **New repository secret**:
   - `WP_USER` = your WordPress username
   - `WP_APP_PASSWORD` = the password from step 1
3. Actions > **Excel Keys blog: save WordPress draft** > Run workflow > slug `attendance-sheet-2027-in-excel` > Run.

You can revoke the Application Password in WordPress at any time; the actions then stop working until a new one is added.

## Files
- `wp_drafts.py`: the uploader (`draft`, `approve`, `check`).
- `queue/<slug>/meta.json`: title, slug, date, category, tags, excerpt, featured image, other media, Rank Math fields.
- `status/<slug>.json`: post id, status, edit link, last run time.
