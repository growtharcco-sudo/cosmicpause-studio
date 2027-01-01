"""Build a long 16:9 clay video for YouTube (1920x1080), chapter by chapter. It never uploads anything.

  python3 tools/wide.py check  <id>                 rules: dashes, sources of today, math, title, description
  python3 tools/wide.py voice  <id>                 speak every chapter, print the length, save the word times (words.txt)
  python3 tools/wide.py pose   <id> <chapter>       test every pose of a chapter without drawing
  python3 tools/wide.py strip  <id> <chapter> 1.0 2.5 ...    small stills -> work/long/<id>/<chapter>/strip.png
  python3 tools/wide.py render <id> [<chapter>]     full render, one chapter after another (finished ones are skipped, so it can be stopped and restarted)
  python3 tools/wide.py join   <id>                 chapters -> long/<id>/video.mp4, thumbnail.png, youtube.txt, sheet.png

Brief: briefs/long/<id>.json {id, voice, speed, chapters: [{id, title, film, lines: [{say, cap, gap}], turn, close}],
  sources, math, thumbnail: {rows, x}, post: {youtube_title, youtube_description, youtube_tags}}.
Each chapter's film is pipeline/films/<film>.py (copy wide_demo.py). Put {chapters} in the description: join fills in the times.
"""
import datetime as dt, json, math, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PIPE = os.path.join(ROOT, "pipeline")
ENV = dict(os.environ, WIDE="1"); ENV.setdefault("SCALE", "0.6667"); ENV.setdefault("SPP", "4")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def brief(vid): return json.load(open(os.path.join(ROOT, "briefs", "long", f"{vid}.json")))
def cdir(vid, ch): return os.path.join(ROOT, "work", "long", vid, ch)
def chapter(b, cid):
    c = next((c for c in b["chapters"] if c["id"] == cid), None)
    return c or sys.exit(f"no chapter {cid!r}; there are: {', '.join(c['id'] for c in b['chapters'])}")
def run(cmd, cwd, env=ENV, quiet=True):
    r = subprocess.run(cmd, cwd=cwd, env=env, text=True, capture_output=quiet)
    if r.returncode: sys.exit(f"FAILED: {' '.join(map(str, cmd[:3]))}\n{(r.stderr or '')[-2500:]}")
    return r.stdout
def seconds(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


def check(b):
    e = []; every = json.dumps(b, ensure_ascii=False); p = b["post"]; d = p["youtube_description"]; today = dt.datetime.now(IST).date().isoformat()
    if "\u2014" in every or "\u2013" in every: e.append("long dash found")
    for w in ("guaranteed", "cure", "cures", "100% sure", "scientifically proven to"):
        if re.search(rf"\b{re.escape(w)}\b", every.lower()): e.append(f"forbidden phrase: {w}")
    if not 0 < len(p["youtube_title"]) <= 70: e.append("title must be 1 to 70 characters")
    if "#" in p["youtube_title"]: e.append("no hashtags in the title")
    tags = [t.lower() for t in re.findall(r"#\w+", d)]
    if len(tags) != 3 or "#thecosmicpause" not in tags or "#shorts" in tags: e.append("description needs exactly 3 hashtags, with #thecosmicpause and without #Shorts")
    if "Sources:" not in d: e.append("description needs a Sources: list")
    if "{chapters}" not in d: e.append("description needs {chapters}")
    if len(d) > 4500: e.append("description is too long")
    if len(b["chapters"]) < 3: e.append("YouTube needs at least 3 chapters")
    if not b.get("sources"): e.append("no sources")
    for s in b.get("sources", []):
        if not s.get("url", "").startswith("http") or s.get("fetched") != today: e.append(f"source must have a url and be read today ({today}): {s.get('url')}")
    spoken = " ".join(l["say"] for c in b["chapters"] for l in c["lines"])
    if re.search(r"\d", spoken) and not b.get("math"): e.append("numbers in the script but math is empty")
    for m in b.get("math", []):
        try: ok = abs(eval(m["expr"], {"__builtins__": {}}, {"round": round, "sum": sum, "math": math}) - float(m["expect"])) <= .005 * max(1, abs(float(m["expect"])))
        except Exception: ok = False
        if not ok: e.append(f"math is wrong: {m}")
    for c in b["chapters"]:
        if not 2 <= c["turn"] < c["close"] < len(c["lines"]): e.append(f"{c['id']}: need 2 <= turn < close < number of lines")
        if not os.path.exists(os.path.join(PIPE, "films", c["film"] + ".py")): print(f"note: {c['id']}: pipeline/films/{c['film']}.py is not written yet")
    if e: sys.exit("CHECK FAILED:\n- " + "\n- ".join(e))
    print("check OK")


def voice(b):
    tot = 0
    for c in b["chapters"]:
        d = cdir(b["id"], c["id"]); os.makedirs(os.path.join(d, "tmp"), exist_ok=True)
        lines = [{"say": l["say"], "cap": l.get("cap", l["say"]), "gap": l.get("gap", .6)} for l in c["lines"]]; v = [b.get("voice", "af_heart"), b.get("speed", .96)]
        topic = dict(id=f"{b['id']}_{c['id']}", format="story", film=c["film"], turn=c["turn"], close=c["close"]); key = [lines, v, topic]; kp = os.path.join(d, "key.json")
        if not (os.path.exists(kp) and json.load(open(kp)) == key and os.path.exists(os.path.join(d, "audio.wav"))):
            json.dump(lines, open(os.path.join(d, "lines.json"), "w")); json.dump(topic, open(os.path.join(d, "topic.json"), "w"))
            run([sys.executable, os.path.join(PIPE, "voice.py"), v[0], str(v[1])], d); run([sys.executable, os.path.join(PIPE, "music_gen.py")], d); json.dump(key, open(kp, "w"))
        tm = json.load(open(os.path.join(d, "timing.json"))); s = tm["duration"] + .6; tot += s
        open(os.path.join(d, "words.txt"), "w").write("\n".join(f"{w['line']:3d} {w['t']:7.2f} {w['w']}" for w in tm["words"]))
        print(f"{c['id']:24s} {s:6.1f} s")
    print(f"{'TOTAL':24s} {tot:6.1f} s = {int(tot // 60)} min {int(tot % 60)} s")


def pose(b, c):
    code = ("import sys,math,importlib; sys.path[:0]=['.',%r]; f=importlib.import_module('films.'+%r); from timing import DUR\n"
            "n={len(f.frame(i/f.STEP)) for i in range(int(DUR*f.STEP)+1) if all(math.isfinite(x) for x in f.frame(i/f.STEP)) or sys.exit(f'bad number at {i/f.STEP:.2f} s')}\n"
            "assert len(n)==1, n; assert f.CUTS==sorted(f.CUTS), 'shots out of order'; f.cover(); f.ambience(48000)\n"
            "g=[b-a for a,b in zip([0]+f.CUTS, f.CUTS+[DUR])]; print('poses OK,', len(g), 'shots, longest', round(max(g),1), 's'); print({k:round(v,2) for k,v in f.T.items()})") % (PIPE, c["film"])
    print(run([sys.executable, "-c", code], cdir(b["id"], c["id"])).strip())


def strip(b, c, ts):
    from PIL import Image, ImageDraw
    d = cdir(b["id"], c["id"]); run([sys.executable, os.path.join(PIPE, "film3d.py"), "still", *ts], d, dict(ENV, SCALE="0.3333", SPP="2"))
    S = Image.new("RGB", (640 * 3, 380 * -(-len(ts) // 3)), "white"); dr = ImageDraw.Draw(S)
    for i, t in enumerate(ts):
        p = os.path.join(d, "tmp", f"still_{t}.png"); x, y = 640 * (i % 3), 380 * (i // 3); S.paste(Image.open(p).resize((640, 360)), (x, y + 20)); dr.text((x + 6, y + 4), t + " s", fill="black"); os.remove(p)
    S.save(os.path.join(d, "strip.png")); print(os.path.join(d, "strip.png"))


def render(b, only=None):
    for c in b["chapters"]:
        if only and c["id"] != only: continue
        d = cdir(b["id"], c["id"]); out = os.path.join(d, "chapter.mp4"); new = max(os.path.getmtime(p) for p in (os.path.join(PIPE, "films", c["film"] + ".py"), os.path.join(d, "audio.wav")))
        if os.path.exists(out) and os.path.getmtime(out) > new: print(c["id"], "is already rendered"); continue
        print("rendering", c["id"], flush=True); part = os.path.join(d, "part.mp4"); run([sys.executable, os.path.join(PIPE, "film3d.py"), "part.mp4"], d, quiet=False); os.replace(part, out)


def thumbnail(b, src, dst):
    """YouTube thumbnail, 1280x720: the first chapter's cover() picture plus 1 to 3 short clay words."""
    import importlib; d = os.path.dirname(os.path.dirname(src)); os.chdir(d); os.environ["WIDE"] = "1"; sys.path[:0] = [".", PIPE]
    argv, sys.argv = sys.argv, ["x"]; F = importlib.import_module("film3d"); sys.argv = argv; import numpy as np; from PIL import Image
    im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32); th = b["thumbnail"]; cols = [(250, 240, 216), (236, 62, 44), (250, 240, 216)]; y = 540 - 125 * (len(th["rows"]) - 1)
    for r, row in enumerate(th["rows"]):
        ls = [None if ch == " " else F._letter(ch, cols[r], 230, 7 + 9 * r + i) for i, ch in enumerate(row)]; ad = [70 if l is None else l[0].shape[1] - 76 for l in ls]; k = min(1., 860 / sum(ad)); x = th.get("x", 520) - k * sum(ad) / 2
        for l, w in zip(ls, ad):
            if l is not None:
                h, q = (int(v * k) for v in l[1].shape); c, a = F.cv2.resize(l[0].astype(np.float32), (q, h)), F.cv2.resize(l[1].astype(np.float32), (q, h))[..., None]; X, Y = int(x + k * w / 2 - q / 2), int(y + 250 * r - h / 2)
                x0, y0, x1, y1 = max(0, X), max(0, Y), min(1920, X + q), min(1080, Y + h); cut = (slice(y0 - Y, y1 - Y), slice(x0 - X, x1 - X)); sh = F.cv2.GaussianBlur(np.roll(a[..., 0], 14, 0), (0, 0), 10)[..., None] * .7
                im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - sh[cut]) * (1 - a[cut]) + c[cut] * a[cut]
            x += k * w
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((1280, 720), Image.LANCZOS).save(dst)


def join(b):
    vid = b["id"]; out = os.path.join(ROOT, "long", vid); os.makedirs(out, exist_ok=True); parts = [os.path.join(cdir(vid, c["id"]), "chapter.mp4") for c in b["chapters"]]
    miss = [p for p in parts if not os.path.exists(p)]
    if miss: sys.exit("not rendered yet: " + ", ".join(miss))
    t = 0; stamps = []
    for c, p in zip(b["chapters"], parts):
        stamps.append(f"{int(t // 60)}:{int(t % 60):02d} {c['title']}"); s = seconds(p); t += s
        if s < 10: print(f"note: YouTube ignores all chapters if one is under 10 s ({c['id']} is {s:.1f} s)")
    lst = os.path.join(ROOT, "work", "long", vid, "list.txt"); open(lst, "w").write("".join("file '%s'\n" % p.replace("'", "'\\''") for p in parts)); mp4 = os.path.join(out, "video.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", mp4], ROOT)
    thumbnail(b, os.path.join(os.path.dirname(parts[0]), "tmp", "cover_raw.png"), os.path.join(out, "thumbnail.png"))
    p = b["post"]; open(os.path.join(out, "youtube.txt"), "w").write(f"TITLE\n{p['youtube_title']}\n\nDESCRIPTION\n{p['youtube_description'].replace('{chapters}', chr(10).join(stamps))}\n\nTAGS\n{', '.join(p.get('youtube_tags', []))}\n")
    run(["ffmpeg", "-y", "-v", "error", "-i", mp4, "-vf", f"fps=1/{max(t / 30, .5):.3f},scale=384:-1,tile=5x6", "-frames:v", "1", os.path.join(out, "sheet.png")], ROOT)
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", mp4, "-vf", "scale=320:-1,blackdetect=d=0.05", "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    size = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", mp4], text=True).strip()
    print("\n".join(stamps)); print(f"{size}, {seconds(mp4):.1f} s (chapters add up to {t:.1f} s), {os.path.getsize(mp4) / 1e6:.0f} MB, black moments: {log.count('black_start')}, " + ", ".join(re.findall(r"(?:mean|max)_volume: [-\d.]+ dB", log))); print("ready:", out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    b = brief(a[1])
    if a[0] == "check": check(b)
    elif a[0] == "voice": voice(b)
    elif a[0] == "pose": pose(b, chapter(b, a[2]))
    elif a[0] == "strip": strip(b, chapter(b, a[2]), a[3:])
    elif a[0] == "render": render(b, a[2] if len(a) > 2 else None)
    elif a[0] == "join": join(b)
    else: sys.exit(__doc__)
