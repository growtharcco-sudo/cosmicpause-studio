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
  rain_road  two hatted monks walk a muddy road in heavy rain
  crossing   they stop at a muddy crossing where a young woman (red umbrella) cannot get over
  carry      one monk lifts her, carries her across the mud, sets her down; the other watches
  walk_on    the monks walk on while the sun crosses the sky to the moon; a knot of thought grows over the second
  temple     night at a temple: two seated figures; the second bursts out (jagged strokes) until "calm"
             (default topic["turn"]); a faint ghost of the woman on his back from "ghost" (default turn+1)
  letgo      a seated figure alone; the thought bubble dissolves into rising red petals from "release" (default at+1)
             option "memory": "woman" (default) or "words"
  today_desk  "you, today": an office; a sharp remark flies from a colleague at "hit" (default at+1) into a thought bubble
             over the person at the desk; the colleague leaves at "gone" (default at+2)
  insult      the Buddha and the angry brahman: insults ("throw" line) stop in the air unaccepted; from "back" they go
             back to the brahman (use the kind again later in the story for the return)
  offer       a host offers food to guests, who decline ("refuse" line); it stays the host's
  today_comment "you, today": a cruel comment (option "remark") from the phone stops short; from "refuse" it drifts away
  elephant    blind people each touch one part of a faint elephant ("touch" line), each says what it is ("says"),
             they shout and fight ("fight"), then the whole elephant appears ("whole")
  today_dinner "you, today": two people argue at dinner; each holds half a circle ("pieces"); halves join ("join")
  nap         the sage asleep under a willow; a butterfly rises from his sleep at "dream" (default at+1)
  dream       he is a butterfly over a sunlit meadow of flowers
  wake        he wakes; a butterfly settles on the willow; thought bubbles at "ask" and "ask2" (default at+2, at+3)
  today_labels "you, today": a person at a mirror; "labels" [{"text", "word"}] stick to them on "labels_line"
  letgo       option "petal": "butterfly" releases butterflies instead of petals
  saiweng     "The old man lost his horse" (Huainanzi 18) in one frontier scene: options "runs", "back", "ride" (the son
             falls on the word "fell"), "war", "dead", "safe" (line indices) and "talk" (speech bubbles)
  today_news  "you, today": bad news on a laptop, then the verdict (option "remark") in a thought bubble
  today_cafe  "you, today": asking a friend for advice and cutting in with "...but"; each "but" bubble fills your
             coffee cup to the brim, then the friend's advice falls as golden drops and spills over: nothing more fits. options: "ask" line (default at+1), "buts" line (default at+2; the 2nd and 3rd
             come on the next line), "but_words" (3 short texts)
  today_night the remark follows them: shower, traffic, then awake in bed at 2 a.m. (shots change on the words
             "traffic" and "bed" of its line); from "split" (default at+1) the one who said it sleeps peacefully above
  today_desk options: "remark" (the words, default "Is this your best?"), "hit_word" (default "comment")
  two_arrows "The Arrow" (Sallatha Sutta, SN 36.6): first arrow ("first" line) strikes a person;
             second arrow ("second" line) aims from their own mind until "drop" (line), when it falls harmlessly.
  cradle, seed_ask, doors   "Kisa Gotami": the empty cradle; the Buddha asks for a mustard seed; door to door, each home has lost someone
  today_windows "you, today": one lit window at night, then ("others" line) window after window lights up
  together   closing: others appear beside the sitting figure ("join" line)
  empty_boat "The Empty Boat" (Zhuangzi, ch. 20): an empty boat bumps yours ("bump1") calmly;
             a second boat with someone inside ("person2", "bump2") sparks shouting ("shout") until "calm".
  lute       "Sona Sutta" (AN 6.55): a lute appears ("lute"); strings pulled too tight ("tight"), too loose
             ("loose"), then tuned in golden harmony ("tuned").
  raft       "Alagaddupama Sutta" (MN 22): traveller crosses a river on a reed raft ("build", "cross"), tries
             to hoist it onto his back ("lift"), then leaves it on the shore ("leave").
  broken_pail "No Water, No Moon" (101 Zen Stories, #29): moonlit night; a bamboo-bound water pail holds a
             reflected moon until "break" (line), when the bottom falls out and water spills.
  great_waves "Great Waves" (101 Zen Stories, #8): wrestler O-nami sits in a temple ("fear"); from "wave"
             and "flood", rolling ocean waves rise across the temple until "calm" dawn.
  useless_tree "The Useless Tree" (Zhuangzi, ch. 4): a vast, gnarled oak stands untouched ("walk_past"
             line: carpenter walks off dismissing it); from "dream", useful timber trees become stumps
             while golden shade warms the untouched oak.
  real_miracle "The Real Miracle" (101 Zen Stories, #80): Bankei sits quietly while a boasting priest
             describes writing across a river ("trick" line); at "eat", the flashy trick fades into
             a simple steaming tea bowl and golden calm.
  giver_thankful "The Giver Should Be Thankful" (101 Zen Stories, #53): a merchant sets a heavy
             sack of gold before master Seisetsu ("give" line) and fumes waiting for thanks
             ("hint" line) until Seisetsu's calm reply ("turn") warms the scene in gold.
  first_principle "The First Principle" (101 Zen Stories, #19): calligrapher Kosen paints sheet
             after sheet under a critic's eye ("pile" line); once the critic steps out ("free" line),
             one unguarded brushstroke glows like a masterpiece.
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
def traveller(cv, x, y, s, d, ph, al, bundle=True, staff=True):
    """an ink traveller: straw hat, robe, bundle, staff. feet at (x, y), facing d (+1 right), step phase ph."""
    sw = math.sin(ph); bob = 2.5 * abs(math.cos(ph))
    def P_(pts): return np.array([[x + d * px * s, y + (py - bob * (py < -20)) * s] for px, py in pts])
    fill(cv["line"], P_([(-12, -80), (12, -80), (20, -24), (-18, -24)]), al)                     # robe
    fill(cv["line"], P_([(-36, -90), (0, -114), (36, -90), (0, -84)]), al)                       # straw hat
    if bundle: c = P_([(-17, -66)])[0]; cv2.circle(cv["line"], (int(c[0] * 4), int(c[1] * 4)), int(11 * s * 4), int(255 * al), -1, cv2.LINE_AA, 2)   # bundle
    for k in (1, -1):                                                                           # legs, one step apart
        fx = 10 * sw * k
        stroke(cv["line"], P_([(3 * k, -26), (fx, -2)]), al, max(2, 5 * s))
        stroke(cv["line"], P_([(fx, -2), (fx + 6, -1)]), al, max(2, 4 * s))
    if staff:
        hand = P_([(12, -60)])[0]; foot = P_([(30 + 6 * sw, 0)])[0]                              # staff swings with the step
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

# ---------- "Muddy Road": two monks, the rain, the woman at the crossing, the temple at night ----------
ROAD_Y = 1130
def woman(cv, x, y, s, al, rot=0.0, umbrella=True, ink="line"):
    """a young woman in a kimono with a red paper umbrella. feet at (x, y); rot turns her about her middle."""
    if al <= 0: return
    T = lambda pts: xf(pts, x, y - 45 * s, s, rot, 0, -45)
    fill(cv[ink], T([(-11, -74), (11, -74), (17, -30), (24, -2), (-24, -2), (-17, -30)]), al)   # kimono
    stroke(cv["red"], T([(-14, -46), (14, -46)]), 0.8 * al, max(2, 7 * s))                       # obi (sash)
    for c_, r_ in (((0, -86), 10), ((5, -99), 6)):                                                 # head, hair bun
        c = T([c_])[0]; cv2.circle(cv[ink], (int(c[0] * 4), int(c[1] * 4)), int(r_ * s * 4), int(255 * al), -1, cv2.LINE_AA, 2)
    if umbrella:                                                                                    # stays upright even when carried
        top = T([(10, -60)])[0] + np.array([0, -62 * s])
        dome = np.array([[top[0] + 46 * s * math.cos(q), top[1] - 26 * s * math.sin(q)] for q in np.linspace(0, math.pi, 30)])
        fill(cv["red"], np.vstack([dome, [[top[0] - 46 * s, top[1] + 4 * s]]]), 0.85 * al)
        stroke(cv[ink], [top + [0, -26 * s], T([(10, -50)])[0]], al, max(2, 3 * s))

def memory(cv, x, y, s, al, content="woman"):
    """a thought bubble over a head at (x, y) holding what is still on the mind: "woman" (red umbrella) or "words" (the remark)."""
    if al <= 0: return
    cy = y - 150 * s; rx = 120 * s
    if content == "words":
        ws = 0.75 * s; rx = max(rx, (text_mask(REMARK(), int(44 * ws)).shape[1] / 2 + 30 * ws) * 1.32 + 24 * s)
    stroke(cv["thin"], np.stack([x + rx * np.cos(ANG), cy + 105 * s * np.sin(ANG)], 1), 0.8 * al, 3)
    for k, r in ((0, 16), (1, 10)):
        c = (x - 30 * s - 22 * k * s, y - 30 * s + 26 * k * s)
        stroke(cv["thin"], np.stack([c[0] + r * s * np.cos(ANG), c[1] + r * s * np.sin(ANG)], 1), 0.8 * al, 3)
    if content == "words": speech(cv, x, cy, 0.75 * s, al, REMARK(), None, jag=True)
    else: woman(cv, x, cy + 70 * s, 1.15 * s, al, ink="thin")

def REMARK():
    """the words in the "you, today" thought bubble (option "remark" on whichever scene sets it)."""
    sc = next((x for x in SCENES if "remark" in x), {})
    return sc.get("remark", "Is this your best?")

def word_t(line, prefix, default=None):
    """when the voice says the first word of `line` starting with `prefix` (falls back to the line start)."""
    for w in WORDS:
        if w["line"] == line and w["w"].lower().strip('"\'.,!?').startswith(prefix): return w["t"]
    return line_t(line) if default is None else default

def eye(cv, hx, hy, s, d, open_=True):
    """a face for the round ink heads: an open eye (a paper-coloured dot) or a closed one (a small curve)."""
    ex, ey = hx + d * 7 * s, hy - 3 * s
    if open_: cv2.circle(cv["line"], (int(ex * 4), int(ey * 4)), int(3.6 * s * 4), 0, -1, cv2.LINE_AA, 2)
    else: cv2.ellipse(cv["line"], (int(ex * 4), int(ey * 4)), (int(5 * s * 4), int(3 * s * 4)), 0, 10, 170, 0, max(1, int(2.2 * s)), cv2.LINE_AA, 2)

def rain(cv, t, al, n=90):
    for k in range(n):
        x = (kr_rain[k, 0] * 1300 - 100 + t * 60) % 1300 - 110; y = (kr_rain[k, 1] * 2000 + t * 900) % 2000 - 60
        stroke(cv["thin"], [(x, y), (x - 9, y + 46)], 0.45 * al * kr_rain[k, 2], 2)
kr_rain = np.random.default_rng(SEED + 7).random((120, 3)) * [1, 1, 0.6] + [0, 0, 0.4]

MUD = (590, 820)                                                    # the muddy crossing, x from .. to
def road(cv, t, al, e, mud=0.0, ripples=True):
    stroke(cv["line"], [(-20, ROAD_Y), (1100, ROAD_Y)], al, 5, 3, float(sm(-3.0, 0.5, e)))
    stroke(cv["thin"], [(-20, ROAD_Y + 70), (1100, ROAD_Y + 58)], 0.5 * al, 3)
    for k, (px, w) in enumerate(((140, 60), (360, 90), (930, 70))):                  # puddles with rain rings
        stroke(cv["thin"], np.stack([px + w * np.cos(ANG), ROAD_Y + 30 + 8 * np.sin(ANG)], 1), 0.45 * al, 2)
        if ripples:
            r = (t * 0.9 + k * 0.37) % 1
            stroke(cv["thin"], np.stack([px + w * 0.6 * r * np.cos(ANG), ROAD_Y + 30 + 5 * r * np.sin(ANG)], 1), 0.5 * al * (1 - r), 2)
    if mud > 0:
        cx, rx = (MUD[0] + MUD[1]) / 2, (MUD[1] - MUD[0]) / 2
        fill(cv["thin"], np.stack([cx + rx * np.cos(ANG), ROAD_Y + 4 + 22 * np.abs(np.sin(ANG)) * (np.sin(ANG) > 0)], 1), 0.5 * al * mud)
        for k in range(4): stroke(cv["thin"], [(MUD[0] + 30 + k * 55, ROAD_Y + 8 + k * 4), (MUD[0] + 90 + k * 55 + 30 * (k % 2), ROAD_Y + 8 + k * 4)], 0.75 * al * mud, 3)
        for k in range(5): stroke(cv["thin"], curve((MUD[0] + 20 + k * 48, ROAD_Y + 2), (MUD[0] + 34 + k * 48, ROAD_Y - 8 - 4 * (k % 2)), (MUD[0] + 50 + k * 48, ROAD_Y + 2), n=12), 0.8 * al * mud, 3)

MONK_S = 1.6
def sc_rain_road(t, al, cv, a, b):
    e = t - a; u = float(np.clip(e / max(1.0, b - a - 0.4), 0, 1))
    road(cv, t, al, e); rain(cv, t, al)
    for x0, x1 in ((210, 400), (60, 250)):                       # Tanzan ahead, Ekido behind, walking right
        traveller(cv, x0 + (x1 - x0) * u, ROAD_Y, MONK_S, 1, e * 6.5, al)

def sc_crossing(t, al, cv, a, b):
    e = t - a
    road(cv, t, al, e + 3, mud=float(sm(0, 1.2, e))); rain(cv, t, al)
    stop = float(sm(0, 0.8, e))                                    # the monks walk the last steps and stop
    traveller(cv, 400 + 20 * stop, ROAD_Y, MONK_S, 1, 0 if stop > 0.99 else e * 6.5, al)
    traveller(cv, 250 + 10 * stop, ROAD_Y, MONK_S, 1, 0 if stop > 0.99 else e * 6.5, al)
    woman(cv, 545, ROAD_Y, MONK_S, al * float(sm(0.2, 1.2, e)))

def sc_carry(t, al, cv, a, b):
    e = t - a; D = max(2.0, b - a - 0.4)
    road(cv, t, al, e + 3, mud=1.0); rain(cv, t, al)
    traveller(cv, 260, ROAD_Y, MONK_S, 1, 0, al)                    # Ekido watches
    lift = float(sm(0.3, 1.1, e)); go = float(sm(1.1, D - 1.0, e)); down = float(sm(D - 1.0, D - 0.3, e))
    x = 450 + 390 * go
    traveller(cv, x, ROAD_Y, MONK_S, 1, e * 5.5 if 0 < go < 1 else 0, al)
    if lift < 1: woman(cv, 545, ROAD_Y, MONK_S, al * (1 - lift))                     # she stands at the edge of the mud...
    held = lift * (1 - down)
    if held > 0: carried(cv, x + 24 * MONK_S, ROAD_Y - 52 * MONK_S, MONK_S, al * held)   # ...is carried across...
    if down > 0: woman(cv, x + 75, ROAD_Y, MONK_S, al * down)                         # ...and set down on the far side

def carried(cv, x, y, s, al):
    """the woman held in his arms: sitting across them, legs over his arm, umbrella still up. hip at (x, y)."""
    T = lambda pts: np.asarray(pts, np.float64) * s + [x, y]
    fill(cv["line"], T([(-7, 2), (7, 2), (-2, -38), (-16, -36)]), al)                          # upper body, leaning on him
    fill(cv["line"], T([(-6, -8), (26, -12), (36, 22), (25, 25), (19, 6), (-6, 10)]), al)      # kimono over his arm
    stroke(cv["red"], T([(-12, -16), (3, -16)]), 0.8 * al, max(2, 6 * s))                      # obi
    for c_, r_ in (((-12, -48), 10), ((-19, -59), 6)):
        c = T([c_])[0]; cv2.circle(cv["line"], (int(c[0] * 4), int(c[1] * 4)), int(r_ * s * 4), int(255 * al), -1, cv2.LINE_AA, 2)
    top = T([(-2, -98)])[0]
    dome = np.array([[top[0] + 46 * s * math.cos(q), top[1] - 26 * s * math.sin(q)] for q in np.linspace(0, math.pi, 30)])
    fill(cv["red"], np.vstack([dome, [[top[0] - 46 * s, top[1] + 4 * s]]]), 0.85 * al)
    stroke(cv["line"], [top + [0, -26 * s], T([(-4, -30)])[0]], al, max(2, 3 * s))

def sc_walk_on(t, al, cv, a, b):
    e = t - a; u = float(np.clip(e / max(1.0, b - a - 0.3), 0, 1))
    stroke(cv["line"], curve((-20, 1180), (300, 1150), (700, 1165), (1100, 1140), n=60), al, 4, 3)
    q = math.pi * (0.95 - 0.9 * u)                                   # sun crosses the sky... and the moon follows
    sx, sy = 540 + 430 * math.cos(q), 820 - 420 * math.sin(q)
    cv2.circle(cv["thin"], (int(sx * 4), int(sy * 4)), 50 * 4, int(255 * 0.65 * al * (1 - u)), 3, cv2.LINE_AA, 2)
    mx, my = 160 + 120 * u, 420 - 60 * u
    cv2.circle(cv["thin"], (int(mx * 4), int(my * 4)), 46 * 4, int(255 * 0.65 * al * float(sm(0.55, 0.95, u))), 3, cv2.LINE_AA, 2)
    wash(cv["A"], np.array([[-20, -20], [1100, -20], [1100, 1150], [-20, 1150]]), 0.05 * al * u)       # evening falls
    for k, (x0, x1) in enumerate(((260, 860), (110, 680))):
        x = x0 + (x1 - x0) * u; y = 1158 - 10 * (x / 1080)
        traveller(cv, x, y, 1.1, 1, e * 6.5, al)
        if k == 1:                                                   # Ekido's thoughts: a knot that keeps growing
            th = np.linspace(0, 7 * np.pi * (0.3 + 0.7 * u), 160); r = 6 + (10 + 26 * u) * np.sin(th * 1.7 + 1) ** 2
            knot = np.stack([x + r * np.cos(th * 2.3), y - 175 - (8 + 18 * u) + r * np.sin(th * 3.1)], 1)
            stroke(cv["thin"], knot, 0.8 * al, 2)

ROOF = curve((150, 500), (330, 420), (540, 370), (750, 420), (930, 500), n=120)
def sc_temple(t, al, cv, a, b):
    e = t - a; sc = scene("temple")
    turn = line_t(sc.get("calm", TOPIC.get("turn", sc["at"] + 2))); ghost_t = line_t(sc.get("ghost", TOPIC.get("turn", sc["at"] + 2) + 1))
    stroke(cv["line"], ROOF, al, 8, 5, float(sm(0, 1.0, e)))                                  # the lodging temple
    stroke(cv["line"], [(200, 510), (880, 510)], al * float(sm(0.3, 1.2, e)), 5)
    for x in (230, 850): stroke(cv["line"], [(x, 510), (x, 1060)], al * float(sm(0.6, 1.4, e)), 6)
    stroke(cv["line"], [(80, 1060), (1000, 1060)], al, 5, 3, float(sm(0, 1.0, e)))
    cv2.circle(cv["thin"], (900 * 4, 250 * 4), 48 * 4, int(255 * 0.6 * al), 3, cv2.LINE_AA, 2)   # night
    fp = float(sm(0.3, 1.8, e))
    draw_figure(cv, 380, 905, 0.38, al, fp, heart=t > turn)                                   # Tanzan, calm
    draw_figure(cv, 720, 905, 0.38, al, fp)                                                   # Ekido
    rage = float(sm(a + 0.8, a + 1.6, t) * (1 - sm(turn, turn + 1.0, t)))                     # his outburst: jagged strokes
    for k in range(9):
        ph = (t * 1.6 + k / 9) % 1; ang = -math.pi / 2 + (k - 4) * 0.28
        r0 = 95 + 60 * ph; zig = [(720 + (r0 + 9 * j) * math.cos(ang) + (7 if j % 2 else -7) * math.sin(ang),
                                   850 + (r0 + 9 * j) * math.sin(ang) * 0.8) for j in range(5)]
        stroke(cv["thin"], zig, 0.85 * al * rage * (1 - ph), 3)
    g = float(sm(ghost_t - 0.2, ghost_t + 1.2, t))                                             # "are you still carrying her?"
    if g > 0: memory(cv, 735, 805, 0.8, al * g)

# ---------- "you, today": the same lesson in a modern life ----------
SPIKES = np.array([[math.cos(q) * (1.0 if k % 2 == 0 else 0.62), math.sin(q) * (0.72 if k % 2 == 0 else 0.45)]
                   for k, q in enumerate(np.linspace(0, 2 * np.pi, 19)[:-1])])
def sharp(cv, x, y, s, al):
    """a jagged speech bubble with a red scribble inside: one sharp remark."""
    if al <= 0: return
    pts = SPIKES * 70 * s + [x, y]
    fill(cv["red"], SPIKES * 52 * s + [x, y], 0.25 * al)
    stroke(cv["line"], np.vstack([pts, pts[:1]]), al, max(2, 4 * s))
    stroke(cv["red"], [(x - 34 * s, y - 4 * s), (x - 18 * s, y - 16 * s), (x - 4 * s, y + 6 * s), (x + 12 * s, y - 14 * s), (x + 30 * s, y + 2 * s)], al, max(2, 5 * s))

def person_sit(cv, x, y, s, al, slump=0.0, d=1, desk=True):
    """a modern person on a chair (at a desk with a laptop if desk), side view facing d (+1 right), feet at (x, y)."""
    if al <= 0: return
    T = lambda pts: np.array([[x + d * px * s, y + py * s] for px, py in pts])
    lean = 10 * slump
    stroke(cv["line"], T([(-34, -62), (12, -62)]), al, max(2, 4 * s))                                  # chair
    stroke(cv["line"], T([(-34, -62), (-40, -140)]), al, max(2, 4 * s))
    for cx_ in (-30, 8): stroke(cv["line"], T([(cx_, -62), (cx_, 0)]), al, max(2, 3 * s))
    fill(cv["line"], T([(-24, -66), (10, -66), (8 + lean, -128), (-18 + lean, -132)]), al)           # body
    fill(cv["line"], T([(-20, -78), (36, -78), (36, -64), (-20, -64)]), al)                            # thighs
    fill(cv["line"], T([(26, -74), (37, -74), (39, -2), (28, -2)]), al)                                # shins
    stroke(cv["line"], T([(28, -2), (46, -2)]), al, max(2, 5 * s))
    h = T([(-2 + lean * 1.4, -150 + 6 * slump)])[0]
    cv2.circle(cv["line"], (int(h[0] * 4), int(h[1] * 4)), int(17 * s * 4), int(255 * al), -1, cv2.LINE_AA, 2)
    eye(cv, h[0], h[1], s, d)
    stroke(cv["line"], T([(0 + lean, -122), (34, -98), (62, -102)]), al, max(2, 6 * s))               # arm on the table
    if not desk: return
    stroke(cv["line"], T([(52, -104), (190, -104)]), al, max(2, 6 * s))                                # desk
    stroke(cv["line"], T([(180, -104), (180, 0)]), al, max(2, 5 * s))
    stroke(cv["line"], T([(72, -106), (126, -106)]), al, max(2, 4 * s))                                # laptop
    stroke(cv["line"], T([(126, -106), (110, -152)]), al, max(2, 4 * s))

def person_stand(cv, x, y, s, d, al):
    """a modern person standing, facing d (-1 = left), one arm out as they speak."""
    if al <= 0: return
    T = lambda pts: np.array([[x + d * px * s, y + py * s] for px, py in pts])
    fill(cv["line"], T([(-15, -136), (15, -136), (17, -62), (-17, -62)]), al)
    for k in (-1, 1): stroke(cv["line"], T([(8 * k, -64), (9 * k, -2)]), al, max(2, 7 * s))
    h = T([(0, -156)])[0]
    cv2.circle(cv["line"], (int(h[0] * 4), int(h[1] * 4)), int(17 * s * 4), int(255 * al), -1, cv2.LINE_AA, 2)
    eye(cv, h[0], h[1], s, d)
    stroke(cv["line"], T([(10, -126), (34, -108), (52, -116)]), al, max(2, 6 * s))

def sc_today_desk(t, al, cv, a, b):
    """an office: a colleague's remark (real words) flies to the person at the desk, then stays in a thought bubble."""
    e = t - a; sc = scene("today_desk"); hl = sc.get("hit", sc["at"] + 1)
    hit = word_t(hl, sc.get("hit_word", "comment")) + 0.2; gone = line_t(sc.get("gone", sc["at"] + 2))
    say = hit - 1.4                                                                # the colleague says it, then it flies
    stroke(cv["line"], [(40, 1120), (1040, 1120)], al, 5, 3, float(sm(-1.0, 0.8, e)))
    stroke(cv["thin"], [(620, 470), (960, 470), (960, 710), (620, 710), (620, 470)], 0.5 * al, 3, None, float(sm(-0.6, 1.0, e)))  # office window
    stroke(cv["thin"], [(790, 470), (790, 710)], 0.5 * al, 2)
    person_sit(cv, 230, 1120, 2.0, al, slump=float(sm(hit + 0.3, hit + 1.5, t)))
    person_stand(cv, 860, 1120, 2.0, -1, al * float(sm(-0.6, 0.4, e)) * (1 - float(sm(gone, gone + 1.2, t))))
    fly = float(sm(hit - 0.2, hit + 0.8, t)); hx, hy = 230 + 2 * 2.0, 1120 - 150 * 2.0
    if say - 0.2 < t and fly < 1:                                                  # the remark: spoken, then flying across
        sx = 690 + (hx + 120 - 690) * fly; sy = 700 - 60 * math.sin(math.pi * fly) + (hy - 190 - 700) * fly
        speech(cv, sx, sy, 1.0 - 0.25 * fly, al * float(sm(say - 0.2, say + 0.1, t)) * (1 - float(sm(0.8, 1.0, fly))), REMARK(), (0.6, 1) if fly < 0.05 else None, jag=True)
    if t > hit + 0.5:                                                              # ...and stays with them
        memory(cv, hx + 20, hy - 10, 0.9, al * float(sm(hit + 0.5, hit + 1.0, t)), "words")

from fonts import font as _font
_TXT = {}
def text_mask(txt, size):
    """ink text (Libre Baskerville italic) as a float mask, cached."""
    k = (txt, size)
    if k not in _TXT:
        f = _font("semibold-italic", size); x0, y0, x1, y1 = f.getbbox(txt)
        im = Image.new("L", (x1 - x0 + 4, y1 - y0 + 4), 0); ImageDraw.Draw(im).text((2 - x0, 2 - y0), txt, font=f, fill=255)
        _TXT[k] = np.asarray(im)
    return _TXT[k]
def put_text(canvas, txt, cx, cy, size, al):
    m = text_mask(txt, size); h, w = m.shape; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    if al <= 0 or x0 < 0 or y0 < 0 or x0 + w > W or y0 + h > H: return
    np.maximum(canvas[y0:y0 + h, x0:x0 + w], (m * min(al, 1)).astype(np.uint8), out=canvas[y0:y0 + h, x0:x0 + w])

def speech(cv, x, y, s, al, txt=None, tail=(0, 1), jag=False):
    """a speech bubble centred at (x, y), sized to its text; tail points toward the speaker (dx, dy); jag = an outburst."""
    if al <= 0: return
    size = int(44 * s)
    tw = text_mask(txt, size).shape[1] if txt and txt != "..." else 90 * s
    rx, ry = tw / 2 + 30 * s, 46 * s
    if jag:
        q = np.linspace(0, 2 * np.pi, 29)[:-1]; r = np.where(np.arange(28) % 2 == 0, 1.32, 1.0)
        pts = np.stack([x + rx * r * np.cos(q), y + ry * r * np.sin(q)], 1)
    else: pts = np.stack([x + rx * np.cos(ANG), y + ry * np.sin(ANG)], 1)
    stroke(cv["line"], np.vstack([pts, pts[:1]]), al, max(2, 4 * s))
    if tail is not None:
        tx, ty = tail; base = np.array([x + 0.4 * rx * tx, y + ry * ty * (1.25 if jag else 0.95)])
        stroke(cv["line"], [base - [12 * s, 0], base + [24 * s * tx, 28 * s * ty], base + [12 * s, 0]], al, max(2, 4 * s))
    if txt == "...":
        for k in (-1, 0, 1): cv2.circle(cv["line"], (int((x + 26 * k * s) * 4), int(y * 4)), int(6 * s * 4), int(255 * al), -1, cv2.LINE_AA, 2)
    elif txt: put_text(cv["red" if jag else "line"], txt, x, y, size, al)

def coffee_cup(cv, x, y, s, level, over, al):
    """a café cup on the table (base at y): fills with coffee (gold), then overflows onto the table."""
    body = np.array([(-34, -70), (-28, -6), (28, -6), (34, -70)], np.float64)
    if level > 0.01:
        top = -6 - 62 * min(level, 1)
        poly = np.array([(-30 + 4 * (1 - min(level, 1)), top), (-28, -6), (28, -6), (30 - 4 * (1 - min(level, 1)), top)])
        m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(poly * s + [x, y]).astype(np.int32)], 255)
        gold_add(cv, cv2.GaussianBlur(m, (0, 0), 1.5).astype(np.float32) / 255, 0.7 * al)
    if over > 0:
        m = np.zeros((H, W), np.uint8)
        for sx in (-1, 1):
            k = float(sm(0, 0.4, over)); cv2.line(m, (int(x + sx * 37 * s), int(y - 70 * s)), (int(x + sx * (37 - 6 * k) * s), int(y - 70 * s + 64 * s * k)), 255, max(2, int(7 * s)), cv2.LINE_AA)
        rx = (40 + 150 * over) * s
        cv2.ellipse(m, (int(x), int(y - 3)), (int(rx), int(8 + 10 * over)), 0, 0, 360, 255, -1, cv2.LINE_AA)
        k2 = float(sm(0.4, 1.0, over)); ex = x + rx                                                 # and drips off the table edge
        if k2 > 0: cv2.line(m, (int(ex - 4), int(y)), (int(ex - 2), int(y + 160 * k2)), 255, max(2, int(6 * s)), cv2.LINE_AA)
        cv2.ellipse(m, (int(x), int(y - 70 * s)), (int(36 * s), int(8 * s)), 0, 0, 360, 255, -1, cv2.LINE_AA)
        gold_add(cv, cv2.GaussianBlur(m, (0, 0), 2).astype(np.float32) / 255, 0.85 * al)
        stroke(cv["thin"], np.stack([x + rx * np.cos(ANG), y - 3 + (8 + 10 * over) * np.sin(ANG)], 1), 0.7 * al, 2)
    stroke(cv["line"], body * s + [x, y], al, max(2, 5 * s))
    stroke(cv["line"], np.stack([x + 34 * s * np.cos(ANG), y - 70 * s + 7 * s * np.sin(ANG)], 1), al, max(2, 4 * s))
    stroke(cv["line"], curve((30, -58), (52, -52), (50, -26), (29, -20), n=20) * s + [x, y], al, max(2, 5 * s))
    stroke(cv["line"], [(x - 50 * s, y), (x + 50 * s, y)], al, max(2, 4 * s))

def sc_today_cafe(t, al, cv, a, b):
    """you ask a friend for advice, then answer every reply with "...but" - each "but" pours into your cup until it overflows."""
    e = t - a; sc = scene("today_cafe")
    ask = line_t(sc.get("ask", sc["at"] + 1)); b1 = line_t(sc.get("buts", sc["at"] + 2)); b2 = line_t(sc.get("buts", sc["at"] + 2) + 1)
    buts = sc.get("but_words", ["Yeah, but...", "I know, but...", "No, but..."])
    stroke(cv["line"], [(40, 1120), (1040, 1120)], al, 5, 3, float(sm(-1.0, 0.8, e)))
    stroke(cv["thin"], np.stack([880 + 46 * np.cos(ANG), 470 + 46 * np.sin(ANG)], 1), 0.5 * al, 3)   # café lamp
    stroke(cv["thin"], [(880, 300), (880, 424)], 0.5 * al, 2)
    S_ = 2.4; TY = 1120 - 104 * S_                                                              # bigger: people fill the frame
    stroke(cv["line"], [(380, TY), (700, TY)], al, 8, 6)                                          # round table
    stroke(cv["line"], [(540, TY), (540, 1118)], al, 7); stroke(cv["line"], [(460, 1118), (620, 1118)], al, 7)
    person_sit(cv, 230, 1120, S_, al, d=1, desk=False)                                            # the friend (left)
    person_sit(cv, 850, 1120, S_, al, d=-1, desk=False, slump=-0.3)                               # you (right)
    bl = sc.get("buts", sc["at"] + 2)                                                             # each bubble pops as the voice says "...but"
    times = [w["t"] - 0.35 for w in WORDS if w["line"] in (bl, bl + 1) and w["w"].lower().startswith("but")][:3] or [b1 + 0.2, b2 + 0.1, b2 + 1.0]
    fill_ = sum(float(sm(tb + 0.6, tb + 1.0, t)) for tb in times) / len(times)
    pour0 = times[-1] + 1.2                                                                        # then the friend's advice pours in...
    over = float(sm(pour0 + 0.5, pour0 + 2.2, t))                                                 # ...and spills: nothing more fits
    coffee_cup(cv, 630, TY, 1.4, 0.15 + 0.85 * fill_, over, al)                                   # your cup
    coffee_cup(cv, 450, TY, 1.4, 0.5, 0, al)
    speech(cv, 720, 560, 1.0, al * float(sm(ask - 0.1, ask + 0.3, t) * (1 - sm(min(ask + 2.6, times[0] - 0.9), min(ask + 3.0, times[0] - 0.6), t))), "What do I do?", (0.6, 1))
    speech(cv, 260, 600, 1.0, al * float(sm(pour0 - 0.5, pour0 - 0.3, t)), "...", (-0.4, 1))   # the friend speaks again
    if t > pour0:                                                                                  # their words fall as golden drops
        m = np.zeros((H, W), np.uint8)
        for j in range(9):
            u = ((t - pour0) * 0.9 + j / 9) % 1
            if t - pour0 < 0.6 and u > (t - pour0) / 0.6: continue
            px_ = 300 + (630 - 300) * u; py_ = 650 - 160 * math.sin(math.pi * u) + (TY - 110 - 650) * u
            cv2.circle(m, (int(px_), int(py_)), 9, 255, -1, cv2.LINE_AA)
        gold_add(cv, cv2.GaussianBlur(m, (0, 0), 1.5).astype(np.float32) / 255, 0.85 * al)
    for k, tb in enumerate(times):                                                                # the friend starts, you cut in
        f0 = tb - 0.9
        speech(cv, 260, 600, 1.0, al * float(sm(f0, f0 + 0.2, t) * (1 - sm(tb - 0.05, tb + 0.15, t))), "...", (-0.4, 1))
        u = float(sm(tb + 0.55, tb + 1.1, t))                                                     # each "but" drops into your cup
        if t > tb - 0.1 and u < 1:
            bx = 760 + (630 - 760) * u; by = 620 + (TY - 110 - 620) * u
            speech(cv, bx, by, 1.0 - 0.8 * u, al * float(sm(tb - 0.1, tb + 0.1, t)) * (1 - u), buts[k % len(buts)], (0.4, 1), jag=True)

def bed(cv, t, al, dy=0.0, awake=True):
    """a bed, side view, someone lying in it: awake with a glowing phone, or asleep with a closed eye and drifting z's."""
    if al <= 0: return
    Y = lambda v: v + dy
    stroke(cv["line"], [(120, Y(1050)), (960, Y(1050))], al, 6, 4)
    stroke(cv["line"], [(140, Y(1110)), (140, Y(880))], al, 6); stroke(cv["line"], [(940, Y(1110)), (940, Y(990))], al, 6)
    stroke(cv["line"], np.stack([250 + 80 * np.cos(ANG), Y(985) + 22 * np.sin(ANG)], 1), al, 4)       # pillow
    cv2.circle(cv["line"], (262 * 4, int(Y(950) * 4)), 26 * 4, int(255 * al), -1, cv2.LINE_AA, 2)    # head
    eye(cv, 262, Y(950), 1.5, 1, awake)
    blanket = curve((290, Y(1000)), (420, Y(950)), (620, Y(960)), (800, Y(975)), (930, Y(1000)), n=80)
    fill(cv["thin"], np.vstack([blanket, [[930, Y(1050)], [290, Y(1050)]]]), 0.35 * al)
    stroke(cv["line"], blanket, al, 5, 4)
    if awake:
        fill(cv["line"], np.array([[316, Y(930)], [350, Y(916)], [356, Y(930)], [322, Y(944)]]), al)   # phone, glowing
        gold_add(cv, np.roll(PHONE_GLOW, int(dy), axis=0), 0.5 * al * (0.85 + 0.15 * math.sin(t * 3)))
    else:
        for k in range(3):                                                                            # z z z
            u = (t * 0.35 + k / 3) % 1
            put_text(cv["thin"], "z", 320 + 50 * u + 14 * k, Y(900) - 110 * u, 34 + 10 * k, al * float(sm(0, 0.2, u) * (1 - sm(0.7, 1, u))))

def shower(cv, t, al):
    stroke(cv["line"], [(40, 1120), (1040, 1120)], al, 5, 3)
    for k in range(4): stroke(cv["thin"], [(760, 300 + 200 * k), (1040, 300 + 200 * k)], 0.35 * al, 2)  # tiles
    stroke(cv["thin"], [(760, 300), (760, 1120)], 0.35 * al, 2)
    stroke(cv["line"], [(840, 300), (840, 420), (650, 450)], al, 6)                                        # pipe + shower head
    stroke(cv["line"], np.stack([625 + 70 * np.cos(ANG), 462 + 14 * np.sin(ANG)], 1), al, 5)
    for k in range(30):                                                                                     # water
        u = (t * 1.6 + k / 30) % 1; x0 = 562 + (k * 7 % 9) * 15 + 10 * u
        stroke(cv["thin"], [(x0, 480 + 620 * u), (x0 - 6, 530 + 620 * u)], 0.8 * al, 3)
    person_stand(cv, 600, 1120, 2.3, 1, al)
    memory(cv, 470, 760, 0.9, al, "words")

def traffic(cv, t, al):
    stroke(cv["line"], [(40, 1120), (1040, 1120)], al, 5, 3)
    body = [(170, 1060), (190, 990), (330, 960), (410, 880), (650, 880), (740, 960), (900, 980), (915, 1060), (170, 1060)]
    stroke(cv["line"], body, al, 6)
    stroke(cv["line"], [(430, 960), (450, 900), (630, 900), (700, 960), (430, 960)], al, 4)                # window
    for wx in (300, 770):
        stroke(cv["line"], np.stack([wx + 52 * np.cos(ANG), 1070 + 52 * np.sin(ANG)], 1), al, 6)
        cv2.circle(cv["line"], (wx * 4, 1070 * 4), 14 * 4, int(255 * al), -1, cv2.LINE_AA, 2)
    cv2.circle(cv["line"], (560 * 4, 930 * 4), 25 * 4, int(255 * al), -1, cv2.LINE_AA, 2); eye(cv, 560, 930, 1.45, 1)   # the driver
    stroke(cv["line"], [(612, 935), (630, 965)], al, 5)                                                       # steering wheel
    stroke(cv["thin"], [(1080, 900), (990, 905), (960, 980), (960, 1060)], 0.6 * al, 4)                       # the car ahead
    stroke(cv["thin"], [(960, 330), (1010, 330), (1010, 500), (960, 500), (960, 330)], 0.6 * al, 3)           # traffic light: red
    cv2.circle(cv["red"], (985 * 4, 370 * 4), 17 * 4, int(255 * al), -1, cv2.LINE_AA, 2)
    stroke(cv["thin"], [(985, 500), (985, 1120)], 0.5 * al, 3)
    memory(cv, 575, 905, 0.9, al, "words")

def sc_today_night(t, al, cv, a, b):
    """the remark follows them all day: in the shower, in traffic, then awake in bed at 2 a.m.
    The shots change on the words "shower", "traffic", "bed" of the scene's first line. From "split" (default at+1) the
    frame splits: the one who said it, asleep and at peace (top), and you, still awake (bottom)."""
    sc = scene("today_night"); ln = sc["at"]
    t_tr = word_t(ln, "traffic", a + 1.5) - 0.15; t_bed = word_t(ln, "bed", a + 3.0) - 0.15
    w_sh = 1 - float(sm(t_tr - 0.15, t_tr + 0.15, t)); w_tr = float(sm(t_tr - 0.15, t_tr + 0.15, t)) * (1 - float(sm(t_bed - 0.15, t_bed + 0.15, t)))
    w_bed = float(sm(t_bed - 0.15, t_bed + 0.15, t))
    if w_sh > 0.003: shower(cv, t, al * w_sh)
    if w_tr > 0.003: traffic(cv, t, al * w_tr)
    if w_bed > 0.003:
        sp = float(sm(line_t(sc.get("split", ln + 1)) - 0.3, line_t(sc.get("split", ln + 1)) + 0.5, t))
        bed(cv, t, al * w_bed, 0, True)
        memory(cv, 300, 900, 0.9, al * w_bed, "words")
        wa = al * w_bed * (1 - sp)                                                                           # window, night
        if wa > 0.003:
            stroke(cv["thin"], [(700, 360), (940, 360), (940, 640), (700, 640), (700, 360)], 0.6 * wa, 3)
            stroke(cv["thin"], [(820, 360), (820, 640)], 0.6 * wa, 2); stroke(cv["thin"], [(700, 500), (940, 500)], 0.6 * wa, 2)
            cv2.circle(cv["thin"], (880 * 4, 430 * 4), 34 * 4, int(255 * 0.6 * wa), 3, cv2.LINE_AA, 2)
        if sp > 0:                                                                                           # they sleep fine
            bed(cv, t, al * w_bed * sp, -610, False)
            stroke(cv["thin"], [(60, 650), (1020, 650)], 0.6 * al * w_bed * sp, 3)

_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
PHONE_GLOW = np.exp(-(((_xx - 336) / 90) ** 2 + ((_yy - 930) / 70) ** 2)).astype(np.float32); del _yy, _xx

# ---------- "The old man lost his horse" (Huainanzi 18): the frontier farm ----------
def horse(cv, x, y, s, d, al, ph=0.0, run=0.0, rear=0.0, ink="line"):
    """an ink horse, side view, hooves at (x, y), facing d; run 0..1 = gallop strength at phase ph; rear lifts the front."""
    if al <= 0: return
    c, si = math.cos(-rear * 0.55), math.sin(-rear * 0.55)
    def P_(pts):
        p = np.asarray(pts, np.float64) - [-45, 0]
        p = np.stack([p[:, 0] * c - p[:, 1] * si, p[:, 0] * si + p[:, 1] * c], 1) + [-45, 0]
        return np.stack([x + d * p[:, 0] * s, y + p[:, 1] * s], 1)
    bob = 4 * run * abs(math.sin(ph))
    body = np.stack([62 * np.cos(ANG), -98 - bob + 27 * np.sin(ANG)], 1)
    fill(cv[ink], P_(body), al)
    fill(cv[ink], P_([(30, -112 - bob), (52, -128 - bob), (82, -170 - bob), (96, -166 - bob), (70, -112 - bob), (48, -88 - bob)]), al)   # neck
    fill(cv[ink], P_([(78, -176 - bob), (92, -172 - bob), (122, -140 - bob), (114, -130 - bob), (84, -146 - bob)]), al)              # head
    fill(cv[ink], P_([(82, -174 - bob), (86, -192 - bob), (92, -172 - bob)]), al)                                                     # ear
    sw = 10 * math.sin(ph * 0.5) * (1 - run) + 0
    stroke(cv[ink], P_(curve((-58, -112 - bob), (-80, -100 - bob + 10 * run), (-88 - 14 * run, -64 + sw - 20 * run), n=20)), al, max(2, 7 * s), max(2, 3 * s))  # tail
    for k, (hx, off) in enumerate(((-42, 0.0), (-30, 1.6), (40, 3.1), (50, 4.7))):                         # legs
        sw_ = math.sin(ph + off) * run; fx = hx + 26 * sw_; kx = hx + 10 * sw_ + (8 if hx > 0 else -6) * run
        lift = max(0.0, -math.cos(ph + off)) * 16 * run
        if hx > 0 and rear > 0: fx, lift = hx + 30 * rear, 40 * rear
        stroke(cv[ink], P_([(hx, -86 - bob), (kx, -44 - lift * 0.6), (fx, -2 - lift)]), al, max(2, 7 * s), max(2, 5 * s))

def villager(cv, x, y, s, d, al, crutch=False, ph=None, ink="line", ride=False):
    """a plain figure in a robe with a topknot, facing d; walking if ph is given; leaning on a crutch if crutch."""
    if al <= 0: return
    sw = math.sin(ph) if ph is not None else 0.0
    T = lambda pts: np.array([[x + d * px * s, y + py * s] for px, py in pts])
    if ride:                                                                                        # seated astride: short robe, leg hanging
        fill(cv[ink], T([(-11, -80), (11, -80), (16, -40), (-14, -40)]), al)
        stroke(cv[ink], T([(2, -44), (20, -30), (12, -4)]), al, max(2, 6 * s))
    else: fill(cv[ink], T([(-11, -80), (11, -80), (18, -26), (-17, -26)]), al)
    for k in ((1, -1) if not ride else ()):
        fx = 9 * sw * k + (4 if crutch and k == -1 else 0)
        stroke(cv[ink], T([(3 * k, -28), (fx, -2)]), al, max(2, 5 * s))
    h = T([(1, -94)])[0]
    cv2.circle(cv[ink], (int(h[0] * 4), int(h[1] * 4)), int(12 * s * 4), int(255 * al), -1, cv2.LINE_AA, 2)
    k_ = T([(-3, -108)])[0]; cv2.circle(cv[ink], (int(k_[0] * 4), int(k_[1] * 4)), int(5 * s * 4), int(255 * al), -1, cv2.LINE_AA, 2)
    if ink == "line": eye(cv, h[0], h[1], s * 0.75, d)
    if crutch:
        stroke(cv[ink], T([(14, -70), (22, -2)]), al, max(2, 4 * s)); stroke(cv[ink], T([(8, -72), (20, -70)]), al, max(2, 4 * s))
        stroke(cv["red"], T([(-5, -16), (-1, -8)]), 0.8 * al, max(2, 4 * s))                       # the bound leg

GROUND = 1150
HILLS = curve((-30, 820), (200, 780), (420, 800), (640, 760), (860, 790), (1110, 770), n=200)
def hill_y(x): return float(np.interp(x, HILLS[:, 0], HILLS[:, 1]))
def frontier(cv, t, al, e):
    stroke(cv["line"], [(-20, GROUND), (1100, GROUND)], al, 5, 3, float(sm(-3.0, 0.5, e)))
    stroke(cv["thin"], HILLS, 0.6 * al, 3)
    cv2.circle(cv["thin"], (760 * 4, 560 * 4), 60 * 4, int(255 * 0.55 * al), 3, cv2.LINE_AA, 2)          # pale sun
    for bx, by in ((300, 520), (350, 560)):                                                           # two birds
        stroke(cv["thin"], [(bx - 16, by - 6), (bx, by), (bx + 16, by - 6)], 0.6 * al, 3)
    wall = []                                                                                       # the border wall on the hills
    for xx in np.arange(560, 1090, 22):
        yy = hill_y(xx) - 14; wall += [(xx, yy), (xx, yy - 10 if int(xx / 22) % 2 else yy)]
    stroke(cv["thin"], wall, 0.7 * al, 3)
    stroke(cv["thin"], [(900, hill_y(900) - 14), (900, hill_y(900) - 60), (940, hill_y(940) - 60), (940, hill_y(940) - 14)], 0.7 * al, 3)  # watchtower
    stroke(cv["line"], [(40, 940), (155, 860), (275, 940)], al, 6)                                 # the old man's house
    for xx in (70, 245): stroke(cv["line"], [(xx, 935), (xx, GROUND)], al, 5)
    stroke(cv["line"], [(135, GROUND), (135, 1055), (180, 1055), (180, GROUND)], al, 4)
    for xx in np.arange(440, 800, 60): stroke(cv["line"], [(xx, 1075), (xx, GROUND)], al, 4)         # the horse pen
    stroke(cv["line"], [(440, 1092), (500, 1092)], al, 3); stroke(cv["line"], [(560, 1092), (800, 1092)], al, 3)
    stroke(cv["line"], [(440, 1122), (500, 1122)], al, 3); stroke(cv["line"], [(560, 1122), (800, 1122)], al, 3)

def talk(cv, t, sc):
    """speech bubbles from scene option "talk": [{"at": line, "who": "old"|"them", "text": ..., "word": prefix}]"""
    items = sc.get("talk", []); times = []
    for it in items: times.append(word_t(it["at"], it["word"]) if it.get("word") else line_t(it["at"]))
    for k, it in enumerate(items):
        t0 = times[k] - 0.15; nxt = [times[j] for j in range(len(items)) if j > k and items[j]["who"] == it["who"]]
        t1 = min([t0 + 3.4] + [n - 0.2 for n in nxt])
        a_ = float(sm(t0, t0 + 0.25, t) * (1 - sm(t1 - 0.25, t1, t)))
        if a_ > 0.003:
            if it["who"] == "old": speech(cv, 360, 690, 1.0, a_, it["text"], (-0.2, 1))
            else: speech(cv, 760, 640, 1.0, a_, it["text"], (0.5, 1), jag=it.get("jag", False))

def sc_saiweng(t, al, cv, a, b):
    """the whole frontier tale in one place. options (line indices): runs, back, ride, war, safe; "talk" bubbles."""
    e = t - a; sc = scene("saiweng"); g = lambda k, dflt: line_t(sc.get(k, dflt))
    t_run, t_back, t_ride, t_war, t_safe = g("runs", 1) + 0.3, g("back", 4), g("ride", 6), g("war", 8), g("safe", 10)
    t_fall = word_t(sc.get("ride", 6), "fell") - 0.4
    frontier(cv, t, al, e)
    old_x = 350; traveller(cv, old_x, GROUND, 1.5, 1, 0, al, bundle=False)                         # the old man
    talk(cv, t, sc)
    # the first horse: in the pen, runs off, comes back leading two more, later ridden by the son
    if t < t_run + 2.4:
        u = float(sm(t_run, t_run + 2.4, t)); hx = 620 + 700 * u ** 1.3
        horse(cv, hx, 1150, 1.25, 1, al, ph=(t - t_run) * 9, run=float(sm(t_run - 0.2, t_run + 0.3, t)))
    if t > t_back - 0.2:
        out = float(sm(t_ride - 0.2, t_ride + 0.4, t))                                             # horse 1 leaves the pen to be ridden
        for k, (px, sz) in enumerate(((560, 1.25), (690, 1.0), (800, 0.9))):
            u = float(sm(t_back + 0.25 * k, t_back + 2.6 + 0.25 * k, t))
            hx = 1300 + (px - 1300) * u; run = 1 - float(sm(0.75, 1.0, u))
            if k == 0 and t > t_ride - 0.2 and t < t_war: continue
            horse(cv, hx, 1150, sz, -1, al, ph=(t - t_back) * 9 + k, run=run)
    if t_ride - 0.2 < t < t_war:                                                                    # the son rides... and falls
        rr = float(sm(t_fall - 0.4, t_fall, t)) * (1 - float(sm(t_fall + 0.5, t_fall + 1.0, t)))
        u = float(sm(t_ride, t_fall, t)); hx = 560 + 260 * u
        back = float(sm(t_fall + 1.0, t_fall + 3.0, t)); hx -= 260 * back                          # then trots back to the pen
        hal = al
        hd = -1 if 0 < back < 1 else 1
        horse(cv, hx, 1150, 1.25, hd, hal, ph=(t - t_ride) * 9, run=(float(sm(t_ride, t_ride + 0.5, t)) * (1 - rr) * (1 - float(sm(t_fall, t_fall + 0.6, t)))) + 0.5 * (0 < back < 1), rear=rr)
        fall = float(sm(t_fall, t_fall + 0.6, t))
        if fall < 1:                                                                                # in the saddle
            sx, sy = hx + 0 * 1.25, 1150 - 125 * 1.25
            ang = -1.2 * fall
            pts_x = sx + 60 * fall; pts_y = sy + (1150 - sy) * fall ** 2
            villager_rot(cv, pts_x, pts_y + 40 * 1.3 * (1 - fall), 1.3, al, ang, ride=fall < 0.15)
        else:
            villager_rot(cv, 820 + 70, 1150 - 12, 1.3, al * (1 - float(sm(t_fall + 1.6, t_fall + 2.2, t))), -1.5)   # on the ground
    son_x = 285
    if t > t_fall + 1.8:                                                                            # the son, with a crutch, by his father
        villager(cv, son_x, GROUND, 1.3, 1, al * float(sm(t_fall + 1.8, t_fall + 2.6, t)), crutch=True)
    # neighbours come to talk, until the war
    na = al * float(sm(g("runs", 1) + 1.0, g("runs", 1) + 1.8, t)) * (1 - float(sm(t_war - 0.3, t_war + 0.3, t)))
    if na > 0.003:
        for k, nx in enumerate((880, 960)): villager(cv, nx, GROUND, 1.25, -1, na)
    # war: banners on the far wall, young men marching off; most never come back
    if t > t_war - 0.3:
        wa = al * float(sm(t_war - 0.3, t_war + 0.6, t))
        dead = float(sm(g("dead", 9), g("dead", 9) + 2.0, t))
        for k in range(10):
            x0 = 640 + 46 * k - 90 * (t - t_war); yy = hill_y(min(1080, max(0, x0))) - 16
            if 0 < x0 < 1080:
                stroke(cv["line"], [(x0, yy), (x0, yy - 58)], wa * (1 - 0.8 * dead), 3)
                if k % 3 == 0: fill(cv["red"], [(x0, yy - 58), (x0 + 26, yy - 50), (x0, yy - 40)], wa * (1 - 0.8 * dead))
        for k in range(10):                                                                         # ten young men walk toward the hills
            u = float(np.clip((t - t_war - 0.15 * k) / 6.0, 0, 1)); x = 300 + 42 * k + 220 * u
            fade = 1.0 if k == 9 else 1 - dead
            if u > 0: villager(cv, x, hill_y(x) + 26, 0.62 - 0.12 * u, 1, wa * fade * (1 - float(sm(t_safe - 0.4, t_safe + 0.4, t))), ph=(t - t_war) * 7, ink="thin")
    if t > t_safe - 0.3:                                                                            # father and son, safe
        lg = al * float(sm(t_safe, t_safe + 1.6, t))
        gold_add(cv, SAFE_GLOW, 0.18 * lg)
        cv2.circle(cv["red"], (int(old_x * 4), int((GROUND - 70 * 1.5) * 4)), int(8 * 4 * float(sm(t_safe + 0.8, t_safe + 1.2, t))), int(255 * al), -1, cv2.LINE_AA, 2)

def villager_rot(cv, x, y, s, al, ang, ride=False):
    """the son as he tumbles: a villager rotated about his middle (drawn into a scratch layer then warped)."""
    if al <= 0: return
    tmp = {"line": np.zeros((H, W), np.uint8), "red": np.zeros((H, W), np.uint8)}
    villager(tmp, x, y, s, 1, al, ride=ride)
    M = cv2.getRotationMatrix2D((x, y - 50 * s), math.degrees(-ang), 1.0)
    np.maximum(cv["line"], cv2.warpAffine(tmp["line"], M, (W, H)), out=cv["line"])

_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
SAFE_GLOW = np.exp(-(((_xx - 320) / 240) ** 2 + ((_yy - 1060) / 220) ** 2)).astype(np.float32); del _yy, _xx

def sc_today_news(t, al, cv, a, b):
    """"you, today": news on the laptop ("news": two short texts, on the words "news_words"), then the verdict
    (option "remark") lands in a thought bubble on the word "verdict_word" of the next line."""
    e = t - a; sc = scene("today_news"); ln = sc.get("news_line", sc["at"] + 1)               # the line that names the news
    news = sc.get("news", ["Not selected.", "Plans cancelled."]); nw = sc.get("news_words", ["job", "plan"])
    t1 = word_t(ln, nw[0]) - 0.3; t2 = word_t(ln, nw[1]) - 0.3
    tv = word_t(ln + 1, sc.get("verdict_word", "disaster")) - 0.2
    stroke(cv["line"], [(40, 1120), (1040, 1120)], al, 5, 3, float(sm(-1.0, 0.8, e)))
    stroke(cv["thin"], [(640, 420), (960, 420), (960, 660), (640, 660), (640, 420)], 0.5 * al, 3, None, float(sm(-0.6, 1.0, e)))
    stroke(cv["thin"], [(800, 420), (800, 660)], 0.5 * al, 2)
    person_sit(cv, 230, 1120, 2.0, al, slump=float(sm(t1 + 0.3, t1 + 1.2, t)))
    speech(cv, 560, 720, 1.0, al * float(sm(t1, t1 + 0.25, t) * (1 - sm(t2 - 0.2, t2, t))), news[0], (-0.6, 1))
    speech(cv, 560, 720, 1.0, al * float(sm(t2, t2 + 0.25, t) * (1 - sm(tv + 0.6, tv + 1.0, t))), news[1], (-0.6, 1))
    if t > tv: memory(cv, 254, 810, 0.9, al * float(sm(tv, tv + 0.4, t)), "words")

# ---------- "The Butterfly Dream" (Zhuangzi, chapter 2) ----------
WING_U = curve((0, -4), (18, -40), (52, -48), (60, -20), (32, -2), (0, 0), n=40)
WING_L = curve((0, 2), (30, 6), (46, 30), (26, 46), (6, 26), (0, 4), n=30)
def butterfly(cv, x, y, s, al, flap, ang=0.0, ink="line", spots=True):
    """a butterfly seen from above: wings open and close with flap; turned by ang (radians)."""
    if al <= 0: return
    k = 0.2 + 0.8 * abs(math.cos(flap))
    for sx in (1, -1):
        for wing in (WING_U, WING_L):
            fill(cv[ink], xf(wing * [sx * k, 1], x, y, s, ang), al)
    stroke(cv[ink], xf([(0, -14), (0, 30)], x, y, s, ang), al, max(2, 5 * s))
    for sx in (1, -1): stroke(cv[ink], xf(curve((0, -14), (sx * 8, -30), (sx * 14, -36), n=10), x, y, s, ang), al, max(1, 2 * s))
    if spots and ink == "line":
        for sx in (1, -1):
            c = xf([(sx * 36 * k, -24)], x, y, s, ang)[0]
            cv2.circle(cv["red"], (int(c[0] * 4), int(c[1] * 4)), int(6 * s * 4 * max(k, 0.3)), int(255 * al), -1, cv2.LINE_AA, 2)

def sage(cv, x, y, s, al, awake=True, lean=0.0):
    """the sage sitting on the ground, back to a tree, facing right; lean 1 = slumped asleep."""
    if al <= 0: return
    T = lambda pts: xf(pts, x, y, s, -0.22 * lean, 0, 0)
    fill(cv["line"], T([(-24, 0), (-28, -88), (-8, -96), (6, -60), (14, 0)]), al)                 # robe, seated
    fill(cv["line"], T([(0, -2), (58, -26), (70, -12), (66, 0)]), al)                              # knees up
    stroke(cv["line"], T([(60, -14), (80, 0)]), al, max(2, 6 * s))
    h = T([(-12, -114)])[0]
    cv2.circle(cv["line"], (int(h[0] * 4), int(h[1] * 4)), int(16 * s * 4), int(255 * al), -1, cv2.LINE_AA, 2)
    kn = T([(-20, -132)])[0]; cv2.circle(cv["line"], (int(kn[0] * 4), int(kn[1] * 4)), int(6 * s * 4), int(255 * al), -1, cv2.LINE_AA, 2)
    stroke(cv["line"], T([(-2, -104), (6, -78), (2, -64)]), al, max(2, 4 * s), max(1, 2 * s))   # long beard
    eye(cv, h[0], h[1], s, 1, awake)
    stroke(cv["line"], T([(-6, -76), (30, -52), (58, -30)]), al, max(2, 6 * s))                    # arm over the knee

TREE = curve((300, 1210), (315, 1000), (300, 820), (340, 640), n=80)
BRANCHES = [curve((340, 640), (450 + 60 * k, 560 + 20 * k), (570 + 90 * k, 600 + 40 * k), n=30) for k in range(3)] + \
           [curve((325, 760), (220, 690), (110, 720), n=30)]
def willow(cv, t, al):
    stroke(cv["line"], TREE, al, 22, 12)
    for br in BRANCHES:
        stroke(cv["line"], br, al, 8, 3)
        for j in range(5, len(br), 6):                                                         # hanging willow strands, swaying
            x0, y0 = br[j]; sw = 12 * math.sin(t * 1.3 + j * 0.4); ln_ = 110 + 90 * ((j * 37) % 7) / 6
            stroke(cv["thin"], curve((x0, y0), (x0 + 6 + sw * 0.4, y0 + ln_ * 0.5), (x0 + 2 + sw, y0 + ln_), n=16), 0.6 * al, 3, 1)

def meadow(cv, t, al, y0=1210):
    stroke(cv["line"], [(-20, y0), (1100, y0)], al, 5, 3)
    for k in range(40):                                                                         # grass tufts
        x = 15 + k * 27; h = 18 + 14 * ((k * 7) % 5)
        stroke(cv["thin"], [(x, y0), (x + 4 * math.sin(t + k), y0 - h)], 0.6 * al, 2)

def sc_nap(t, al, cv, a, b):
    """the sage dozing under a willow; at "dream" (default at+1) a butterfly rises from his sleep."""
    e = t - a; sc = scene("nap"); td = line_t(sc.get("dream", sc["at"] + 1))
    meadow(cv, t, al); willow(cv, t, al)
    sage(cv, 385, 1210, 1.9, al, awake=False, lean=float(sm(0.3, 2.0, e)))
    for k in range(3):                                                                          # z z z
        u = (t * 0.35 + k / 3) % 1
        put_text(cv["thin"], "z", 420 + 60 * u + 14 * k, 940 - 130 * u, 40 + 10 * k, al * float(sm(0, 0.2, u) * (1 - sm(0.7, 1, u))))
    if t > td - 0.5:                                                                            # the dream begins
        u = float(sm(td - 0.5, td + 2.5, t))
        gold_add(cv, DREAM_GLOW, 0.22 * al * u)
        butterfly(cv, 420 + 300 * u, 930 - 380 * u + 30 * math.sin(t * 3), 0.6 + 0.6 * u, al * u, t * 11, 0.5 * math.sin(t * 2))

BF_PATH = lambda t: (540 + 300 * math.sin(t * 0.55) + 70 * math.sin(t * 1.7), 760 + 180 * math.sin(t * 0.8 + 1) + 50 * math.sin(t * 2.3))
def sc_dream(t, al, cv, a, b):
    """the dream: he is a butterfly over a sunlit meadow of flowers, free."""
    e = t - a
    gold_add(cv, DREAM_GLOW2, 0.20 * al)
    meadow(cv, t, al, 1250)
    for k, (fx, fh) in enumerate(((140, 150), (300, 110), (470, 170), (640, 120), (800, 160), (960, 130))):   # flowers
        stroke(cv["line"], curve((fx, 1250), (fx + 8, 1250 - fh * 0.6), (fx + 4 * math.sin(t + k), 1250 - fh), n=12), al, 4)
        cx, cy = fx + 4 * math.sin(t + k), 1250 - fh
        for j in range(5):
            q = j * 2 * math.pi / 5 + k
            cv2.circle(cv["red" if k % 2 == 0 else "line"], (int((cx + 15 * math.cos(q)) * 4), int((cy + 15 * math.sin(q)) * 4)), 10 * 4, int(255 * al * (0.85 if k % 2 == 0 else 0.9)), -1, cv2.LINE_AA, 2)
    x, y = BF_PATH(t); x2, y2 = BF_PATH(t + 0.05)
    butterfly(cv, x, y, 1.6, al, t * 10, 0.6 * math.atan2(y2 - y, x2 - x + 1e-6) * 0 + 0.35 * math.sin(t * 1.4))
    for k in range(10):                                                                           # a dotted trail of where he flew
        px, py = BF_PATH(t - 0.12 * (k + 1))
        cv2.circle(cv["thin"], (int(px * 4), int(py * 4)), int((5 - 0.4 * k) * 4), int(255 * al * 0.5 * (1 - k / 10)), -1, cv2.LINE_AA, 2)

def sc_wake(t, al, cv, a, b):
    """he wakes, solid Zhuang Zhou; a butterfly flutters by and settles on the willow. From "ask" (default at+2)
    his thought bubble holds the butterfly; from "ask2" (default at+3) the butterfly's bubble holds him."""
    e = t - a; sc = scene("wake"); ta = line_t(sc.get("ask", sc["at"] + 2)); tb = line_t(sc.get("ask2", sc["at"] + 3))
    meadow(cv, t, al); willow(cv, t, al)
    sage(cv, 385, 1210, 1.9, al, awake=True, lean=1 - float(sm(0, 0.4, e)))
    u = float(sm(0.6, 4.0, e)); bx = 1000 + (690 - 1000) * u; by = 420 + (588 - 420) * u + 40 * math.sin(t * 3) * (1 - u)
    butterfly(cv, bx, by, 0.9, al, t * (11 - 9 * u) if u < 1 else 0.6 + 0.4 * math.sin(t * 2), 0.3 * (1 - u))
    if t > ta - 0.2:                                                                              # a man who dreamed of a butterfly?
        aa = al * float(sm(ta - 0.2, ta + 0.4, t))
        cy = 700
        cx_, cy = 600, 800
        stroke(cv["thin"], np.stack([cx_ + 120 * np.cos(ANG), cy + 95 * np.sin(ANG)], 1), 0.8 * aa, 3)
        for k, r in ((0, 16), (1, 10)): stroke(cv["thin"], np.stack([(500 - 30 * k) + r * np.cos(ANG), (905 + 24 * k) + r * np.sin(ANG)], 1), 0.8 * aa, 3)
        butterfly(cv, cx_, cy, 0.9, aa, t * 9, 0, ink="thin", spots=False)
    if t > tb - 0.2:                                                                              # ...or a butterfly dreaming of a man?
        ab = al * float(sm(tb - 0.2, tb + 0.4, t))
        cx_, cy = 860, 400
        stroke(cv["thin"], np.stack([cx_ + 110 * np.cos(ANG), cy + 85 * np.sin(ANG)], 1), 0.8 * ab, 3)
        for k, r in ((0, 12), (1, 8)): stroke(cv["thin"], np.stack([(770 - 16 * k) + r * np.cos(ANG), (500 + 24 * k) + r * np.sin(ANG)], 1), 0.8 * ab, 3)
        tmp = {"line": np.zeros((H, W), np.uint8), "red": np.zeros((H, W), np.uint8)}
        sage(tmp, cx_ - 30, cy + 60, 0.75, 1.0, awake=False, lean=0.6)
        np.maximum(cv["thin"], (tmp["line"].astype(np.float32) * ab).astype(np.uint8), out=cv["thin"])

_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
DREAM_GLOW = np.exp(-(((_xx - 520) / 360) ** 2 + ((_yy - 700) / 320) ** 2)).astype(np.float32)
DREAM_GLOW2 = np.exp(-(((_xx - 540) / 520) ** 2 + ((_yy - 820) / 520) ** 2)).astype(np.float32); del _yy, _xx

def sc_today_labels(t, al, cv, a, b):
    """"you, today": a person at a mirror; labels stick to them one by one ("labels": [{"text", "word"}] on line
    "labels_line", default at+1)."""
    e = t - a; sc = scene("today_labels"); ln = sc.get("labels_line", sc["at"] + 1)
    stroke(cv["line"], [(40, 1150), (1040, 1150)], al, 5, 3, float(sm(-1.0, 0.8, e)))
    stroke(cv["line"], [(720, 560), (940, 560), (940, 1060), (720, 1060), (720, 560)], al, 5)       # the mirror
    person_stand(cv, 470, 1150, 2.4, 1, al)
    tmp = {"line": np.zeros((H, W), np.uint8), "red": np.zeros((H, W), np.uint8)}
    person_stand(tmp, 830, 1060, 1.5, -1, 1.0)                                                    # the reflection, faint
    refl = tmp["line"].astype(np.float32); refl[1058:] = 0                                        # (kept inside the mirror frame)
    np.maximum(cv["thin"], (refl * al * 0.8).astype(np.uint8), out=cv["thin"])
    for k, lb in enumerate(sc.get("labels", [])):
        tl = word_t(ln, lb["word"]) - 0.2
        la = al * float(sm(tl, tl + 0.2, t))
        if la <= 0.003: continue
        pop = 1 + 0.25 * math.exp(-max(0, t - tl) * 12)
        cx, cy = 470 + (-40, 50, -20)[k % 3] * 1.0, 1150 - (300, 230, 150)[k % 3]
        rot = (-0.12, 0.10, -0.06)[k % 3]
        m = text_mask(lb["text"], 34); w_, h_ = m.shape[1] / 2 + 16, 30
        box = xf([(-w_, -h_), (w_, -h_), (w_, h_), (-w_, h_)], cx, cy, pop, rot)
        cv2.fillPoly(cv["line"], [np.round(box * 4).astype(np.int32)], 0, cv2.LINE_AA, 2)          # a paper label over the body
        stroke(cv["line"], np.vstack([box, box[:1]]), la, 3)
        put_text(cv["red"], lb["text"], cx, cy, 34, la)

# ---------- "Insult" (Akkosa Sutta, SN 7.2): insults offered, not accepted ----------
INS = np.random.default_rng(SEED + 11).random((9, 4))
def insults_state(t):
    """where each thrown insult is: flying out, hovering unaccepted before the Buddha, or going back to the thrower."""
    sc = scene("insult"); t0 = line_t(sc.get("throw", 1)); tb = line_t(sc.get("back", sc.get("throw", 1) + 7)) + 0.3
    out = []
    for k, (rx, ry, rs, ph) in enumerate(INS):
        ts = t0 + 0.38 * k
        if t < ts: continue
        hx, hy = 440 + 95 * (k % 3) + 30 * rx, 640 + 110 * (k // 3) + 30 * ry          # stops short of him, hangs there
        px, py = 330 + 55 * (k % 3) + 20 * rx, 1115 - 28 * (k // 3) - 10 * ry      # ...later, a heap at the thrower's feet
        f = float(sm(ts, ts + 0.6, t)); g = float(sm(tb + 0.15 * k, tb + 1.2 + 0.15 * k, t))
        x = 300 + (hx - 300) * f + (px - hx) * g; y = 820 + (hy - 820) * f - 80 * math.sin(math.pi * f) + (py - hy) * g - 90 * math.sin(math.pi * g)
        out.append((x + 4 * math.sin(t * 3 + ph * 6) * (1 - g), y, 0.55 + 0.25 * rs - 0.2 * g))
    return out

def sc_insult(t, al, cv, a, b):
    """the angry brahman (left) hurls insults at the Buddha (right); they stop in the air, unaccepted, and from
    "back" go back to him. options: "throw" (line), "back" (line)."""
    e = t - a; sc = scene("insult"); t0 = line_t(sc.get("throw", 1)); tb = line_t(sc.get("back", sc.get("throw", 1) + 7))
    stroke(cv["line"], [(40, 1150), (1040, 1150)], al, 5, 3, float(sm(-1.5, 0.6, e)))
    for k in range(5):                                                                            # bamboo grove behind
        x = 600 + 95 * k; sw = 6 * math.sin(t * 0.8 + k)
        stroke(cv["thin"], curve((x, 1150), (x + sw * 0.3, 800), (x + sw, 380 + 40 * (k % 2)), n=30), 0.25 * al, 6, 4)
        for j in range(4): stroke(cv["thin"], [(x + sw * 0.5, 1000 - 150 * j), (x + 40 + sw, 970 - 150 * j)], 0.22 * al, 3)
    draw_figure(cv, 790, 960, 0.5, al, 1.0, heart=True)                                         # the Buddha, unmoved
    shake = 5 * math.sin(t * 40) * float(sm(t0 - 0.2, t0, t) * (1 - sm(t0 + 4, t0 + 4.5, t)))
    shrink = float(sm(tb + 0.8, tb + 2.0, t))
    villager(cv, 230 + shake, 1150, 3.0 - 0.3 * shrink, 1, al)                                   # the brahman
    for x, y, sz in insults_state(t): sharp(cv, x, y, sz, al)

def sc_offer(t, al, cv, a, b):
    """the Buddha's question, pictured: a host offers food to guests; they don't take it; it stays the host's.
    options: "refuse" (line where the guests decline, default at+2)."""
    e = t - a; sc = scene("offer"); tr = line_t(sc.get("refuse", sc["at"] + 2))
    stroke(cv["line"], [(40, 1150), (1040, 1150)], al, 5, 3, float(sm(-1.0, 0.6, e)))
    stroke(cv["line"], [(50, 1150), (50, 720), (230, 600), (410, 720), (410, 1150)], al * float(sm(-0.6, 0.8, e)), 6)   # the house
    stroke(cv["line"], [(180, 1150), (180, 930), (290, 930), (290, 1150)], al, 4)
    S = 2.7; hx0 = 480
    villager(cv, hx0, 1150, S, 1, al)                                                              # the host
    offer = float(sm(0.6, 1.6, e)) * (1 - float(sm(tr + 1.0, tr + 2.0, t)))
    bx = hx0 + 55 + 60 * offer; by = 1150 - 72 * S
    stroke(cv["line"], [(hx0 + 10, 1150 - 66 * S), (bx - 12, by + 6)], al, 8)                      # his arm, holding out the bowl
    draw_bowl(cv, bx + 14, by, 0.26, 0.6, al)
    for k in range(3):                                                                              # steam
        u = (t * 0.5 + k / 3) % 1; sx = bx + 14 * k
        stroke(cv["thin"], curve((sx, by - 40 - 60 * u), (sx + 6, by - 60 - 60 * u), (sx - 2, by - 85 - 60 * u), n=10), 0.5 * al * (1 - u), 2)
    walk = float(sm(tr + 0.6, tr + 3.0, t))
    for k, gx in enumerate((760, 900)):                                                            # the guests: no, thank you
        turn = 1 if t < tr + 0.6 else -1
        villager(cv, gx + 300 * walk, 1150, 2.5, -turn, al * (1 - float(sm(0.7, 1.0, walk))), ph=(t * 6 if 0 < walk < 1 else None))
    if t > tr - 0.1 and t < tr + 1.4:
        speech(cv, 830, 780, 1.0, al * float(sm(tr - 0.1, tr + 0.2, t) * (1 - sm(tr + 1.1, tr + 1.4, t))), "No, thank you.", (0.2, 1))

def sc_today_comment(t, al, cv, a, b):
    """"you, today": a cruel comment (option "remark") flies in from the phone; it stops short; from "refuse"
    (line, default at+2) they put the phone down and it drifts away, never taken in."""
    e = t - a; sc = scene("today_comment"); tc = line_t(sc.get("comes", sc["at"] + 1)) + 0.3; tr = line_t(sc.get("refuse", sc["at"] + 2)) + 0.2
    stroke(cv["line"], [(40, 1120), (1040, 1120)], al, 5, 3, float(sm(-1.0, 0.8, e)))
    stroke(cv["line"], [(600, 943), (820, 943)], al, 7, 5); stroke(cv["line"], [(710, 943), (710, 1118)], al, 6)   # side table
    person_sit(cv, 300, 1120, 2.4, al, d=1, desk=False)
    down = float(sm(tr, tr + 0.8, t))
    px, py = 470 + (660 - 470) * down, 830 + (930 - 830) * down                                     # the phone: in hand, then set down
    fill(cv["line"], [(px - 16, py - 30), (px + 16, py - 30), (px + 16, py + 30), (px - 16, py + 30)], al)
    if down < 0.5: gold_add(cv, np.roll(np.roll(PHONE_GLOW, int(py - 930), 0), int(px - 336), 1), 0.4 * al * (1 - 2 * down))
    f = float(sm(tc, tc + 0.7, t)); g = float(sm(tr + 0.3, tr + 2.2, t))
    if t > tc:
        x = px + (560 - px) * f + 520 * g; y = py + (620 - py) * f - 120 * g
        speech(cv, x, y, 1.0, al * (1 - g), REMARK(), None, jag=True)

# ---------- "Blind men and the elephant" (Udana 6.4): each touches one part ----------
def _ell(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi, n=60):
    q = np.linspace(a0, a1, n); return np.stack([cx + rx * np.cos(q), cy + ry * np.sin(q)], 1)
ELEPHANT = {                                                     # side view facing left, feet at (0, 0): one outline in parts
    "body": [curve((230, -250), (200, -330), (100, -370), (0, -375), (-100, -360), n=50),
             np.array([[-105, -110], [-40, -115]], float), np.array([[15, -115], [105, -118]], float)],
    "head": [curve((-100, -360), (-170, -385), (-235, -355), (-265, -295), (-272, -230), n=40),
             np.array([[-208, -218], [-190, -200]], float)],
    "ear":  [curve((-150, -335), (-90, -330), (-68, -262), (-92, -190), (-140, -182), (-162, -235), (-150, -335), n=50)],
    "trunk": [curve((-272, -230), (-272, -140), (-258, -60), (-238, -22), (-214, -30), (-222, -58), (-238, -130), (-232, -200), (-208, -218), n=60)],
    "tusk": [curve((-215, -212), (-245, -180), (-282, -168), (-294, -182), n=20)],
    "foot": [np.array([[-190, -200], [-165, -130], [-165, 0], [-105, 0], [-105, -110]], float),
             np.array([[-40, -115], [-40, 0], [15, 0], [15, -115]], float),
             np.array([[105, -118], [105, 0], [162, 0], [170, -120], [212, -160], [230, -205], [230, -250]], float)],
    "tail": [curve((226, -240), (246, -200), (250, -150), n=20), np.array([[244, -152], [236, -118]]), np.array([[250, -152], [250, -114]]), np.array([[256, -152], [264, -118]])],
}
ELE_EYE = (-205, -300)
TOUCH = {"head": (-268, -300), "ear": (-100, -245), "foot": (135, -60), "tail": (250, -125), "trunk": (-262, -140), "tusk": (-294, -182)}

def gold_stroke(cv, pts, w, al):
    m = np.zeros((H, W), np.uint8); stroke(m, pts, 1.0, w); gold_add(cv, cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 9), al)

def sc_elephant(t, al, cv, a, b):
    """an elephant (faint: they can't see it) and blind people each touching one part. options: "touch" (line they
    reach out), "says": [{"part", "x", "d", "line", "word", "text"}], "fight" (line: shouting, shaking), "whole"
    (line: the whole elephant appears)."""
    e = t - a; sc = scene("elephant"); S, X0, Y0 = 1.2, 560, 1150
    tt = line_t(sc.get("touch", 2)); tf = line_t(sc.get("fight", 7)); tw = line_t(sc.get("whole", 9))
    whole = float(sm(tw, tw + 1.8, t))
    stroke(cv["line"], [(40, Y0), (1040, Y0)], al, 5, 3, float(sm(-1.5, 0.6, e)))
    T = lambda pts: xf(pts, X0, Y0, S)
    says = sc.get("says", [])
    lit = {}
    for m in says:
        ts = word_t(m["line"], m.get("word", ""), line_t(m["line"])) - 0.1
        lit[m["part"]] = float(sm(ts, ts + 0.5, t))
    for part, polys in ELEPHANT.items():
        on = max(lit.get(part, 0.0), whole)
        for pl in polys:
            stroke(cv["thin"], T(pl), 0.55 * al * float(sm(-1.0, 1.0, e)), 5)
            if on > 0: stroke(cv["line"], T(pl), al * on, 6, 5)
            if lit.get(part, 0) > 0 and whole < 1: gold_stroke(cv, T(pl), 14, 0.5 * al * lit[part] * (1 - whole))
    ex, ey = T([ELE_EYE])[0]; fill(cv["line"], _ell(ex, ey, 7, 7, n=16), al * whole)
    fight = float(sm(tf - 0.2, tf + 0.3, t)) * (1 - float(sm(tw - 0.3, tw + 0.5, t)))
    for k, m in enumerate(says):
        x, d = m["x"], m.get("d", 1); sh = 7 * math.sin(t * 38 + k * 2) * fight
        villager(cv, x + sh, Y0, 2.0, d, al)
        tx, ty = T([TOUCH[m["part"]]])[0]; sx, sy = x + sh + d * 12, Y0 - 66 * 2.0
        reach = float(sm(tt + 0.25 * k, tt + 0.8 + 0.25 * k, t)) * (1 - fight)
        stroke(cv["line"], [(sx, sy), (sx + (tx - sx) * reach, sy + (ty - sy) * reach)], al, 7, 5)
        ts = word_t(m["line"], m.get("word", ""), line_t(m["line"])) - 0.1
        sa = float(sm(ts, ts + 0.3, t)) * (1 - float(sm(tw - 0.4, tw, t)))
        if sa > 0:
            by = 520 + 70 * (k % 2); bx = min(max(x, 190), 890)
            if t < tf - 0.2: speech(cv, bx, by, 0.9, al * sa, m["text"], (0, 1))
            else: speech(cv, bx, by, 0.9, al * sa, m.get("shout", "Like this!"), None, jag=True)
    if fight > 0:
        for k in range(3):
            u = (t * 1.7 + k * 0.37) % 1
            sharp(cv, 260 + 230 * k + 30 * math.sin(t * 5 + k), 980 - 40 * u, 0.35 + 0.2 * u, al * fight * math.sin(math.pi * u))

def sc_today_dinner(t, al, cv, a, b):
    """"you, today": two people argue across a dinner table, each sure. From "pieces" (line) each holds half a circle;
    from "join" (line) the halves slide together into one whole and the shouting fades. options: "shout": [left, right]."""
    e = t - a; sc = scene("today_dinner"); tp = line_t(sc.get("pieces", sc["at"] + 1)); tj = line_t(sc.get("join", sc["at"] + 2))
    if "join_word" in sc: tj = word_t(sc["pieces"], sc["join_word"], tj)
    if "pieces_word" in sc: tp = word_t(sc["pieces"], sc["pieces_word"], tp)
    stroke(cv["line"], [(40, 1150), (1040, 1150)], al, 5, 3, float(sm(-1.0, 0.8, e)))
    stroke(cv["line"], [(395, 960), (685, 960)], al, 8, 6); stroke(cv["line"], [(540, 960), (540, 1148)], al, 7)   # the table
    for k, cx in enumerate((470, 610)):                                                             # two plates
        stroke(cv["line"], _ell(cx, 948, 38, 7, 0, math.pi), al, 4)
    person_sit(cv, 210, 1150, 2.3, al, d=1, desk=False)
    person_sit(cv, 870, 1150, 2.3, al, d=-1, desk=False)
    j = float(sm(tj, tj + 1.6, t)); calm = float(sm(tj - 0.2, tj + 0.6, t))
    sh = sc.get("shout", ["You're wrong!", "No, you are!"])
    for k, (x, txt) in enumerate(zip((300, 780), sh)):
        ts = a + 0.5 + 0.7 * k
        if t > ts: speech(cv, x, 330 + 60 * k, 1.0, al * float(sm(ts, ts + 0.3, t)) * (1 - calm), txt, None, jag=True)
    p = float(sm(tp, tp + 0.8, t))
    if p > 0:
        R = 95
        for k, (x0, a0) in enumerate(((300, math.pi / 2), (780, -math.pi / 2))):
            cx = x0 + (540 - x0) * j + (-6 if k == 0 else 6) * (1 - j); cy = 580 + (520 - 580) * j
            arc = _ell(cx, cy, R, R, a0, a0 + math.pi, 40)
            stroke(cv["line"], arc, al * p, 9, 7)
            gold_stroke(cv, arc, 18, 0.6 * al * p)

PETALS = np.random.default_rng(SEED + 3).random((40, 4))
def sc_letgo(t, al, cv, a, b):
    e = t - a; sc = scene("letgo"); d0 = line_t(sc.get("release", sc["at"] + 1)) - 0.2
    under = cv["line"]; cv["line"] = np.zeros_like(under)                            # own layer: fading in must not cut the scene below
    draw_figure(cv, 540, 880, 0.6, al, 1.0, heart=False)
    rel = float(sm(d0, d0 + 2.5, t))
    labels = sc.get("labels")
    if labels:                                                                                 # labels on the figure, each flying off as butterflies
        for k, txt in enumerate(labels):
            tk = d0 + 0.7 * k; lr = float(sm(tk, tk + 0.6, t))
            cx, cy = 540 + (-30, 35, -10)[k % 3], 900 + (-60, 0, 60)[k % 3]
            if lr < 1:
                m = text_mask(txt, 28); w_, h_ = m.shape[1] / 2 + 12, 24
                box = xf([(-w_, -h_), (w_, -h_), (w_, h_), (-w_, h_)], cx, cy - 30 * lr, 1.0, (-0.1, 0.08, -0.05)[k % 3])
                cv2.fillPoly(cv["line"], [np.round(box * 4).astype(np.int32)], 0, cv2.LINE_AA, 2)
                stroke(cv["line"], np.vstack([box, box[:1]]), al * (1 - lr), 3)
                put_text(cv["red"], txt, cx, cy - 30 * lr, 28, al * (1 - lr))
            for j in range(3):
                k_ = t - tk - 0.2 * j
                if 0 < k_ < 4.0:
                    x = cx + (j - 1) * 30 + 50 * math.sin(k_ * 1.6 + j + k); y = cy - (70 + 25 * j) * k_
                    pa = float(al * 0.9 * sm(0, 0.3, k_) * (1 - sm(2.6, 4.0, k_)))
                    butterfly({"line": cv["red"], "red": cv["red"]}, x, y, 0.32, pa, t * 12 + j * 2 + k, 0.4 * math.sin(t + j + k), spots=False)
    elif rel < 1: memory(cv, 565, 750, 0.72, al * (1 - rel), sc.get("memory", "woman"))                                     # what he still carries
    for k, (px, py, sp, ph) in enumerate(PETALS if not labels else []):                                             # ...dissolves into petals, rising
        k_ = (t - d0) - px * 0.8
        if 0 < k_ < 4.5:
            x = 490 + 150 * px + 40 * math.sin(k_ * 1.5 + ph * 6); y = 570 + 90 * py - (45 + 60 * sp) * k_
            pa = float(al * 0.8 * sm(0, 0.4, k_) * (1 - sm(2.8, 4.5, k_)))
            if sc.get("petal") == "butterfly":
                if k % 3 == 0: butterfly({"line": cv["red"], "red": cv["red"]}, x, y, 0.32, pa, t * 12 + ph * 6, 0.4 * math.sin(t + ph * 6), spots=False)
            else:
                cv2.ellipse(cv["red"], (int(x * 4), int(y * 4)), (int(7 * 4), int(4 * 4)), (k_ * 90 + ph * 360) % 360, 0, 360,
                            int(255 * pa), -1, cv2.LINE_AA, 2)
    cv["line"] = np.maximum(under, cv["line"])
    if rel > 0.6: gold_add(cv, LIGHT_FIG, 0.14 * al * float(sm(0.6, 1.0, rel)))

_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
LIGHT_FIG = np.exp(-(((_xx - 540) / 300) ** 2 + ((_yy - 860) / 300) ** 2)).astype(np.float32); del _yy, _xx

def draw_arrow(cv, tx, ty, ang, length, al, ink="line"):
    """an ink arrow whose tip is at (tx, ty), pointing along angle `ang` (radians)."""
    if al <= 0: return
    c, s = math.cos(ang), math.sin(ang); ux, uy = c, s; nx, ny = -s, c
    tail = (tx - length * ux, ty - length * uy)
    stroke(cv[ink], [tail, (tx - 12 * ux, ty - 12 * uy)], al, 5, 4)
    head = np.array([[tx, ty], [tx - 30 * ux + 12 * nx, ty - 30 * uy + 12 * ny], [tx - 30 * ux - 12 * nx, ty - 30 * uy - 12 * ny]])
    fill(cv[ink], head, al)
    for d_ in (0, 14):
        base = (tail[0] + d_ * ux, tail[1] + d_ * uy)
        for k in (-1, 1):
            stroke(cv[ink], [base, (base[0] - 14 * ux + 11 * k * nx, base[1] - 14 * uy + 11 * k * ny)], 0.85 * al, 3)

def sc_two_arrows(t, al, cv, a, b):
    """Sallatha Sutta (SN 36.6): the first arrow ("first" line) hits; the second ("second" line) comes from within,
    until "drop" (line), when the wise person lets the second arrow fall."""
    e = t - a; sc = scene("two_arrows")
    t1 = line_t(sc.get("first", 1)); t2 = line_t(sc.get("second", 3)); td = line_t(sc.get("drop", 8))
    stroke(cv["line"], [(40, 1150), (1040, 1150)], al, 5, 3, float(sm(-1.5, 0.6, e)))
    stroke(cv["thin"], HILLS, 0.35 * al, 3, None, float(sm(-1.0, 1.0, e)))
    villager(cv, 760, 1150, 2.6, -1, al)
    # first arrow: flies in from left and lands right at the shoulder
    f1 = float(sm(t1, t1 + 0.55, t))
    if f1 > 0:
        x1 = 160 + (712 - 160) * f1; y1 = 740 + (970 - 740) * f1
        ang1 = math.atan2(970 - 740, 712 - 160)
        draw_arrow(cv, x1, y1, ang1, 180, al * float(sm(0, 0.15, f1)), ink="line")
        if f1 >= 1:
            ring = float(sm(t1 + 0.52, t1 + 1.2, t))
            if ring < 1: stroke(cv["red"], np.stack([712 + 42 * ring * np.cos(ANG), 970 + 42 * ring * np.sin(ANG)], 1), 0.7 * al * (1 - ring), 3)
    # second arrow: lands too, then drops harmlessly at td
    f2 = float(sm(t2, t2 + 0.9, t)); dr = float(sm(td, td + 1.2, t))
    if f2 > 0:
        hx, hy = 350 + (728 - 350) * f2, 640 + (928 - 640) * f2                      # it lands beside the first
        ang2 = math.atan2(928 - 640, 728 - 350)
        x2 = hx + (520 - hx) * dr; y2 = hy + (1142 - hy) * dr
        ang = ang2 + (0.08 - ang2) * dr
        draw_arrow(cv, x2, y2, ang, 170, al * (1 - 0.55 * dr), ink="red" if dr < 0.6 else "thin")
    pain = float(sm(t2 + 0.6, t2 + 1.1, t)) * (1 - float(sm(td - 0.2, td + 0.5, t)))
    if pain > 0:
        for k, (sx, sy) in enumerate(((690, 770), (855, 815))):
            sharp(cv, sx + 4 * math.sin(t * 24 + k), sy, 0.45, 0.85 * al * pain)
    calm = float(sm(td + 0.3, td + 1.5, t))
    if calm > 0:
        m = np.zeros((H, W), np.uint8); cv2.circle(m, (760, 960), 140, 255, -1)
        gold_add(cv, cv2.GaussianBlur(m, (0, 0), 36).astype(np.float32) / 255, 0.32 * al * calm)

# ---------- "Kisa Gotami and the mustard seed" (Therigatha 10.1, commentary) ----------
def glow_at(cv, x, y, r, w):
    """a soft round gold light."""
    if w <= 0: return
    m = np.zeros((H, W), np.uint8); cv2.circle(m, (int(x), int(y)), int(r), 255, -1)
    gold_add(cv, cv2.GaussianBlur(m, (0, 0), max(2, r * 0.45)).astype(np.float32) / 255, w)

def gotami(cv, x, y, s, d, al, ph=None, bow=0.0, reach=0.0):
    """Kisa Gotami: a long robe, a shawl over the head with a red edge. feet at (x, y), facing d."""
    if al <= 0: return
    sw = math.sin(ph) if ph is not None else 0.0
    def T(pts):
        out = []
        for px, py in pts:
            k = max(0.0, (-py - 40) / 60.0); out.append([x + d * (px + 14 * bow * k) * s, y + (py + 7 * bow * k) * s])
        return np.array(out)
    for k in (1, -1): stroke(cv["line"], T([(3 * k, -12), (4 * k + 7 * sw * k, -1)]), al, max(2, 5 * s))
    fill(cv["line"], T([(-11, -78), (10, -78), (15, -40), (19, -8), (-18, -8), (-14, -40)]), al)
    h = T([(2, -92)])[0]; cv2.circle(cv["line"], (int(h[0] * 4), int(h[1] * 4)), int(12 * s * 4), int(255 * al), -1, cv2.LINE_AA, 2)
    fill(cv["line"], T([(-1, -107), (-13, -100), (-18, -76), (-20, -50), (-8, -56), (0, -80)]), al)         # the shawl
    stroke(cv["red"], T([(2, -108), (-12, -101), (-18, -76), (-21, -50)]), 0.85 * al, max(2, 3 * s))
    eye(cv, h[0], h[1], s * 0.75, d)
    if reach > 0: stroke(cv["line"], T([(6, -70), (6 + 18 * reach, -58), (6 + 32 * reach, -64)]), al, max(2, 5 * s))

def sc_cradle(t, al, cv, a, b):
    """a mother by an empty cradle; from "ask" (line) she turns to one person after another, who can't help."""
    e = t - a; sc = scene("cradle"); ta = line_t(sc.get("ask", 1))
    stroke(cv["line"], [(40, 1150), (1040, 1150)], al, 5, 3, float(sm(-1.5, 0.6, e)))
    rot = 0.10 * math.sin(e * 1.8) * math.exp(-0.28 * max(e, 0)); C = lambda pts: xf(pts, 230, 1150, 1.35, rot)     # it rocks, slower and slower
    stroke(cv["line"], C(_ell(0, -62, 92, 60, 0, math.pi, 40)), al, 6)
    stroke(cv["line"], C([(-92, -62), (92, -62)]), al, 6)
    stroke(cv["line"], C(curve((-92, -62), (-112, -104), (-84, -138), (-40, -126), n=24)), al, 6, 4)
    stroke(cv["line"], C(_ell(0, -40, 110, 38, math.radians(25), math.radians(155), 30)), al, 5)
    stroke(cv["red"], C([(-60, -62), (-30, -56), (0, -62), (30, -56), (60, -62)]), 0.6 * al, 4)                  # the blanket's edge
    xs = (640, 790, 940); u = float(np.clip((t - ta) / 3.0, 0, 1))
    gx = 430 + 100 * float(sm(ta - 0.2, ta + 1.2, t)); go = 0.0 < t - ta + 0.2 < 1.4
    gotami(cv, gx, 1150, 2.6, -1 if t < ta - 0.2 else 1, al, ph=t * 7 if go else None, bow=0.9 * (1 - float(sm(ta - 0.4, ta + 0.2, t))), reach=float(sm(ta + 0.6, ta + 1.3, t)))
    for k, x in enumerate(xs):
        away = t > ta + 1.3 + 0.55 * k                                                                           # each turns away
        villager(cv, x + 40 * float(sm(ta + 1.3 + 0.55 * k, ta + 2.6 + 0.55 * k, t)), 1150, 2.2, 1 if away else -1, al * float(sm(ta - 0.6 + 0.15 * k, ta + 0.2 + 0.15 * k, t)) * (1 - 0.45 * (1.0 if away else 0.0) * float(sm(ta + 1.3 + 0.55 * k, ta + 2.6 + 0.55 * k, t))))

def sc_seed_ask(t, al, cv, a, b):
    """she kneels her head to the Buddha; a mustard seed lights between them ("seed" line); then the condition
    ("home" line): a house outline closes around the seed."""
    e = t - a; sc = scene("seed_ask"); ts = word_t(sc.get("seed", sc["at"] + 1), "mustard"); th = word_t(sc.get("home", sc["at"] + 2), "home")
    stroke(cv["line"], [(40, 1150), (1040, 1150)], al, 5, 3, float(sm(-1.5, 0.6, e)))
    draw_figure(cv, 780, 960, 0.5, al, 1.0, heart=True)
    w = float(sm(-0.8, 1.2, e)); gotami(cv, 90 + 210 * w, 1150, 2.6, 1, al, ph=t * 7 if w < 1 else None, bow=0.7 * float(sm(1.0, 1.9, e)) * (1 - 0.6 * float(sm(ts, ts + 0.8, t))), reach=float(sm(ts, ts + 0.8, t)))
    p = float(sm(ts - 0.1, ts + 0.9, t))
    if p > 0:
        sx, sy = 660 + (540 - 660) * p, 930 + (640 - 930) * p + 6 * math.sin(t * 2)
        glow_at(cv, sx, sy, 34, 0.75 * al * p); cv2.circle(cv["line"], (int(sx * 4), int(sy * 4)), 11 * 4, int(255 * al * p), -1, cv2.LINE_AA, 2)
        hp = float(sm(th - 0.5, th + 0.9, t))
        if hp > 0: stroke(cv["line"], np.vstack([np.linspace(q, r, 20) for q, r in zip([(440, 740), (440, 600), (540, 515), (640, 600), (640, 740)], [(440, 600), (540, 515), (640, 600), (640, 740), (440, 740)])]), al, 6, 5, hp)

def sc_doors(t, al, cv, a, b):
    """door to door: at every house someone offers a seed ("seeds" line); then, beside each of them, the faint outline
    of the one they lost ("lost" line); at "whole" the view widens over the whole village."""
    e = t - a; sc = scene("doors"); ts = line_t(sc.get("seeds", sc["at"] + 1)); tl = word_t(sc.get("lost", sc["at"] + 2), sc.get("lost_word", "yes")); tw = line_t(sc.get("whole", sc["at"] + 4))
    stops = [(a, a + 1.6), (ts + 0.2, ts + 1.8), (tl + 0.7, tl + 2.2)]                                          # when she walks on to the next door
    n = sum(float(sm(q, r, t)) for q, r in stops); walking = any(q + 0.05 < t < r - 0.05 for q, r in stops)
    z = 1.0 - 0.52 * float(sm(tw - 0.4, tw + 2.2, t)); GAP = 470
    gw = -600 + GAP * n; cam = gw + 220; cam = cam + (GAP * 1.0 - cam) * float(sm(tw - 0.4, tw + 2.2, t))
    X = lambda xw: 540 + (xw - cam) * z; G = 1150 - 90 * (1 - z) / 0.52
    stroke(cv["line"], [(-20, G), (1100, G)], al, 5, 4)
    stroke(cv["thin"], HILLS, 0.4 * al, 3)
    for k in range(-2, 5):
        xw = GAP * k + 60; hh = (10, 0, 26, -14, 18, 6, 20)[k + 2]
        if not -330 < X(xw) < 1410: continue
        R = lambda pts: np.array([[X(xw + px), G + py * z] for px, py in pts])
        lw = max(3, 6 * z)
        stroke(cv["line"], R([(-130, 0), (-130, -290 - hh), (0, -400 - hh), (130, -290 - hh), (130, 0)]), al, lw)
        stroke(cv["line"], R([(-158, -268 - hh), (0, -400 - hh), (158, -268 - hh)]), al, lw)
        fill(cv["thin"], R([(-52, 0), (-52, -215), (62, -215), (62, 0)]), 0.10 * al); stroke(cv["line"], R([(-52, 0), (-52, -215), (62, -215), (62, 0)]), al, max(2, 4 * z))
        villager(cv, X(xw - 18), G, 1.75 * z, -1, al)
        seed = float(sm(ts - 0.1 + 0.15 * k, ts + 0.6 + 0.15 * k, t))
        if seed > 0:
            sx, sy = X(xw - 62), G - 130 * z
            stroke(cv["line"], [(X(xw - 24), G - 118 * z), (sx, sy + 6 * z)], al * seed, max(2, 6 * z))
            glow_at(cv, sx, sy - 6 * z, 22 * z, 0.7 * al * seed); cv2.circle(cv["line"], (int(sx * 4), int((sy - 6 * z) * 4)), int(7 * z * 4), int(255 * al * seed), -1, cv2.LINE_AA, 2)
        lost = float(sm(tl - 0.1, tl + 1.0, t))
        if lost > 0:                                                                                            # the one who is missing: only an outline
            o = [(-13, -8), (-10, -62), (-5, -72), (5, -72), (10, -62), (13, -8)]; q = 1.65
            stroke(cv["red"], R([(px * q + 34, py * q) for px, py in o]), 0.75 * al * lost, max(2, 3 * z))
            stroke(cv["red"], _ell(X(xw + 34), G - 88 * q * z, 12 * q * z, 12 * q * z), 0.75 * al * lost, max(2, 3 * z))
    still = float(sm(tw - 1.8, tw - 0.6, t))
    gotami(cv, X(gw), G, 2.3 * z, 1, al, ph=t * 7 if walking else None, bow=0.35 * still, reach=0.0 if walking else 0.8 * (1 - still))
    u = float(sm(0.3, 0.6, e)) * float(sm(tl - 0.15, tl + 0.2, t)) * (1 - float(sm(tl + 0.9, tl + 1.3, t)))
    if u > 0: speech(cv, min(max(X(GAP * 1 + 60), 260), 820), 640, 1.0, al * u, sc.get("answer", "Oh, yes."), (0, 1))

WIN = np.random.default_rng(SEED + 22).random((20, 3))
def sc_today_windows(t, al, cv, a, b):
    """"you, today": an apartment block at night, one lit window with someone in it, alone; from "others" (line) window
    after window lights up, someone in each."""
    e = t - a; sc = scene("today_windows"); to = line_t(sc.get("others", sc["at"] + 2))
    wash(cv["A"], np.array([[-20, -20], [1100, -20], [1100, 1150], [-20, 1150]]), 0.16 * al)
    stroke(cv["line"], [(40, 1150), (1040, 1150)], al, 5, 3, float(sm(-1.0, 0.8, e)))
    stroke(cv["line"], [(200, 1150), (200, 330), (880, 330), (880, 1150)], al, 7, 6, float(sm(-0.8, 0.9, e)))
    stroke(cv["line"], [(180, 330), (900, 330)], al, 8)
    mx, my = 960, 250; cv2.circle(cv["thin"], (mx * 4, my * 4), 36 * 4, int(200 * al), 4, cv2.LINE_AA, 2)
    for r in range(5):
        for c in range(4):
            i = 4 * r + c; mine = (r, c) == (2, 1); x, y = 285 + 170 * c, 425 + 148 * r
            on = 1.0 if mine else 0.0
            if not mine and WIN[i, 0] < 0.8: ton = to + 0.2 + 2.6 * WIN[i, 1]; on = float(sm(ton, ton + 0.5, t))
            stroke(cv["line"], [(x - 46, y - 50), (x + 46, y - 50), (x + 46, y + 50), (x - 46, y + 50), (x - 46, y - 50)], al, 4)
            if on <= 0: stroke(cv["thin"], [(x, y - 48), (x, y + 48)], 0.5 * al, 2); continue
            m = np.zeros((H, W), np.uint8); cv2.rectangle(m, (x - 44, y - 48), (x + 44, y + 48), 255, -1)
            gold_add(cv, np.maximum(m.astype(np.float32) / 255, 0.7 * cv2.GaussianBlur(m, (0, 0), 16).astype(np.float32) / 255), (0.85 if mine else 0.6) * al * on)
            px = x + (0 if mine else 18 * (WIN[i, 2] - 0.5)); dip = 5 if mine else 0
            fill(cv["line"], [(px - 23, y + 48), (px - 17, y + 8), (px + 17, y + 8), (px + 23, y + 48)], al * on)
            cv2.circle(cv["line"], (int((px + dip) * 4), int((y - 10 + dip) * 4)), 15 * 4, int(255 * al * on), -1, cv2.LINE_AA, 2)

def sc_together(t, al, cv, a, b):
    """closing: the sitting figure; from "join" (line) others appear beside them, and the light is shared."""
    sc = scene("together"); tj = line_t(sc.get("join", sc["at"] + 1)) - 0.3
    under = cv["line"]; cv["line"] = np.zeros_like(under)                            # own layer: fading in must not cut the scene below
    draw_figure(cv, 540, 880, 0.6, al, 1.0, heart=False)
    for k, (x, y, s_) in enumerate(((314, 966, 0.21), (766, 966, 0.21))):
        p = float(sm(tj + 0.35 * k, tj + 1.4 + 0.35 * k, t))
        if p > 0: draw_figure(cv, x, y, s_, al * p, 1.0, heart=False); glow_at(cv, x, y - 6, 12, 0.8 * al * p)
    cv["line"] = np.maximum(under, cv["line"])
    g = float(sm(tj, tj + 2.0, t))
    if g > 0: gold_add(cv, LIGHT_FIG, 0.35 * al * g)

# ---------- "The frog in the well" (Zhuangzi 17) ----------
def blob(canvas, x, y, r, al): cv2.circle(canvas, (int(x * 4), int(y * 4)), max(1, int(r * 4)), int(255 * min(al, 1)), -1, cv2.LINE_AA, 2)

def frog(cv, x, y, s, d, al, hop=0.0, gape=0.0):
    """a small ink frog, side view facing d, feet at (x, y). hop 0..1 stretches the legs; gape opens the mouth."""
    if al <= 0: return
    T = lambda pts: np.array([[x + d * px * s, y + py * s] for px, py in pts])
    fill(cv["line"], T(curve((-40, -12), (-34, -34), (-8, -56), (22, -66), (44, -56), (50, -42), (34, -26), (10, -8), (-20, -4), (-40, -12), n=60)), al)
    if hop > 0.05:
        stroke(cv["line"], T([(-28, -14), (-52, -2 + 10 * hop), (-70, 16 * hop), (-86, 12 + 14 * hop)]), al, max(2, 9 * s), max(2, 5 * s))
        stroke(cv["line"], T([(22, -20), (40, -4), (52, 6)]), al, max(2, 7 * s))
    else:
        fill(cv["line"], T(curve((-46, -4), (-40, -32), (-16, -30), (-2, -8), (-20, 0), (-46, -4), n=40)), al)
        stroke(cv["line"], T([(-40, -2), (-4, -2)]), al, max(2, 6 * s))
        stroke(cv["line"], T([(24, -26), (26, -10), (22, -2), (38, -2)]), al, max(2, 7 * s))
    ex, ey = T([(24, -68)])[0]; blob(cv["line"], ex, ey, 12 * s, al); blob(cv["line"], ex + d * 2 * s, ey - 1 * s, (4.5 + 2 * gape) * s, 0)
    if gape > 0: fill(cv["line"], T([(54, -50 - 4 * gape), (26, -44), (52, -40 + 10 * gape)]), 0.001); fill_paper(cv["line"], T([(56, -50), (26, -44), (54, -40 + 8 * gape)]))
    else: fill_paper(cv["line"], T([(50, -47), (26, -43), (26, -41), (50, -44)]))

def fill_paper(canvas, poly): cv2.fillPoly(canvas, [np.round(np.asarray(poly) * 4).astype(np.int32)], 0, cv2.LINE_AA, 2)

def turtle(cv, x, y, s, d, al, ph=None, reach=0.0, tilt=0.0, talk_=0.0):
    """the big sea turtle, side view facing d, feet at (x, y). reach 0..1: the front leg goes down into the well."""
    if al <= 0: return
    sw = math.sin(ph) if ph is not None else 0.0
    T = lambda pts: xf([(d * px, py) for px, py in pts], x, y, s, d * tilt)
    shell = np.vstack([curve((-118, -46), (-104, -104), (-50, -146), (14, -150), (74, -118), (104, -52), n=80), [(-118, -46)]])
    stroke(cv["line"], T([(-66, -44), (-72 - 12 * sw, -4), (-88 - 12 * sw, -2)]), al, max(3, 22 * s), max(3, 14 * s))           # back leg
    stroke(cv["line"], T([(64, -46), (80 + 12 * sw * (1 - reach) + 34 * reach, -6 + 52 * reach), (94 + 12 * sw * (1 - reach) + 30 * reach, -2 + 88 * reach)]), al, max(3, 22 * s), max(3, 14 * s))
    stroke(cv["line"], T([(-112, -46), (-146, -34)]), al, max(2, 9 * s), max(2, 4 * s))                                         # tail
    nod = 4 * math.sin(talk_ * 9) if talk_ else 0
    stroke(cv["line"], T(curve((88, -62), (116, -70), (134, -92 + nod), n=20)), al, max(3, 26 * s), max(3, 24 * s))             # neck
    h = T([(148, -104 + nod)])[0]; stroke(cv["line"], T([(138, -104 + nod), (160, -100 + nod)]), al, max(3, 36 * s), max(3, 26 * s)); blob(cv["line"], *h, 20 * s, al)
    e_ = T([(156, -110 + nod)])[0]; blob(cv["line"], e_[0], e_[1], 4.2 * s, 0)
    fill_paper(cv["line"], T(shell)); wash(cv["A"], T(shell), 0.20 * al)
    stroke(cv["line"], T(shell), al, max(3, 8 * s)); stroke(cv["line"], T([(-122, -44), (108, -48)]), al, max(3, 9 * s))
    for q in (curve((-62, -48), (-58, -100), (-46, -142), n=20), curve((0, -48), (0, -100), (-4, -150), n=20), curve((58, -50), (54, -96), (44, -136), n=20), curve((-104, -92), (-30, -104), (40, -102), (94, -84), n=30)):
        stroke(cv["line"], T(q), 0.8 * al, max(2, 4 * s))

def well_wall(cv, x0, x1, y0, y1, al, rows=None, off=0):
    """a strip of brick wall between x0..x1, y0 (top)..y1 (bottom)."""
    if al <= 0 or y1 - y0 < 4: return
    stroke(cv["line"], [(x0, y0), (x0, y1)], al, 5); stroke(cv["line"], [(x1, y0), (x1, y1)], al, 5)
    for k, yy in enumerate(np.arange(y1, y0 - 1, -46)):
        stroke(cv["line"], [(x0, yy), (x1, yy)], 0.8 * al, 3)
        if yy - 46 >= y0 - 1: xm = x0 + (x1 - x0) * (0.36 if (k + off) % 2 else 0.68); stroke(cv["line"], [(xm, yy), (xm, yy - 46)], 0.7 * al, 3)

def ripples_(cv, x0, x1, y, t, al, amp=5, wl=90.0, ink="line", w=4, sp=1.6):
    xs = np.linspace(x0, x1, max(20, int((x1 - x0) / 8))); stroke(cv[ink], np.stack([xs, y + amp * np.sin(xs / wl * 2 * math.pi + t * sp)], 1), al, w)

def sc_frog_well(t, al, cv, a, b):
    """a cutaway well: the frog hops rail -> ledge -> water; a turtle arrives ("visit" line), tries one leg ("stuck" line)."""
    e = t - a; sc = scene("frog_well"); tv = line_t(sc.get("visit", 1)); ts = line_t(sc.get("stuck", 3))
    XL, XR, G, TOP, WL, BOT = 190, 620, 700, 610, 1060, 1180; g = float(sm(-1.5, 0.6, e))
    for x0, x1, o in ((XL - 62, XL, 0), (XR, XR + 62, 1)): well_wall(cv, x0, x1, TOP, BOT, al * g, off=o)
    stroke(cv["line"], [(20, G), (XL - 62, G)], al, 6); stroke(cv["line"], [(XR + 62, G), (1060, G)], al, 6)
    stroke(cv["line"], [(XL - 76, TOP), (XL + 12, TOP)], al, 9); stroke(cv["line"], [(XR - 12, TOP), (XR + 76, TOP)], al, 9)
    stroke(cv["line"], [(XL, BOT), (XR, BOT)], al, 5)
    wash(cv["A"], np.array([[XL + 4, WL], [XR - 4, WL], [XR - 4, BOT], [XL + 4, BOT]]), 0.5 * al)
    for k in range(3): ripples_(cv, XL + 8 + 30 * k, XR - 8 - 24 * k, WL + 34 * k, t + k, al * (1 - 0.25 * k), 4, 80, w=4 - k)
    LED = (XR - 92, 860); stroke(cv["line"], [(LED[0] - 40, LED[1]), (XR, LED[1])], al, 9); stroke(cv["line"], [(LED[0] - 40, LED[1]), (LED[0] - 20, LED[1] + 30), (XR, LED[1] + 30)], al, 4)
    # the frog's happy round: rail, water, ledge, then up on the left rail to talk
    P_ = [(XL - 30, TOP - 4), (330, WL + 4), LED, (XL - 30, TOP - 4)]; ks = [a + 0.9, a + 2.0, max(a + 3.1, tv - 0.9)]
    x, y = P_[0]; hp = 0.0; d = 1
    for k, tk in enumerate(ks):
        u = float(np.clip((t - tk) / 0.6, 0, 1)); q, r = P_[k], P_[k + 1]
        if u > 0: x = q[0] + (r[0] - q[0]) * u; y = q[1] + (r[1] - q[1]) * u - 190 * math.sin(math.pi * u) * (1 if k != 1 else 0.6); hp = math.sin(math.pi * u); d = 1 if r[0] > q[0] or u >= 1 and k == 2 else -1
    sp = t - ks[0] - 0.6
    if 0 < sp < 0.9:
        for k in (-2, -1, 1, 2): blob(cv["line"], 330 + 34 * k * (0.5 + sp), WL - (110 - 18 * abs(k)) * math.sin(math.pi * min(1, sp / 0.8)), 5, al * (1 - sp / 0.9))
    proud = 5 * abs(math.sin(t * 5)) if tv < t < ts - 0.3 else 0
    frog(cv, x, y - proud, 1.45, d, al, hop=hp)
    w = float(sm(tv - 1.6, tv + 0.9, t)); r_ = float(sm(ts, ts + 0.8, t)); wob = 0.035 * math.sin(t * 17) * float(sm(ts + 0.9, ts + 1.2, t)) * (1 - float(sm(b - 0.6, b, t)))
    tx = 1330 + (872 - 1330) * w - 142 * r_; turtle(cv, tx, G - 4 - 44 * float(sm(ts - 0.1, ts + 0.6, t)), 1.15, -1, al, ph=t * 6 if w < 1 else None, reach=r_, tilt=0.06 * r_ + wob)

def sc_sea_tale(t, al, cv, a, b):
    """the turtle tells of the sea: it opens wide over them; a sounding line never finds the bottom ("deep" line); flood rain
    ("flood") and drought sun ("drought", words on the same line) leave the waterline where it was; the frog is speechless ("hush")."""
    e = t - a; sc = scene("sea_tale"); td = line_t(sc.get("deep", sc["at"] + 1)); lf = sc.get("flood", sc["at"] + 2)
    tf = word_t(lf, "flood") - 0.4; tr = word_t(lf, "drought") - 0.4; th = line_t(sc.get("hush", sc["at"] + 3))
    G = 1180; o = float(sm(0.4, 2.4, e)); HZ = 560
    stroke(cv["line"], [(40, G), (1040, G)], al, 5)
    turtle(cv, 260, G - 2, 0.95, 1, al, talk_=t if t < th - 0.4 else 0.0)
    for k in range(3): yy = G - 92 + 46 * k; stroke(cv["line"], [(752, yy), (980, yy)], 0.85 * al, 3); [stroke(cv["line"], [(x_, yy), (x_, min(G, yy + 46))], 0.7 * al, 3) for x_ in (range(800, 960, 64) if k % 2 else range(832, 960, 64)) if yy < G]
    for x_ in (752, 980): stroke(cv["line"], [(x_, G - 92), (x_, G)], al, 5)
    stroke(cv["line"], [(736, G - 94), (996, G - 94)], al, 8)
    h_ = float(sm(th - 0.1, th + 0.5, t)); frog(cv, 856, G - 97, 1.35, -1, al, gape=h_)
    if o <= 0: return
    half = 540 * o; x0, x1 = 540 - half, 540 + half
    m = np.zeros((H, W), np.float32); yy = np.arange(HZ, 990); xa, xb = max(0, int(x0)), min(W, int(x1))            # darker with depth, then lost: no bottom
    m[HZ:990, xa:xb] = ((0.14 + 0.46 * sm(HZ, 840, yy)) * (1 - sm(850, 990, yy)))[:, None] * (np.clip(np.minimum(np.arange(xa, xb) - x0, x1 - np.arange(xa, xb)) / (1 + 170 * (1 - sm(0.8, 1.0, o))), 0, 1))[None, :]; np.maximum(cv["A"], (m * al * o).astype(np.float32), out=cv["A"])
    stroke(cv["line"], [(x0, HZ), (x1, HZ)], al, 5)
    for k in range(8): ripples_(cv, x0, x1, HZ + 24 + 9 * k * (1 + 0.5 * k), t * 0.8 + k * 1.7, al * o * (0.85 - 0.08 * k), 2 + 1.3 * k, 110 + 34 * k, w=4)
    bt = float(sm(td - 0.8, td - 0.1, t)) * (1 - float(sm(tf - 0.5, tf, t)))
    if bt > 0:                                                                                     # a tiny boat, and its weighted line
        bx, by = 540, HZ + 34 + 3 * math.sin(t * 2)
        stroke(cv["line"], curve((bx - 60, by - 12), (bx - 30, by + 8), (bx + 30, by + 8), (bx + 60, by - 12), n=30), al * bt, 8)
        stroke(cv["line"], [(bx, by + 4), (bx, by - 96)], al * bt, 4); fill(cv["line"], [(bx + 6, by - 92), (bx + 50, by - 22), (bx + 6, by - 22)], 0.8 * al * bt)
        dp = 285 * float(np.clip((t - td) / 2.6, 0, 1)); 
        if dp > 4: stroke(cv["red"], [(bx - 34, by), (bx - 34, by + dp)], al * bt, 4); blob(cv["red"], bx - 34, by + dp, 9, al * bt)
    rn = float(sm(tf, tf + 0.4, t)) * (1 - float(sm(tr - 0.2, tr + 0.3, t)))
    if rn > 0:
        for k in range(70):
            px, py, ps = RAIN_[k]; y = 300 + ((py * 260 + t * (520 + 200 * ps)) % 250); x = 40 + 1000 * px
            stroke(cv["line"], [(x, y), (x - 8, y + 34)], 0.75 * al * rn, 3)
    sn = float(sm(tr, tr + 0.5, t)) * (1 - 0.0 * h_)
    if sn > 0:
        stroke(cv["line"], _ell(540, 440, 62, 62), al * sn, 6); glow_at(cv, 540, 440, 84, 0.95 * al * sn)
        for k in range(12): q = k * math.pi / 6; stroke(cv["line"], [(540 + 82 * math.cos(q), 440 + 82 * math.sin(q)), (540 + (104 + 6 * math.sin(t * 3 + k)) * math.cos(q), 440 + (104 + 6 * math.sin(t * 3 + k)) * math.sin(q))], al * sn, 5)
RAIN_ = np.random.default_rng(SEED + 41).random((70, 3))

def sc_today_phone(t, al, cv, a, b):
    """"you, today": someone with a phone; the same small hearts float up ("more" line) while a well of bricks rises around
    them ("world" line); at "sea" (line) the bricks sink and there is a horizon."""
    e = t - a; sc = scene("today_phone"); tm = line_t(sc.get("more", sc["at"] + 1)); tw = line_t(sc.get("world", sc["at"] + 2)); ts = line_t(sc.get("sea", sc["at"] + 3))
    G = 1150; up = float(np.clip((t - tm + 0.2) / (tw + 1.6 - tm), 0, 1)); dn = float(sm(ts - 0.1, ts + 1.5, t)); top = G - 760 * up * (1 - dn)
    if dn > 0:                                                                                     # the sea was there all along
        glow_at(cv, 800, 700, 110, 0.8 * al * dn); arc = _ell(800, 720, 84, 84, math.pi, 2 * math.pi, 50); stroke(cv["line"], arc, al * dn, 6)
        stroke(cv["line"], [(20, 720), (1060, 720)], al * dn, 5); yy = np.arange(720, 1060); np.maximum(cv["A"][720:1060], ((0.16 + 0.26 * sm(720, 940, yy)) * (1 - sm(930, 1060, yy)) * al * dn)[:, None].astype(np.float32), out=cv["A"][720:1060])
        for k in range(6): ripples_(cv, 20, 1060, 748 + 12 * k * (1 + 0.5 * k), t * 0.8 + 1.7 * k, al * dn * (0.7 - 0.08 * k), 2 + 1.2 * k, 120 + 30 * k, w=4)
    stroke(cv["line"], [(40, G), (1040, G)], al, 5)
    for x0, x1, o in ((190, 262, 0), (818, 890, 1)): well_wall(cv, x0, x1, top, G, al * (1 - 0.9 * float(sm(0.75, 1.0, dn))), off=o)
    X, Y, S = 480, G, 2.5; person_sit(cv, X, Y, S, al, slump=1.0 * (1 - dn), d=1, desk=False)
    px, py = X + 66 * S, Y - 112 * S; lit = 1 - 0.75 * dn
    stroke(cv["line"], xf([(-15, -27), (15, -27), (15, 27), (-15, 27), (-15, -27)], px + 8, py, 1.25, 0.25), al, 5); glow_at(cv, px - 4, py, 46, 0.95 * al * lit)
    hv = float(sm(tm - 0.2, tm + 0.3, t)) * (1 - float(sm(ts - 0.3, ts + 0.4, t)))
    for k in range(7):                                                                             # the same little heart, again and again
        u = ((t - tm) * 0.42 + k / 7.0) % 1.0
        if hv > 0 and t - tm > 0.0 and (t - tm) * 0.42 + k / 7.0 >= 1.0 - 1e-6 or (hv > 0 and k == 0 and t > tm):
            hx = px + 30 + 22 * math.sin(u * 6 + k); hy = py - 60 - 330 * u; fa = al * hv * float(sm(0, 0.12, u) * (1 - sm(0.75, 1.0, u)))
            q = np.linspace(0, 2 * math.pi, 40); hp = np.stack([16 * np.sin(q) ** 3, -(13 * np.cos(q) - 5 * np.cos(2 * q) - 2 * np.cos(3 * q) - np.cos(4 * q))], 1)
            fill(cv["red"], xf(hp, hx, hy, 1.25), 0.9 * fa)

def sc_shore(t, al, cv, a, b):
    """closing: the sitting figure by the sea; from "hop" (line) a small frog comes to sit beside them."""
    sc = scene("shore"); th = line_t(sc.get("hop", sc["at"] + 1)) - 0.2
    under = cv["line"]; cv["line"] = np.zeros_like(under)
    draw_figure(cv, 540, 880, 0.6, al, 1.0, heart=False)
    u = float(np.clip((t - th) / 1.4, 0, 1)); v = (u * 2) % 1.0 if u < 1 else 0.0; n_ = min(2, int(u * 2 + 1e-6))
    if u > 0: frog(cv, 52 + 125 * (n_ + (v if u < 1 else 0)), 1044 - 90 * math.sin(math.pi * v), 1.0, 1, al * float(sm(0, 0.15, u)), hop=math.sin(math.pi * v))
    cv["line"] = np.maximum(under, cv["line"])
    g = float(sm(th, th + 2.0, t))
    if g > 0: gold_add(cv, LIGHT_FIG, 0.3 * al * g)

def draw_boat(cv, cx, cy, s, d, al, has_person=True, tilt=0.0):
    """a wooden river skiff at (cx, cy), facing d (+1 right), optionally carrying a seated/standing villager."""
    if al <= 0: return
    if has_person:
        villager(cv, cx - 10 * d * s, cy - 6 * s, 1.9 * s, d, al)
    hull = curve((-110, -28), (-78, 8), (78, 8), (110, -28), n=40)
    top = np.array([(-110, -28), (110, -28)], np.float64)
    fill(cv["thin"], xf(np.vstack([hull, top[::-1]]), cx, cy, s, tilt), 0.25 * al)
    stroke(cv["line"], xf(hull, cx, cy, s, tilt), al, max(2, 6 * s), max(2, 5 * s))
    stroke(cv["line"], xf(top, cx, cy, s, tilt), al, max(2, 4 * s))

def sc_empty_boat(t, al, cv, a, b):
    """Zhuangzi ch. 20: an empty boat bumps yours ("bump1") with no anger; a boat with someone inside
    ("person2", "bump2") brings shouting ("shout") until "calm"."""
    e = t - a; sc = scene("empty_boat")
    tb1 = line_t(sc.get("bump1", 1)); tp2 = line_t(sc.get("person2", 3))
    tb2 = line_t(sc.get("bump2", 4)); tsh = line_t(sc.get("shout", 5)); tca = line_t(sc.get("calm", 7))
    WY = 1120
    stroke(cv["line"], [(40, WY), (1040, WY)], al, 4, 3, float(sm(-1.5, 0.6, e)))
    for k in range(4):
        rx = 140 + ((k * 240 + t * 28) % 860); ry = WY + 26 + (k % 2) * 20
        stroke(cv["thin"], [(rx - 65, ry), (rx + 65, ry)], 0.45 * al, 2)
    for k in range(3):
        mx = 90 + ((t * 18 + k * 330) % 900); my = 690 + 75 * k
        stroke(cv["thin"], [(mx, my), (mx + 220, my + 4)], 0.3 * al, 3)
    bob1 = 4 * math.sin(t * 1.5); bob2 = 4 * math.cos(t * 1.3)
    bump1_rock = 0.05 * math.sin((t - tb1 - 0.8) * 6) * float(sm(tb1 + 0.8, tb1 + 0.95, t) * (1 - sm(tb1 + 1.4, tb1 + 2.0, t)))
    bump2_rock = 0.06 * math.sin((t - tb2 - 0.6) * 7) * float(sm(tb2 + 0.6, tb2 + 0.75, t) * (1 - sm(tb2 + 1.3, tb2 + 2.0, t)))
    draw_boat(cv, 770, WY + bob1, 1.0, -1, al, has_person=True, tilt=bump1_rock + bump2_rock)
    if t < tp2 + 0.4:
        p1 = float(sm(a + 0.2, tb1 + 0.8, t))
        ret1 = float(sm(tp2 - 0.7, tp2 + 0.3, t))
        x_b2 = 170 + (555 - 170) * p1 - 360 * ret1
        draw_boat(cv, x_b2, WY + bob2, 0.95, 1, al * (1 - ret1), has_person=False, tilt=-bump1_rock)
    if t > tp2 - 0.2:
        p2 = float(sm(tp2, tb2 + 0.6, t))
        drift_out = float(sm(tca, tca + 2.0, t))
        x_b2 = 160 + (555 - 160) * p2 - 220 * drift_out
        draw_boat(cv, x_b2, WY + bob2, 0.95, 1, al * float(sm(tp2 - 0.2, tp2 + 0.4, t)), has_person=True, tilt=-bump2_rock)
    sh = float(sm(tsh - 0.1, tsh + 0.3, t)) * (1 - float(sm(tca - 0.2, tca + 0.4, t)))
    if sh > 0:
        speech(cv, 740, 740, 0.95, al * sh, "Keep clear!", (0.2, 1), jag=True)
        for k, (sx, sy) in enumerate(((660, 860), (850, 845))):
            sharp(cv, sx + 4 * math.sin(t * 26 + k), sy, 0.42, 0.85 * al * sh)
    calm = float(sm(tca + 0.3, tca + 1.5, t))
    if calm > 0:
        m = np.zeros((H, W), np.uint8); cv2.circle(m, (760, 1000), 150, 255, -1)
        gold_add(cv, cv2.GaussianBlur(m, (0, 0), 36).astype(np.float32) / 255, 0.3 * al * calm)

def sc_lute(t, al, cv, a, b):
    """Sona Sutta (AN 6.55): a monk bows beside a stringed lute ("lute"); strings pulled too tight ("tight"),
    hanging too loose ("loose"), then tuned neither too tight nor too loose ("tuned")."""
    e = t - a; sc = scene("lute")
    tl = line_t(sc.get("lute", 2)); tt = line_t(sc.get("tight", 3))
    tlo = line_t(sc.get("loose", 5)); ttu = line_t(sc.get("tuned", 6))
    stroke(cv["line"], [(40, 1150), (1040, 1150)], al, 5, 3, float(sm(-1.5, 0.6, e)))
    draw_figure(cv, 210, 995, 0.42, al * (1 - 0.3 * float(sm(tl, tl + 0.8, t))), 1.0, heart=False)
    la = al * float(sm(tl - 0.5, tl + 0.5, t))
    if la > 0.005:
        # traditional wooden vina / lute body on right-center, strings spanning x=420..880 at y~760
        cx, cy = 770, 790
        body = np.stack([cx + 135 * np.cos(ANG), cy + 95 * np.sin(ANG)], 1)
        fill(cv["thin"], body, 0.22 * la)
        stroke(cv["line"], body, la, 7, 6)
        cv2.circle(cv["thin"], (cx * 4, cy * 4), 34 * 4, int(255 * 0.65 * la), 3, cv2.LINE_AA, 2)
        stroke(cv["line"], [(410, cy - 28), (645, cy - 24)], la, 7, 5)
        stroke(cv["line"], [(410, cy + 28), (645, cy + 24)], la, 7, 5)
        stroke(cv["line"], [(410, cy - 36), (410, cy + 36)], la, 7)
        stroke(cv["line"], [(745, cy - 42), (745, cy + 42)], la, 6)
        for k in range(3):
            stroke(cv["line"], [(410 - 12, cy - 20 + 20 * k), (410, cy - 20 + 20 * k)], la, 4)
        w_tight = float(sm(tt, tt + 0.4, t)) * (1 - float(sm(tlo - 0.2, tlo + 0.3, t)))
        w_loose = float(sm(tlo, tlo + 0.5, t)) * (1 - float(sm(ttu - 0.2, ttu + 0.4, t)))
        w_tuned = float(sm(ttu, ttu + 0.6, t))
        xs = np.linspace(410, 745, 50)
        u = (xs - 410) / (745 - 410)
        for k in range(3):
            y0 = cy - 18 + 18 * k
            sag = 48 * w_loose * np.sin(math.pi * u)
            vib_t = 9 * w_tight * math.sin(t * 55 + k * 2) * np.sin(math.pi * u)
            vib_h = 5 * w_tuned * math.sin(t * 16 + k * 1.4) * np.sin(math.pi * u)
            pts = np.stack([xs, y0 + sag + vib_t + vib_h], 1)
            ink = "red" if w_tight > 0.35 else ("thin" if w_loose > 0.35 else "line")
            stroke(cv[ink], pts, la, 4 if w_tight < 0.35 else 5)
            if w_tuned > 0.1:
                gold_stroke(cv, pts, 14, 0.55 * la * w_tuned)
        if w_tight > 0.2:
            for k, (sx, sy) in enumerate(((560, 650), (630, 890))):
                sharp(cv, sx + 3 * math.sin(t * 32 + k), sy, 0.38, 0.85 * la * w_tight)
        if w_tuned > 0.2:
            m = np.zeros((H, W), np.uint8); cv2.circle(m, (580, cy), 170, 255, -1)
            gold_add(cv, cv2.GaussianBlur(m, (0, 0), 38).astype(np.float32) / 255, 0.28 * la * w_tuned)

def draw_raft(cv, cx, cy, s, al, rot=0.0):
    """a simple log-and-reed raft centred at (cx, cy)."""
    if al <= 0: return
    plank = np.array([(-90, -8), (90, -8), (82, 10), (-82, 10)], np.float64)
    fill(cv["thin"], xf(plank, cx, cy, s, rot), 0.35 * al)
    stroke(cv["line"], xf([(-90, -8), (90, -8)], cx, cy, s, rot), al, max(2, 6 * s))
    stroke(cv["line"], xf([(-82, 10), (82, 10)], cx, cy, s, rot), al, max(2, 5 * s))
    for lx in (-54, -18, 18, 54):
        stroke(cv["line"], xf([(lx, -10), (lx, 12)], cx, cy, s, rot), al, max(2, 4 * s))

def sc_raft(t, al, cv, a, b):
    """Alagaddupama Sutta (MN 22): cross a river on a raft ("build", "cross"), hoist it onto your back
    ("lift"), then set it down on the shore ("leave")."""
    e = t - a; sc = scene("raft")
    tb = line_t(sc.get("build", 2)); tc = line_t(sc.get("cross", 3))
    tli = line_t(sc.get("lift", 6)); tle = line_t(sc.get("leave", 7))
    WY = 1130
    stroke(cv["line"], [(40, WY - 14), (245, WY - 14), (285, WY + 18)], al, 5, 4)        # near shore (left)
    stroke(cv["line"], [(740, WY + 18), (780, WY - 14), (1040, WY - 14)], al, 5, 4)      # safe shore (right)
    stroke(cv["thin"], [(270, WY + 12), (755, WY + 12)], 0.55 * al, 3)                    # river surface
    for k in range(4):
        rx = 310 + ((k * 105 + t * 22) % 380); ry = WY + 28 + (k % 2) * 18
        stroke(cv["thin"], [(rx, ry), (rx + 65, ry)], 0.4 * al, 2)
    # crossing & shore motion
    cr = float(sm(tc, tc + 2.6, t))
    ra = al * float(sm(tb - 0.3, tb + 0.5, t))
    bob = 4 * math.sin(t * 2.2) * (1 - float(sm(0.85, 1.0, cr)))
    rx_ = 340 + (795 - 340) * cr; ry_ = (WY + 2 + bob) - 16 * float(sm(0.8, 1.0, cr))
    lift_u = float(sm(tli, tli + 1.0, t)) * (1 - float(sm(tle, tle + 1.0, t)))
    # traveller position: starts on left shore, rides raft, steps onto right shore, then walks slightly right
    vx = 180 + (340 - 180) * float(sm(tb + 0.2, tc, t)) + (795 - 340) * cr + 95 * float(sm(tle + 0.3, tle + 1.6, t))
    vy = (WY - 14) + 12 * float(sm(tb + 0.2, tc, t)) * (1 - float(sm(0.8, 1.0, cr))) + bob
    ph = (t * 6.5) if (tle + 0.3 < t < tle + 1.6) else None
    villager(cv, vx, vy, 2.2, 1, al, ph=ph)
    # raft position: rises overhead during lift, then rests back on shore
    raft_x = rx_ + 15 * lift_u - 45 * float(sm(tle + 0.2, tle + 1.0, t))
    raft_y = ry_ - 225 * lift_u
    if ra > 0.005:
        draw_raft(cv, raft_x, raft_y, 0.95, ra, rot=-0.06 * lift_u)
    calm = float(sm(tle + 0.4, tle + 1.6, t))
    if calm > 0:
        m = np.zeros((H, W), np.uint8); cv2.circle(m, (int(vx), int(vy - 120)), 150, 255, -1)
        gold_add(cv, cv2.GaussianBlur(m, (0, 0), 36).astype(np.float32) / 255, 0.3 * al * calm)

def sc_broken_pail(t, al, cv, a, b):
    """101 Zen Stories #29: Chiyono carries water in a bamboo-bound pail reflecting the moon until "break"
    (line), when the bamboo snaps, the bottom falls out, and the reflection disappears."""
    e = t - a; sc = scene("broken_pail")
    tw = line_t(sc.get("walk", 1)); th = line_t(sc.get("hold", 4)); tb = line_t(sc.get("break", 5))
    stroke(cv["line"], [(40, 1150), (1040, 1150)], al, 5, 3, float(sm(-1.5, 0.6, e)))
    # full moon high in the night sky
    cv2.circle(cv["line"], (790 * 4, 460 * 4), 56 * 4, int(255 * 0.85 * al), 4, cv2.LINE_AA, 2)
    m_moon = np.zeros((H, W), np.uint8); cv2.circle(m_moon, (790, 460), 56, 255, -1)
    gold_add(cv, cv2.GaussianBlur(m_moon, (0, 0), 34).astype(np.float32) / 255, (0.35 + 0.35 * float(sm(tb + 0.5, tb + 2.0, t))) * al)
    # figure on the left watching the pail
    vx = 180 + 70 * float(sm(tw, tw + 2.0, t))
    ph = (t * 5.0) if (tw < t < tw + 2.0) else None
    villager(cv, vx, 1150, 2.2, 1, al, ph=ph)
    # close-up wooden pail bound with bamboo at centre (560, 860)
    px, py = 560, 840
    brk = float(sm(tb, tb + 1.1, t))
    shake = 4 * math.sin(t * 36) * float(sm(th, th + 0.4, t)) * (1 - float(sm(tb, tb + 0.4, t)))
    cx = px + shake
    stroke(cv["line"], [(cx - 105, py - 95), (cx - 88, py + 90)], al, 7, 6)
    stroke(cv["line"], [(cx + 105, py - 95), (cx + 88, py + 90)], al, 7, 6)
    stroke(cv["line"], np.stack([cx + 105 * np.cos(ANG), py - 95 + 16 * np.sin(ANG)], 1), al, 5)
    # bamboo binding hoop: snaps at tb
    gap_ = 28 * brk
    stroke(cv["line"], [(cx - 98, py + 12), (cx - gap_, py + 12 + 12 * brk)], al, 6)
    stroke(cv["line"], [(cx + gap_, py + 12 + 12 * brk), (cx + 98, py + 12)], al, 6)
    # bottom board: intact until tb, then drops toward ground
    by_ = py + 90 + 185 * brk
    stroke(cv["line"], [(cx - 88, by_), (cx + 88, by_)], al * (1 - 0.3 * brk), 7, 6)
    # water + moon reflection inside pail: vanishes at tb
    wat_al = al * (1 - float(sm(tb, tb + 0.5, t)))
    if wat_al > 0.01:
        stroke(cv["thin"], np.stack([cx + 95 * np.cos(ANG), py - 55 + 14 * np.sin(ANG)], 1), 0.7 * wat_al, 3)
        cv2.circle(cv["thin"], (int(cx * 4), int((py - 55) * 4)), 24 * 4, int(255 * 0.85 * wat_al), 3, cv2.LINE_AA, 2)
        m_ref = np.zeros((H, W), np.uint8); cv2.circle(m_ref, (int(cx), py - 55), 24, 255, -1)
        gold_add(cv, cv2.GaussianBlur(m_ref, (0, 0), 10).astype(np.float32) / 255, 0.55 * wat_al)
    # spilling water drops from tb
    if t > tb:
        sp = float(sm(tb, tb + 1.4, t))
        for k in range(11):
            dx = (k - 5) * 18 + 8 * math.sin(k * 2.1)
            dy = (py + 90) + (250 + (k % 3) * 20) * min(sp, 1.0)
            drop_al = al * float(sm(0, 0.2, sp) * (1 - sm(0.7, 1.0, sp)))
            if drop_al > 0.01:
                stroke(cv["thin"], [(cx + dx, min(dy, 1140)), (cx + dx, min(dy + 22, 1148))], 0.85 * drop_al, 3)
        if sp > 0.35:
            puddle = float(sm(0.35, 1.0, sp))
            stroke(cv["thin"], np.stack([cx + 140 * puddle * np.cos(ANG), 1152 + 12 * np.sin(ANG)], 1), 0.55 * al * (1 - 0.3 * puddle), 3)

def sc_great_waves(t, al, cv, a, b):
    """101 Zen Stories #8: O-nami sits in a temple gripped by stage fright ("fear"); as he meditates
    ("wave", "flood"), vast ocean waves sweep over the temple until "calm" dawn."""
    e = t - a; sc = scene("great_waves")
    tf = line_t(sc.get("fear", 1)); tw = line_t(sc.get("wave", 4))
    tfl = line_t(sc.get("flood", 5)); tc = line_t(sc.get("calm", 7))
    flood = float(sm(tw, tfl + 1.8, t))
    calm = float(sm(tc, tc + 1.4, t))
    temple_al = al * (1 - 0.72 * flood)
    stroke(cv["line"], [(40, 1150), (1040, 1150)], al, 5, 3, float(sm(-1.5, 0.6, e)))
    if temple_al > 0.01:
        stroke(cv["thin"], [(170, 560), (540, 440), (910, 560)], 0.55 * temple_al, 4)
        stroke(cv["thin"], [(220, 560), (220, 1150)], 0.4 * temple_al, 3)
        stroke(cv["thin"], [(860, 560), (860, 1150)], 0.4 * temple_al, 3)
        # small flower vase on the temple stand, swept away as flood rises
        vx = 805 + 180 * float(sm(tfl, tfl + 1.6, t))
        stroke(cv["thin"], [(vx - 16, 1150), (vx - 12, 1105), (vx + 12, 1105), (vx + 16, 1150)], 0.7 * temple_al, 3)
        cv2.circle(cv["red"], (int(vx * 4), 1085 * 4), 9 * 4, int(255 * 0.8 * temple_al), -1, cv2.LINE_AA, 2)
    draw_figure(cv, 540, 1005, 0.5, al, 1.0, heart=(calm > 0.2))
    fear = float(sm(tf, tf + 0.4, t)) * (1 - float(sm(tw - 0.2, tw + 0.5, t)))
    if fear > 0.01:
        for k, (sx, sy) in enumerate(((435, 865), (645, 865))):
            sharp(cv, sx + 4 * math.sin(t * 28 + k), sy, 0.4, 0.8 * al * fear)
    if flood > 0.005:
        xs = np.linspace(-30, 1110, 90)
        for k in range(5):
            base_y = 1130 - (45 + 62 * k) * flood
            amp = (18 + 14 * k) * flood * (1 - 0.35 * calm)
            ys = base_y + amp * np.sin(xs * 0.012 + t * (2.2 - 0.2 * k) + k * 1.1)
            pts = np.stack([xs, ys], 1)
            stroke(cv["line" if k < 3 else "thin"], pts, al * min(1.0, flood * 1.4) * (0.85 - 0.1 * k), 5 - k // 2)
            if calm > 0.1 and k in (1, 3):
                gold_stroke(cv, pts, 14, 0.45 * al * calm)
    if calm > 0.05:
        m = np.zeros((H, W), np.uint8); cv2.circle(m, (540, 960), 180, 255, -1)
        gold_add(cv, cv2.GaussianBlur(m, (0, 0), 40).astype(np.float32) / 255, 0.3 * al * calm)

def sc_useless_tree(t, al, cv, a, b):
    """Zhuangzi ch. 4: a huge, gnarled oak stands beside a shrine; Carpenter Shih walks past ("walk_past"),
    and from "dream" golden light warms the oak while straight useful trees lie felled as stumps."""
    e = t - a; sc = scene("useless_tree")
    tp = line_t(sc.get("walk_past", 2)); td = line_t(sc.get("dream", 5))
    walk = float(sm(tp, tp + 2.2, t))
    dream = float(sm(td, td + 1.6, t))
    stroke(cv["line"], [(40, 1150), (1040, 1150)], al, 5, 3, float(sm(-1.5, 0.6, e)))
    # Giant gnarled ancient oak (center-right)
    tx = 640.0
    trunk_l = curve((tx - 65, 1150), (tx - 38, 1020), (tx - 58, 880), (tx - 32, 740), n=50)
    trunk_r = curve((tx + 72, 1150), (tx + 42, 1010), (tx + 55, 870), (tx + 28, 740), n=50)
    stroke(cv["line"], trunk_l, al, 8, 5); stroke(cv["line"], trunk_r, al, 8, 5)
    for br in [
        curve((tx - 32, 760), (tx - 150, 710), (tx - 250, 620), (tx - 290, 560), n=45),
        curve((tx - 10, 745), (tx - 70, 620), (tx - 110, 515), n=40),
        curve((tx + 20, 745), (tx + 120, 640), (tx + 225, 575), (tx + 275, 520), n=45),
        curve((tx + 5, 760), (tx + 75, 670), (tx + 160, 700), n=35),
    ]:
        stroke(cv["line"], br, al, 7, 3)
    for cx, cy, rx, ry in [(tx - 210, 610, 115, 70), (tx - 65, 535, 130, 82), (tx + 115, 550, 135, 80), (tx + 235, 625, 105, 65), (tx + 10, 625, 155, 85)]:
        canopy = np.stack([cx + rx * np.cos(ANG), cy + ry * np.sin(ANG)], 1)
        wash(cv["A"], canopy, 0.24 * al)
    for lx, ly in [(tx - 240, 585), (tx - 110, 505), (tx + 60, 495), (tx + 195, 555), (tx + 255, 615)]:
        cv2.circle(cv["red"], (int(lx * 4), int(ly * 4)), 6 * 4, int(255 * 0.78 * al), -1, cv2.LINE_AA, 2)
    # Carpenter Shih and apprentice on the left walking past at walk_past
    carp_al = al * (1 - walk)
    if carp_al > 0.01:
        villager(cv, 240 - 170 * walk, 1150, 2.7, -1 if walk > 0.15 else 1, carp_al)
        person_stand(cv, 155 - 150 * walk, 1150, 2.0, -1 if walk > 0.15 else 1, carp_al)
    # Straight timber trees beside it: straight before dream, felled stumps when dream arrives
    if dream < 0.99:
        st_al = al * (1 - dream) * 0.7
        for sx in (370, 425):
            stroke(cv["thin"], [(sx, 1150), (sx, 860)], st_al, 5, 3)
            stroke(cv["thin"], [(sx, 930), (sx - 28, 885)], st_al, 3)
            stroke(cv["thin"], [(sx, 900), (sx + 26, 855)], st_al, 3)
    if dream > 0.02:
        for sx in (340, 395):
            stroke(cv["line"], [(sx - 12, 1150), (sx - 9, 1118), (sx + 11, 1112), (sx + 14, 1150)], 0.75 * al * dream, 4)
        m = np.zeros((H, W), np.uint8); cv2.circle(m, (int(tx), 720), 260, 255, -1)
        gold_add(cv, cv2.GaussianBlur(m, (0, 0), 45).astype(np.float32) / 255, 0.35 * al * dream)
        draw_figure(cv, tx - 135, 1105, 0.36, al * dream, 1.0, heart=True)

def sc_real_miracle(t, al, cv, a, b):
    """101 Zen Stories #80 (Bankei): boasting priest tells of writing across a river ("trick" line);
    when Bankei answers ("eat" line), the flashy scroll fades into a warm steaming tea bowl."""
    e = t - a; sc = scene("real_miracle")
    tt = line_t(sc.get("trick", 2)); te = line_t(sc.get("eat", 5))
    trick = float(sm(tt, tt + 0.8, t)) * (1 - float(sm(te - 0.1, te + 0.7, t)))
    eat = float(sm(te, te + 1.1, t))
    stroke(cv["line"], [(40, 1150), (1040, 1150)], al, 5, 3, float(sm(-1.5, 0.6, e)))
    draw_figure(cv, 320, 1020, 0.48, al, 1.0, heart=(eat > 0.25))
    priest_al = al * (1 - eat)
    if priest_al > 0.01:
        villager(cv, 760, 1150, 2.7, -1, priest_al)
    if trick > 0.01:
        ta = al * trick
        stroke(cv["thin"], [(850, 560), (945, 560), (945, 790), (850, 790), (850, 560)], 0.75 * ta, 3)
        stroke(cv["line"], curve((495, 860), (665, 625), (895, 670), n=45), 0.75 * ta, 4, 2, trick)
        cv2.circle(cv["red"], (898 * 4, 672 * 4), 10 * 4, int(255 * 0.85 * ta), -1, cv2.LINE_AA, 2)
        xs = np.linspace(470, 930, 40)
        stroke(cv["thin"], np.stack([xs, 1132 + 7 * np.sin(xs * 0.05 + t * 3)], 1), 0.6 * ta, 3)
    if eat > 0.01:
        draw_bowl(cv, 620, 1038, 0.44, 0.78 * eat, al * eat, glow=0.35 * eat)
        for j in (-1, 0, 1):
            phase = t * 1.4 + j * 1.1
            pts = curve((620 + j * 24, 1018), (612 + j * 24 + 10 * math.sin(phase), 955), (626 + j * 24 - 10 * math.cos(phase), 885), n=25)
            stroke(cv["thin"], pts, 0.45 * al * eat, 3, 1)
        m = np.zeros((H, W), np.uint8); cv2.circle(m, (480, 980), 220, 255, -1)
        gold_add(cv, cv2.GaussianBlur(m, (0, 0), 45).astype(np.float32) / 255, 0.28 * al * eat)

def sc_giver_thankful(t, al, cv, a, b):
    """101 Zen Stories #53 (Seisetsu): wealthy merchant hands over a sack of 500 gold ryo ("give"),
    waits stiffly for praise ("hint"), until Seisetsu replies 'The giver should be thankful' ("reply")."""
    e = t - a; sc = scene("giver_thankful")
    tg = line_t(sc.get("give", 1)); th = line_t(sc.get("hint", 3)); tr = line_t(sc.get("reply", 6))
    give = float(sm(tg, tg + 0.9, t))
    hint = float(sm(th, th + 0.6, t)) * (1 - float(sm(tr - 0.1, tr + 0.7, t)))
    reply = float(sm(tr, tr + 1.0, t))
    stroke(cv["line"], [(40, 1150), (1040, 1150)], al, 5, 3, float(sm(-1.5, 0.6, e)))
    draw_figure(cv, 300, 1020, 0.48, al, 1.0, heart=(reply > 0.2))
    villager(cv, 770, 1150, 2.7, -1, al)
    # Sack of gold moving from merchant toward center
    sx = 690 - 150 * give
    sy = 1092 - 42 * math.sin(math.pi * give)
    sack = np.stack([sx + 48 * np.cos(ANG), sy + 52 * np.sin(ANG)], 1)
    wash(cv["A"], sack, 0.18 * al)
    stroke(cv["line"], sack, al, 5)
    stroke(cv["line"], [(sx - 18, sy - 48), (sx + 18, sy - 48)], al, 5)
    stroke(cv["line"], [(sx - 24, sy - 64), (sx, sy - 48), (sx + 24, sy - 64)], al, 4)
    if hint > 0.01:
        for k, (hx, hy) in enumerate(((735, 760), (815, 745))):
            sharp(cv, hx + 3 * math.sin(t * 20 + k), hy, 0.36, 0.85 * al * hint)
    if reply > 0.01:
        m = np.zeros((H, W), np.uint8); cv2.circle(m, (int(sx), int(sy)), 165, 255, -1)
        gold_add(cv, cv2.GaussianBlur(m, (0, 0), 42).astype(np.float32) / 255, 0.38 * al * reply)

def sc_first_principle(t, al, cv, a, b):
    """101 Zen Stories #19 (Kosen): a calligrapher paints rejected sheets ("pile") while a bold pupil
    watches and critiques; when the pupil steps out ("free"), one clean stroke glows warmly ("masterpiece")."""
    e = t - a; sc = scene("first_principle")
    tp = line_t(sc.get("pile", 2)); tf = line_t(sc.get("free", 5)); tm = line_t(sc.get("masterpiece", 7))
    pile = float(sm(tp, tf - 0.3, t))
    free = float(sm(tf, tf + 1.4, t))
    mast = float(sm(tm, tm + 1.0, t))
    stroke(cv["line"], [(40, 1150), (1040, 1150)], al, 5, 3, float(sm(-1.5, 0.6, e)))
    draw_figure(cv, 300, 1020, 0.48, al, 1.0, heart=(free > 0.35))
    # Low writing table & paper sheet
    stroke(cv["line"], [(420, 1065), (670, 1065)], al, 5)
    stroke(cv["line"], [(445, 1065), (445, 1150)], al, 4); stroke(cv["line"], [(645, 1065), (645, 1150)], al, 4)
    # Stack of rejected sheets growing beside the table before free
    n_sheets = int(round(1 + 7 * pile))
    for k in range(n_sheets):
        sy = 1144 - k * 8
        stroke(cv["thin"], [(145, sy), (215, sy)], 0.65 * al, 3)
    # Pupil standing on the right critiquing until free
    pupil_al = al * (1 - free)
    if pupil_al > 0.01:
        villager(cv, 770 + 180 * free, 1150, 2.6, -1, pupil_al)
        cr = float(sm(tp - 0.2, tp + 0.5, t)) * (1 - free)
        if cr > 0.01:
            for k, (hx, hy) in enumerate(((560, 860), (630, 825))):
                sharp(cv, hx + 3 * math.sin(t * 18 + k), hy, 0.34, 0.8 * al * cr)
    # Clean single calligraphy stroke appearing freely at free
    if free > 0.01:
        scroll = [(460, 1035), (480, 930), (620, 930), (640, 1035), (460, 1035)]
        wash(cv["A"], np.array(scroll[:-1]), 0.14 * al * free)
        stroke(cv["thin"], scroll, 0.65 * al * free, 3)
        brush = curve((495, 1005), (520, 960), (570, 995), (605, 955), n=36)
        stroke(cv["line"], brush, al * free, 8, 4, free)
        if mast > 0.01:
            gold_stroke(cv, brush, 14, 0.5 * al * mast)
            m = np.zeros((H, W), np.uint8); cv2.circle(m, (550, 975), 175, 255, -1)
            gold_add(cv, cv2.GaussianBlur(m, (0, 0), 42).astype(np.float32) / 255, 0.36 * al * mast)

KINDS = {"frog_well": sc_frog_well, "sea_tale": sc_sea_tale, "today_phone": sc_today_phone, "shore": sc_shore,
         "mountain": sc_mountain, "meeting": sc_meeting, "pour": sc_pour, "empty": sc_empty,
         "rain_road": sc_rain_road, "crossing": sc_crossing, "carry": sc_carry, "walk_on": sc_walk_on,
         "temple": sc_temple, "letgo": sc_letgo,
         "today_desk": sc_today_desk, "today_night": sc_today_night, "today_cafe": sc_today_cafe,
         "saiweng": sc_saiweng, "today_news": sc_today_news,
         "nap": sc_nap, "dream": sc_dream, "wake": sc_wake, "today_labels": sc_today_labels,
         "insult": sc_insult, "offer": sc_offer, "today_comment": sc_today_comment,
         "elephant": sc_elephant, "today_dinner": sc_today_dinner, "two_arrows": sc_two_arrows, "empty_boat": sc_empty_boat, "lute": sc_lute, "raft": sc_raft, "broken_pail": sc_broken_pail, "great_waves": sc_great_waves, "useless_tree": sc_useless_tree, "real_miracle": sc_real_miracle, "giver_thankful": sc_giver_thankful, "first_principle": sc_first_principle,
         "cradle": sc_cradle, "seed_ask": sc_seed_ask, "doors": sc_doors, "today_windows": sc_today_windows, "together": sc_together}
CLOSE_DOT = {"empty": (CUP[0], CUP[1] + 120), "letgo": (540, 880 - 20 * 0.6), "together": (540, 880 - 20 * 0.6), "shore": (540, 880 - 20 * 0.6)}   # where the red dot lands, by closing scene

ZOOM = {"saiweng": (1.22, 540.0, 1150.0)}                                  # wide scenes drawn closer: scale about a point
def zoomed(kind, t, al, cv, a, b):
    z, px, py = ZOOM[kind]
    tmp = {"thin": np.zeros((H, W), np.uint8), "line": np.zeros((H, W), np.uint8), "red": np.zeros((H, W), np.uint8),
           "A": np.zeros((H, W), np.float32), "gold": None}
    KINDS[kind](t, al, tmp, a, b)
    M = np.float32([[z, 0, px * (1 - z)], [0, z, py * (1 - z)]])
    for k in ("thin", "line", "red", "A"): np.maximum(cv[k], cv2.warpAffine(tmp[k], M, (W, H)), out=cv[k])
    if tmp["gold"] is not None: gold_add(cv, cv2.warpAffine(tmp["gold"][0], M, (W, H)), 1.0)

def render(f):
    t = f / FPS; z = 1 + 0.04 * t / DUR
    cv = {"thin": np.zeros((H, W), np.uint8), "line": np.zeros((H, W), np.uint8), "red": np.zeros((H, W), np.uint8),
          "A": np.zeros((H, W), np.float32), "gold": None}
    for i, s in enumerate(SCENES):
        a, b = span(i)
        al = float(sm(a - 0.35, a + 0.35, t) * (1 - sm(b - 0.35, b + 0.35, t))) if s["at"] else float(1 - sm(b - 0.35, b + 0.35, t))
        if al > 0.003:
            if s["kind"] in ZOOM: zoomed(s["kind"], t, al, cv, a, b)
            else: KINDS[s["kind"]](t, al, cv, a, b)
    if t > B3 - 0.3:                                                         # close: ensō around the bowl + red dot
        enso(cv["A"], t, 345, 44, math.radians(215), math.radians(330), float(sm(B3 - 0.1, B3 + 2.2, t)), 1.0, 4.1)
        dr = 11 * sm(B3 + 0.6, B3 + 1.0, t)
        dot = CLOSE_DOT.get(SCENES[-1]["kind"], CLOSE_DOT["empty"])
        cv2.circle(cv["red"], (int(dot[0] * 4), int(dot[1] * 4)), int(dr * 4), 255, -1, cv2.LINE_AA, 2)
    # camera: a slow push-in, applied to every layer
    M = np.float32([[z, 0, C[0] * (1 - z)], [0, z, C[1] * (1 - z)]])
    for k in ("thin", "line", "red"): cv[k] = cv2.warpAffine(cv[k], M, (W, H))
    cv["A"] = cv2.warpAffine(cv["A"], M, (W, H))
    gold = None
    if cv["gold"] is not None: gold = (cv2.warpAffine(cv["gold"][0], M, (W, H)), 1.0)
    return composite(t, f, cv["thin"], cv["line"], cv["red"], cv["A"], gold, T_SEAL, (255.0, 285.0), 1.0)

if __name__ == "__main__":
    main(render, sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != "still" else "reel.mp4")
