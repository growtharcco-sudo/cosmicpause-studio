"""Free Mac storage: delete the local video, cover and sheet of Reels that are already live on BOTH Instagram and YouTube.

  python3 tools/clean_posted.py          show what would be deleted (deletes nothing)
  python3 tools/clean_posted.py --yes    delete it

A Reel's files go only if: GitHub's record (origin/main posted/<id>/result.json) has a YouTube id and an Instagram id,
it was posted at least 1 hour ago, YouTube answers for the video right now, and the local file is not newer than the post
(a re-render is kept). Waiting Reels are never touched. Scripts, captions, small covers and links stay in posted/<id>/.
With --yes, tools/queue_reel.py also runs this after every use, once the owner has switched the rule on (file: .autoclean).
"""
import datetime as dt, json, os, re, shutil, subprocess, sys, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BUFFER_MIN = 60; FILES = ("video.mp4", "cover.png", "sheet.png")


def git(*a): return subprocess.run(("git", *a), cwd=ROOT, text=True, capture_output=True)

def result(vid):
    r = git("show", f"origin/main:posted/{vid}/result.json")
    try: return json.loads(r.stdout) if r.returncode == 0 else None
    except ValueError: return None

def on_youtube(yid):
    u = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(f"https://www.youtube.com/watch?v={yid}")
    try: return urllib.request.urlopen(u, timeout=15).status == 200
    except Exception: return False

def why_keep(d, res, now, live=on_youtube):
    """None when the local files of folder d may go, else the reason to keep them."""
    if not res or not res.get("yt_video_id") or not res.get("ig_media_id"): return "not posted on both yet"
    try: at = dt.datetime.fromisoformat(res["posted_at"])
    except (KeyError, ValueError): return "no posting time"
    if (now - at).total_seconds() < BUFFER_MIN * 60: return f"posted less than {BUFFER_MIN} minutes ago"
    v = os.path.join(d, "video.mp4")
    if os.path.exists(v) and os.path.getmtime(v) > at.timestamp(): return "local video is newer than the post"
    if not live(res["yt_video_id"]): return "YouTube did not confirm it"
    return None

def clean(yes, qdir=None, get=result, live=on_youtube, now=None):
    qdir = qdir or os.path.join(ROOT, "queue"); now = now or dt.datetime.now(dt.timezone.utc); total = 0; gone = []
    for vid in sorted(os.listdir(qdir)):
        d = os.path.join(qdir, vid)
        if not re.fullmatch(r"\d{3}_[a-z0-9_]+", vid) or os.path.islink(d) or not os.path.isdir(d): continue
        have = [f for f in FILES if os.path.isfile(os.path.join(d, f))]
        if not have: continue
        k = why_keep(d, get(vid), now, live)
        if k: print(f"keep    {vid}: {k}"); continue
        n = sum(os.path.getsize(os.path.join(d, f)) for f in have); total += n; gone.append(vid); print(f"{'deleted' if yes else 'would delete'} {vid}: {n / 1e6:.0f} MB")
        if yes:
            for f in have: os.remove(os.path.join(d, f))
            if not os.listdir(d): os.rmdir(d)
    print(f"{'freed' if yes else 'would free'} {total / 1e6:.0f} MB from {len(gone)} posted Reels"); return gone


if __name__ == "__main__":
    if git("fetch", "-q", "origin", "main").returncode: sys.exit("could not reach GitHub: nothing deleted")
    clean("--yes" in sys.argv)
