"""Shared Zen ink-on-paper engine."""
import math, sys, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from timing import *
W, H, FPS = 1080, 1920, 30
C = np.array([540.0, 840.0])
rng = np.random.default_rng(3)
def sm(a, b, x):
    x = np.clip((x - a) / (b - a), 0.0, 1.0); return x * x * (3 - 2 * x)
def pulse(t, t0, rise, fall): return sm(t0 - rise, t0, t) * (1 - sm(t0, t0 + fall, t))

INK = np.array([0.15, 0.12, 0.10], np.float32)
RED = np.array([0.70, 0.17, 0.12], np.float32)
GOLD = np.array([0.86, 0.63, 0.27], np.float32)

# ---------- paper ----------
def fbm(seed, h, w, octaves=6, base=3):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1.0
    for o in range(octaves):
        s = base * 2 ** o
        out += amp * cv2.resize(r.random((max(2, s * h // w), s)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); amp *= 0.5
    out -= out.min(); return out / out.max()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
tone = fbm(1, H // 4, W // 4); tone = cv2.resize(tone, (W, H))[..., None]
fine = cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), 0.7)
fine = ((fine - fine.mean()) / fine.std())[..., None]
fibers = cv2.GaussianBlur(rng.random((H // 2, W // 2)).astype(np.float32), (0, 0), sigmaX=6, sigmaY=0.6)
fibers = cv2.resize((fibers - fibers.mean()) / fibers.std(), (W, H))[..., None]
vig = (((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2)[..., None]
PAPER = np.array([0.935, 0.898, 0.838], np.float32) * (0.965 + 0.06 * tone) + 0.010 * fine + 0.008 * fibers
PAPER = PAPER * (1 - 0.30 * np.clip(vig, 0, 1.4) ** 1.5 * np.array([1.0, 1.08, 1.25], np.float32))
INK_TEX = np.clip(0.86 + 0.07 * fine[..., 0] + 0.06 * (tone[..., 0] - 0.5), 0, 1)
GRAIN = [(rng.standard_normal((H, W, 1)) * 0.010).astype(np.float32) for _ in range(5)]
R_FULL = np.hypot(xx - C[0], yy - C[1]); TH_FULL = np.arctan2(yy - C[1], xx - C[0])
del yy, xx, vig, tone

_nz = np.convolve(rng.random(4096 + 64), np.exp(-np.linspace(-2, 2, 17) ** 2), "same")[32:-32]
_nz = (_nz - _nz.min()) / (_nz.max() - _nz.min())
def n1(x): return np.interp(np.mod(x, 4095.0), np.arange(4096), _nz)


def tf(p, s): return C + (np.asarray(p, np.float64) - C) * s
# ---------- ensō (analytic brush) ----------
def enso(A, t, R0, W0, th0, sweep, p, s, seed, alpha=1.0):
    if p <= 0 or alpha <= 0: return
    ext = int((R0 * 1.06 + W0) * s) + 4
    y0, y1 = max(0, int(C[1]) - ext), min(H, int(C[1]) + ext)
    x0, x1 = max(0, int(C[0]) - ext), min(W, int(C[0]) + ext)
    r = R_FULL[y0:y1, x0:x1] / s; th = TH_FULL[y0:y1, x0:x1]
    u = np.mod(th - th0, 2 * np.pi) / sweep
    Ru = R0 * (1 + 0.022 * np.sin(u * 7 + seed) + 0.018 * u)
    wu = W0 * (1.22 - 0.25 * sm(0, 0.10, u)) * (1 - 0.70 * sm(0.55, 1.0, u)) * (1 + 0.13 * np.sin(u * 9 + seed) + 0.06 * np.sin(u * 23 + 2 * seed))
    d = (r - Ru) / wu
    edge = 0.5 - 0.07 * n1(u * 900 + seed * 13) - 0.04 * n1(u * 3100 + seed * 5)
    a = sm(edge, edge - 0.09, np.abs(d)) * (u <= 1.0) * sm(p, p - 0.006, u)
    lane = d + 0.5
    bristle = n1(lane * 34 + seed * 300); along = n1(u * 70 + lane * 9 + seed * 77)
    dry = 1.0 * sm(0.38, 1.0, u) + 0.3 * sm(0.22, 0.5, np.abs(d)) + 0.12
    a *= sm(dry - 0.14, dry + 0.02, 0.78 * bristle + 0.22 * along)
    a *= 0.78 + 0.22 * n1(u * 40 + seed * 31)
    # round pooled-ink start
    P0 = C + R0 * np.array([math.cos(th0), math.sin(th0)])
    dd = np.hypot((C[0] + (np.arange(x0, x1) - C[0]) / s)[None, :] - P0[0], (C[1] + (np.arange(y0, y1) - C[1]) / s)[:, None] - P0[1])
    a = np.maximum(a, sm(W0 * 0.62, W0 * 0.52, dd))
    A[y0:y1, x0:x1] = np.maximum(A[y0:y1, x0:x1], a * alpha)

# ---------- figure (one-line contour) ----------
FS, FCY = 1.05, 840 + 50 * 1.05
def P(x, y): return (540 + (x - 540) * FS, FCY + (y - 850) * FS)
def Pi(x, y): a = P(x, y); return (int(a[0]), int(a[1]))
mask = np.zeros((H, W), np.uint8)
cv2.circle(mask, Pi(540, 622), int(66 * FS), 255, -1)
cv2.rectangle(mask, Pi(508, 630), Pi(572, 770), 255, -1)
cv2.ellipse(mask, Pi(540, 752), (int(60 * FS), int(40 * FS)), 0, 0, 360, 255, -1)
cv2.fillPoly(mask, [np.array([Pi(420, 738), Pi(660, 738), Pi(622, 985), Pi(458, 985)])], 255)
for sx in (-1, 1):
    cv2.circle(mask, Pi(540 + sx * 100, 760), int(48 * FS), 255, -1)
    pts = [Pi(540 + sx * 112, 752), Pi(540 + sx * 158, 895), Pi(540 + sx * 102, 1010)]
    cv2.line(mask, pts[0], pts[1], 255, int(50 * FS)); cv2.line(mask, pts[1], pts[2], 255, int(46 * FS))
    cv2.circle(mask, Pi(540 + sx * 102, 1012), int(30 * FS), 255, -1)
cv2.ellipse(mask, Pi(540, 1035), (int(252 * FS), int(70 * FS)), 0, 0, 360, 255, -1)
mask = ((cv2.GaussianBlur(mask, (0, 0), 11) > 127) * 255).astype(np.uint8)
cnt = max(cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0, :].astype(np.float64)
k = np.ones(15) / 15
cnt = np.stack([np.convolve(np.r_[cnt[-7:, i], cnt[:, i], cnt[:7, i]], k, "valid") for i in (0, 1)], 1)
ib = int(np.argmax(cnt[:, 1] - 0.6 * np.abs(cnt[:, 0] - 540)))
it = int(np.argmin(cnt[:, 1] + 0.6 * np.abs(cnt[:, 0] - 540)))
seq = np.roll(cnt, -ib, 0); it2 = (it - ib) % len(cnt)
HALF_A, HALF_B = seq[: it2 + 1], np.r_[seq[:1], seq[::-1][: len(cnt) - it2]]
_fill = np.zeros((H, W), np.uint8); cv2.fillPoly(_fill, [cnt.astype(np.int32)], 255)
GOLDMASK = cv2.GaussianBlur(cv2.erode(_fill, np.ones((15, 15), np.uint8)).astype(np.float32) / 255, (0, 0), 14)

def polyline(canvas, pts, val, thick):
    if len(pts) < 2 or val <= 0: return
    cv2.polylines(canvas, [np.round(pts * 4).astype(np.int32)], False, int(255 * min(val, 1)), thick, cv2.LINE_AA, 2)

LX = 420
def scribble(canvas, head_x, y, d, phase, alpha, s_cam, thick=3, amp=1.0, lx=LX):
    if alpha <= 0.01: return
    s = np.linspace(0, 1, 260)
    x = s * lx + 26 * amp * np.cos(s * 2 * np.pi * 5 + phase)
    yv = 24 * amp * np.sin(s * 2 * np.pi * 5 + phase) + 16 * amp * np.sin(s * 2 * np.pi * 1.3 + phase * 2)
    xw = head_x - lx + x if d > 0 else head_x + lx - x
    pts = tf(np.stack([xw, y + yv], 1), s_cam)
    for c in range(8):
        a, b = c * 32, min(260, c * 32 + 34)
        polyline(canvas, pts[a:b], alpha * float(sm(0, 0.45, (a + b) / 520)), thick)

# ---------- seal ----------
SEAL = np.zeros((130, 130), np.float32)
cv2.rectangle(SEAL, (12, 12), (118, 118), 1.0, -1)
SEAL = cv2.GaussianBlur(SEAL, (0, 0), 1.5)
sn = cv2.resize(rng.random((26, 26)).astype(np.float32), (130, 130), interpolation=cv2.INTER_CUBIC) * 0.5 + rng.random((130, 130)).astype(np.float32) * 0.5
SEAL *= sm(0.2, 0.38, sn)
carve = np.zeros((130, 130), np.uint8)
cv2.ellipse(carve, (65, 65), (32, 32), 0, 210, 520, 255, 8, cv2.LINE_AA); cv2.circle(carve, (65, 65), 7, 255, -1, cv2.LINE_AA)
SEAL *= 1 - carve.astype(np.float32) / 255 * 0.95

# ---------- captions ----------
from fonts import font as _font
_IDX = {0: 'regular', 1: 'bold', 2: 'regular-italic', 3: 'bold-italic', 4: 'semibold', 5: 'semibold-italic'}
def font(i, sz): return _font(_IDX[i], sz)
F_CAP, F_END = font(4, 74), font(2, 48)
HOLD_LINES = set()
CAP_Y = 1500
line_tokens = []
for li, ln in enumerate(LINES):
    toks = ln["text"].split(); ws = [w for w in WORDS if w["line"] == li]
    times = [w["t"] for w in ws] if len(ws) == len(toks) else list(np.linspace(ln["start"], ln["end"] - 0.3, len(toks)))
    line_tokens.append(list(zip(toks, times)))

def caption_layer(t):
    img = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(img); any_ = False
    ink, red = (40, 33, 28), (165, 45, 32)
    for li, ln in enumerate(LINES):
        nxt = LINES[li + 1]["start"] if li + 1 < len(LINES) else DUR
        t_out = (nxt - 0.35) if li in HOLD_LINES else min(ln["end"] + 0.7, nxt - 0.35)
        if not (ln["start"] - 0.1 <= t <= t_out + 0.3): continue
        fade = 1 - sm(t_out, t_out + 0.3, t)
        rows, row, wsum = [], [], 0; space = d.textlength(" ", font=F_CAP)
        for tok, tt in line_tokens[li]:
            tw = d.textlength(tok, font=F_CAP)
            if row and wsum + space + tw > 880: rows.append((row, wsum)); row, wsum = [], 0
            wsum += (space if row else 0) + tw; row.append((tok, tt, tw))
        rows.append((row, wsum))
        flat = [w for r_, _ in rows for w in r_]
        y = 210 - len(rows) * 46
        idx = 0
        for row, rw in rows:
            x = (W - rw) / 2
            for tok, tt, tw in row:
                a = sm(tt - 0.1, tt + 0.3, t) * fade
                if a > 0:
                    nt = flat[idx + 1][1] if idx + 1 < len(flat) else ln["end"]
                    col = red if tt - 0.05 <= t < nt else ink
                    d.text((x, y + (1 - sm(tt - 0.1, tt + 0.35, t)) * 10), tok, font=F_CAP, fill=col + (int(255 * a),)); any_ = True
                x += tw + space; idx += 1
            y += 92
    if t > T_END + 0.9:
        a = sm(T_END + 0.9, T_END + 1.7, t); txt = END_TEXT
        d.text(((W - d.textlength(txt, font=F_END)) / 2, 190), txt, font=F_END, fill=(70, 58, 48, int(220 * a))); any_ = True
    if not any_: return None
    arr = np.asarray(img).astype(np.float32) / 255
    return arr[..., :3], arr[..., 3]


def composite(t, f, thin=None, line=None, red=None, A=None, gold=None, seal_t=None, seal_off=(300.0, 330.0), z=1.0):
    img = PAPER.copy()
    if gold is not None:
        gm, gw = gold; g = gm[..., None] * gw; img = img * (1 - g) + GOLD * g
    a = np.zeros((H, W), np.float32)
    if thin is not None: a = np.maximum(a, thin.astype(np.float32) / 255 * 0.62)
    if line is not None: a = np.maximum(a, line.astype(np.float32) / 255)
    if A is not None: a = np.maximum(a, A)
    a = (a * INK_TEX)[..., None]; img = img * (1 - a) + INK * a
    if red is not None:
        ar = (red.astype(np.float32) / 255 * INK_TEX)[..., None]; img = img * (1 - ar) + RED * ar
    if seal_t is not None and t > seal_t:
        e = t - seal_t; sc = 1 + 0.18 * math.exp(-e * 18)
        sz = int(130 * sc * z); s_img = cv2.resize(SEAL, (sz, sz))
        cx, cy = tf(C + np.array(seal_off), z).astype(int); y0, x0 = cy - sz // 2, cx - sz // 2
        sa = (s_img * 0.88 * sm(0, 0.08, e))[..., None] * INK_TEX[y0:y0 + sz, x0:x0 + sz, None]
        img[y0:y0 + sz, x0:x0 + sz] = img[y0:y0 + sz, x0:x0 + sz] * (1 - sa) + RED * sa
    cap = caption_layer(t)
    if cap is not None:
        rgb, ca = cap; y0 = CAP_Y - 210
        ca = ca[..., None] * INK_TEX[y0:y0 + 420, :, None]
        img[y0:y0 + 420] = img[y0:y0 + 420] * (1 - ca) + rgb * ca
    img += GRAIN[f % len(GRAIN)]
    return (np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes()

def main(render, out, crf=22):
    if len(sys.argv) > 2 and sys.argv[1] == "still":
        for s_ in sys.argv[2:]:
            Image.frombytes("RGB", (W, H), render(int(float(s_) * FPS))).save(f"tmp/still_{s_}.png")
        print("stills ok"); return
    from multiprocessing import Pool
    nf = int(DUR * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", "audio.wav", "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-tune", "grain", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with Pool(min(8, os.cpu_count() or 2)) as pool:
        for i, fr in enumerate(pool.imap(render, range(nf), chunksize=4)):
            ff.stdin.write(fr)
    ff.stdin.close(); ff.wait(); print("done", out)
