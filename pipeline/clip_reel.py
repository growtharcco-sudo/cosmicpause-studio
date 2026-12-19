"""A short quote Reel on a ready-made video clip (format "clip"): big serif text, calm music, the red seal at the end.

Called by make_reel.py. Spec: {"id", "format": "clip", "reflection": true, "post": {...},
  "clip": {"file": "clips/car.mp4", "crop": "w:h:x:y" (source pixels), "y": 0.42 (text centre), "shade": 0.45,
           "parts": ["line|line|line", "optional second text"], "switch": 4.0}}
clips/ is local only (gitignored). Clips are AI generated: the AI labels stay on when posting.
"""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
W, H, TEXT_W = 1080, 1920, 900


def layout(spec):
    from fonts import font
    c = spec.get("clip") or {}; parts = c.get("parts") or []; probs = []
    if not 1 <= len(parts) <= 2: probs.append("clip.parts: write 1 or 2 texts")
    if not c.get("file") or not c.get("crop"): probs.append("clip.file and clip.crop are needed")
    for p in parts:
        ls = p.split("|")
        if len(ls) > 4: probs.append(f"{p!r}: max 4 rows")
        for l in ls:
            if font("semibold", 66).getlength(l) > TEXT_W: probs.append(f"{l!r} is too wide")
    return probs


def text_png(part, y, shade, out):
    from PIL import Image, ImageDraw, ImageFilter
    from fonts import font
    ls = part.replace("'", "\u2019").split("|"); size = 76
    while max(font("semibold", size).getlength(l) for l in ls) > TEXT_W: size -= 2
    f = font("semibold", size); lh = int(size * 1.5); top = H * y - lh * len(ls) / 2
    txt = Image.new("L", (W, H), 0); d = ImageDraw.Draw(txt)
    for i, l in enumerate(ls): d.text((W / 2, top + lh * (i + 0.5)), l, font=f, fill=255, anchor="mm")
    yy = np.abs(np.arange(H) - H * y) / (lh * len(ls) / 2 + 260); band = np.clip(1 - yy, 0, 1); band = band * band * (3 - 2 * band)
    a = np.repeat((shade * band)[:, None], W, 1)                                                     # a soft dark band behind the words
    g = lambda r: np.asarray(txt.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
    a = 1 - (1 - a) * (1 - np.clip(1.3 * g(14), 0, .75)) * (1 - np.clip(g(4), 0, .6))
    t = np.asarray(txt, np.float32) / 255; alpha = t + a * (1 - t)
    rgb = np.array([255, 248, 236]) * (t / np.maximum(alpha, 1e-4))[..., None]
    Image.fromarray(np.dstack([rgb, alpha * 255]).clip(0, 255).astype(np.uint8), "RGBA").save(out)


def seal_png(out, y=1400):
    import cv2
    from PIL import Image, ImageDraw, ImageFilter
    from fonts import font
    s = 4; m = np.zeros((130 * s, 130 * s), np.uint8); cv2.rectangle(m, (12 * s, 12 * s), (118 * s, 118 * s), 255, -1)
    cv2.ellipse(m, (65 * s, 65 * s), (32 * s, 32 * s), 0, 210, 520, 0, 8 * s, cv2.LINE_AA); cv2.circle(m, (65 * s, 65 * s), 7 * s, 0, -1, cv2.LINE_AA)
    m = cv2.resize(m, (130, 130), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    rng = np.random.default_rng(7); m *= 1 - 0.35 * (cv2.resize(rng.random((26, 26)).astype(np.float32), (130, 130)) > 0.72)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); st = np.zeros((130, 130, 4), np.uint8); st[..., :3] = (196, 58, 42); st[..., 3] = m * 245
    im.paste(Image.fromarray(st, "RGBA"), (W // 2 - 65, y - 65))
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).rounded_rectangle((W // 2 - 210, y - 70, W // 2 + 210, y + 130), 60, fill=165)
    base = Image.new("RGBA", (W, H), (14, 9, 6, 0)); base.putalpha(glow.filter(ImageFilter.GaussianBlur(45))); im = Image.alpha_composite(base, im)   # readable on bright water or sand
    d = ImageDraw.Draw(im); kw = dict(font=font("medium", 34), anchor="mm")
    d.text((W / 2, y + 104), "THE COSMIC PAUSE", fill=(255, 244, 225, 235), stroke_width=3, stroke_fill=(0, 0, 0, 90), **kw); im.save(out)


def music(dur, seed, out):
    from audiolib import Track, pad, melody, bowl, kalimba, note, sm, SR
    from scipy.signal import fftconvolve
    tr = Track(dur, seed=seed); t = tr.t; env = sm(0, .25, t) * (1 - sm(dur - 1.3, dur, t))
    tr.add(bowl(note(-14)), 0.0, 0.8); tr.add(bowl(note(-19)), dur - 2.1, 0.5)
    melody(tr, 0.5, dur - 1.6, [-7, -5, -3, 0, 2, 5, 7], gap=(.65, 1.15), vel=(.35, .25))
    m = tr.out / np.abs(tr.out).max() + 0.45 * pad(tr, [-31, -24, -19, -15, -12], sm(0, 1.2, t))
    n = int(3 * SR); ir = tr.rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / 1.1)[:, None]; ir /= np.sqrt((ir ** 2).sum(0))
    st = np.stack([.6 * m + .7 * fftconvolve(m, ir[:, k])[:tr.n] for k in (0, 1)], 1) * env[:, None]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11",
                    "-ar", "48000", out], input=(st / np.abs(st).max() * .9).astype(np.float32).tobytes(), check=True)


def build(spec, work, out):
    """-> video.mp4 and cover.png in out; returns (seconds, cover time)."""
    c = spec["clip"]; src = os.path.join(ROOT, c["file"]); tmp = os.path.join(work, "tmp")
    if not os.path.exists(src): raise SystemExit(f"missing clip {c['file']}")
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
    dur = round(min(dur, c.get("end", dur)) - 0.04, 2); sw = c.get("switch", dur / 2); ts = dur - 2.0
    P = [os.path.join(tmp, f"t{i}.png") for i in range(len(c["parts"]))]
    for p, o in zip(c["parts"], P): text_png(p, c.get("y", .42), c.get("shade", .45), o)
    seal = os.path.join(tmp, "seal.png"); seal_png(seal); wav = os.path.join(tmp, "music.wav"); music(dur, sum(map(ord, spec["id"])), wav)
    fc = f"[0:v]crop={c['crop']},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.4,setsar=1,fps=30[b];"
    if len(P) == 1: fc += "[1:v]format=rgba[x0];[b][x0]overlay=0:0[v1];"
    else: fc += (f"[1:v]format=rgba,fade=t=out:st={sw - .45}:d=0.45:alpha=1[x0];[2:v]format=rgba,fade=t=in:st={sw}:d=0.5:alpha=1[x1];"
                 "[b][x0]overlay=0:0[v0];[v0][x1]overlay=0:0[v1];")
    k = len(P) + 1; fc += f"[{k}:v]format=rgba,fade=t=in:st={ts}:d=0.3:alpha=1[s];[v1][s]overlay=0:0,format=yuv420p[v]"
    inp = [x for p in P + [seal] for x in ("-loop", "1", "-framerate", "30", "-t", str(dur), "-i", p)]; mp4 = os.path.join(out, "video.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, *inp, "-i", wav, "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a", "-t", str(dur),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", mp4], check=True)
    ct = dur - 0.4; subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(ct), "-i", mp4, "-frames:v", "1", os.path.join(out, "cover.png")], check=True)
    return dur, ct
