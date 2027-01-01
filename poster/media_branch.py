"""The `media` branch holds only the videos waiting to be posted, served by GitHub Pages.

It is rebuilt as a single fresh commit every time, so its history never grows.
  python poster/media_branch.py add <id> <video.mp4> <cover.png>   # queue a video
  python poster/media_branch.py prune                               # drop everything already posted
"""
import atexit, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sh(*a, cwd=None, check=True):
    return subprocess.run(a, cwd=cwd, check=check, text=True, capture_output=True)


def _url():
    """In GitHub Actions use the job's token; locally (or in Claude's workspace) git's own credentials apply."""
    url = sh("git", "remote", "get-url", "origin", cwd=ROOT).stdout.strip()
    tok, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if tok and repo: url = f"https://x-access-token:{tok}@github.com/{repo}.git"
    return url


def _head(url):
    """Commit of the media branch on GitHub, or "" when the branch does not exist. Stops if GitHub can't be reached."""
    r = sh("git", "ls-remote", "--heads", url, "media", check=False)
    if r.returncode: raise RuntimeError("could not reach GitHub to read the media branch: nothing was changed")
    return r.stdout.split()[0] if r.stdout.strip() else ""


def _checkout():
    url = _url()
    tmp = tempfile.mkdtemp(); atexit.register(shutil.rmtree, tmp, ignore_errors=True)      # never leave video copies behind
    r = sh("git", "clone", "--depth", "1", "--branch", "media", url, tmp, check=False)
    if r.returncode and _head(url):                # a failed download must never look like an empty branch (that wiped the queue on 28 Dec 2026)
        raise RuntimeError("could not download the media branch: nothing was changed. " + r.stderr.strip()[-200:])
    if r.returncode:                               # first run: no media branch yet
        shutil.rmtree(tmp); os.makedirs(tmp)
        sh("git", "init", "-q", cwd=tmp); sh("git", "remote", "add", "origin", url, cwd=tmp)
    return tmp


def _publish(tmp):
    open(os.path.join(tmp, ".nojekyll"), "w").close()
    site = os.path.join(ROOT, "pages")                      # home, privacy and terms pages always stay on the site
    for f in os.listdir(site) if os.path.isdir(site) else []:
        shutil.copy(os.path.join(site, f), os.path.join(tmp, f))
    old = sh("git", "rev-parse", "-q", "--verify", "HEAD", cwd=tmp, check=False).stdout.strip()     # what we downloaded
    shutil.rmtree(os.path.join(tmp, ".git"), ignore_errors=True)
    url = _url()
    sh("git", "init", "-q", "-b", "media", cwd=tmp)
    sh("git", "config", "user.name", "cosmicpause-bot", cwd=tmp); sh("git", "config", "user.email", "cosmicpause-bot@users.noreply.github.com", cwd=tmp)
    sh("git", "add", "-A", cwd=tmp); sh("git", "commit", "-q", "-m", "media queue", "--allow-empty", cwd=tmp)
    sh("git", "push", "-q", f"--force-with-lease=refs/heads/media:{old}", url, "media", cwd=tmp)      # refused if another run changed the branch meanwhile


def add(vid, video, cover):
    """Add a video, then re-check it is really on the branch (another run may have pushed at the same moment)."""
    import time
    for attempt in range(4):
        try: tmp = _checkout()
        except RuntimeError as e: print(e); time.sleep(20); continue
        d = os.path.join(tmp, vid); os.makedirs(d, exist_ok=True)
        shutil.copy(video, os.path.join(d, "video.mp4")); shutil.copy(cover, os.path.join(d, "cover.png"))
        try: _publish(tmp)
        except subprocess.CalledProcessError as e:          # GitHub refuses a push while another run is updating the branch
            print("push refused, retrying:", (e.stderr or "").strip()[-200:]); time.sleep(20); continue
        time.sleep(5)
        chk = _checkout()
        if os.path.exists(os.path.join(chk, vid, "video.mp4")): print("media branch has", vid); return
        print("video was overwritten by a parallel run, retrying"); time.sleep(10)
    raise SystemExit("could not add video to media branch")


def missing():
    """Queued Reels (not skipped) whose video is not on the media branch: these would fail to post."""
    tmp = tempfile.mkdtemp(); atexit.register(shutil.rmtree, tmp, ignore_errors=True); sh("git", "init", "-q", cwd=tmp)     # only the file list, no videos
    sh("git", "fetch", "-q", "--depth", "1", "--filter=blob:none", _url(), "media", cwd=tmp)
    have = set(sh("git", "ls-tree", "-r", "--name-only", "FETCH_HEAD", cwd=tmp).stdout.split("\n"))
    q = [l.split("/")[1] for l in sh("git", "ls-tree", "-r", "--name-only", "origin/main", "queue/", cwd=ROOT).stdout.split("\n") if l.endswith("/post.json")]
    return [v for v in q if f"{v}/video.mp4" not in have or f"{v}/cover.png" not in have]


def prune():
    """Nothing breaks if this is skipped once, so a busy or unreachable GitHub only postpones it."""
    try: _prune()
    except (RuntimeError, subprocess.CalledProcessError) as e: print("prune skipped this time:", e)


def _prune():
    tmp = _checkout()
    queued = set(os.listdir(os.path.join(ROOT, "queue"))) if os.path.isdir(os.path.join(ROOT, "queue")) else set()
    for name in os.listdir(tmp):
        if name.startswith((".", "_")) or name in queued or name.endswith(".html"): continue   # _test stays for the deep check
        shutil.rmtree(os.path.join(tmp, name), ignore_errors=True)
    _publish(tmp)


if __name__ == "__main__":
    if sys.argv[1] == "add": add(*sys.argv[2:5])
    elif sys.argv[1] == "check": print("on media branch" if os.path.exists(os.path.join(_checkout(), sys.argv[2], "video.mp4")) else "MISSING")
    elif sys.argv[1] == "missing": print("\n".join(missing()) or "every queued Reel has its video online")
    elif sys.argv[1] == "prune": prune()
