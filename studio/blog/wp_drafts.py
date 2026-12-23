#!/usr/bin/env python3
"""Excel Keys blog drafts: push a queued post package to WordPress as a DRAFT,
or (only when Jitendra runs the approve workflow) schedule an existing draft.

Usage:
  python studio/blog/wp_drafts.py draft    studio/blog/queue/<slug> [more folders]
  python studio/blog/wp_drafts.py approve  <slug>
  python studio/blog/wp_drafts.py check

Secrets (GitHub repo secrets, added by Jitendra, never seen by Claude):
  WP_USER          WordPress username (best: a separate account with the Editor role, not the admin)
  WP_APP_PASSWORD  WordPress Application Password (Users > Profile > Application Passwords)
Optional: WP_URL (default https://excelkeys.in)

Safety rules built in:
  * "draft" never publishes and never schedules. It only creates or updates DRAFTS.
  * A post that is already scheduled or published is never touched by "draft".
  * "approve" only schedules a draft whose date is in the future. It never publishes now.
"""
import json, mimetypes, os, re, sys, datetime as dt
from pathlib import Path
import requests

WP = os.environ.get("WP_URL", "https://excelkeys.in").rstrip("/")
API = WP + "/wp-json"
UA = "ExcelKeys-Studio/1.0 (+https://github.com/jtndrrao-rao/excelkeys-studio)"
SUMMARY = os.environ.get("GITHUB_STEP_SUMMARY")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def say(line=""):
    print(line, flush=True)
    if SUMMARY:
        with open(SUMMARY, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def session():
    user, pw = os.environ.get("WP_USER"), os.environ.get("WP_APP_PASSWORD")
    if not user or not pw:
        say("## Setup pending")
        say("The secrets **WP_USER** and **WP_APP_PASSWORD** are not set in this repository yet, so nothing was sent to WordPress.")
        say("Add them in GitHub: Settings > Secrets and variables > Actions > New repository secret. See studio/blog/README.md.")
        print("::warning::WP_USER / WP_APP_PASSWORD secrets missing; nothing sent to WordPress")
        sys.exit(0)
    s = requests.Session()
    s.auth = (user, pw)
    s.headers.update({"User-Agent": UA, "Accept": "application/json"})
    return s


def call(s, method, path, ok=(200, 201), **kw):
    url = path if path.startswith("http") else API + path
    r = s.request(method, url, timeout=120, **kw)
    if r.status_code not in ok:
        body = r.text[:400].replace("\n", " ")
        hint = ""
        if r.status_code == 401:
            hint = " (login failed: check WP_USER and the Application Password)"
        elif r.status_code == 403 and "<html" in r.text.lower():
            hint = " (the host's firewall blocked GitHub; allow REST API requests in Hostinger security)"
        raise SystemExit(f"{method} {path} -> HTTP {r.status_code}{hint}: {body}")
    return r.json() if r.text.strip() else {}


def whoami(s):
    me = call(s, "GET", "/wp/v2/users/me?context=edit")
    say(f"Signed in to {WP} as **{me.get('name')}** (user id {me.get('id')}).")
    return me


def find_media(s, filename):
    stem = Path(filename).stem
    for m in call(s, "GET", "/wp/v2/media", params={"search": stem, "per_page": 50, "context": "edit"}):
        src = m.get("source_url", "")
        base = src.rsplit("/", 1)[-1]
        if base == filename or re.fullmatch(re.escape(stem) + r"(-\d+)?" + re.escape(Path(filename).suffix), base):
            return m
    return None


def upload(s, folder, item):
    fn = item["file"]
    m = find_media(s, fn)
    if m:
        say(f"- Media already in library: `{fn}` (id {m['id']})")
    else:
        data = (folder / fn).read_bytes()
        mime = mimetypes.guess_type(fn)[0] or ("image/webp" if fn.endswith(".webp") else "application/octet-stream")
        if fn.endswith(".xlsx"):
            mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        m = call(s, "POST", "/wp/v2/media", data=data, headers={"Content-Type": mime, "Content-Disposition": f'attachment; filename="{fn}"'})
        say(f"- Uploaded `{fn}` (id {m['id']}, {len(data)//1024} KB)")
    fields = {k: item[k] for k in ("alt", "title") if item.get(k)}
    if fields:
        body = {"title": fields.get("title", "")}
        if "alt" in fields:
            body["alt_text"] = fields["alt"]
        call(s, "POST", f"/wp/v2/media/{m['id']}", json=body)
    return m


def term_id(s, tax, name, create):
    for t in call(s, "GET", f"/wp/v2/{tax}", params={"search": name, "per_page": 100}):
        if t["name"].strip().lower() == name.strip().lower():
            return t["id"]
    if not create:
        raise SystemExit(f"Category '{name}' does not exist on the site. Create it in WordPress or fix meta.json.")
    t = call(s, "POST", f"/wp/v2/{tax}", json={"name": name})
    say(f"- Created tag `{name}`")
    return t["id"]


def existing_post(s, slug):
    r = call(s, "GET", "/wp/v2/posts", params={"slug": slug, "status": "publish,future,draft,pending,private", "context": "edit"})
    return r[0] if r else None


def push_draft(s, folder):
    folder = Path(folder)
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    html = (folder / "post.html").read_text(encoding="utf-8")
    slug = meta["slug"]
    say(f"\n## {meta['title']}")
    post = existing_post(s, slug)
    if post and post["status"] in ("publish", "future", "private"):
        say(f"Post `{slug}` is already **{post['status']}** (id {post['id']}). Not touched. Edit it in WordPress if needed.")
        return {"slug": slug, "id": post["id"], "status": post["status"], "skipped": True}
    when = dt.datetime.fromisoformat(meta["date"])
    if when.replace(tzinfo=IST) <= dt.datetime.now(IST):
        say(f"**Warning:** the planned date {meta['date']} IST has passed. Draft saved anyway; choose a new date before scheduling.")
    # media
    feat = upload(s, folder, meta["featured"])
    urls = {meta["featured"]["file"]: feat["source_url"]}
    for item in meta.get("media", []):
        urls[item["file"]] = upload(s, folder, item)["source_url"]
    for fn, src in urls.items():
        html = re.sub(r"https?://[^\"'\s]+/wp-content/uploads/\d{4}/\d{2}/" + re.escape(fn), src, html)
    missing = [fn for fn in re.findall(r"/wp-content/uploads/\d{4}/\d{2}/([^\"'\s<]+)", html) if fn not in [u.rsplit('/', 1)[-1] for u in urls.values()]]
    if missing:
        raise SystemExit(f"Post links to files that are not in the package: {missing}")
    cat = term_id(s, "categories", meta["category"], create=False)
    tags = [term_id(s, "tags", t, create=True) for t in meta.get("tags", [])]
    body = {"title": meta["title"], "slug": slug, "content": html, "status": "draft", "date": meta["date"],
            "categories": [cat], "tags": tags, "featured_media": feat["id"], "excerpt": meta.get("excerpt", ""),
            "comment_status": "open"}
    if meta.get("author"):
        body["author"] = meta["author"]   # show the founder as author even when a separate Editor account sends the post
    if post:
        res = call(s, "POST", f"/wp/v2/posts/{post['id']}", json=body)
        say(f"- Draft **updated** (id {res['id']})")
    else:
        res = call(s, "POST", "/wp/v2/posts", json=body)
        say(f"- Draft **created** (id {res['id']})")
    if meta.get("author") and res.get("author") != meta["author"]:
        say(f"- **Warning:** author is user {res.get('author')}, not {meta['author']}. Give the sending account the Editor role.")
    rm = meta.get("rank_math")
    if rm:
        call(s, "POST", "/rankmath/v1/updateMeta", json={"objectType": "post", "objectID": res["id"], "meta": {
            "rank_math_title": rm["title"], "rank_math_description": rm["description"], "rank_math_focus_keyword": rm["focus_keyword"]}})
        say(f"- Rank Math set: title ({len(rm['title'])} chars), meta ({len(rm['description'])} chars), keyphrase `{rm['focus_keyword'].split(',')[0]}`")
    # verify
    chk = call(s, "GET", f"/wp/v2/posts/{res['id']}", params={"context": "edit"})
    problems = []
    if chk["status"] != "draft": problems.append(f"status is {chk['status']}")
    if chk["featured_media"] != feat["id"]: problems.append("featured image not set")
    if chk["slug"] != slug: problems.append(f"slug became {chk['slug']}")
    if not chk["date"].startswith(meta["date"][:16]): problems.append(f"date is {chk['date']}")
    for fn, src in urls.items():
        if fn != meta["featured"]["file"] and src not in chk["content"]["raw"]: problems.append(f"{fn} link missing")
    say(f"- Check: {'OK' if not problems else 'PROBLEMS: ' + '; '.join(problems)}")
    edit = f"{WP}/wp-admin/post.php?post={res['id']}&action=edit"
    say(f"- Open and check: {edit}")
    say(f"- Planned time: {meta['date'].replace('T', ' ')} IST. After checking, click **Schedule** (or run the *Excel Keys blog: approve and schedule* action with slug `{slug}`).")
    return {"slug": slug, "id": res["id"], "status": "draft", "date": meta["date"], "edit": edit, "problems": problems,
            "saved_at": dt.datetime.now(IST).isoformat(timespec="seconds")}


def approve(s, slug):
    post = existing_post(s, slug)
    if not post:
        raise SystemExit(f"No post with slug {slug}")
    if post["status"] in ("future", "publish"):
        say(f"`{slug}` is already {post['status']} for {post['date']} IST. Nothing to do.")
        return {"slug": slug, "id": post["id"], "status": post["status"], "date": post["date"]}
    when = dt.datetime.fromisoformat(post["date"]).replace(tzinfo=IST)
    if when <= dt.datetime.now(IST) + dt.timedelta(minutes=10):
        raise SystemExit(f"The draft date {post['date']} IST is not in the future, so it would publish at once. Change the date in WordPress first.")
    res = call(s, "POST", f"/wp/v2/posts/{post['id']}", json={"status": "future", "date": post["date"]})
    say(f"## Scheduled: {res['title']['raw'] if isinstance(res.get('title'), dict) else slug}")
    say(f"- Status **{res['status']}**, goes live {res['date'].replace('T', ' ')} IST: {WP}/{slug}/")
    return {"slug": slug, "id": res["id"], "status": res["status"], "date": res["date"],
            "approved_at": dt.datetime.now(IST).isoformat(timespec="seconds")}


def write_status(info):
    p = Path(__file__).parent / "status" / f"{info['slug']}.json"
    p.parent.mkdir(exist_ok=True)
    old = json.loads(p.read_text()) if p.exists() else {}
    old.update(info)
    p.write_text(json.dumps(old, indent=2) + "\n")


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    cmd, args = sys.argv[1], sys.argv[2:]
    s = session()
    whoami(s)
    if cmd == "check":
        return
    if cmd == "draft":
        for f in args:
            write_status(push_draft(s, f))
    elif cmd == "approve":
        write_status(approve(s, args[0].strip().strip("/")))
    else:
        raise SystemExit("unknown command " + cmd)


if __name__ == "__main__":
    main()
