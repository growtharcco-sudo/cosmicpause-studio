"""3D story films: GPU frames (gpu3d + a .metal world) + captions, golden enso, red seal. Same commands as the ink templates:
film3d.py out.mp4 | still t1 t2 ...   (run in work/<id>; topic.json has "film": "frog"). macOS only."""
import importlib, json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from timing import LINES, WORDS, DUR, T_END, END_TEXT
from fonts import font
from gpu3d import Renderer
WIDE = os.environ.get("WIDE") == "1"                                                     # 16:9 long videos (tools/wide.py); Reels stay 1080x1920
W, H, FPS = (1920, 1080, 30) if WIDE else (1080, 1920, 30)
CAP_W, CAP_N, CAP_Y = (1500, 26, 750) if WIDE else (900, 17, 1255)                       # caption width, letters at a time, top of the caption strip
TOPIC = json.load(open("topic.json")); film = importlib.import_module("films." + TOPIC["film"]); END_TEXT = getattr(film, "END_TEXT", END_TEXT)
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

FAT = "/System/Library/Fonts/Supplemental/SuperClarendon.ttc"; ROUND = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
def _fat(sz):
    for i in range(12):
        try: f = ImageFont.truetype(FAT, sz, index=i)
        except OSError: break
        if f.getname()[1] == "Black": return f
    return font("bold", sz)
def _chunks():
    """2 to 4 words at a time, never across a sentence end."""
    out = []
    for i, tk in enumerate(toks):
        cur = []
        for tok, tt in tk:
            if cur and (len(" ".join(c for c, _ in cur) + " " + tok) > CAP_N or cur[-1][0].rstrip('"')[-1] in ".?!,:"): out.append([cur, i]); cur = []
            cur.append((tok, tt))
        out.append([cur, i])
    r = []
    for k, (c, i) in enumerate(out):
        nx = out[k + 1][0][0][1] if k + 1 < len(out) else 1e9; r.append((" ".join(w for w, _ in c), c[0][1] - .04, min(nx - .04, LINES[i]["end"] + .45, min([q for q in getattr(film, "CUTS", []) if q > c[0][1] + .3 and q > LINES[i]["end"] - .3] or [1e9]))))
    return r
def pop_captions(img, t):
    """fat yellow words with a clay-soft shadow, changing with the voice."""
    global _CH, _PF
    if "_CH" not in globals(): _CH, _PF = _chunks(), _fat(88)
    txt = next((c for c in _CH if c[1] <= t < c[2]), None); f, al = _PF, 1.
    if txt is None:
        if t < T_END + .9 or (WIDE and film.SEAL_T > 900): return img                        # only the last chapter says goodbye
        txt, f, al = (END_TEXT, t, 0), _fat(44), float(sm(T_END + .9, T_END + 1.4, t))
    ws = txt[0].split(); d0 = ImageDraw.Draw(Image.new("L", (4, 4))); rows = [txt[0]]
    if d0.textlength(txt[0], font=f) > CAP_W: k = min(range(1, len(ws)), key=lambda q: abs(len(" ".join(ws[:q])) - len(" ".join(ws[q:])))); rows = [" ".join(ws[:k]), " ".join(ws[k:])]
    m = Image.new("L", (W, 330), 0); d = ImageDraw.Draw(m); lh = 90 if f is _PF else 50
    for i, r_ in enumerate(rows): d.text((W / 2, 165 + (i - (len(rows) - 1) / 2) * lh), r_, font=f, fill=255, anchor="mm")
    a = np.asarray(m, np.float32) / 255 * al; k = 1 + .10 * max(0, 1 - (t - txt[1]) / .09) if f is _PF else 1
    if k > 1.001: a = cv2.warpAffine(a, np.float32([[k, 0, W / 2 * (1 - k)], [0, k, 165 * (1 - k)]]), (W, 330))
    y0 = CAP_Y; sh = np.clip(.85 * cv2.GaussianBlur(np.roll(a, 7, 0), (0, 0), 4) + .55 * cv2.GaussianBlur(np.roll(a, 9, 0), (0, 0), 16), 0, .85)[..., None]
    g = cv2.GaussianBlur(a, (0, 0), 3.2); hi = np.clip((g - np.roll(g, 5, 0)) * 1.1, -.35, .3)[..., None]; col = np.array([255, 214, 22], np.float32) * (1 + hi)
    if f is not _PF: col = np.array([255, 246, 224], np.float32)
    img = img.copy(); reg = img[y0:y0 + 330].astype(np.float32) * (1 - sh); img[y0:y0 + 330] = np.clip(reg * (1 - a[..., None]) + col * a[..., None], 0, 255).astype(np.uint8); return img

def _letter(ch, col, sz, seed):
    """one hand-rolled clay letter: puffy height from a distance transform, lit from the top left."""
    f = ImageFont.truetype(ROUND, sz); w = int(f.getlength(ch)) + 90; h_ = sz + 110; m = Image.new("L", (w, h_), 0); ImageDraw.Draw(m).text((w / 2, h_ / 2), ch, font=f, fill=255, anchor="mm", stroke_width=9, stroke_fill=255)
    if ch == "S":                                                                          # the font's S closes up when puffed and reads as 8: draw an open one
        bx = m.getbbox(); m = Image.new("L", (w, h_), 0); d_ = ImageDraw.Draw(m); r = sz * .097; x0, y0, x1, y1 = bx[0] + r - sz * .04, bx[1] + r - sz * .06, bx[2] - r + sz * .04, bx[3] - r + sz * .06; cx, rx, ry = (x0 + x1) / 2, (x1 - x0) / 2, (y1 - y0) / 4
        P = [(cx + rx * math.cos(q), y0 + ry - ry * math.sin(q)) for q in np.linspace(math.radians(38), math.radians(270), 60)] + [(cx + rx * math.cos(q), y1 - ry - ry * math.sin(q)) for q in np.linspace(math.radians(90), math.radians(-142), 60)]
        for x_, y_ in P: d_.ellipse((x_ - r, y_ - r, x_ + r, y_ + r), fill=255)
    rg = np.random.default_rng(seed); lo = lambda s, n: cv2.resize(rg.standard_normal((n, n)).astype(np.float32), (w, h_), interpolation=cv2.INTER_CUBIC) * s
    yy, xx = np.mgrid[0:h_, 0:w].astype(np.float32); a = cv2.remap(np.asarray(m, np.float32) / 255, xx + lo(4, 5), yy + lo(4, 5), cv2.INTER_LINEAR); a = np.clip(cv2.GaussianBlur(a, (0, 0), 3) * 3 - 1, 0, 1)
    d = cv2.distanceTransform((a > .5).astype(np.uint8), cv2.DIST_L2, 5); R = 27.; q = np.clip(d / R, 0, 1); z = R * np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)) + lo(1.6, 14) + lo(.55, 44); z = cv2.GaussianBlur(z.astype(np.float32), (0, 0), 2.0)
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, scale=.125), cv2.Sobel(z, cv2.CV_32F, 0, 1, scale=.125); nz = 1 / np.sqrt(gx * gx + gy * gy + 1); nx, ny = -gx * nz, -gy * nz
    dif = np.clip(nx * -.42 + ny * -.60 + nz * .68, 0, 1); sp = np.clip(nx * -.24 + ny * -.36 + nz * .90, 0, 1) ** 38; c = np.array(col, np.float32) * (.34 + .86 * dif)[..., None] + 90 * sp[..., None]
    return np.clip(c, 0, 255), a
def title(img, t):
    TT = getattr(film, "TITLE", None)
    if not TT or not TT["t0"] <= t < TT["t1"]: return img
    global _LT
    if "_LT" not in globals():
        _LT = []; n = 0
        for r_, (txt, col) in enumerate(TT["rows"]):
            sz = 190 if r_ == 0 else 166; ls = [(None, None) if c == " " else _letter(c, col, sz, 40 + n + i) for i, c in enumerate(txt)]; ad = [58 if l[0] is None else l[0].shape[1] - 76 for l in ls]; x = W / 2 - sum(ad) / 2
            for l, w in zip(ls, ad):
                if l[0] is not None: _LT.append((l[0], l[1], x + w / 2, TT["y"] + 200 * r_ + 90, n))
                x += w; n += 1
    st = round(t * film.STEP); img = img.astype(np.float32)
    for c, a, x, y, i in _LT:
        out_ = max(0., (t - (TT["t1"] - .35) - i * .012) / .2); y -= 900 * out_ ** 2; k = 1 + .025 * math.sin(i * 9.1 + st * 2.1); an = 3.2 * math.sin(i * 5.3 + (st // 2) * 1.9); x += 2.0 * math.sin(st * 3.7 + i); h_, w = a.shape; M = cv2.getRotationMatrix2D((w / 2, h_ / 2), an, k); M[:, 2] += (x - w / 2 - int(x - w / 2), 0)
        c2, a2 = cv2.warpAffine(c.astype(np.float32), M, (w, h_), borderMode=cv2.BORDER_REPLICATE), cv2.warpAffine(a, M, (w, h_)); s_ = np.clip(.75 * cv2.GaussianBlur(np.roll(np.roll(a2, 12, 0), 7, 1), (0, 0), 7), 0, .7)
        X, Y = int(x - w / 2), int(y - h_ / 2); x0, x1, y0, y1 = max(0, X), min(W, X + w), max(0, Y), min(H, Y + h_)
        if x1 <= x0 or y1 <= y0: continue
        sl = (slice(y0 - Y, y1 - Y), slice(x0 - X, x1 - X)); reg = img[y0:y1, x0:x1] * (1 - s_[sl][..., None]); img[y0:y1, x0:x1] = reg * (1 - a2[sl][..., None]) + c2[sl] * a2[sl][..., None]
    return np.clip(img, 0, 255).astype(np.uint8)

def captions(img, t):
    if getattr(film, "CAPTIONS", "") == "pop": return pop_captions(title(img, t), t)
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
        if getattr(film, "CAPTIONS", "") == "pop": cv2.rectangle(img, (cx - sz * 45 // 100, cy - sz * 45 // 100), (cx + sz * 45 // 100, cy + sz * 45 // 100), (255, 243, 222), -1, cv2.LINE_AA)      # cream edge, so it reads on a red sofa
        img[y:y + sz, x:x + sz] = (img[y:y + sz, x:x + sz] * (1 - al[..., None]) + (np.array([196, 48, 34]) * m[..., None] + np.array([255, 243, 222]) * (1 - m[..., None])) * al[..., None]).astype(np.uint8)
    return img

def overlay(img, t): return captions(finishing(img, t), t)

if __name__ == "__main__":
    spp = int(os.environ.get("SPP", getattr(film, "SPP", 4))); sc = float(os.environ.get("SCALE", "1")); rw, rh = int(W * sc) // 2 * 2, int(H * sc) // 2 * 2
    R = Renderer(open(os.path.join(HERE, film.SHADER)).read(), rw, rh)
    def big(im): return im if rw == W else cv2.addWeighted(u := cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC), 1.25, cv2.GaussianBlur(u, (0, 0), 1.6), -.25, 0)
    def one(t): return overlay(big(R.frame(film.frame(t), spp)), t)
    if sys.argv[1] == "still":
        for s in sys.argv[2:]: Image.fromarray(one(float(s))).save(f"tmp/still_{s}.png")
        sys.exit()
    cv_ = big(R.frame(film.cover() if hasattr(film, "cover") else film.frame(film.COVER_T), 12))
    if getattr(film, "TITLE", None) and not WIDE: cv_ = title(cv_, film.TITLE["t0"])
    Image.fromarray(cv_).save("tmp/cover_raw.png")     # clean picture for the cover, no captions
    aud = "audio.wav"
    if hasattr(film, "ambience"):                          # quiet natural sound under the score
        raw = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", aud, "-f", "f32le", "-ac", "2", "-ar", "48000", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
        am = film.ambience(48000)[:len(raw)]; mix = raw.copy(); mix[:len(am)] += am.astype(np.float32); aud = "tmp/mix.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ac", "2", "-ar", "48000", "-i", "-", "-af", "alimiter=limit=0.89:level=disabled", aud], input=mix.tobytes(), check=True)
    import queue, threading, time
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", aud, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "7M", "-bufsize", "14M", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", sys.argv[1]], stdin=subprocess.PIPE)
    Q = queue.Queue(4); n = int(DUR * FPS); t0 = time.time(); STEP = getattr(film, "STEP", FPS); last = -1; pic = None                       # GPU draws while the CPU adds text and encodes
    def cpu():
        while (it := Q.get()) is not None: ff.stdin.write(overlay(big(it[0]), it[1]).tobytes())
    th = threading.Thread(target=cpu); th.start()
    for f in range(n):
        k = int(f * STEP / FPS + 1e-6)                                              # clay films hold each pose for a few frames
        if k != last: pic, last = R.frame(film.frame(k / STEP), spp), k
        Q.put((pic, f / FPS))
        if f % 100 == 0: print(f"{f}/{n} {time.time() - t0:.0f}s", flush=True)
    Q.put(None); th.join(); ff.stdin.close(); ff.wait(); print("done")
