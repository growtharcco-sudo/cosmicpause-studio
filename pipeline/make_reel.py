"""spec -> rules check -> voice -> music -> video -> cover -> queue/<id>/

Usage:
  python pipeline/make_reel.py specs/<id>.json            # full build into queue/<id>/ (video.mp4, cover.png, post.json)
  python pipeline/make_reel.py specs/<id>.json --sheet    # ONE check image: 7 key frames + the cover -> queue/<id>/sheet.png
  python pipeline/make_reel.py specs/<id>.json --check    # rules only, no voice, no video
Add --allow-old-sources only for re-rendering a reel that was already checked on an earlier day.
"""
import datetime as dt, json, math, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
BRAND_TAG = "#thecosmicpause"
VOICES = {"pause": ("af_heart", 0.86), "cosmic": ("am_michael", 0.86), "story": ("af_heart", 0.92)}     # Kokoro voice, speed
LENGTH = {"pause": (24, 42), "cosmic": (26, 48), "story": (35, 70)}
SLOT_FORMAT = {"morning": "pause", "midday": "story", "evening": "cosmic"}
W, H = 1080, 1920


def check_spec(spec, allow_old_sources=False):
    """Hard channel rules. Fails loudly instead of posting something wrong."""
    errs = []
    post = spec.get("post", {})
    for k in ("post_at", "slot", "instagram_caption", "youtube_title", "youtube_description"):
        if not post.get(k): errs.append(f"post.{k} is missing")
    if post.get("slot") not in SLOT_FORMAT: errs.append(f"post.slot must be one of {list(SLOT_FORMAT)}")
    elif spec.get("format") not in ("story", "clip") and SLOT_FORMAT[post["slot"]] != spec.get("format"): errs.append(f"slot {post['slot']} is for {SLOT_FORMAT[post['slot']]} reels")
    try:
        when = dt.datetime.fromisoformat(post.get("post_at", ""))
        if when.tzinfo is None: errs.append("post.post_at needs a timezone, like 2026-12-04T20:00:00+05:30")
    except ValueError:
        errs.append("post.post_at is not an ISO time")
    every = json.dumps(spec, ensure_ascii=False)
    if "—" in every: errs.append("em dash found (channel rule: no em dashes)")
    if "–" in every: errs.append("en dash found (use a comma, colon, 'to' or a hyphen)")
    ig = post.get("instagram_caption", "")
    paras = [p.strip() for p in ig.strip().split("\n\n") if p.strip()]
    tags = re.findall(r"#\w+", ig)
    if len(tags) != 5: errs.append(f"Instagram caption needs exactly 5 hashtags, has {len(tags)}")
    if BRAND_TAG not in [t.lower() for t in tags]: errs.append(f"Instagram caption must include {BRAND_TAG}")
    if paras and not all(w.startswith("#") for w in paras[-1].split()): errs.append("Instagram caption must end with the hashtag line")
    if len(paras) < 2 or not paras[-2].rstrip().endswith("?"): errs.append("Instagram caption: the line just before the hashtags must be a real question")
    if len(ig) > 2200: errs.append("Instagram caption over 2,200 characters")
    title = post.get("youtube_title", ""); yt = post.get("youtube_description", "")
    if len(title) > 70: errs.append("YouTube title over 70 characters")
    if "#" in title: errs.append("no hashtags in the YouTube title")
    if "Sources:" not in yt: errs.append("YouTube description needs a 'Sources:' list")
    yt_tags = re.findall(r"#\w+", yt)
    if len(yt_tags) != 3 or "#Shorts" not in yt_tags: errs.append("YouTube description must have exactly 3 hashtags including #Shorts")
    src = spec.get("sources", [])
    if not src and not spec.get("reflection"): errs.append("spec.sources is empty: every fact needs a source")
    if spec.get("reflection") and not src and "no factual claims" not in yt: errs.append("a reflection without sources must say 'no factual claims' under Sources:")
    today = dt.datetime.now(IST).date().isoformat()
    for i, s in enumerate(src):
        if not s.get("url", "").startswith("http"): errs.append(f"sources[{i}] has no url")
        if not allow_old_sources and s.get("fetched") != today: errs.append(f"sources[{i}] must be fetched today ({today}), has {s.get('fetched')}")
    for i, m in enumerate(spec.get("math", [])):
        try:
            v = eval(m["expr"], {"__builtins__": {}}, {"round": round, "abs": abs, "min": min, "max": max, "int": int,
                                                       "float": float, "sum": sum, "math": math})
            if abs(v - float(m["expect"])) > float(m.get("tol", 0.005)) * max(1, abs(float(m["expect"]))):
                errs.append(f"math[{i}] {m['expr']} = {v}, but the script says {m['expect']}")
        except Exception as e:
            errs.append(f"math[{i}] could not run: {e}")
    spoken = " ".join(l.get("cap", l.get("say", "")) for l in spec.get("lines", []))
    if re.search(r"\d", spoken + " " + ig + " " + yt.split("Sources:")[0]) and not spec.get("math"):
        errs.append("there are numbers in the script or captions but spec.math is empty: put every number in math")
    for bad in ("guaranteed", "cure", "cures", "heals cancer", "100% sure", "scientifically proven to"):
        if re.search(r"\b" + re.escape(bad) + r"\b", every.lower()): errs.append(f"forbidden phrase: {bad!r}")
    if errs: raise SystemExit("SPEC CHECK FAILED:\n- " + "\n- ".join(errs))


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode: raise SystemExit(f"{os.path.basename(cmd[1])} failed:\n{r.stderr[-2500:]}")
    return r.stdout


def cover(frame, spec, out):
    """The cover = a calm frame of the closing image, the caption band softened, the title on top."""
    from PIL import Image, ImageDraw
    import numpy as np, cv2
    from fonts import font
    if spec.get("cover", {}).get("baked"): Image.fromarray(frame).save(out); return          # clay title is already in the picture
    if spec.get("film"):                                  # 3D film: big white title on the picture
        from PIL import ImageFilter
        im = Image.fromarray(frame); sh = Image.new("L", (W, H), 0); kw = dict(font=font("semibold", 104), anchor="mm", align="center", spacing=22)
        ImageDraw.Draw(sh).multiline_text((540, 1420), spec["cover"]["title"], fill=255, **kw); ImageDraw.Draw(sh).text((540, 1610), "THE COSMIC PAUSE", font=font("medium", 36), fill=255, anchor="mm")
        a = np.clip(1.5 * np.asarray(sh.filter(ImageFilter.GaussianBlur(34)), np.float32) / 255, 0, .6); a = 1 - (1 - a) * (1 - np.clip(1.3 * np.asarray(sh.filter(ImageFilter.GaussianBlur(8)), np.float32) / 255, 0, .55))
        im = Image.fromarray((np.asarray(im, np.float32) * (1 - a[..., None])).astype(np.uint8)); d = ImageDraw.Draw(im)
        d.multiline_text((540, 1420), spec["cover"]["title"], fill=(255, 250, 238), **kw); d.text((540, 1610), "THE COSMIC PAUSE", font=font("medium", 36), fill=(255, 206, 105), anchor="mm"); im.save(out); return
    fr = frame.astype(np.float32) / 255
    bg = np.median(fr[1180:1260].reshape(-1, 3), 0); yy = np.arange(H)[:, None, None]
    m = np.clip((yy - 1180) / 180, 0, 1) * (1 - np.clip((yy - 1660) / 160, 0, 1)); m = m * m * (3 - 2 * m)
    cosmic = spec["format"] == "cosmic"
    fill = 0.45 * cv2.GaussianBlur(fr, (0, 0), 50) + 0.55 * bg * (0.75 if cosmic else 1.0)
    fr = fr * (1 - m) + fill * m
    im = Image.fromarray((np.clip(fr, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    col = (250, 240, 220) if cosmic else (42, 34, 29); acc = (230, 196, 130) if cosmic else (165, 45, 32)
    d.multiline_text((540, 1420), spec["cover"]["title"], font=font("semibold", 84), fill=col, anchor="mm", align="center", spacing=18)
    d.text((540, 1585), "THE COSMIC PAUSE", font=font("regular", 32), fill=acc, anchor="mm")
    im.save(out)


def frame_at(video, t):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", video, "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3)


def finish(path, spec, out, work, total, cover_t):
    shutil.copy(path, os.path.join(out, "spec.json"))
    post = dict(spec["post"]); post["id"] = spec["id"]; post["duration"] = round(total, 1); post["cover_time"] = round(cover_t, 2)
    json.dump(post, open(os.path.join(out, "post.json"), "w"), indent=1, ensure_ascii=False)
    shutil.rmtree(work, ignore_errors=True)
    print(f"ready: {os.path.join(out, 'video.mp4')} ({total:.1f}s), post_at {post['post_at']}")


def main():
    os.environ.setdefault("SCALE", "0.6667")                 # 3D films: drawn at 720x1280, 4 samples, then enlarged (12 min on an M1)
    path = sys.argv[1]
    spec = json.load(open(path))
    check_spec(spec, allow_old_sources="--allow-old-sources" in sys.argv)
    if spec["format"] == "clip": from clip_reel import layout as layout_check
    else: from kit import layout_check
    probs = layout_check(spec)
    if probs: raise SystemExit("LAYOUT PROBLEMS (fix the brief, run kit.py again):\n  " + "\n  ".join(probs))
    if "--check" in sys.argv: print("spec OK"); return
    vid, fmt = spec["id"], spec["format"]
    work = os.path.join(ROOT, "work", vid); out = os.path.join(ROOT, "queue", vid)
    os.makedirs(os.path.join(work, "tmp"), exist_ok=True); os.makedirs(out, exist_ok=True)
    json.dump(spec, open(os.path.join(work, "topic.json"), "w"), indent=1, ensure_ascii=False)
    if fmt == "clip":                                        # a ready-made clip with text, music and the seal (no voice)
        import clip_reel
        total, cover_t = clip_reel.build(spec, work, out)
        return finish(path, spec, out, work, total, cover_t)
    voice, speed = spec.get("voice", VOICES[fmt][0]), spec.get("speed", VOICES[fmt][1])
    lines = [{"say": l["say"], "cap": l.get("cap", l["say"]), "gap": l.get("gap", 0.6)} for l in spec["lines"]]
    old = json.load(open(os.path.join(work, "lines.json"))) if os.path.exists(os.path.join(work, "lines.json")) else None
    tm_p = os.path.join(work, "timing.json")
    same_voice = os.path.exists(tm_p) and json.load(open(tm_p)).get("voice") == voice and json.load(open(tm_p)).get("speed") == speed
    if old != lines or not same_voice or not os.path.exists(os.path.join(work, "tmp", "voice.f32")):
        json.dump(lines, open(os.path.join(work, "lines.json"), "w"), indent=1, ensure_ascii=False)
        print(run([sys.executable, os.path.join(HERE, "voice.py"), voice, str(speed)], work).strip())
    tm = json.load(open(tm_p)); total = tm["duration"] + 0.6
    lo, hi = LENGTH[fmt]
    if not lo <= total <= hi: raise SystemExit(f"LENGTH CHECK FAILED: {total:.1f}s, a {fmt} reel must be {lo} to {hi} s: change the script")
    L = [l["start"] for l in tm["lines"]]; B1, B2, B3 = L[2], L[spec["turn"]], L[spec["close"]]
    if B2 - B1 < 3.5 or B3 - B2 < 4.0:
        raise SystemExit(f"PACING CHECK FAILED: need 3.5 s or more from line 2 to the turn ({B2 - B1:.1f}s) and 4 s or more from the turn to the close ({B3 - B2:.1f}s): move turn/close or add a line")
    tpl = os.path.join(HERE, {"pause": "ink_template.py", "cosmic": "cosmic_template.py", "story": "film3d.py" if spec.get("film") else "story_template.py"}[fmt])
    end = tm["lines"][-1]["end"]
    cover_t = min(B3 + 2.6, total - 0.5)
    if "--sheet" in sys.argv:
        ts = [0.0, B1 + 1.2, B2 - 0.3, B2 + 2.0, B3 + 0.8, cover_t, min(end + 1.6, total - 0.2)]
        ts = [f"{t:.2f}" for t in ts]
        run([sys.executable, tpl, "still", *ts], work)
        from PIL import Image, ImageDraw
        import numpy as np
        from fonts import font
        cov = os.path.join(work, "tmp", "cover.png")
        cover(np.asarray(Image.open(os.path.join(work, "tmp", f"still_{ts[5]}.png")).convert("RGB")), spec, cov)
        files = [os.path.join(work, "tmp", f"still_{t}.png") for t in ts] + [cov]
        labels = ["frame 0", "develop", "before turn", "turn", "close", "cover frame", "end card", "COVER"]
        sheet = Image.new("RGB", (360 * 4, 660 * 2), "white"); d = ImageDraw.Draw(sheet)
        for i, f in enumerate(files):
            x, y = (i % 4) * 360, (i // 4) * 660
            sheet.paste(Image.open(f).convert("RGB").resize((360, 640)), (x, y + 20))
            d.text((x + 6, y + 2), f"{labels[i]}" + (f"  {ts[i]}s" if i < len(ts) else ""), font=font("regular", 15), fill=(0, 0, 0))
        sheet.save(os.path.join(out, "sheet.png"))
        for f in files: os.remove(f)                     # only the one sheet is kept and read
        print(f"check sheet: {os.path.join(out, 'sheet.png')} ({total:.1f}s, combo {spec.get('combo')})"); return
    run([sys.executable, os.path.join(HERE, "music_gen.py")], work)
    mp4 = os.path.join(out, "video.mp4")
    run([sys.executable, tpl, mp4], work)
    raw = os.path.join(work, "tmp", "cover_raw.png")
    if os.path.exists(raw):
        import numpy as np; from PIL import Image
        fr = np.asarray(Image.open(raw).convert("RGB"))
    else: fr = frame_at(mp4, cover_t)
    cover(fr, spec, os.path.join(out, "cover.png"))
    finish(path, spec, out, work, total, cover_t)


if __name__ == "__main__":
    main()
