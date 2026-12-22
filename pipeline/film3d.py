"""3D story films: GPU frames (gpu3d + a .metal world) + captions, golden enso, red seal. Same commands as the ink templates:
film3d.py out.mp4 | still t1 t2 ...   (run in work/<id>; topic.json has "film": "frog"). macOS only."""
import importlib, json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from timing import LINES, WORDS, DUR, T_END, END_TEXT
from fonts import font
from gpu3d import Renderer
W, H, FPS = 1080, 1920, 30
TOPIC = json.load(open("topic.json")); film = importlib.import_module("films." + TOPIC["film"])
F_CAP, F_END = font("semibold", 74), font("medium", 40)
def sm(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

_rng = np.random.default_rng(7); _s = 4; _m = np.zeros((520, 520), np.uint8); cv2.rectangle(_m, (48, 48), (472, 472), 255, -1)
cv2.ellipse(_m, (260, 260), (128, 128), 0, 210, 520, 0, 32, cv2.LINE_AA); cv2.circle(_m, (260, 260), 28, 0, -1, cv2.LINE_AA)
SEAL = cv2.resize(_m, (130, 130), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * (1 - .35 * (cv2.resize(_rng.random((26, 26)).astype(np.float32), (130, 130)) > .72))
toks = []
for i, ln in enumerate(LINES):
    tk = ln["text"].split(); ws = [w for w in WORDS if w["line"] == i]
    toks.append(list(zip(tk, [w["t"] for w in ws] if len(ws) == len(tk) else np.linspace(ln["start"], ln["end"] - .3, len(tk)))))

def rows_of(i, d):
    rows, row, w = [], [], 0; sp = d.textlength(" ", font=F_CAP)
    for tok, tt in toks[i]:
        tw = d.textlength(tok, font=F_CAP)
        if row and w + sp + tw > 880: rows.append((row, w)); row, w = [], 0
        w += (sp if row else 0) + tw; row.append((tok, tt, tw))
    return rows + [(row, w)]

def captions(img, t):
    """white serif words that light up in gold as they are spoken, over a soft shadow."""
    y0 = 1290; lay = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); sh = Image.new("L", (W, 420), 0); d = ImageDraw.Draw(lay); ds = ImageDraw.Draw(sh); on = 0.0
    for i, ln in enumerate(LINES):
        nx = LINES[i + 1]["start"] if i + 1 < len(LINES) else DUR; to = min(ln["end"] + .7, nx - .35)
        if not ln["start"] - .1 <= t <= to + .3: continue
        fade = 1 - sm(to, to + .3, t); rows = rows_of(i, d); y = 210 - len(rows) * 46; flat = [w for r, _ in rows for w in r]; n = 0; sp = d.textlength(" ", font=F_CAP)
        for row, rw in rows:
            x = (W - rw) / 2
            for tok, tt, tw in row:
                a = float(sm(tt - .1, tt + .2, t) * fade); nt = flat[n + 1][1] if n + 1 < len(flat) else ln["end"]
                if a > 0:
                    yy = y + (1 - float(sm(tt - .1, tt + .3, t))) * 14; hot = tt - .05 <= t < nt
                    d.text((x, yy), tok, font=F_CAP, fill=((255, 206, 105) if hot else (255, 250, 240)) + (int(255 * a),)); ds.text((x, yy), tok, font=F_CAP, fill=int(255 * a)); on = max(on, a)
                x += tw + sp; n += 1
            y += 92
    if t > T_END + .9:
        a = float(sm(T_END + .9, T_END + 1.7, t)); d.text((W / 2, 215), END_TEXT, font=F_END, fill=(255, 248, 232, int(235 * a)), anchor="mm"); ds.text((W / 2, 215), END_TEXT, font=F_END, fill=int(255 * a), anchor="mm"); on = max(on, a)
    if on <= 0: return img
    s = np.asarray(sh, np.float32) / 255; g = np.clip(1.25 * cv2.GaussianBlur(s, (0, 0), 5), 0, .62); g2 = np.clip(1.5 * cv2.GaussianBlur(s, (0, 0), 30), 0, .42)
    reg = img[y0:y0 + 420].astype(np.float32) * ((1 - g) * (1 - g2))[..., None]; L_ = np.asarray(lay, np.float32); al = L_[..., 3:] / 255
    img[y0:y0 + 420] = np.clip(reg * (1 - al) + L_[..., :3] * al, 0, 255).astype(np.uint8); return img

ENSO = getattr(film, "ENSO", (540, 800, 330))
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32); _r = np.hypot(_xx - ENSO[0], _yy - ENSO[1]); _u = np.mod(np.arctan2(_yy - ENSO[1], _xx - ENSO[0]) - math.radians(215), 2 * np.pi) / math.radians(330)
_n = cv2.resize(_rng.random((1, 900)).astype(np.float32), (4096, 1))[0]; _b = _n[(np.clip((_r - ENSO[2]) * 9 + 2000 + 60 * np.sin(_u * 9), 0, 4095)).astype(int)]
_w = 21 * (1.2 - .75 * sm(.45, 1, _u)); _R = ENSO[2] * (1 + .012 * np.sin(_u * 7) + .014 * _u)
RINGM = sm(1.0, .72, np.abs(_r - _R) / _w) ;_p0 = (ENSO[0] + ENSO[2] * math.cos(math.radians(215)), ENSO[1] + ENSO[2] * math.sin(math.radians(215)))
RINGM = RINGM * (_u <= 1) * sm(.62 * sm(.45, 1, _u) - .22, .62 * sm(.45, 1, _u) + .02, _b)
RINGM = np.maximum(RINGM, sm(26, 23, np.hypot(_xx - _p0[0], _yy - _p0[1]))); _u = np.where(np.hypot(_xx - _p0[0], _yy - _p0[1]) < 27, 0, _u); del _xx, _yy, _r, _R, _w

def finishing(img, t):
    t0 = film.SEAL_T - 2.6; p = float(sm(t0, t0 + 2.2, t))
    if p > 0:
        a = (RINGM * sm(p * 1.02, p * 1.02 - .02, _u)).astype(np.float32); gl = cv2.resize(cv2.GaussianBlur(cv2.resize(a, (W // 4, H // 4)), (0, 0), 9), (W, H)); f = img.astype(np.float32)
        f *= 1 - .38 * np.clip(gl * 1.3, 0, 1)[..., None]; f = f * (1 - .97 * a[..., None]) + np.array([255, 247, 226], np.float32) * .97 * a[..., None]; img = np.clip(f, 0, 255).astype(np.uint8)
    if t > film.SEAL_T:
        e = t - film.SEAL_T; sz = int(130 * (1 + .25 * math.exp(-e * 16))); m = cv2.resize(SEAL, (sz, sz)); al = cv2.resize(cv2.copyMakeBorder(np.ones((106, 106), np.float32), 12, 12, 12, 12, cv2.BORDER_CONSTANT), (sz, sz)) * min(1, e / .08); cx, cy = int(ENSO[0] + .74 * ENSO[2]), int(ENSO[1] + .82 * ENSO[2]); y, x = cy - sz // 2, cx - sz // 2
        img[y:y + sz, x:x + sz] = (img[y:y + sz, x:x + sz] * (1 - al[..., None]) + (np.array([196, 48, 34]) * m[..., None] + np.array([255, 243, 222]) * (1 - m[..., None])) * al[..., None]).astype(np.uint8)
    return img

def overlay(img, t): return captions(finishing(img, t), t)

if __name__ == "__main__":
    spp = int(os.environ.get("SPP", "4")); sc = float(os.environ.get("SCALE", "1")); rw, rh = int(W * sc) // 2 * 2, int(H * sc) // 2 * 2
    R = Renderer(open(os.path.join(HERE, film.SHADER)).read(), rw, rh)
    def big(im): return im if rw == W else cv2.addWeighted(u := cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC), 1.25, cv2.GaussianBlur(u, (0, 0), 1.6), -.25, 0)
    def one(t): return overlay(big(R.frame(film.frame(t), spp)), t)
    if sys.argv[1] == "still":
        for s in sys.argv[2:]: Image.fromarray(one(float(s))).save(f"tmp/still_{s}.png")
        sys.exit()
    Image.fromarray(big(R.frame(film.frame(film.COVER_T), 12))).save("tmp/cover_raw.png")     # clean picture for the cover, no captions
    aud = "audio.wav"
    if hasattr(film, "ambience"):                          # quiet natural sound under the score
        raw = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", aud, "-f", "f32le", "-ac", "2", "-ar", "48000", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
        am = film.ambience(48000)[:len(raw)]; mix = raw.copy(); mix[:len(am)] += am.astype(np.float32); aud = "tmp/mix.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ac", "2", "-ar", "48000", "-i", "-", "-af", "alimiter=limit=0.89:level=disabled", aud], input=mix.tobytes(), check=True)
    import queue, threading, time
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", aud, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "7M", "-bufsize", "14M", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", sys.argv[1]], stdin=subprocess.PIPE)
    Q = queue.Queue(4); n = int(DUR * FPS); t0 = time.time()                       # GPU draws while the CPU adds text and encodes
    def cpu():
        while (it := Q.get()) is not None: ff.stdin.write(overlay(big(it[0]), it[1]).tobytes())
    th = threading.Thread(target=cpu); th.start()
    for f in range(n):
        Q.put((R.frame(film.frame(f / FPS), spp), f / FPS))
        if f % 100 == 0: print(f"{f}/{n} {time.time() - t0:.0f}s", flush=True)
    Q.put(None); th.join(); ff.stdin.close(); ff.wait(); print("done")
