"""Clay film "Dreamland" (In Dreamland, 101 Zen Stories, 40). The schoolmaster (10, seated), three children (15, 12, 14, small), the old sage (0) on a dream hill; today: a parent (7) and a child (2, small) with their phones."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, crew, ease, jitter, mix, pop
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and w["w"].lower().strip('".,?!:') == key][n]
def talk(t, a, b, o=0): return .22 + .66 * abs(math.sin(t * 11.3 + o + 1.7 * math.sin(t * 5.1 + o))) if a - .02 <= t <= b else 0.
T = dict(why=L[1] - .2, say=L[2] - .2, hot=L[3] - .25, mad=L[4] - .25, dream=L[5] - .15, really=L[6] - .2, asked=L[7] - .2, never=L[8] - .2, face=E[8] + .15, today=L[9] - .3, own=W(9, "from") - .15, hear=L[10] - .25, copy=W(10, "but") - .12, close=L[11] - .3)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
TITLE = dict(rows=[("DREAM", (244, 232, 206)), ("LAND", (238, 92, 62))], t0=0.0, t1=T["why"] - .1, y=205)
END_CAM = ((.0, 1.66, 4.45), (.0, 1.56, -.2), 1.50); MID = (0., 1.52, -.2)
def project(cam, tgt, fov, p):
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, MID); ENSO = (round(_x), round(_y), 430)

K = .72; KY = .30 * K                                                                      # children
LAP = dict(lh=(.12, .02, .50), rh=(-.12, .02, .50), le=(.50, .16, .16), re=(-.50, .16, .16))
KID = dict(LAP, lid=.12, low=.15, smile=.3, brow=.3, mw=.13, ang=-.2)
A = dict(KID, ty=15); B = dict(KID, ty=12); C = dict(KID, ty=14, mw=.15)
MA = dict(LAP, ty=10, tw=-9., pos=(0, .30, -.55), lid=.3, low=.3, smile=.2, mw=.15); STAND = dict(MA, tw=0., pos=(0, .79, -.70))
NAP = dict(lid=1.02, low=.35, smile=.5, brow=.3)
WOW = dict(lid=-.05, low=0, brow=1., ang=-.3)
ARMSX = dict(lh=(-.06, .22, .50), le=(.48, .16, .30), rh=(.10, .30, .50), re=(-.48, .16, .30), pl=1, pr=1)
def hill(x, z): return -2.6 + 2.62 * math.sqrt(max(0, 1 - (x / 7) ** 2 - ((z + .6) / 3.6) ** 2))
PH = dict(lh=(.10, .32, .54), rh=(-.10, .32, .54), le=(.47, .12, .22), re=(-.47, .12, .22), pl=1, pr=1)
KNEE = dict(lh=(.30, .10, .56), rh=(-.30, .10, .56), le=(.54, .14, .20), re=(-.54, .14, .20), pl=0, pr=0)
PA = dict(ty=7, pos=(-.58, .62, -.42), yaw=.12, lid=.3, low=.3, mw=.14, smile=.1); CH = dict(ty=2, pos=(.78, .60, -.26), yaw=-.12, lid=.2, low=.2, mw=.14, smile=.2)


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=0, apr=.022); a = b = d = e_ = None; p = dict(four=1, sizes=(1, K, K, K)); s = sc.update; g = lambda k: t - T[k]
    def c(cam, tgt, fov=1.6, foc=None): s(cam=cam, tgt=tgt, fov=fov, foc=foc or math.dist(cam, tgt) - .4)
    br = math.sin(t * 2.3)
    if t < T["why"]:                                                                       # snore
        a = act(t, {**MA, **NAP, "hp": .16 + .05 * br, "hr": .14, "lean": .04 + .02 * br, "open": .16 + .14 * max(0, br), "mw": .09}); p.update(zzz=(.34, 1.92, -.35, .85))
        b = act(t, {**A, "pos": (-1.0, KY, .75), "yaw": .95, "gy": .3, "gx": .2}, (W(0, "schoolmaster"), .3, dict(hy=-.7, gx=-.3, gy=0, brow=.8))); d = act(t, {**B, "pos": (1.0, KY, .75), "yaw": -.95, "gy": .3, "gx": -.2}, (W(0, "nap"), .3, dict(hy=.7, gx=.3, gy=0, brow=.8, smile=.7))); e_ = None; b["lid"] = max(b["lid"], blink(t, 1.1)); d["lid"] = max(d["lid"], blink(t, 1.7)); k = t / T["why"]; c((.0, 1.85, 5.35 - .35 * k), (0, 1.62, -.2), 1.55, 5.2)
    elif t < T["say"]:                                                                     # why?
        q = g("why"); a = None; y = W(1, "why"); P = lambda x, x0, z0, o: act(t, {**x, "pos": (x0, KY, z0), "gy": .4, "hp": -.10, "brow": .6}, (y - .15 + o, .2, dict(open=.45, mw=.09, brow=.9))); b = P(A, -.98, .15, .05); d = act(t, P(B, 0, .35, 0), (L[1], .3, dict(lh=(.42, 1.02, .30), le=(.62, .50, .12)))); e_ = P(C, .98, .15, .1); a = act(t, dict(MA, pos=(0, -9, 0))); c((.0, 1.42, 3.75 - .12 * q), (0, 1.12, .1), 1.60)
    elif t < T["hot"]:                                                                     # I go to dreamland
        q = g("say"); a = act(t, {**MA, **NAP, "hr": .10}, (L[2] - .12, .25, dict(lid=.42, hr=0, brow=.6, smile=.4)), (W(2, "dreamland") - .12, .35, dict(gy=.55, hp=-.12, lid=.2, lh=(.58, .82, .44), le=(.64, .34, .18), rh=(-.58, .82, .44), re=(-.64, .34, .18), smile=.8)), (W(2, "sages"), .35, dict(gy=.0, hp=0, lid=.6, smile=.9, lh=(.10, .36, .50), rh=(-.02, .34, .54), le=(.52, .16, .28), re=(-.50, .16, .28)))); a["open"] = talk(t, L[2], E[2]); c((.0, 1.60, 3.15 - .12 * q), (0, 1.52, -.5), 1.60)
    elif t < T["mad"]:                                                                     # the children nap too
        q = g("hot"); a = act(t, dict(MA, pos=(0, -9, 0))); f = lambda o: ease((t - W(3, "children") - o) / .5)
        P = lambda x, x0, z0, o, r: act(t, {**x, "pos": (x0, KY, z0), "flush": .30, "lid": .5, "smile": -.2}, (W(3, "children") + o, .5, dict(**NAP, hr=r, roll=r * .5, hp=.12, flush=.12, open=.18, mw=.08), ease)); b = P(A, -.90, .15, .0, .24); d = P(B, .02, .35, .15, -.16); e_ = P(C, .94, .15, .3, -.24)
        for x in (b, d, e_): x["hp"] += .03 * br
        p.update(zzz=(.0, 1.45, .2, min(1., max(0, f(.45))))); c((.0, 1.50, 4.05 - .14 * q), (0, 1.22, .1), 1.58)
    elif t < T["dream"]:                                                                   # not happy
        q = g("mad"); m = W(4, "schoolmaster"); a = act(t, {**STAND, **ARMSX, "ang": 1.2, "brow": -.3, "smile": -.9, "lid": .2, "gy": -.35, "hp": .12, "flush": .4}, (W(4, "not") - .1, .2, dict(flush=.95, open=.6, lean=.12, lh=(.66, .74, .56), le=(.66, .32, .22), rh=(-.66, .74, .56), re=(-.66, .32, .22)))); a["hy"] += .03 * math.sin(n * 2.4)
        P = lambda x, x0, z0, o, r: act(t, {**x, "pos": (x0, KY, z0), **NAP, "hr": r}, (W(4, "not") + o, .15, dict(**WOW, hr=0, open=.35, mw=.09, smile=-.2, gy=.35))); b = P(A, -1.0, .55, 0, .2); d = P(B, .0, .80, .06, -.12); e_ = P(C, 1.0, .55, .1, -.2)
        for x in (b, d, e_): x["pos"] = (x["pos"][0], x["pos"][1] + .16 * max(0, math.sin((t - W(4, "not")) / .3 * math.pi)) * (0 < t - W(4, "not") < .3), x["pos"][2])
        p.update(sizes=(1.2, K, K, K)); c((.0, 1.95, 4.95 - .15 * q), (0, 1.70, -.2), 1.52, 4.4)
    elif t < T["really"] or T["never"] <= t < T["face"]:                                   # the dream: an old sage under the moon
        nv = t >= T["never"]; s(scn=4, night=1., moonr=1.45, apr=.02); q = t - (T["never"] if nv else T["dream"]); y = lambda x, z: hill(x, z) + KY + .02
        a = act(t, {**LAP, "ty": 0, "pos": (.05, hill(0, -.2) + .33, -.2), "lid": .4, "low": .4, "smile": .5, "mw": .13, "brow": .3})
        if nv: v = W(8, "never"); a = act(t, a, (v - .3, .2, dict(gy=.4, brow=.6)), (v, .2, dict(hy=.45, gy=0, lid=.5, smile=-.2)), (v + .22, .2, dict(hy=-.45)), (v + .44, .2, dict(hy=.35)), (v + .64, .25, dict(hy=0, brow=1., lid=.2, lh=(.62, .72, .44), le=(.64, .30, .16), rh=(-.62, .72, .44), re=(-.64, .30, .16), smile=.2)))
        sm = dict(yaw=1.0, gy=.3, smile=.8); b = act(t, {**A, **sm, "pos": (-1.08, y(-1.08, .55), .55)}); d = act(t, {**B, **sm, "yaw": -1.0, "pos": (1.10, y(1.1, .55), .55)}, *([(L[8] - .1, .3, dict(rh=(-.44, .92, .36), re=(-.62, .44, .14)))] if nv else [(L[5] + .4, .4, dict(lean=.25)), (L[5] + 1.0, .4, dict(lean=0))])); e_ = None
        bob = .03 * math.sin(t * 2); c((.0 + .1 * (0 if nv else 1) - .06 * q, 1.45, 5.0 - .14 * q), (.05, 1.55 + bob, 0), 1.48, 4.9); s(steam=0)
    elif t < T["asked"]:                                                                   # really?
        q = g("really"); a = act(t, {**STAND, **ARMSX, "ang": .5, "brow": .2, "lid": .42, "smile": -.2, "gy": -.25, "hp": .06}, (W(6, "really") - .05, .2, dict(brow=.8, ang=.1, hr=.12)), (W(6, "what") - .1, .3, dict(lean=.14, hr=-.05, smile=.3, ang=.4, brow=.3))); a["open"] = talk(t, L[6], E[6]); b = act(t, dict(A, pos=(0, -9, 0))); p.update(sizes=(1.2, K, K, K)); c((.0, 1.70, 3.25 - .12 * q), (0, 1.98, -.7), 1.58)
    elif t < T["never"]:                                                                   # we asked if you come there
        q = g("asked"); a = act(t, dict(MA, pos=(0, -9, 0))); d = act(t, {**B, "pos": (0, KY, .55), "smile": .5, "gy": .3}, (L[7] - .1, .3, dict(lh=(.44, .50, .70), le=(.60, .20, .30), brow=.6)), (W(7, "every") - .1, .3, dict(rh=(-.44, .50, .70), re=(-.60, .20, .30), hr=.10))); d["open"] = talk(t, L[7], E[7]); d["lid"] = max(d["lid"], blink(t, W(7, "if")))
        b = act(t, {**A, "pos": (-.92, KY, .10), "yaw": .2, "gx": .4, "smile": .6}, (W(7, "come"), .3, dict(gx=-.1, gy=.4))); e_ = act(t, {**C, "pos": (.92, KY, .10), "yaw": -.2, "gx": -.4, "smile": .6}, (W(7, "every"), .3, dict(gx=.1, gy=.4, smile=.9))); c((.0, 1.32, 3.40 - .12 * q), (0, 1.12, .3), 1.60)
    elif t < T["today"]:                                                                   # ... oh
        q = g("face"); a = act(t, {**STAND, **ARMSX, "ang": .3, "lid": .35, "smile": -.1, "gy": -.25}, (T["face"] + .15, .15, dict(**WOW, smile=-.3, mw=.09, open=.4, gy=0)), (T["face"] + .65, .3, dict(gx=.6, open=0, mw=.15, smile=-.5, lid=.2, ang=-.6, flush=.75, cheek=.4)), (T["face"] + 1.05, .3, dict(gx=-.6)))
        P = lambda x, x0, z0, yw, o: act(t, {**x, "pos": (x0, KY, z0), "yaw": yw, "smile": .7, "gy": .1, "lid": .15}, (T["face"] + .5 + o, .25, dict(smile=1., lid=.6, low=.6, mw=.18, brow=.6))); b = P(A, -1.0, .55, .15, 0); d = P(B, .0, .80, 0, .08); e_ = P(C, 1.0, .55, -.15, .15); p.update(sizes=(1.2, K, K, K)); c((.0, 1.95, 4.85 - .12 * q), (0, 1.70, -.2), 1.52, 4.3)
    else:                                                                                  # ---- today: two phones on one sofa ----
        s(scn=1); p.pop("four"); p.update(sizes=(1, K, 1, 1)); up = t >= T["copy"]; pd = W(10, "copy") + .05; kd = pd + .42
        if t < T["own"]:                                                                   # put that phone away
            q = g("today"); s(phone=0, glow=0); p.update(phoneb=1); a = act(t, {**PA, **KNEE, "ang": .5, "hy": .5, "gx": .4, "gy": -.2, "smile": -.3, "brow": .1}, (L[9] - .1, .25, dict(lh=(.60, .52, .66), le=(.62, .22, .24), ang=.7))); a["open"] = talk(t, L[9], W(9, "we") - .05)
            b = act(t, {**CH, **PH, "hp": .20, "gy": -.5, "lid": .4}, (W(9, "phone") + .1, .25, dict(hp=.0, gy=.1, gx=-.6, hy=-.35, lid=.15, brow=.7, smile=-.3))); c((.10, 1.72, 4.25 - .12 * q), (.05, 1.45, -.3), 1.55)
        elif t < T["copy"]:                                                                # from behind our own
            q = t - T["own"]; s(phone=1, glow=.6); p.update(phoneb=1); a = act(t, {**PA, **PH, "hp": .20, "gy": -.5, "lid": .42, "smile": .2}); b = act(t, {**CH, **PH, "hp": .0, "gy": .1, "gx": -.6, "hy": -.35, "lid": .15, "brow": .7, "smile": -.2}, (W(9, "own"), .3, dict(hy=0, gx=.1, gy=0, lid=.45, brow=.4)), (W(9, "phone", 1) + .15, .35, dict(hp=.20, gy=-.5, lid=.42, smile=.2, brow=0)))
            if t > T["hear"]: a = act(t, a, (W(10, "hear"), .3, dict(hr=.14))); b = act(t, b, (W(10, "hear") + .22, .3, dict(hr=.14)))
            c((.05, 1.70, 4.45 - .07 * q), (.05, 1.45, -.3), 1.55)
        elif t < T["close"]:                                                               # she puts it down; a beat later so does the child
            q = g("copy"); s(phone=1 if t < pd else 2, glow=.4 if t < pd else 0); p.update(phoneb=1 if t < kd else 0); dn = lambda x, at: act(t, {**x, **PH, "hp": .20, "gy": -.5, "lid": .42, "smile": .2, "hr": .14}, (at - .2, .3, dict(hr=0, hp=0, gy=-.2, lid=.25, brow=.5)), (at, .35, dict(KNEE, smile=.6, gy=0)), (at + .25, .3, dict(hy=0)))
            a = dn(PA, pd); b = dn(CH, kd); a = act(t, a, (pd + .30, .3, dict(hy=.45, gx=.45, gy=-.2, smile=.8))); b = act(t, b, (kd + .20, .3, dict(hy=-.45, gx=-.45, gy=.3, smile=.9))); c((.05, 1.70, 4.40 - .12 * q), (.05, 1.45, -.3), 1.55)
        else:                                                                              # the same little tilt of the head
            q = g("close"); s(phone=2); mv = lambda x, o, h: act(t, {**x, **KNEE, "smile": .85, "brow": .4, "hy": h, "gx": h, "lid": .25}, (T["close"] + .1 + o, .35, dict(hy=0, gx=0)), (W(11, "learn") + o, .35, dict(hr=.15)), (E[11] + .4 + o, .4, dict(hr=-.12)), (E[11] + 1.3 + o, .35, dict(hr=0, lh=(.46, .96, .40), le=(.62, .46, .16)))); a = mv(PA, 0, .45); b = mv(CH, .25, -.45); a["lid"] = max(a["lid"], blink(t, L[11] + .3, E[11] + 1.0)); b["lid"] = max(b["lid"], blink(t, L[11] + .55, E[11] + 1.25))
            cam, tg, fv = END_CAM; k = 1 - ease(q / 2.2); c((cam[0], cam[1], cam[2] - .25 * k), tg, fv, 4.3)
    J = [jitter(x, n + 50 * i) if x else None for i, x in enumerate((a, b, d, e_))]
    return crew(sc, *J, **p)


def cover():
    a = act(9, {**MA, **NAP, "pos": (0, .42, -.35), "hp": .10, "hr": .14, "open": .30, "mw": .10}); b = act(9, {**A, "pos": (-.98, KY, .75), "yaw": .35, "gx": .5, "gy": .3, "smile": .8, "brow": .8}); d = act(9, {**B, "pos": (.98, KY, .75), "yaw": -.35, "gx": -.5, "gy": .3, "smile": .8, "brow": .8, "rh": (-.04, .46, .56), "re": (-.50, .20, .28)})
    return crew(dict(time=9.1, scn=0, apr=.012, cam=(.0, 1.80, 4.9), tgt=(.0, 1.90, 0), fov=1.52, foc=4.6), a, b, d, four=1, sizes=(1, K, K, K), zzz=(.36, 2.02, -.1, 1.25))


def ambience(sr):
    """a soft snore, small snores, a startled hop, night air and a shimmer in the dream, a quiet room, two phones put down one after the other."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(40); out = np.zeros(N)
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.2): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: x = np.arange(m) / sr; out[i:i + m] += g * fn(x)
    bell = lambda f, d: (lambda x: (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * d) * np.minimum(x / .004, 1))
    sn = np.maximum(0, np.sin(2.3 * t)); out += noise(90, 420) * sn ** 2 * (.6 + .4 * np.sin(2 * np.pi * 24 * t)) * env(-1, T["why"], .15) * .10
    sm = np.maximum(0, np.sin(3.4 * t)); out += noise(300, 900) * sm ** 2 * (.6 + .4 * np.sin(2 * np.pi * 31 * t)) * env(W(3, "nap"), W(4, "not"), .1) * .045
    for i in range(3): hit(W(1, "why") - .12 + i * .05, .14, lambda x, i=i: np.sin(2 * np.pi * ((420 + 90 * i) * x + 700 * x * x)) * np.exp(-x * 22), .05)
    for i in range(3): hit(W(4, "not") + i * .06, .14, lambda x, i=i: np.sin(2 * np.pi * ((360 + 80 * i) * x + 1200 * x * x)) * np.exp(-x * 20), .07); hit(W(4, "not") + .28 + i * .04, .10, lambda x: np.sin(2 * np.pi * 140 * x) * np.exp(-x * 40), .10)
    cr = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 27 * t) > .1) * (np.mod(t, 1.15) < .42); out += cr * (env(T["dream"], T["really"], .1) + env(T["never"], T["face"], .1)) * .006
    for base in (T["dream"], T["never"]):
        for i, f in enumerate((1046, 1318, 1568, 2093, 2637)): hit(base + .02 + i * .08, 1.4, bell(f, 3.2), .024)
    hit(T["face"] + .15, .16, lambda x: np.sin(2 * np.pi * (320 * x + 900 * x * x)) * np.exp(-x * 18), .12); hit(T["face"] + .66, .5, lambda x: np.sin(2 * np.pi * (300 * x - 170 * x * x)) * np.sin(np.pi * np.minimum(x / .5, 1)), .06)
    out += noise(60, 320) * env(T["today"], DUR + 1) * .024
    for q in (W(10, "copy") + .30, W(10, "copy") + .72): hit(q, .12, lambda x: np.sin(2 * np.pi * 170 * x) * np.exp(-x * 40), .16)
    for i, f in enumerate((784, 1046, 1318)): hit(W(11, "learn") + i * .14, 1.6, bell(f, 2.6), .024)
    for i, f in enumerate((1046, 1318, 1568, 2093)): hit(E[11] + .5 + i * .1, 1.5, bell(f, 3.2), .022)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1)
