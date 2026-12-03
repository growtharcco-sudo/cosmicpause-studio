"""Queue a reel that is already rendered (e.g. the channel's first reels), with the same channel checks.

    python3 tools/queue_ready.py ready/<id>.json [--cover-only]
ready/<id>.json: {"id", "format", "video": path, "cover_time": seconds, "cover": {"title"}, "sources", "math", "post"}
Copies the video to queue/<id>/video.mp4, makes queue/<id>/cover.png from the frame at cover_time,
writes post.json. Then run media_branch.py add/check and push, as in ROUTINE.md step 6.
"""
import json, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import make_reel
r = json.load(open(sys.argv[1])); vid = r["id"]
src = r["video"] if os.path.isabs(r["video"]) else os.path.join(ROOT, r["video"])
w, h = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", src],
                      capture_output=True, text=True).stdout.strip().split(",")[:2]
if (int(w), int(h)) != (1080, 1920): raise SystemExit(f"video is {w}x{h}, must be 1080x1920")
make_reel.check_spec(r)
from PIL import Image, ImageDraw
from fonts import font
_d = ImageDraw.Draw(Image.new("L", (10, 10)))
for ln in r["cover"]["title"].split("\n"):
    if _d.textlength(ln, font=font("semibold", 84)) > 960: raise SystemExit(f"cover line {ln!r} is too wide: shorten it")
out = os.path.join(ROOT, "queue", vid); os.makedirs(out, exist_ok=True)
make_reel.cover(make_reel.frame_at(src, r["cover_time"]), r, os.path.join(out, "cover.png"))
if "--cover-only" in sys.argv: print("cover:", os.path.join(out, "cover.png")); sys.exit()
shutil.copy(src, os.path.join(out, "video.mp4"))
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
post = dict(r["post"], id=vid, duration=round(dur, 1), cover_time=r["cover_time"])
json.dump(post, open(os.path.join(out, "post.json"), "w"), indent=1, ensure_ascii=False)
json.dump(r, open(os.path.join(out, "spec.json"), "w"), indent=1, ensure_ascii=False)
print(f"ready: queue/{vid} ({dur:.1f}s), post_at {post['post_at']}")
