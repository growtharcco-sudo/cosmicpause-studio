"""'Story' reel template: a wisdom tale told in the ink-on-paper look (same paper, brush, captions, ensō and seal
as the Pause reels), with simple characters and props drawn by code.

Run from inside a reel folder that has timing.json + topic.json (make_reel.py does this).
topic.json "scenes": [{"at": <line index>, "kind": <scene kind>}, ...]  (first one at line 0)
Scene kinds (each holds until the next scene starts; the last one holds to the end):
  mountain   a brush mountain range, mist, moon, a tiny traveller climbing to a hut on the peak
  meeting    two seated figures (teacher left, visitor right) at a low table with a teapot and a cup;
             the visitor's words drift up as curls
  pour       close-up: a teapot pours into a tea bowl; the bowl fills, overflows, and tea spreads over the table
             options: "full": line where the bowl is full (default at+1), "stop": line where pouring stops (default at+3)
  empty      close-up: the same bowl, still full, then it empties and a soft light rises (the lesson)
             option: "drain": line where it empties (default at+2)
The closing ensō + red dot + seal starts at topic["close"], around the centre of the frame.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inklib import *

TOPIC = json.load(open("topic.json"))
SCENES = sorted(TOPIC.get("scenes") or [{"at": 0, "kind": "mountain"}], key=lambda s: s["at"])
SEED = sum(map(ord, TOPIC["id"]))
B3 = L(TOPIC["close"]); T_SEAL = T_END + 0.8
kr = np.random.default_rng(SEED)

def span(i):
    """start and end time of scene i (end = the next scene's start)."""
    a = 0.0 if SCENES[i]["at"] == 0 else L(SCENES[i]["at"]) - 0.25
    b = (L(SCENES[i + 1]["at"]) - 0.25) if i + 1 < len(SCENES) else DUR + 5
    return a, b
def first(kind):
    for i, s in enumerate(SCENES):
        if s["kind"] == kind: return span(i)
    return None
def scene(kind):
    return next(s for s in SCENES if s["kind"] == kind)
def line_t(i, end=False):
    i = max(0, min(len(LINES) - 1, i)); return E(i) if end else L(i)

# ---------- brush helpers ----------
def stroke(canvas, pts, al, w0, w1=None, p=1.0):
    """a brush line that tapers from w0 to w1 px (drawn at 4x subpixel), revealed up to fraction p."""
    pts = np.asarray(pts, np.float64); n = len(pts)
    m = int(round(n * max(0.0, min(1.0, p))))
    if m < 2 or al <= 0: return
    w1 = w0 if w1 is None else w1
    segs = 12
    for k in range(segs):
        a, b = k * (m - 1) // segs, (k + 1) * (m - 1) // segs + 1
        if b - a < 2: continue
        w = w0 + (w1 - w0) * (a / max(1, n - 1))
        cv2.polylines(canvas, [np.round(pts[a:b] * 4).astype(np.int32)], False, int(255 * min(al, 1)), max(1, int(round(w))), cv2.LINE_AA, 2)

def curve(*ctrl, n=120):
    """smooth path through control points (Catmull-Rom)."""
    P_ = np.asarray(ctrl, np.float64); P_ = np.vstack([P_[0], P_, P_[-1]]); out = []
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
        for s in np.linspace(0, 1, max(4, n // (len(P_) - 3)), endpoint=False):
            out.append(0.5 * (2 * p1 + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s + (-p0 + 3 * p1 - 3 * p2 + p3) * s ** 3))
    out.append(P_[-2]); return np.array(out)

def xf(pts, cx, cy, s, rot=0.0, ox=0.0, oy=0.0):
    """local -> frame: rotate about (ox, oy), scale, move to (cx, cy)."""
    p = np.asarray(pts, np.float64) - [ox, oy]; c, si = math.cos(rot), math.sin(rot)
    p = p @ np.array([[c, si], [-si, c]]); return p * s + [cx, cy]

FADE = (1 - sm(950, 1250, np.arange(H, dtype=np.float32)))[:, None].astype(np.float32)   # washes melt away downwards
def wash(A, poly, val):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(poly).astype(np.int32)], 255)
    m = cv2.GaussianBlur(m, (0, 0), 3).astype(np.float32) / 255 * val * FADE
    np.maximum(A, m, out=A)

def gold_add(cv, mask, w):
    if cv["gold"] is None: cv["gold"] = [np.zeros((H, W), np.float32), 1.0]
    np.maximum(cv["gold"][0], mask * w, out=cv["gold"][0])

# ---------- props (local coordinates, bowl rim centre at 0,0; teapot body centre at 0,0) ----------
RIM_RX, RIM_RY = 210, 36
BOWL = curve((-RIM_RX, 0), (-195, 95), (-150, 175), (-80, 214), (0, 222), (80, 214), (150, 175), (195, 95), (RIM_RX, 0), n=160)
def bowl_half_width(y):          # inner half-width of the bowl at height y (0 = rim, 222 = bottom)
    yy = BOWL[:, 1]; xx = np.abs(BOWL[:, 0]); o = np.argsort(yy)
    return float(np.interp(y, yy[o], xx[o]))
ANG = np.linspace(0, 2 * np.pi, 120)

def draw_bowl(cv, cx, cy, s, level, al, glow=0.0):
    """level 0 = empty, 1 = full to the rim."""
    if al <= 0: return
    if level > 0.01:
        ly = 214 - level * 210                   # tea surface height (local)
        hw = bowl_half_width(ly) * 0.97
        ys = np.linspace(ly, 214, 40); side = np.array([bowl_half_width(y) * 0.97 for y in ys])
        poly = np.vstack([np.stack([-side, ys], 1), np.stack([side[::-1], ys[::-1]], 1)])
        top = np.stack([hw * np.cos(ANG), ly + RIM_RY * (hw / RIM_RX) * np.sin(ANG)], 1)
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.round(xf(poly, cx, cy, s)).astype(np.int32)], 255)
        cv2.fillPoly(m, [np.round(xf(top, cx, cy, s)).astype(np.int32)], 255)
        gold_add(cv, cv2.GaussianBlur(m, (0, 0), 2).astype(np.float32) / 255, 0.55 * al)
        stroke(cv["thin"], xf(top[:61], cx, cy, s), 0.55 * al, 2)
    if glow > 0:
        m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(xf(BOWL, cx, cy, s)).astype(np.int32)], 255)
        gold_add(cv, cv2.GaussianBlur(m, (0, 0), 18).astype(np.float32) / 255, glow * al)
    stroke(cv["line"], xf(BOWL, cx, cy, s), al, max(2, 7 * s), max(2, 5 * s))
    rim = np.stack([RIM_RX * np.cos(ANG), RIM_RY * np.sin(ANG)], 1)
    stroke(cv["line"], xf(rim, cx, cy, s), al, max(2, 5 * s))
    foot = curve((-70, 214), (-66, 238), (66, 238), (70, 214), n=40)
    stroke(cv["line"], xf(foot, cx, cy, s), al, max(2, 5 * s))

POT_BODY = np.stack([118 * np.cos(ANG), 100 * np.sin(ANG)], 1)
POT_SPOUT = curve((-100, 35), (-150, 20), (-190, -25), (-225, -70), n=40)
POT_SPOUT2 = curve((-108, 70), (-165, 45), (-205, -10), (-238, -62), n=40)
POT_HANDLE = curve((100, -55), (160, -70), (185, -5), (150, 55), (108, 50), n=50)
POT_LID = curve((-60, -95), (-40, -118), (40, -118), (60, -95), n=30)
def spout_tip(cx, cy, s, rot): return xf([(-231, -66)], cx, cy, s, rot)[0]
def draw_teapot(cv, cx, cy, s, rot, al):
    if al <= 0: return
    for part, w in ((POT_BODY, 8), (POT_SPOUT, 6), (POT_SPOUT2, 6), (POT_HANDLE, 7), (POT_LID, 6)):
        stroke(cv["line"], xf(part, cx, cy, s, rot), al, max(2, w * s))
    k = xf([(0, -128)], cx, cy, s, rot)[0]
    cv2.circle(cv["line"], (int(k[0] * 4), int(k[1] * 4)), int(13 * s * 4), int(255 * al), -1, cv2.LINE_AA, 2)
    wash(cv["A"], xf(POT_BODY, cx, cy, s, rot), 0.10 * al)

def draw_figure(cv, cx, cy, s, al, p=1.0, heart=False):
    """the channel's seated one-line figure (inklib HALF_A/HALF_B), small, at (cx, cy)."""
    if al <= 0: return
    for half in (HALF_A, HALF_B):
        stroke(cv["line"], (half - C) * s + [cx, cy], al, 4, 3, p)
    if heart:
        h = np.array([cx, cy - 20 * s])
        cv2.circle(cv["red"], (int(h[0] * 4), int(h[1] * 4)), int(9 * 4), int(255 * al), -1, cv2.LINE_AA, 2)

# ---------- scenes ----------
RIDGE = curve((-30, 1180), (150, 900), (330, 560), (430, 690), (560, 800), (700, 560), (800, 430), (900, 600), (1110, 980), n=260)
RIDGE2 = curve((-30, 1060), (200, 940), (420, 980), (640, 900), (860, 960), (1110, 900), n=160)
PATH = curve((150, 1175), (330, 1100), (520, 1050), (650, 1005), (770, 950), (640, 870), (760, 790), (680, 700),
             (765, 615), (725, 545), (790, 480), n=600)          # switchback trail on the peak's face, up to the hut door
_seg = np.r_[0, np.cumsum(np.hypot(*np.diff(PATH, axis=0).T))]; PATH_S = _seg / _seg[-1]
def path_at(u):
    """point and walking direction at arc-length fraction u."""
    i = int(np.clip(np.searchsorted(PATH_S, u), 1, len(PATH) - 1))
    return PATH[i], (1 if PATH[i][0] >= PATH[i - 1][0] else -1), i

def fill(canvas, poly, al):
    cv2.fillPoly(canvas, [np.round(np.asarray(poly) * 4).astype(np.int32)], int(255 * min(al, 1)), cv2.LINE_AA, 2)
def traveller(cv, x, y, s, d, ph, al):
    """an ink traveller: straw hat, robe, bundle, staff. feet at (x, y), facing d (+1 right), step phase ph."""
    sw = math.sin(ph); bob = 2.5 * abs(math.cos(ph))
    def P_(pts): return np.array([[x + d * px * s, y + (py - bob * (py < -20)) * s] for px, py in pts])
    fill(cv["line"], P_([(-12, -80), (12, -80), (20, -24), (-18, -24)]), al)                     # robe
    fill(cv["line"], P_([(-36, -90), (0, -114), (36, -90), (0, -84)]), al)                       # straw hat
    c = P_([(-17, -66)])[0]; cv2.circle(cv["line"], (int(c[0] * 4), int(c[1] * 4)), int(11 * s * 4), int(255 * al), -1, cv2.LINE_AA, 2)   # bundle
    for k in (1, -1):                                                                           # legs, one step apart
        fx = 10 * sw * k
        stroke(cv["line"], P_([(3 * k, -26), (fx, -2)]), al, max(2, 5 * s))
        stroke(cv["line"], P_([(fx, -2), (fx + 6, -1)]), al, max(2, 4 * s))
    hand = P_([(12, -60)])[0]; foot = P_([(30 + 6 * sw, 0)])[0]                                  # staff swings with the step
    stroke(cv["line"], [hand + (foot - hand) * -0.35, foot], al, max(2, 3 * s))

HUT = np.array([[742, 440], [790, 398], [838, 440]], np.float64)
def sc_mountain(t, al, cv, a, b):
    p = float(sm(-3.6, 1.2, t - a))                           # almost fully drawn at frame 0
    stroke(cv["line"], RIDGE, al, 7, 3, p)
    wash(cv["A"], np.vstack([RIDGE, [[1110, 1300], [-30, 1300]]]), 0.07 * al * p)
    stroke(cv["thin"], RIDGE2, 0.7 * al, 3, 2, float(sm(-1.0, 2.6, t - a)))
    for k in range(3):                                         # mist
        y = 760 + k * 120; x0 = -200 + ((t * 22 + k * 300) % 1400)
        stroke(cv["thin"], [(x0, y), (x0 + 260, y + 4)], 0.35 * al, 3)
    cv2.circle(cv["thin"], (230 * 4, 300 * 4), 62 * 4, int(255 * 0.6 * al), 3, cv2.LINE_AA, 2)   # moon
    ha = al * float(sm(-0.6, 1.2, t - a))
    stroke(cv["line"], HUT, ha, 5)
    stroke(cv["line"], [(752, 440), (752, 476), (828, 476), (828, 440)], ha, 4)
    u = 0.42 + 0.58 * float(np.clip((t - a - 0.2) / max(1.0, b - a - 0.6), 0, 1))   # starts part-way up, reaches the door
    (x, y), d, i = path_at(u)
    j0 = int(np.searchsorted(PATH_S, 0.30))                                    # the trail, drawn ahead as a faint line
    stroke(cv["thin"], PATH[j0:], 0.30 * al * float(sm(-1.0, 1.0, t - a)), 2)
    stroke(cv["thin"], PATH[j0:i + 1], 0.55 * al, 3)                            # and darker where he has walked
    s_ = 0.95 - 0.45 * float(np.clip((1150 - y) / 700, 0, 1))                    # smaller as he climbs
    traveller(cv, x, y, s_, d, (t - a) * 7.5, al * float(1 - sm(b - 0.6, b - 0.2, t)))

CURLS = [(kr.random() * 3.0, kr.random() * 6.28, (kr.random() - 0.5) * 90) for _ in range(14)]
def sc_meeting(t, al, cv, a, b):
    e = t - a
    stroke(cv["line"], [(60, 1060), (1020, 1060)], al, 5, 3, float(sm(0, 1.0, e)))            # floor
    stroke(cv["line"], [(400, 990), (680, 990)], al, 7, 5, float(sm(0.3, 1.1, e)))           # low table
    for x in (420, 660): stroke(cv["line"], [(x, 990), (x, 1058)], al * float(sm(0.6, 1.2, e)), 5)
    fp = float(sm(0.2, 1.8, e))
    draw_figure(cv, 250, 860, 0.42, al, fp, heart=True)                                        # teacher
    draw_figure(cv, 830, 860, 0.42, al, fp)                                                    # visitor
    pot_t = sm(a + 2.5, a + 3.5, t) * (1 - sm(b - 1.0, b, t))                                 # teapot tilts to pour
    pot_x = 625 - 74 * pot_t; pot_y = 960 - 90 * pot_t                                                                    # lifted off the table to pour
    draw_teapot(cv, pot_x, pot_y, 0.30, -0.55 * pot_t, al * float(sm(0.8, 1.6, e)))
    draw_bowl(cv, 470, 952, 0.17, 0.5 * float(sm(a + 3.2, b, t)), al * float(sm(0.8, 1.6, e)))
    if pot_t > 0.6:                                                                            # small stream into the bowl
        tip = spout_tip(pot_x, pot_y, 0.30, -0.55 * pot_t)
        stroke(cv["line"], curve(tip, (tip[0] - 4, (tip[1] + 948) / 2), (478, 950), n=20), al * float(sm(0.6, 1.0, pot_t)), 2)
    for ts, ph, xo in CURLS:                                                                   # the visitor's words
        k = t - (a + 1.2 + ts * max(1.0, (b - a - 2) / 3))
        if 0 < k < 3.2:
            y = 660 - 80 * k; x = 830 + xo + 22 * math.sin(k * 2 + ph)
            th = np.linspace(0, 4.5 * np.pi, 70); r = 6 + 24 * th / (4.5 * np.pi)
            sp = np.stack([x + r * np.cos(th + ph), y + r * np.sin(th + ph)], 1)
            stroke(cv["thin"], sp, 0.85 * al * float(sm(0, 0.4, k) * (1 - sm(2.2, 3.2, k))), 3)

CUP = (540.0, 760.0)                  # bowl rim centre in the close-ups (inside the closing ensō)
TABLE_Y = CUP[1] + 240
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
LIGHT = np.exp(-(((_xx - CUP[0]) / 300) ** 2 + ((_yy - CUP[1] + 40) / 230) ** 2)).astype(np.float32); del _yy, _xx
DRIP_L = BOWL[BOWL[:, 0] < 0]; DRIP_R = BOWL[BOWL[:, 0] > 0][::-1]
def pour_state(t):
    """(level, overflow 0..1, stream on) for the pour scene."""
    a, b = first("pour"); sc = scene("pour")
    full_t = line_t(sc.get("full", sc["at"] + 1), end=True)
    stop_t = line_t(sc.get("stop", sc["at"] + 3)) + 0.3
    level = float(sm(a + 0.6, full_t, t)) ** 0.8
    over = float(sm(full_t - 0.1, stop_t + 1.5, t))
    return level, over, a + 0.5 < t < stop_t
def sc_pour(t, al, cv, a, b):
    e = t - a
    stroke(cv["line"], [(80, TABLE_Y), (1000, TABLE_Y)], al, 6, 4, float(sm(0, 0.8, e)))
    level, over, on = pour_state(t)
    if over > 0:                                                           # spill on the table
        rx, ry = 60 + 380 * over, 10 + 26 * over
        pud = np.stack([CUP[0] + rx * np.cos(ANG), TABLE_Y + 4 + ry * np.sin(ANG) * 0.6], 1)
        m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(pud).astype(np.int32)], 255)
        gold_add(cv, cv2.GaussianBlur(m, (0, 0), 3).astype(np.float32) / 255, 0.6 * al)
        stroke(cv["thin"], pud, 0.7 * al, 2)
        m = np.zeros((H, W), np.uint8)                                      # tea running over the rim and down the bowl
        for side, sx in ((DRIP_L, -1), (DRIP_R, 1)):
            pts = xf(side, *CUP, 1.0) + [sx * 8, 0]
            k = max(2, int(len(pts) * float(sm(0, 0.35, over))))
            cv2.polylines(m, [np.round(pts[:k]).astype(np.int32)], False, 255, 16, cv2.LINE_AA)
            stroke(cv["thin"], pts[:k] + [sx * 9, 0], 0.7 * al, 2)
        cv2.ellipse(m, (int(CUP[0]), int(CUP[1] - 4)), (RIM_RX + 6, RIM_RY + 8), 0, 180, 360, 255, -1, cv2.LINE_AA)   # brimming surface
        gold_add(cv, cv2.GaussianBlur(m, (0, 0), 2).astype(np.float32) / 255, 0.6 * al * float(sm(0, 0.15, over)))
    draw_bowl(cv, *CUP, 1.0, level, al)
    stop_t = line_t(scene("pour").get("stop", scene("pour")["at"] + 3)) + 0.3
    rot = -0.62 * float(sm(a + 0.1, a + 0.7, t)) * (1 - 0.8 * float(sm(stop_t, stop_t + 0.8, t)))
    draw_teapot(cv, 800, 420, 1.0, rot, al)
    if on:                                                                 # the stream
        tip = spout_tip(800, 420, 1.0, rot); ly = CUP[1] + 214 - level * 210
        st = curve(tip, (tip[0] - 25, (tip[1] + ly) / 2), (CUP[0] + 40, min(ly, CUP[1] + 10)), n=50)
        stroke(cv["line"], st, al * 0.9, 5, 3)

def sc_empty(t, al, cv, a, b):
    stroke(cv["line"], [(80, TABLE_Y), (1000, TABLE_Y)], al * (1 - float(sm(B3 - 0.5, B3 + 1.0, t))), 6, 4)
    sc = scene("empty"); d0 = line_t(sc.get("drain", sc["at"] + 2)) + 0.3
    drain = float(sm(d0, d0 + 3.0, t))
    pf = 1 - drain                                                          # the spill dries up too
    if pf > 0:
        rx, ry = 420 * pf, 28 * pf
        pud = np.stack([CUP[0] + rx * np.cos(ANG), TABLE_Y + 4 + ry * np.sin(ANG) * 0.6], 1)
        m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(pud).astype(np.int32)], 255)
        gold_add(cv, cv2.GaussianBlur(m, (0, 0), 3).astype(np.float32) / 255, 0.5 * al * pf)
    draw_bowl(cv, *CUP, 1.0, 1 - drain, al)
    lg = float(sm(d0 + 2.0, d0 + 4.5, t)) * al                             # a soft light rises from the empty bowl
    if lg > 0: gold_add(cv, LIGHT, 0.16 * lg)

KINDS = {"mountain": sc_mountain, "meeting": sc_meeting, "pour": sc_pour, "empty": sc_empty}

def render(f):
    t = f / FPS; z = 1 + 0.04 * t / DUR
    cv = {"thin": np.zeros((H, W), np.uint8), "line": np.zeros((H, W), np.uint8), "red": np.zeros((H, W), np.uint8),
          "A": np.zeros((H, W), np.float32), "gold": None}
    for i, s in enumerate(SCENES):
        a, b = span(i)
        al = float(sm(a - 0.35, a + 0.35, t) * (1 - sm(b - 0.35, b + 0.35, t))) if s["at"] else float(1 - sm(b - 0.35, b + 0.35, t))
        if al > 0.003: KINDS[s["kind"]](t, al, cv, a, b)
    if t > B3 - 0.3:                                                         # close: ensō around the bowl + red dot
        enso(cv["A"], t, 345, 44, math.radians(215), math.radians(330), float(sm(B3 - 0.1, B3 + 2.2, t)), 1.0, 4.1)
        dr = 11 * sm(B3 + 0.6, B3 + 1.0, t)
        cv2.circle(cv["red"], (int(CUP[0] * 4), int((CUP[1] + 120) * 4)), int(dr * 4), 255, -1, cv2.LINE_AA, 2)
    # camera: a slow push-in, applied to every layer
    M = np.float32([[z, 0, C[0] * (1 - z)], [0, z, C[1] * (1 - z)]])
    for k in ("thin", "line", "red"): cv[k] = cv2.warpAffine(cv[k], M, (W, H))
    cv["A"] = cv2.warpAffine(cv["A"], M, (W, H))
    gold = None
    if cv["gold"] is not None: gold = (cv2.warpAffine(cv["gold"][0], M, (W, H)), 1.0)
    return composite(t, f, cv["thin"], cv["line"], cv["red"], cv["A"], gold, T_SEAL, (255.0, 285.0), 1.0)

if __name__ == "__main__":
    main(render, sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != "still" else "reel.mp4")
