"""Generic 'Pause' (ink-on-paper) reel template.
Run from inside a reel folder that has timing.json + topic.json (make_reel.py does this).
A reel = hook scene -> develop scene -> turn scene, then a closing ensō + red dot + seal.
The scene combination rotates per topic so consecutive reels look different.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inklib import *

TOPIC = json.load(open("topic.json"))
COMBO = TOPIC["combo"]                     # e.g. ["enso", "scribbles", "figure"]
SEED = sum(map(ord, TOPIC["id"]))
B1 = L(min(2, len(LINES) - 1)); B2 = L(TOPIC["turn"]); B3 = L(TOPIC["close"])
T_SEAL = T_END + 0.8
kr = np.random.default_rng(SEED)

def act_alpha(t, a, b, fin=0.5, fout=0.7):
    return float(sm(a - fin, a, t) * (1 - sm(b, b + fout, t)))

# ---------- hook scenes ----------
def hook_enso(t, al, cv):
    enso(cv["A"], t, 300, 50, math.radians(205), math.radians(325), float(sm(-0.8, 1.6, t)), cv["z"], 1.3 + SEED % 3, al)
NP = 600; U = np.linspace(0, 1, NP)
def wave_pts(t, amp=26, y=None):
    y0 = C[1] if y is None else y
    return np.stack([90 + U * 900, y0 + amp * np.sin(U * 2 * np.pi * 2.2 - t * 1.4) * np.sin(np.pi * U) ** 0.6], 1)
def hook_line(t, al, cv):
    p = 0.25 + 0.75 * float(sm(0, 3.0, t)); m = int(NP * p)
    polyline(cv["line"], tf(wave_pts(t, 10 + 16 * sm(1, 4, t))[:m], cv["z"]), al, 4)
def hook_dot(t, al, cv):
    c = tf(C, cv["z"]); cv2.circle(cv["red"], (int(c[0] * 4), int(c[1] * 4)), int(11 * 4 * min(1, 0.4 + t)), int(255 * al), -1, cv2.LINE_AA, 2)
    for k in range(6):
        tk = 0.2 + k * 0.9
        if tk < t < tk + 4.5:
            rr = ((t - tk) * 150 + 14) * cv["z"]; a = 0.7 * math.exp(-(t - tk) / 1.6) * al
            cv2.circle(cv["thin"], (int(C[0] * 4), int(C[1] * 4)), int(rr * 4), int(255 * a), 2, cv2.LINE_AA, 2)

# ---------- develop scenes ----------
SCR = [(B1 - 0.5 + i * 0.9 + kr.random() * 0.5, 380 + kr.random() * 900, 1 if i % 2 else -1, 330 + 180 * kr.random(), kr.random() * 6) for i in range(30)]
def dev_scribbles(t, al, cv):
    for i, (ts, y, d, sp, ph) in enumerate(SCR):
        if ts < t < min(ts + 5.5, B2 + 0.6):
            hx = (-20 + sp * (t - ts)) if d > 0 else (W + 20 - sp * (t - ts))
            scribble(cv["thin"], hx, y, d, ph, 0.8 * al, cv["z"], thick=3, amp=0.8, lx=380)
def _knot(seed, R):
    r = np.random.default_rng(seed); S_ = np.linspace(0, 2 * np.pi, NP); x = np.zeros(NP); y = np.zeros(NP)
    for k in range(1, 7):
        x += r.normal(0, 1 / k ** 0.9) * np.cos(k * S_ + r.random() * 6.28); y += r.normal(0, 1 / k ** 0.9) * np.sin(k * S_ + r.random() * 6.28)
    m = max(np.abs(x).max(), np.abs(y).max()); return np.stack([x, y], 1) / m * R
KNOTS = [_knot(SEED + s, R) for s, R in ((3, 190), (8, 170), (13, 200))]
def dev_knot(t, al, cv, unravel=0.0):
    span = max(B2 - B1, 3)
    for k, K in enumerate(KNOTS):
        t0 = B1 - 0.3 + k * span / 3.5
        if t < t0: continue
        p = float(sm(t0, t0 + 1.1, t)); rot = (t - t0) * (0.22 if k % 2 else -0.18)
        tight = sm(B1, B2, t); ca, sa = math.cos(rot), math.sin(rot)
        kp = C + (K @ np.array([[ca, sa], [-sa, ca]])) * (1 - 0.2 * tight)
        if unravel > 0:
            tgt = np.stack([-60 + U * (W + 120), C[1] + (k - 1) * 26 + 20 * np.sin(U * 2 * np.pi * 1.6 + t * 1.1 + k)], 1)
            e = sm(U * 1.0, 1.0 + U * 1.0, unravel * 2.2)[:, None]; kp = kp * (1 - e) + tgt * e
        polyline(cv["line"], tf(kp[: int(NP * p)], cv["z"]), al, 3 + int(round(2 * tight * (1 - min(unravel, 1)))))
def dev_wave(t, al, cv):
    polyline(cv["line"], tf(wave_pts(t, 34 * (0.75 + 0.25 * math.sin(t * 1.4))), cv["z"]), al, 4)
    ud = float(sm(B1, B2, t)); j = int(ud * (NP - 1)); c = tf(wave_pts(t, 34 * (0.75 + 0.25 * math.sin(t * 1.4)))[j], cv["z"])
    cv2.circle(cv["red"], (int(c[0] * 4), int(c[1] * 4)), int(10 * 4), int(255 * al), -1, cv2.LINE_AA, 2)

# ---------- turn scenes (stay through the close) ----------
def turn_figure(t, al, cv):
    pf = float(sm(B2 - 0.2, B2 + 2.2, t))
    for half in (HALF_A, HALF_B):
        polyline(cv["line"], tf(half[: int(len(half) * pf)], cv["sb"]), al, 4)
    gw = 0.19 * sm(B2 + 1.0, B2 + 2.6, t) * al
    if gw > 0:
        M = np.float32([[cv["sb"], 0, C[0] * (1 - cv["sb"])], [0, cv["sb"], C[1] * (1 - cv["sb"])]])
        cv["gold"] = (cv2.warpAffine(GOLDMASK, M, (W, H)), gw)
def turn_breath(t, al, cv):
    r = 150 + 170 * sm(B2, B2 + 3.5, t) - 120 * sm(B3 - 0.5, B3 + 2.5, t)
    a = np.pi + U * 2 * np.pi; e = float(sm(B2 - 0.3, B2 + 0.8, t))
    pts = np.stack([C[0] + r * np.cos(a), C[1] + r * np.sin(a)], 1)
    polyline(cv["line"], tf(pts[: max(2, int(NP * e))], cv["z"]), al, 5)
    for k, fct in enumerate((0.82, 0.66, 1.18)):
        polyline(cv["thin"], tf(np.stack([C[0] + r * fct * np.cos(a), C[1] + r * fct * np.sin(a)], 1), cv["z"]), 0.5 * al * e, 2)
    cv["gold"] = (np.exp(-(R_FULL / (r * 0.95)) ** 2).astype(np.float32), 0.18 * e * al)
NPET = 46
pet = [(kr.random(), kr.random() * 6.28, kr.random() * 3.2, (kr.random() - 0.5) * 760) for _ in range(NPET)]
def turn_release(t, al, cv):
    un = float(sm(B2 - 0.2, B2 + 2.4, t))
    dev_knot(t, al * (1 - sm(B2 + 3, B2 + 5, t)), cv, unravel=un)
    for u, ph, dly, xo in pet:
        e = t - (B2 + 1.8 + dly)
        if 0 < e < 6:
            x = C[0] + xo + 30 * math.sin(e * 1.4 + ph); y = C[1] - 55 * e - 9 * e * e
            a = sm(0, 0.4, e) * (1 - sm(2.5, 5.5, e)) * al; c = tf((x, y), cv["z"])
            cv2.ellipse(cv["thin"], (int(c[0] * 4), int(c[1] * 4)), (52, 20), 30 * math.sin(e * 1.4 + ph + 1.2), 0, 360, int(255 * a), -1, cv2.LINE_AA, 2)

HOOKS = {"enso": hook_enso, "line": hook_line, "dot": hook_dot}
DEVS = {"scribbles": dev_scribbles, "knot": dev_knot, "wave": dev_wave}
TURNS = {"figure": turn_figure, "breath": turn_breath, "release": turn_release}
R_CLOSE = 395 if COMBO[2] == "figure" else 345

def render(f):
    t = f / FPS; z = 1 + 0.05 * t / DUR
    sb = z * (1 + 0.015 * math.sin(2 * math.pi * t / 4.5) * sm(B3 - 1, B3 + 1, t))
    cv = {"thin": np.zeros((H, W), np.uint8), "line": np.zeros((H, W), np.uint8), "red": np.zeros((H, W), np.uint8),
          "A": np.zeros((H, W), np.float32), "gold": None, "z": z, "sb": sb}
    a1 = act_alpha(t, 0.0, B1 + 0.8, fin=0.01)
    if a1 > 0: HOOKS[COMBO[0]](t, a1, cv)
    a2 = act_alpha(t, B1 - 0.2, B2 - 0.2)
    if a2 > 0: DEVS[COMBO[1]](t, a2, cv)
    a3 = act_alpha(t, B2 - 0.3, DUR + 5)
    if a3 > 0: TURNS[COMBO[2]](t, a3, cv)
    # close: ensō + red dot at the heart
    if t > B3 - 0.3:
        enso(cv["A"], t, R_CLOSE, 44, math.radians(215), math.radians(330), float(sm(B3 - 0.1, B3 + 2.2, t)), sb, 4.1)
        c = tf(C, sb); dr = 11 * sm(B3, B3 + 0.4, t)
        cv2.circle(cv["red"], (int(c[0] * 4), int(c[1] * 4)), int(dr * 4), 255, -1, cv2.LINE_AA, 2)
    return composite(t, f, cv["thin"], cv["line"], cv["red"], cv["A"], cv["gold"], T_SEAL, (300.0, 330.0) if R_CLOSE > 380 else (255.0, 285.0), z)

if __name__ == "__main__":
    main(render, sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != "still" else "reel.mp4")
