"""Post every queued Reel whose time has come. Runs in GitHub Actions.

queue/<id>/post.json   captions, titles, post_at (ISO time with timezone), optional "breaking": true
queue/<id>/SKIP        if present, the post is cancelled (the owner's veto)
media branch           <id>/video.mp4 and <id>/cover.png, served at $PAGES_BASE/<id>/...

Safe to re-run: what was already posted is recorded in queue/<id>/result.json and never posted twice.
  --dry-run         show what would post now
  --breaking-only   used by post-now.yml: only posts marked "breaking"
"""
import datetime as dt, json, os, shutil, subprocess, sys, tempfile, time, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRY = "--dry-run" in sys.argv
BREAKING_ONLY = "--breaking-only" in sys.argv
PAGES = os.environ.get("PAGES_BASE", "").rstrip("/")


def wait_public(url, tries=36):
    """GitHub Pages needs a minute or two after a push: wait until the file really answers 200."""
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=20) as r:
                if r.status == 200: return True
        except Exception:
            pass
        time.sleep(10)
    raise RuntimeError(f"not reachable yet: {url}")


def on_media_branch(vid):
    r = subprocess.run([sys.executable, os.path.join(ROOT, "poster", "media_branch.py"), "check", vid], capture_output=True, text=True)
    return "on media branch" in r.stdout


def save_cover(cover_url, dest):
    """Keep a small copy of the cover with the posted Reel (for the thumbnail backfill)."""
    try:
        from PIL import Image
        tmp = os.path.join(tempfile.gettempdir(), "cover_dl.png"); urllib.request.urlretrieve(cover_url, tmp)
        Image.open(tmp).convert("RGB").save(dest, quality=88); return dest
    except Exception:
        return None


def main():
    now = dt.datetime.now(dt.timezone.utc)
    if not PAGES and not DRY: raise SystemExit("PAGES_BASE is not set")
    qdir = os.path.join(ROOT, "queue"); pdir = os.path.join(ROOT, "posted"); failures = 0; changed = False
    os.makedirs(pdir, exist_ok=True)
    for vid in sorted(os.listdir(qdir)) if os.path.isdir(qdir) else []:
        d = os.path.join(qdir, vid); pj = os.path.join(d, "post.json")
        if not os.path.exists(pj): continue
        post = json.load(open(pj))
        if os.path.exists(os.path.join(d, "SKIP")):
            print(f"{vid}: skipped (owner said skip)")
            shutil.move(d, os.path.join(pdir, vid + "__skipped")); changed = True; continue
        when = dt.datetime.fromisoformat(post["post_at"])
        if BREAKING_ONLY and not post.get("breaking"): continue
        if not BREAKING_ONLY and post.get("breaking") and (now - when).total_seconds() < 1800: continue
        if when > now:
            print(f"{vid}: not due until {when.isoformat()}"); continue
        rp = os.path.join(d, "result.json")
        res = json.load(open(rp)) if os.path.exists(rp) else {}
        video_url, cover_url = f"{PAGES}/{vid}/video.mp4", f"{PAGES}/{vid}/cover.png"
        print(f"{vid}: due, posting. video {video_url}")
        if DRY: continue
        try:
            if not on_media_branch(vid): raise RuntimeError("the video is not on the media branch")
            wait_public(video_url); wait_public(cover_url)
            if "yt_video_id" not in res:
                import youtube
                local = os.path.join(tempfile.gettempdir(), f"{vid}.mp4")
                urllib.request.urlretrieve(video_url, local)
                res.update(youtube.upload_short(local, post["youtube_title"], post["youtube_description"], post.get("youtube_tags")))
                json.dump(res, open(rp, "w"), indent=1)
                print("  YouTube:", res["yt_url"], res.get("yt_privacy"))
                cov = save_cover(cover_url, os.path.join(d, "cover.jpg"))
                res["yt_thumbnail"] = youtube.set_thumbnail(res["yt_video_id"], cov) if cov else "failed (cover download)"
                print("  YouTube thumbnail:", res["yt_thumbnail"])
                os.remove(local); json.dump(res, open(rp, "w"), indent=1)
            if "ig_media_id" not in res:
                import instagram
                res.update(instagram.publish_reel(video_url, post["instagram_caption"], cover_url))
                json.dump(res, open(rp, "w"), indent=1); print("  Instagram:", res.get("ig_permalink"))
            res["posted_at"] = now.isoformat(); json.dump(res, open(rp, "w"), indent=1)
            shutil.move(d, os.path.join(pdir, vid)); changed = True
        except Exception as e:                      # record and keep going; the run is marked failed at the end
            failures += 1; res["last_error"] = f"{now.isoformat()} {e}"
            json.dump(res, open(rp, "w"), indent=1); changed = True
            print(f"  FAILED: {e}")
    open(os.path.join(ROOT, ".changed"), "w").write("1" if changed else "0")
    if failures: sys.exit(1)


if __name__ == "__main__":
    main()
