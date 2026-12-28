"""Clay film "Better light" (There Is More Light Here, Mulla Nasrudin). Nasrudin (10) stoops searching under a streetlamp while a villager friend (8) helps look, then cuts to the dark hut where the golden key actually lies; today: a person (7) glued to a bright phone on the sofa while the golden key gleams beside them."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, crew, ease, jitter, mix, pop
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and w["w"].lower().strip('".,?!:') == key][n]
def talk(t, a, b, o=0): return .22 + .66 * abs(math.sin(t * 11.3 + o + 1.7 * math.sin(t * 5.1 + o))) if a - .02 <= t <= b else 0.
T = dict(ask=L[1] - .2, key=L[2] - .2, wait=L[3] - .2, dark=L[4] - .2, why=L[5] - .2, light=L[6] - .2, today=L[7] - .35, screen=L[8] - .2, away=L[9] - .25, close=L[10] - .30)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
TITLE = dict(rows=[("BETTER", (250, 204, 72)), ("LIGHT", (244, 232, 206))], t0=0.0, t1=T["ask"] - .1, y=205)
END_CAM = ((.0, 1.66, 4.55), (.0, 1.56, -.2), 1.50); MID = (0., 1.52, -.2)
def project(cam, tgt, fov, p):
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, MID); ENSO = (round(_x), round(_y), 430)

LAP = dict(lh=(.12, .02, .50), rh=(-.12, .02, .50), le=(.50, .16, .16), re=(-.50, .16, .16))
WOW = dict(lid=-.05, low=0, brow=1., ang=-.3)
KNEE = dict(lh=(.34, .10, .60), rh=(-.34, .10, .60), le=(.54, .14, .20), re=(-.54, .14, .20), pl=0, pr=0)
PH = dict(lh=(.20, .30, .48), rh=(-.20, .30, .48), le=(.48, .12, .22), re=(-.48, .12, .22), pl=1, pr=1)
NA = dict(ty=10, pos=(1.05, .66, .35), yaw=-.22, lid=.25, low=.25, smile=.2, mw=.15, brow=.3, lean=.0)
FR = dict(ty=8, pos=(-.65, .66, .35), yaw=.30, lid=.25, low=.2, smile=.1, mw=.14, brow=.3, lh=(.36, .04, .24), rh=(-.36, .04, .24), le=(.56, .18, .08), re=(-.56, .18, .08))
ME = dict(ty=7, pos=(0, .62, -.42), lid=.25, low=.2, mw=.15, smile=.1)
STREET = dict(scn=5, night=1., lamp=1.65, lampp=(1.50, 2.85, -.95), moonr=1.1, aux=1.0, apr=.020)
def search(t, ph=0.):
    sw = math.sin(t * 7.5 + ph)
    return dict(lean=.50, gy=-.50, hp=.14, lid=.18, brow=.55, lh=(.26 + .20 * sw, -.12, .62), rh=(-.26 + .20 * sw, -.12, .62), le=(.52, .12, .34), re=(-.52, .12, .34))


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), **STREET); a = b = None; p = {}; s = sc.update; g = lambda k: t - T[k]
    def c(cam, tgt, fov=1.56, foc=None): s(cam=cam, tgt=tgt, fov=fov, foc=foc or math.dist(cam, tgt) - .4)
    away = dict(pos=(0, -9, 0))
    if t < T["ask"]:                                                                       # Nasrudin searches under street lamp; friend walks in
        q = t / T["ask"]; a = act(t, {**NA, **search(t), "pos": (1.00, .62, .32), "yaw": -.15}); k = ease((t - .1) / (T["ask"] - .5)); x = mix(-1.40, -.52, k); st = 0 < k < 1
        b = act(t, {**FR, "pos": (x, .66 + .09 * abs(math.sin(t * 9.5)) * st, .32), "tw": 1.4 + t * 14 if st else 0., "yaw": .85 if st else .32, "gx": .55, "brow": .8, "lid": .08}); c((.22, 1.72, 5.75 - .25 * q), (.22, 1.65, .1), 1.50, 5.3)
    elif t < T["key"]:                                                                     # what did you lose?
        q = g("ask"); a = act(t, {**NA, **away}); b = act(t, {**FR, "pos": (-.10, .66, .20), "yaw": .28, "gx": .35, "gy": -.15, "brow": .8}, (L[1] - .05, .25, dict(rh=(-.44, .38, .64), re=(-.58, .18, .22), hp=.06))); b["open"] = talk(t, L[1], W(1, "asks") - .06); c((-.02, 1.68, 3.25 - .12 * q), (-.08, 1.66, .2), 1.58, 2.8)
    elif t < T["wait"]:                                                                    # my house key, come help me look!
        q = g("key"); a = act(t, {**NA, **search(t), "pos": (1.02, .62, .32), "yaw": -.12, "smile": .7}, (L[2], .25, dict(hy=-.45, gx=-.5, gy=.35, lean=.32)), (W(2, "come"), .3, dict(lh=(.45, .42, .62), le=(.58, .16, .24))), (W(2, "look") + .1, .35, dict(**search(t), hy=-.1, gx=0))); a["open"] = talk(t, L[2], E[2])
        b = act(t, {**FR, "pos": (-.38, .66, .35), "yaw": .35, "gx": .5}, (W(2, "come") - .05, .45, dict(**search(t, 2.2), pos=(.05, .62, .35), yaw=.25))); c((.35, 1.68, 4.90 - .14 * q), (.45, 1.48, .2), 1.52, 4.5)
    elif t < T["dark"]:                                                                    # wait. did you drop it out here?
        q = g("wait"); a = act(t, {**NA, **search(t), "pos": (.88, .62, .30), "yaw": -.28}, (W(3, "drop"), .3, dict(lean=.22, hy=-.55, gx=-.5, gy=.2, smile=.5)))
        b = act(t, {**FR, **search(t, 2.0), "pos": (-.48, .62, .30), "yaw": .32}, (L[3] - .08, .22, dict(**WOW, lean=.0, pos=(-.48, .66, .30), lh=(.48, .52, .54), le=(.60, .20, .20), rh=FR["rh"], re=FR["re"], gx=.5, hy=.35))); b["open"] = talk(t, L[3], E[3]); c((.20, 1.68, 4.25 - .14 * q), (.18, 1.58, .2), 1.54, 3.8)
    elif t < T["why"]:                                                                     # inside my dark house: the key sits gleaming calmly on the dark floor
        q = g("dark"); s(scn=3, night=1., lamp=.0, aux=.15, expo=.45, moonr=0); p.update(key=(.0, .09, .45, .92)); a = act(t, {**NA, **away}); c((.0, 1.38, 3.35 - .35 * q), (.0, .35, .40), 1.56, 2.8)
    elif t < T["light"]:                                                                   # then why are we looking under this street lamp?
        q = g("why"); a = act(t, {**NA, "pos": (.88, .66, .25), "yaw": -.35, "gx": -.5, "smile": .4, "lh": LAP["lh"], "rh": LAP["rh"], "le": LAP["le"], "re": LAP["re"]}, (W(5, "street"), .25, dict(gy=.6, hp=-.12)))
        b = act(t, {**FR, "pos": (-.50, .66, .25), "yaw": .28, "gx": .55, **WOW, "ang": .4}, (L[5] - .06, .25, dict(rh=(-.52, .94, .44), re=(-.64, .46, .16), pr=2, gy=.35, brow=.9)), (W(5, "street"), .25, dict(gy=.55, hp=-.15, open=.5))); b["open"] = max(talk(t, L[5], E[5]), .25); c((.15, 1.72, 4.30 - .14 * q), (.16, 1.68, .2), 1.54, 3.9)
    elif t < T["today"]:                                                                   # simple. there is much more light out here.
        q = g("light"); r_ = E[6] + .05
        a = act(t, {**NA, "pos": (.78, .66, .25), "yaw": -.28, "gx": -.45, "smile": .75, "lh": (.38, .38, .54), "rh": (-.38, .38, .54), "le": (.56, .14, .20), "re": (-.56, .14, .20)}, (W(6, "more"), .3, dict(gy=.65, hp=-.20, smile=.95, brow=.7, lh=(.48, .82, .42), le=(.60, .40, .14)))); a["open"] = talk(t, L[6], E[6])
        b = act(t, {**FR, "pos": (-.62, .66, .25), "yaw": .30, "gx": .55, "lid": .25, "brow": .4}, (W(6, "light"), .2, dict(**WOW, yaw=.10, gx=.4)), (r_, .28, dict(yaw=.0, gx=0, hy=0, gy=0, lid=.52, low=.45, brow=-.2, smile=-.3, mw=.10))); b["lid"] = max(b["lid"], blink(t, r_ + .75)); c((.08, 1.75, 4.45 - .10 * q), (.08, 1.70, .2), 1.54, 4.0)
    else:                                                                                  # ---- today: searching the bright screen while key sits beside them ----
        s(scn=1, night=0, lamp=0, moonr=0, aux=0, expo=1.0)
        if t < T["away"]:
            q = g("today") if t < T["screen"] else g("screen"); s(phone=1, glow=1.1); p.update(key=(-.78, .58, .12, .44))
            a = act(t, {**ME, **PH, "hp": .22, "gy": -.52, "brow": .45, "lid": .18, "smile": -.25}, (L[8], .25, dict(lean=.12, hp=.26, brow=.7, lid=.08, mw=.11)), (W(8, "peace"), .35, dict(hp=.28, gy=-.58, open=.15, brow=.8)))
            if t >= T["screen"]: a["hy"] += .03 * math.sin(t * 14)
            a["lid"] = max(a["lid"], blink(t, L[7] + .3, W(8, "screen") + .2))
            if t < T["screen"]: c((.0, 1.72, 4.70 - .14 * q), (-.06, 1.48, -.3), 1.54, 4.3)
            else: c((-.06, 1.66, 3.85 - .16 * q), (-.12, 1.42, -.25), 1.58, 3.5)
        elif t < T["close"]:                                                               # look away from the glare. check the quiet room within.
            q = g("away"); v_off = W(9, "away") - .05; v_chk = W(9, "check") - .05; ph_down = t >= v_off
            s(phone=2 if ph_down else 1, glow=0 if ph_down else 1.1)
            k_up = ease((t - v_chk - .35) / .65); ky = mix((-.78, .58, .12), (-.20, .99, .18), k_up); ks = mix(.44, .52, k_up); p.update(key=(*ky, ks))
            a = act(t, {**ME, **PH, "hp": .24, "gy": -.52, "brow": .5, "smile": -.2}, (v_off, .25, dict(KNEE, hp=0, gy=0, hy=0, gx=0, brow=.3, lid=.4, smile=.2)), (v_chk, .3, dict(hy=-.55, gx=-.65, gy=-.35, brow=.9, lid=.05, smile=.4)), (v_chk + .35, .45, dict(rh=(-.18, .28, .56), re=(-.50, .18, .28), hy=-.15, gx=-.15, gy=-.2, smile=.85, lid=.35)))
            a["lid"] = max(a["lid"], blink(t, v_off + .25)); c((-.04, 1.70, 4.35 - .12 * q), (-.06, 1.46, -.2), 1.54, 4.0)
        else:                                                                              # where are you looking just because the light is brighter?
            q = g("close"); s(phone=2, glow=0); g_end = E[10] + .55; p.update(key=(-.20, .99, .18, .52))
            a = act(t, {**ME, **KNEE, "rh": (-.18, .28, .56), "re": (-.50, .18, .28), "smile": .85, "lid": .3, "brow": .35}, (W(10, "light"), .3, dict(hr=.10)), (g_end, .2, dict(hr=0, gx=.75, hy=.35, gy=-.2, brow=.7, smile=.5)), (g_end + .75, .3, dict(gx=0, hy=0, gy=0, smile=.98, lid=.45, brow=.35))); a["lid"] = max(a["lid"], blink(t, L[10] + .35, g_end + 1.4))
            cam, tg, fv = END_CAM; k = 1 - ease(q / 2.2); c((cam[0], cam[1], cam[2] - .20 * k), tg, fv, 4.3)
    J = [jitter(x, n + 50 * i) if x else None for i, x in enumerate((a, b))]
    return crew(sc, *J, **p)


def cover():
    a = act(9, {**NA, **search(1.1), "pos": (.82, .62, .22), "yaw": -.22, "gx": -.2, "gy": -.4, "brow": .7, "smile": .3})
    b = act(9, {**FR, "pos": (-.76, .66, .22), "yaw": .28, **WOW, "gx": .6, "gy": .1, "open": .45, "rh": (-.42, .86, .48), "re": (-.58, .40, .18), "pr": 2})
    return crew({**STREET, "time": 9.1, "apr": .012, "cam": (.06, 1.72, 4.65), "tgt": (.06, 1.84, .15), "fov": 1.52, "foc": 4.3}, a, b, key=(-.05, .11, .70, .75))


def ambience(sr):
    """night crickets, soft cobble pats, footsteps, tiny key clink in dark hut, living room hum, phone pop, warm chimes."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(60); out = np.zeros(N); pan = np.zeros((N, 2))
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.2): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g, x=0.):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: k = np.arange(m) / sr; v = g * fn(k); pan[i:i + m, 0] += v * (1 - .6 * x); pan[i:i + m, 1] += v * (1 + .6 * x)
    bell = lambda f, d: (lambda x: (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * d) * np.minimum(x / .004, 1))
    pat = lambda x: rg.standard_normal(len(x)) * np.exp(-x * 95) * .6 + np.sin(2 * np.pi * 160 * x) * np.exp(-x * 45)
    foot = lambda x: np.sin(2 * np.pi * 115 * x) * np.exp(-x * 36) + .25 * rg.standard_normal(len(x)) * np.exp(-x * 110)
    cr = np.sin(2 * np.pi * 4250 * t) * (np.sin(2 * np.pi * 26 * t) > .1) * (np.mod(t, 1.2) < .40)
    out += cr * (env(0., T["today"], .2)) * .0055
    for q in (0.3, 0.72, 1.15, 1.6, 2.05, 6.4, 6.85, 7.3, 7.75, 8.2, 8.65, 9.1): hit(q, .08, pat, .08, .4)
    q = .25
    while q < T["ask"] - .45: hit(q, .14, foot, .12, -.6); q += math.pi / 9.5
    hit(T["dark"] + .15, 1.8, bell(1174, 2.2), .05); hit(T["dark"] + .32, 1.6, bell(1760, 2.6), .035)
    hit(W(5, "why") - .05, .18, lambda x: np.sin(2 * np.pi * (300 * x + 900 * x * x)) * np.exp(-x * 18), .12)
    hit(E[6] + .15, .12, lambda x: np.sin(2 * np.pi * 220 * x) * np.exp(-x * 36), .08)
    out += noise(60, 320) * env(T["today"], DUR + 1) * .022
    for q in (T["screen"] + .4, T["screen"] + 1.1, T["screen"] + 1.8, T["screen"] + 2.5): hit(q, .03, lambda x: np.sin(2 * np.pi * 1450 * x) * np.exp(-x * 160), .05)
    hit(W(9, "away") - .05, .14, foot, .14, .4)
    for i, f in enumerate((784, 1046, 1318)): hit(W(9, "check") + .35 + i * .12, 1.5, bell(f, 3.0), .028)
    for i, f in enumerate((1046, 1318, 1568, 2093)): hit(E[10] + .55 + i * .1, 1.4, bell(f, 3.2), .022)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1) + pan
