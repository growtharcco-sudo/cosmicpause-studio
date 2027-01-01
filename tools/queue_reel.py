"""Put a rendered Reel into the posting automation in one command (for any agent: Claude, Antigravity, ...).

  python3 tools/queue_reel.py <id>          schedule it: posts at the post_at in queue/<id>/post.json
  python3 tools/queue_reel.py <id> --now    post it right away (marks it "breaking"; GitHub posts it within minutes)
  python3 tools/queue_reel.py <id> --skip   cancel a queued Reel (creates queue/<id>/SKIP)
  add --allow-old-sources only to re-schedule a Reel that was already checked on an earlier day
  python3 tools/queue_reel.py --slots       list the taken and the empty 08:00 / 14:00 / 20:00 slots (next 7 days)

What it does: checks the files and the channel rules, makes sure the slot is free, puts video.mp4 and cover.png on the
`media` branch, then commits only this Reel's files (brief, spec, post.json, spec.json, IDEAS.md) and pushes to main.
GitHub Actions (.github/workflows/post.yml, post-now.yml) then posts it to Instagram and YouTube. No secrets needed here.
"""
import datetime as dt, glob, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
SLOTS = {"morning": 8, "midday": 14, "evening": 20}


def run(*cmd, check=True):
    print("$", " ".join(cmd))
    r = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
    out = (r.stdout + r.stderr).strip()
    if out: print(out)
    if check and r.returncode != 0: sys.exit(f"FAILED: {' '.join(cmd)}")
    return out


def taken(skip_id=None):
    """post_at -> id for every Reel still waiting (not skipped, not yet posted)."""
    out = {}
    for p in glob.glob(os.path.join(ROOT, "queue", "*", "post.json")):
        d = os.path.dirname(p); vid = os.path.basename(d)
        if vid == skip_id or os.path.exists(os.path.join(d, "SKIP")) or os.path.exists(os.path.join(d, "result.json")): continue
        try: out[dt.datetime.fromisoformat(json.load(open(p))["post_at"]).astimezone(IST)] = vid
        except Exception: pass
    return out


def slots():
    run("git", "pull", "--rebase", "--autostash", "-q", check=False)
    t = taken(); now = dt.datetime.now(IST); day = now.date()
    for k in range(8):
        for name, h in SLOTS.items():
            s = dt.datetime.combine(day + dt.timedelta(days=k), dt.time(h), IST)
            if s <= now or s > now + dt.timedelta(days=7): continue
            print(f"{s:%a %d %b %H:%M} IST  {name:8s} {t.get(s, '-- EMPTY --')}")
    print("\nvideo missing online (would fail to post; queue it again):", run(sys.executable, "poster/media_branch.py", "missing", check=False).replace("\n", ", "))


def git_commit_push(vid, msg, files):
    files = [f for f in files if os.path.exists(os.path.join(ROOT, f))]
    if os.path.exists(os.path.join(ROOT, "IDEAS.md")) and run("git", "status", "--porcelain", "IDEAS.md", check=False): files.append("IDEAS.md")
    run("git", "add", *files)
    run("git", "commit", "-q", "-m", msg, check=False)
    for _ in range(3):
        run("git", "pull", "--rebase", "--autostash", "-q", check=False)
        if subprocess.run(["git", "push", "-q"], cwd=ROOT).returncode == 0: print("pushed"); return
    sys.exit("FAILED: git push (tell the owner; never force-push)")


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): print(__doc__); return
    if a[0] == "--slots": slots(); return
    vid = a[0].rstrip("/").split("/")[-1]; now_mode = "--now" in a; skip = "--skip" in a
    q = os.path.join(ROOT, "queue", vid)
    if skip:
        open(os.path.join(q, "SKIP"), "w").close()
        git_commit_push(vid, f"skip {vid}", [f"queue/{vid}/SKIP"]); print(f"{vid} cancelled: it will not be posted"); return

    for f in ("video.mp4", "cover.png", "post.json", "spec.json"):
        if not os.path.exists(os.path.join(q, f)): sys.exit(f"missing queue/{vid}/{f}: render it first (python3 pipeline/make_reel.py specs/{vid}.json)")
    if os.path.exists(os.path.join(q, "result.json")): sys.exit(f"{vid} was already posted")
    spec = os.path.join(ROOT, "specs", f"{vid}.json")
    # sources must be fetched today for a new Reel; a Reel checked on an earlier day (a re-schedule) passes --allow-old-sources
    run(sys.executable, "pipeline/make_reel.py", spec if os.path.exists(spec) else os.path.join(q, "spec.json"), "--check",
        *(["--allow-old-sources"] if "--allow-old-sources" in a else []))

    run("git", "pull", "--rebase", "--autostash", "-q", check=False)
    pp = os.path.join(q, "post.json"); post = json.load(open(pp))
    if now_mode:
        post["post_at"] = dt.datetime.now(IST).replace(microsecond=0).isoformat(); post["breaking"] = True
        json.dump(post, open(pp, "w"), indent=1, ensure_ascii=False)
    else:
        when = dt.datetime.fromisoformat(post["post_at"]).astimezone(IST)
        if when <= dt.datetime.now(IST): sys.exit(f"post_at {post['post_at']} has passed: pick a future slot (or use --now)")
        other = taken(skip_id=vid).get(when)
        if other: sys.exit(f"slot {when:%a %d %b %H:%M} IST is already taken by {other}: pick an empty one (--slots)")

    run(sys.executable, "poster/media_branch.py", "add", vid, f"queue/{vid}/video.mp4", f"queue/{vid}/cover.png")
    if "on media branch" not in run(sys.executable, "poster/media_branch.py", "check", vid, check=False):
        sys.exit("FAILED: video is not on the media branch")
    git_commit_push(vid, f"{'post now' if now_mode else 'queue'} {vid}",
                    [f"briefs/{vid}.json", f"specs/{vid}.json", f"queue/{vid}/post.json", f"queue/{vid}/spec.json"])
    if now_mode: print(f"{vid}: posting now. GitHub Actions 'Post a Reel now' publishes it in a few minutes.")
    else: print(f"{vid}: scheduled for {post['post_at']}. GitHub Actions posts it then.")


if __name__ == "__main__":
    main()
    if os.path.exists(os.path.join(ROOT, ".autoclean")): subprocess.run([sys.executable, os.path.join(ROOT, "tools", "clean_posted.py"), "--yes"])   # posted Reels leave the Mac
