"""Generic 'Cosmic' reel template (particles, nebula, sacred geometry).
Run from inside a reel folder with timing.json + topic.json (make_reel.py does this).
combo = [hook, develop, turn, close]:
  hook: orb | swirl     develop: figure | galaxy     turn: mandala | supernova     close: eye | ocean
"""
import sys, os, math, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from fonts import font
from timing import *

W, H, FPS = 1080, 1920, 30
TOPIC = json.load(open("topic.json")); COMBO = TOPIC["combo"]; PAL = np.array(TOPIC["palette"], np.float32)
SEED = sum(map(ord, TOPIC["id"]))
rng = np.random.default_rng(SEED)
def sm(a, b, x):
    x = np.clip((x - a) / (b - a), 0.0, 1.0); return x * x * (3 - 2 * x)
def pulse(t, t0, rise, fall): return sm(t0 - rise, t0, t) * (1 - sm(t0, t0 + fall, t))
B1 = L(min(2, len(LINES) - 1)); B2 = L(TOPIC["turn"]); B3 = L(TOPIC["close"])
CEN = np.array([540.0, 860.0])
# ---- figure ----
S, CY = 1.05, 860
def P(x, y): return (540 + (x - 540) * S, CY + (y - 850) * S)
def Pi(x, y): a = P(x, y); return (int(a[0]), int(a[1]))
mask = np.zeros((H, W), np.uint8)
cv2.circle(mask, Pi(540, 618), int(64 * S), 255, -1)
cv2.rectangle(mask, Pi(510, 640), Pi(570, 760), 255, -1)
cv2.fillPoly(mask, [np.array([Pi(420, 738), Pi(660, 738), Pi(622, 985), Pi(458, 985)])], 255)
for sx in (-1, 1):
    cv2.circle(mask, Pi(540 + sx * 100, 760), int(48 * S), 255, -1)
    pts = [Pi(540 + sx * 112, 752), Pi(540 + sx * 158, 895), Pi(540 + sx * 102, 1010)]
    cv2.line(mask, pts[0], pts[1], 255, int(50 * S)); cv2.line(mask, pts[1], pts[2], 255, int(46 * S))
    cv2.circle(mask, Pi(540 + sx * 102, 1012), int(30 * S), 255, -1)
cv2.ellipse(mask, Pi(540, 1035), (int(252 * S), int(70 * S)), 0, 0, 360, 255, -1)
mask = ((cv2.GaussianBlur(mask, (0, 0), 9) > 127) * 255).astype(np.uint8)
edge = mask & ~cv2.erode(mask, np.ones((9, 9), np.uint8))
HEART = np.array(P(540, 800)); HEAD = np.array(P(540, 610))
def sample(m, n):
    ys, xs = np.nonzero(m); i = rng.integers(0, len(xs), n)
    return np.stack([xs[i] + rng.random(n), ys[i] + rng.random(n)], 1)
QW, QH = W // 4, H // 4
def fbm(seed, h, w, octaves=6):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1.0
    for o in range(octaves):
        s = 2 ** (o + 2)
        out += amp * cv2.resize(r.random((max(2, h * s // w), s)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); amp *= 0.55
    out -= out.min(); out /= out.max(); return out
NB1 = fbm(SEED, QH * 2, QW * 2) ** 2.2; NB2 = fbm(SEED + 1, QH * 2, QW * 2) ** 2.6
qy, qx = np.mgrid[0:QH, 0:QW].astype(np.float32) * 4 + 2
_yy, _xx = np.mgrid[0:H, 0:W]
VIGN = (1 - 0.55 * (((_xx - W / 2) / (W * 0.75)) ** 2 + ((_yy - H / 2) / (H * 0.62)) ** 2)).clip(0.15, 1).astype(np.float32)[..., None]
del _yy, _xx
def neb_layer(img, t, a):
    M = cv2.getRotationMatrix2D((QW, QH), a, 1.15 + 0.004 * t); M[:, 2] -= (QW / 2, QH / 2)
    return cv2.warpAffine(img, M, (QW, QH), borderMode=cv2.BORDER_REFLECT)
def splat(buf, pos, col, w):
    x, y = pos[:, 0], pos[:, 1]
    ok = (x >= 0) & (x < W - 1) & (y >= 0) & (y < H - 1)
    x, y = x[ok], y[ok]; col = col[ok] if col.ndim == 2 else col; w = w[ok] if np.ndim(w) else w
    xi, yi = x.astype(int), y.astype(int); fx, fy = x - xi, y - yi
    flat = buf.reshape(-1, 3); c = col * w
    for ox, oy, ww in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        np.add.at(flat, (yi + oy) * W + xi + ox, c * ww[:, None])
def orb(field, c, R, col, amp=1.0):
    r = np.hypot(qx - c[0], qy - c[1])
    field += (amp * np.exp(-(r / max(R, 1)) ** 2) + amp * 0.35 * np.exp(-r / (R * 2.5 + 1)))[..., None] * np.array(col, np.float32)

# captions (series style: Baskerville SemiBold)
F_CAP = font("semibold", 80)
F_END = font("regular-italic", 48)
CAP_Y = 1480
line_tokens = []
for li, ln in enumerate(LINES):
    toks = ln["text"].split(); ws = [w for w in WORDS if w["line"] == li]
    times = [w["t"] for w in ws] if len(ws) == len(toks) else list(np.linspace(ln["start"], ln["end"] - 0.3, len(toks)))
    line_tokens.append(list(zip(toks, times)))
def caption_layer(t):
    img = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(img); any_ = False
    for li, ln in enumerate(LINES):
        nxt = LINES[li + 1]["start"] if li + 1 < len(LINES) else DUR
        t_out = min(ln["end"] + 0.7, nxt - 0.35)
        if not (ln["start"] - 0.1 <= t <= t_out + 0.3): continue
        fade = 1 - sm(t_out, t_out + 0.3, t)
        rows, row, wsum = [], [], 0; space = d.textlength(" ", font=F_CAP)
        for tok, tt in line_tokens[li]:
            tw = d.textlength(tok, font=F_CAP)
            if row and wsum + space + tw > 900: rows.append((row, wsum)); row, wsum = [], 0
            wsum += (space if row else 0) + tw; row.append((tok, tt, tw))
        rows.append((row, wsum)); flat = [w for r_, _ in rows for w in r_]
        y = 210 - len(rows) * 50; idx = 0
        for row, rw in rows:
            x = (W - rw) / 2
            for tok, tt, tw in row:
                a = sm(tt - 0.08, tt + 0.2, t) * fade
                if a > 0:
                    nt = flat[idx + 1][1] if idx + 1 < len(flat) else ln["end"]
                    col = (255, 214, 140) if tt - 0.05 <= t < nt else (255, 250, 240)
                    d.text((x, y + (1 - sm(tt - 0.08, tt + 0.25, t)) * 16), tok, font=F_CAP, fill=col + (int(255 * a),)); any_ = True
                x += tw + space; idx += 1
            y += 100
    if t > T_END + 0.9:
        a = sm(T_END + 0.9, T_END + 1.7, t)
        d.text(((W - d.textlength(END_TEXT, font=F_END)) / 2, 190), END_TEXT, font=F_END, fill=(235, 220, 190, int(230 * a))); any_ = True
    if not any_: return None
    arr = np.asarray(img).astype(np.float32) / 255
    return arr[..., :3], arr[..., 3]

def mandala(t, c, alpha, T_MANDALA):
    can = np.zeros((H, W, 3), np.uint8)
    if alpha <= 0.01: return None
    gold = (int(255), int(200), int(120))
    rot = (t - T_MANDALA) * 6
    SH = 4; k = 1 << SH
    def circ(cx, cy, r, prog, th=2, col=gold):
        if prog <= 0: return
        cv2.ellipse(can, (int(cx * k), int(cy * k)), (int(r * k), int(r * k)), rot, -90, -90 + 360 * prog, col, th, cv2.LINE_AA, SH)
    r0 = 78; t0 = T_MANDALA
    centers = [(0, 0)] + [(r0 * math.cos(a), r0 * math.sin(a)) for a in np.arange(6) * math.pi / 3] + \
              [(2 * r0 * math.cos(a), 2 * r0 * math.sin(a)) for a in np.arange(6) * math.pi / 3] + \
              [(math.sqrt(3) * r0 * math.cos(a), math.sqrt(3) * r0 * math.sin(a)) for a in np.arange(6) * math.pi / 3 + math.pi / 6]
    rr = math.radians(rot)
    for i, (ox, oy) in enumerate(centers):
        x = ox * math.cos(rr) - oy * math.sin(rr); y = ox * math.sin(rr) + oy * math.cos(rr)
        circ(c[0] + x, c[1] + y, r0, float(sm(t0 + i * 0.09, t0 + i * 0.09 + 0.8, t)))
    for i, rad in enumerate((3 * r0 + 6, 3 * r0 + 18, 4.6 * r0, 4.75 * r0)):
        circ(c[0], c[1], rad, float(sm(t0 + 1.2 + i * 0.25, t0 + 2.4 + i * 0.25, t)), 2 if i % 2 else 3)
    p = float(sm(t0 + 1.8, t0 + 3.2, t))
    for s, off in ((1, 0), (-1, 180)):
        a0 = math.radians(-rot * 1.6 * s + off)
        pts = [(c[0] + 3.55 * r0 * math.cos(a0 + j * 2.094), c[1] + 3.55 * r0 * math.sin(a0 + j * 2.094)) for j in range(3)]
        for j in range(3):
            if p > j / 3:
                q = min(1, (p - j / 3) * 3); a, b = pts[j], pts[(j + 1) % 3]
                e = (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)
                cv2.line(can, (int(a[0] * k), int(a[1] * k)), (int(e[0] * k), int(e[1] * k)), gold, 2, cv2.LINE_AA, SH)
    p = float(sm(t0 + 2.4, t0 + 3.6, t))
    for j in range(int(48 * p)):
        a = math.radians(j * 7.5 - rot * 0.5); r1, r2 = 4.0 * r0, (4.45 if j % 2 else 4.25) * r0
        cv2.line(can, (int((c[0] + r1 * math.cos(a)) * k), int((c[1] + r1 * math.sin(a)) * k)),
                 (int((c[0] + r2 * math.cos(a)) * k), int((c[1] + r2 * math.sin(a)) * k)), gold, 2, cv2.LINE_AA, SH)
    for j in range(12):
        a = math.radians(j * 30 + rot * 0.7)
        circ(c[0] + 5.2 * r0 * math.cos(a), c[1] + 5.2 * r0 * math.sin(a), 18, float(sm(t0 + 3 + j * 0.06, t0 + 3.6 + j * 0.06, t)), 2)
    return can.astype(np.float32) / 255 * alpha


# ================= scenes =================
# stars
NS = 1700
st_xy = (rng.random((NS, 2)) - 0.5) * np.array([3.2, 5.2]); st_z = rng.random(NS)
st_b = 0.3 + 0.7 * rng.random(NS); st_tw = rng.random(NS) * 6.28
# figure
NF = 6000; NFE = int(NF * 0.35)
fig_t = np.zeros((NF, 2)); fig_t[:NFE] = sample(edge, NFE); fig_t[NFE:] = sample(mask, NF - NFE)
f_ang = rng.random(NF) * 6.28; f_dir = np.stack([np.cos(f_ang), np.sin(f_ang)], 1)
f_start = HEART + f_dir * (300 + 600 * rng.random(NF))[:, None]; f_arr = rng.random(NF) * 1.6
f_b = 0.35 + 0.65 * rng.random(NF) ** 2; f_ph = rng.random(NF) * 6.28; f_tf = 0.6 + 2 * rng.random(NF)
BLUE = np.array([0.5, 0.65, 1.0]); GOLDC = np.array([1.0, 0.8, 0.42])
f_col = np.where(rng.random(NF)[:, None] < 0.25, GOLDC, BLUE)
# galaxy
NG = 8000
g_arm = rng.integers(0, 2, NG); g_u = rng.random(NG); g_r = 150 + 380 * g_u ** 0.85
g_th = g_arm * np.pi + np.log(g_r / 150) / 0.30 + rng.normal(0, 0.32, NG); g_r = g_r + rng.normal(0, 14, NG)
g_col = np.where(g_u[:, None] < 0.25, np.array([1.0, 0.8, 0.5]), np.where(g_u[:, None] < 0.6, np.array([0.8, 0.35, 1.0]), np.array([0.3, 0.65, 1.0])))
g_b = 0.3 + 0.7 * rng.random(NG)
# swirl hook
NW = 3500
w_r0 = 250 + 600 * rng.random(NW); w_a0 = rng.random(NW) * 6.28; w_d = rng.random(NW) * 1.2
# supernova burst
NB = 9000
b_ang = rng.random(NB) * 6.28; b_dir = np.stack([np.cos(b_ang), np.sin(b_ang)], 1); b_v = 950 * rng.random(NB) ** 1.4
b_col = np.array([[1.0, 0.85, 0.5], [1.0, 0.45, 0.15], [0.95, 0.25, 0.6], [0.4, 0.6, 1.0], [0.6, 0.3, 1.0]])[rng.integers(0, 5, NB)]
# ocean
NO = 12000
oc_gx = (rng.random(NO) - 0.5) * 7; oc_z = 1.0 + 19 * rng.random(NO) ** 1.6; oc_ph = rng.random(NO) * 6.28
HORIZON = 940; MOON = np.array([540.0, 760.0])
TB = B2 + 0.6   # supernova moment

def act(t, a, b, fin=0.6, fout=0.8): return float(sm(a - fin, a, t) * (1 - sm(b, b + fout, t)))

def render(f):
    t = f / FPS
    buf = np.zeros((H, W, 3), np.float32); q = np.zeros((QH, QW, 3), np.float32)
    a_hook = act(t, 0.0, B1 + 0.6, fin=0.01)
    a_dev = act(t, B1 - 0.2, DUR + 9)
    a_close = act(t, B3 - 0.3, DUR + 9)
    ocean = COMBO[3] == "ocean"
    if ocean: a_dev *= 1 - sm(B3 - 0.2, B3 + 1.8, t)
    if COMBO[2] == "supernova": a_dev *= 1 - 0.7 * sm(B2 + 0.5, B2 + 0.8, t) * (1 - sm(B2 + 2.0, B2 + 4.5, t))
    shrink = sm(B3 - 0.2, B3 + 2.6, t) if COMBO[3] == "eye" else 0.0
    nova = COMBO[2] == "supernova"; dtb = t - TB
    # nebula
    neb = 0.16 + 0.08 * sm(B1, B2, t) + (0.35 * sm(TB, TB + 2, t) * math.exp(-max(dtb, 0) * 0.1) if nova else 0.15 * sm(B2, B2 + 2, t)) - 0.08 * a_close * ocean
    n1 = neb_layer(NB1, t, t * 0.5); n2 = neb_layer(NB2, t, -t * 0.35 + 40)
    q += neb * (n1[..., None] * PAL[0] + n2[..., None] * PAL[1])
    # stars
    z = (st_z - 0.012 * t) % 1.0 + 0.04
    pos = np.stack([540 + st_xy[:, 0] / z * 300, 860 + st_xy[:, 1] / z * 300], 1)
    sb = st_b * np.clip(1 - z, 0, 1) ** 1.5 * (0.7 + 0.3 * np.sin(t * 3 + st_tw))
    if ocean: sb = sb * (1 - a_close * (pos[:, 1] > HORIZON - 20))
    splat(buf, pos, np.array([0.85, 0.9, 1.0], np.float32), (sb * 3.0)[:, None])

    # ---- hook ----
    if a_hook > 0:
        if COMBO[0] == "orb":
            R = 10 + 130 * sm(0.5, 3.0, t) - 60 * sm(3.0, B1 + 0.5, t) + 4 * math.sin(t * 2.5)
            orb(q, CEN, R, (0.9, 0.85, 1.0), 1.4 * a_hook)
            r = np.hypot(qx - CEN[0], qy - CEN[1])
            q += (0.35 * a_hook * np.exp(-((r - R * 1.7) / 5) ** 2))[..., None] * np.array([0.9, 0.85, 1.0], np.float32)
        else:
            e = sm(0, 1, (t + 0.3 - w_d) / 2.2)
            rr = w_r0 * (1 - 0.92 * e); aa = w_a0 + 3.5 * e
            p = CEN + np.stack([np.cos(aa) * rr, np.sin(aa) * rr], 1)
            splat(buf, p, np.array([0.7, 0.8, 1.0], np.float32), np.full((NW, 1), 2.6 * a_hook, np.float32))
            orb(q, CEN, 18 + 30 * sm(0.8, 2.5, t), (1.0, 0.9, 0.75), 1.2 * a_hook * sm(0.3, 1.5, t))

    # where the develop element sits (shrinks into the pupil for the eye ending)
    sc = 1 - 0.76 * shrink
    def place(p, c0): return CEN + (p - c0) * sc + (c0 - CEN) * sc
    boost = 1 + (1.2 * math.exp(-max(dtb, 0) * 0.8) * (dtb > 0) if nova else 0.6 * pulse(t, B2 + 1.2, 1.0, 3.0))

    # ---- develop ----
    if a_dev > 0:
        if COMBO[1] == "figure":
            e = sm(0, 1, (t - B1 + 0.6 - f_arr) / 1.6)[:, None]
            p = f_start + (fig_t - f_start) * e
            p = HEART + (p - HEART) * (1 + 0.012 * math.sin(t * 1.4))
            perp = np.stack([-(fig_t - f_start)[:, 1], (fig_t - f_start)[:, 0]], 1); perp /= np.linalg.norm(perp, axis=1, keepdims=True) + 1e-3
            p = p + perp * (np.sin(np.pi * e[:, 0]) * 160)[:, None]
            tw = 0.75 + 0.25 * np.sin(t * f_tf * 2 + f_ph)
            splat(buf, place(p, CEN), f_col.astype(np.float32), (f_b * tw * 3.4 * a_dev * boost * (1 + 0.6 * shrink))[:, None])
            orb(q, place(HEART, CEN), (24 + 4 * math.sin(t * 2)) * sc + 4, (1.0, 0.85, 0.6), 0.9 * a_dev * sm(B1 + 0.5, B1 + 2.5, t) * boost)
        else:
            th = g_th - (t - B1) * 0.22 * (150 / g_r)
            grow = sm(B1 - 0.4, B1 + 2.6, t) * 1.2
            squash = 1 - 0.55 * sm(B3 + 1.0, B3 + 2.6, t) if COMBO[3] == "eye" else 1.0
            gx = g_r * np.cos(th); gy = g_r * np.sin(th) * squash * 0.85
            a = sm(g_u - 0.05, g_u + 0.05, grow)
            splat(buf, CEN + np.stack([gx, gy], 1) * (0.55 + 0.45 * sc if COMBO[3] != "eye" else 1.0), g_col.astype(np.float32), (g_b * a * 4.0 * a_dev * boost)[:, None])
            orb(q, CEN, 40, (1.0, 0.85, 0.6), 0.9 * a_dev * sm(B1, B1 + 2, t) * boost)

    # ---- turn ----
    if COMBO[2] == "mandala" and t > B2 - 0.3:
        ma = (0.55 * sm(B2, B2 + 1, t) + 0.5 * pulse(t, B2 + 1.6, 0.8, 3)) * (1 - 0.75 * sm(B3 - 0.5, B3 + 1.2, t))
        mc = mandala(t, CEN if COMBO[1] == "galaxy" else HEART, ma, B2)
        if mc is not None: buf += mc * 0.9
        r = np.hypot(qx - CEN[0], qy - CEN[1]); thq = np.arctan2(qy - CEN[1], qx - CEN[0])
        ra = pulse(t, B2 + 1.6, 1.0, 3.0)
        rays = ((0.5 + 0.5 * np.cos(thq * 16 + t * 0.4)) ** 8 * 0.7 + (0.5 + 0.5 * np.cos(thq * 7 - t * 0.25)) ** 6 * 0.5) * np.exp(-r / 520) * sm(60, 160, r)
        q += (rays * ra * 0.6)[..., None] * np.array([1.0, 0.8, 0.5], np.float32)
    if nova and dtb > -2.2:
        if dtb < 0: orb(q, CEN, 30 + 60 * sm(-2.2, 0, dtb) ** 2, (1.0, 0.5, 0.2), 1.5 * sm(-2.2, 0, dtb))
        else:
            q += (2.0 * math.exp(-dtb * 7)) * np.array([1.0, 0.8, 0.55], np.float32)
            r = np.hypot(qx - CEN[0], qy - CEN[1])
            if dtb < 2.2: q += (math.exp(-dtb * 1.6) * 1.2 * np.exp(-((r - dtb * 1500) / (18 + dtb * 50)) ** 2))[..., None] * np.array([0.6, 0.85, 1.0], np.float32)
            d = b_v * (1 - math.exp(-dtb * 1.7)) + dtb * 9
            bp = CEN + b_dir * d[:, None]
            hot = math.exp(-dtb * 2.2)
            splat(buf, bp, (b_col * (1 - hot) + hot).astype(np.float32), np.full((NB, 1), (9.0 * math.exp(-dtb * 0.8) + 1.0) * float(1 - sm(B3, B3 + 2, t)), np.float32))

    # ---- close ----
    if a_close > 0:
        if COMBO[3] == "eye":
            sq = 1 - 0.55 * sm(B3 + 1.0, B3 + 2.6, t)
            if COMBO[1] == "figure":   # galaxy iris grows around the shrunken figure
                th = g_th - (t - B3) * 0.22 * (150 / g_r); grow = sm(B3 - 0.4, B3 + 2.2, t) * 1.2
                gx = g_r * np.cos(th); gy = g_r * np.sin(th) * sq
                RX = 560.0; lid = RX * 0.45 * (1 - (gx / RX) ** 2).clip(0, 1)
                clip = np.where(sq < 0.98, sm(4, -10, np.abs(gy) - lid), 1)
                splat(buf, CEN + np.stack([gx, gy], 1), g_col.astype(np.float32), (g_b * sm(g_u - 0.05, g_u + 0.05, grow) * clip * 4.2 * a_close)[:, None])
            rim = sm(B3 + 1.2, B3 + 2.8, t) * a_close
            if rim > 0:
                xs = np.linspace(-560, 560, 1400)
                for sg in (1, -1):
                    rp = np.stack([CEN[0] + xs, CEN[1] + sg * 560 * 0.45 * (1 - (xs / 560) ** 2)], 1)
                    splat(buf, rp, np.array([1.0, 0.85, 0.6], np.float32), np.full((len(xs), 1), 0.9 * rim, np.float32))
        else:
            mv = sm(B3 - 0.4, B3 + 2.4, t)
            gx, gz = oc_gx, oc_z
            hh = 10 * np.sin(gx * 3 + t * 1.1 + gz * 0.9) + 6 * np.sin(gx * 7 - t * 1.6 + gz * 1.7 + oc_ph * 0.2)
            ox = 540 + gx * 900 / gz; oy = HORIZON + 1000 / gz - hh * 3 / gz
            refl = 0.35 + 2.2 * np.exp(-((ox - 540) / (40 + 900 / gz * 0.08)) ** 2) * (0.6 + 0.4 * np.sin(t * 3 + oc_ph))
            ob = (0.25 + 0.75 / gz ** 0.4) * refl * (0.7 + 0.3 * np.sin(t * 2 + oc_ph))
            eo = sm(0, 1, (t - B3 + 0.4 - gz / 20) / 1.6)
            k = np.clip(refl - 0.35, 0, 1)[:, None]
            col = np.array([0.35, 0.55, 1.0]) * (1 - k) + np.array([1.0, 0.88, 0.62]) * k
            splat(buf, np.stack([ox, oy], 1), col.astype(np.float32), (ob * 6.5 * eo * a_close)[:, None])
            orb(q, CEN + (MOON - CEN) * mv, 26 + 12 * mv, (1.0, 0.88, 0.62), 0.9 * mv)
            colm = np.exp(-((qx - 540) / 46) ** 2) * (qy > HORIZON) * np.exp(-(qy - HORIZON) / 700)
            q += (0.22 * mv * colm * (0.8 + 0.2 * np.sin(qy / 9 + t * 4)))[..., None] * np.array([1.0, 0.85, 0.6], np.float32)
            q += (0.18 * mv * np.exp(-((qy - HORIZON) / 26) ** 2))[..., None] * np.array([0.5, 0.6, 1.0], np.float32)

    # ---- compose ----
    buf += cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR)
    soft = cv2.GaussianBlur(buf, (0, 0), 1.1)
    small = cv2.resize(buf, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b1 = cv2.GaussianBlur(small, (0, 0), 2.5)
    b2 = cv2.GaussianBlur(cv2.resize(small, (W // 16, H // 16), interpolation=cv2.INTER_AREA), (0, 0), 2.5)
    img = soft * 1.2 + cv2.resize(b1, (W, H)) * 0.9 + cv2.resize(b2, (W, H)) * 0.8
    img = (1 - np.exp(-img * 1.15)) ** 0.92 * VIGN
    cap = caption_layer(t)
    if cap is not None:
        rgb, a = cap; y0 = CAP_Y - 210; band = img[y0:y0 + 420]
        sh = cv2.GaussianBlur(a, (0, 0), 9)[..., None]; gl = cv2.GaussianBlur(rgb * a[..., None], (0, 0), 7)
        band *= (1 - 0.6 * sh); band += gl * 0.35
        band[:] = band * (1 - a[..., None]) + rgb * a[..., None]
    img += (rng.random((H, W, 1), np.float32) - 0.5) / 255
    return (np.clip(np.nan_to_num(img), 0, 1) * 255).astype(np.uint8).tobytes()

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "still":
        for s_ in sys.argv[2:]:
            Image.frombytes("RGB", (W, H), render(int(float(s_) * FPS))).save(f"tmp/still_{s_}.png")
        print("stills ok"); sys.exit()
    out = sys.argv[1] if len(sys.argv) > 1 else "reel.mp4"
    from multiprocessing import Pool
    nf = int(DUR * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", "audio.wav", "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with Pool(min(8, os.cpu_count() or 2)) as pool:
        for fr in pool.imap(render, range(nf), chunksize=4): ff.stdin.write(fr)
    ff.stdin.close(); ff.wait(); print("done", out)
