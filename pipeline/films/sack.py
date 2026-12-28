"""Clay film "Put it down" (Happy Chinaman / Hotei, 101 Zen Stories, 12). Jolly Hotei (10) carries a giant cloth sack down the village street (8), thumps it down before a serious scholar monk (13), swings it back on his shoulder and walks on; today: a person (2) slumped under the same giant sack on the sofa before setting it down."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, crew, ease, jitter, mix, pop
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and w["w"].lower().strip('".,?!:') == key][n]
def talk(t, a, b, o=0): return .22 + .66 * abs(math.sin(t * 11.3 + o + 1.7 * math.sin(t * 5.1 + o))) if a - .02 <= t <= b else 0.
T = dict(ask=L[1] - .2, silent=L[2] - .2, drop=L[3] - .2, wait=L[4] - .2, swing=L[5] - .2, walk=L[6] - .15, today=L[7] - .35, stuff=L[8] - .2, breath=L[9] - .25, close=L[10] - .30)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
TITLE = dict(rows=[("PUT IT", (238, 92, 62)), ("DOWN", (244, 232, 206))], t0=0.0, t1=T["ask"] - .1, y=205)
END_CAM = ((.0, 1.66, 4.55), (.0, 1.56, -.2), 1.50); MID = (0., 1.52, -.2)
def project(cam, tgt, fov, p):
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, MID); ENSO = (round(_x), round(_y), 430)

LAP = dict(lh=(.12, .02, .50), rh=(-.12, .02, .50), le=(.50, .16, .16), re=(-.50, .16, .16))
HOLD = dict(lh=(.42, .56, .32), rh=(-.32, .26, .48), le=(.60, .30, .14), re=(-.54, .18, .20), pl=1, pr=0)
KNEE = dict(lh=(.32, .10, .58), rh=(-.32, .10, .58), le=(.54, .14, .20), re=(-.54, .14, .20), pl=0, pr=0)
WOW = dict(lid=-.05, low=0, brow=1., ang=-.3)
HO = dict(HOLD, ty=10, pos=(-.62, .66, .35), yaw=.30, lid=.35, low=.35, smile=.95, mw=.17, brow=.4, lean=.12)
SC = dict(LAP, ty=13, pos=(.74, .30, .35), yaw=-.35, lid=.22, low=.2, smile=-.2, mw=.13, brow=.1, ang=.5)
ME = dict(ty=2, pos=(0, .62, -.42), lid=.25, low=.2, mw=.15, smile=-.2)


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=8, apr=.022); a = b = None; p = {}; s = sc.update; g = lambda k: t - T[k]
    def c(cam, tgt, fov=1.56, foc=None): s(cam=cam, tgt=tgt, fov=fov, foc=foc or math.dist(cam, tgt) - .4)
    away = dict(pos=(0, -9, 0))
    if t < T["ask"]:                                                                       # Hotei walks cheerfully with giant heavy sack
        q = t / T["ask"]; k = ease((t - .05) / (T["ask"] - .3)); x = mix(-1.35, -.64, k); hp_b = .09 * abs(math.sin(t * 9.)) * (k < 1)
        a = act(t, {**HO, "pos": (x, .66 + hp_b, .40), "yaw": .52 if k < 1 else .28, "gx": .35}); a["roll"] = .05 * math.sin(t * 9.) * (k < 1)
        b = act(t, {**SC, "pos": (.82, .30, .30), "gx": -.4}, (W(0, "street"), .3, dict(brow=.6)))
        p.update(sack=(x - .48, 1.62 + hp_b, .26, 1.15)); c((.0, 1.74, 5.55 - .25 * q), (.0, 1.66, .25), 1.50, 5.0)
    elif t < T["silent"]:                                                                  # what is the meaning of Zen? a serious scholar asked
        q = g("ask"); a = act(t, {**HO, **away}); b = act(t, {**SC, "pos": (.0, .30, .15), "yaw": -.10, "gx": -.2, "ang": .7, "brow": -.1}, (L[1], .25, dict(rh=(-.44, .46, .58), re=(-.58, .20, .20), pr=2, hp=-.08))); b["open"] = talk(t, L[1], W(1, "a") - .06); c((.0, 1.58, 3.25 - .12 * q), (.0, 1.48, .15), 1.60, 2.8)
    elif t < T["drop"]:                                                                    # old monk said nothing at all
        q = g("silent"); a = act(t, {**HO, "pos": (-.64, .66, .40), "yaw": .28, "gx": .35, "lid": .48, "smile": .95}); b = act(t, {**SC, "pos": (.82, .30, .30), "gx": -.45}); p.update(sack=(-1.12, 1.62, .26, 1.15)); c((.0, 1.72, 4.75 - .12 * q), (.0, 1.62, .25), 1.54, 4.3)
    elif t < T["wait"]:                                                                    # dropped that giant sack straight onto the ground!
        q = g("drop"); vd = W(3, "dropped") - .06; k = ease((t - vd) / .38); bo = .10 * math.exp(-max(0, t - vd - .38) * 12) * abs(math.sin(max(0, t - vd - .38) * 18)) if t > vd + .38 else 0.
        sk = mix((-1.12, 1.62, .26), (-.04, .44, .74), k); sk = (sk[0], sk[1] + .35 * math.sin(math.pi * k) + bo, sk[2])
        a = act(t, {**HO, "pos": (-.74, .66, .35), "yaw": .32, "gx": .3, "smile": .95}, (vd, .28, dict(KNEE, lean=.0, smile=1.0, brow=.6, lid=.40)))
        b = act(t, {**SC, "pos": (.82, .30, .30), "gx": -.45}, (vd + .2, .2, dict(**WOW, gy=-.55, hp=.10)))
        p.update(sack=(*sk, 1.04)); c((.0, 1.68, 4.75 - .14 * q), (.0, 1.50, .25), 1.54, 4.3)
    elif t < T["swing"]:                                                                   # wait, then what is living Zen?
        q = g("wait"); a = act(t, {**HO, **away}); b = act(t, {**SC, "pos": (.0, .30, .15), "yaw": -.10, **WOW, "gx": -.15, "gy": -.35}, (W(4, "what"), .22, dict(gy=.15, hp=-.08, lh=(.48, .54, .52), le=(.60, .20, .20), brow=.9)))
        b["open"] = max(talk(t, L[4], W(4, "said") - .06), talk(t, W(4, "then"), E[4])); c((.0, 1.58, 3.25 - .12 * q), (.0, 1.48, .15), 1.60, 2.8)
    elif t < T["walk"]:                                                                    # grinned, swung the sack right back on his shoulder
        q = g("swing"); vs = W(5, "swung") - .06; k = ease((t - vs) / .50); sk = mix((-.04, .44, .74), (-.98, 1.62, .26), k); sk = (sk[0], sk[1] + .40 * math.sin(math.pi * k), sk[2])
        a = act(t, {**HO, **KNEE, "pos": (-.66, .66, .35), "yaw": .30, "lean": .0, "smile": .95}, (vs, .4, dict(HOLD, lean=.12, smile=1.0, brow=.6)))
        b = act(t, {**SC, "pos": (.82, .30, .30), "gx": -.45, **WOW}); p.update(sack=(*sk, 1.08)); c((.0, 1.68, 4.75 - .12 * q), (.0, 1.54, .25), 1.54, 4.3)
    elif t < T["today"]:                                                                   # and walked happily down the road
        q = g("walk"); k = ease(q / (T["today"] - T["walk"])); x = mix(.05, 2.35, k); hp_b = .09 * abs(math.sin(t * 9.5))
        a = act(t, {**HO, "pos": (x, .66 + hp_b, .42), "yaw": .85, "smile": 1.0, "gx": .2}); a["roll"] = .05 * math.sin(t * 9.5)
        b = act(t, {**SC, "pos": (-.82, .30, .15), "yaw": .30, **WOW, "gx": .7, "hy": max(0., min(.7, (x + .6) * .30)), "open": .25})
        p.update(sack=(x - .46, 1.62 + hp_b, .28, 1.10)); c((.0, 1.72, 5.15 - .10 * q), (.0, 1.62, .25), 1.50, 4.7)
    else:                                                                                  # ---- today: slumped under giant sack -> set it down ----
        s(scn=1)
        if t < T["breath"]:
            q = g("today") if t < T["stuff"] else g("stuff")
            a = act(t, {**ME, **KNEE, "pos": (.0, .62, -.42), "lean": .20, "hp": .18, "gy": -.35, "brow": .7, "lid": .42, "ang": -.3, "smile": -.55, "lh": (.36, .48, .38), "le": (.58, .22, .16)}, (L[8], .3, dict(hp=.22, lid=.58, smile=-.75)))
            p.update(sack=(-.48, 1.44, -.28, 1.04))
            if t < T["stuff"]: c((.0, 1.72, 4.70 - .14 * q), (.0, 1.52, -.3), 1.54, 4.3)
            else: c((.0, 1.68, 3.85 - .16 * q), (.0, 1.50, -.25), 1.56, 3.5)
        elif t < T["close"]:                                                               # set it down for one breath. lighter when you pick it up
            q = g("breath"); v_dn = W(9, "down") - .06; k = ease((t - v_dn) / .48)
            sk = mix((-.48, 1.44, -.28), (-.96, .74, -.20), k); sk = (sk[0], sk[1] + .28 * math.sin(math.pi * k), sk[2]); sz = mix(1.04, .66, k)
            a = act(t, {**ME, **KNEE, "lean": .20, "hp": .18, "smile": -.5, "lh": (.36, .48, .38), "le": (.58, .22, .16)}, (v_dn, .35, dict(KNEE, lean=0, hp=0, gy=0, lid=.92, low=.45, smile=.85, brow=.4)), (W(9, "lighter") - .1, .35, dict(lid=.28, smile=.98, brow=.5, hr=.08)))
            a["lid"] = max(a["lid"], blink(t, W(9, "up") + .2)); p.update(sack=(*sk, sz)); c((.0, 1.70, 4.45 - .12 * q), (.0, 1.50, -.2), 1.54, 4.1)
        else:                                                                              # what heavy bag could you set down today?
            q = g("close"); g_end = E[10] + .55; p.update(sack=(-.96, .74, -.20, .66))
            a = act(t, {**ME, **KNEE, "smile": .95, "lid": .3, "brow": .4}, (W(10, "heavy"), .3, dict(hr=.08)), (g_end, .25, dict(hr=0, hy=.45, gx=.6, gy=-.2, brow=.6)), (g_end + .7, .3, dict(hy=0, gx=0, gy=0, smile=1.0, lid=.45)))
            a["lid"] = max(a["lid"], blink(t, L[10] + .35, g_end + 1.4)); cam, tg, fv = END_CAM; k = 1 - ease(q / 2.2); c((cam[0], cam[1], cam[2] - .20 * k), tg, fv, 4.3)
    J = [jitter(x, n + 50 * i) if x else None for i, x in enumerate((a, b))]
    return crew(sc, *J, **p)


def cover():
    a = act(9, {**HO, **KNEE, "pos": (-.66, .66, .35), "yaw": .30, "lean": .0, "smile": 1.0, "brow": .7, "lh": (.48, .50, .54), "le": (.60, .20, .20)})
    b = act(9, {**SC, "pos": (.74, .30, .35), "yaw": -.35, **WOW, "gx": -.5, "gy": -.35, "open": .45, "rh": (-.44, .50, .58), "re": (-.58, .20, .20)})
    return crew(dict(time=9.1, scn=8, apr=.012, cam=(.0, 1.66, 4.45), tgt=(.0, 1.72, .25), fov=1.54, foc=4.1), a, b, sack=(-.02, .44, .75, 1.02))


def ambience(sr):
    """village birds, cheerful steps, heavy cloth THUMP, stunned silence pop, sofa breath, gentle closing chimes."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(12); out = np.zeros(N); pan = np.zeros((N, 2))
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.2): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g, x=0.):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: k = np.arange(m) / sr; v = g * fn(k); pan[i:i + m, 0] += v * (1 - .6 * x); pan[i:i + m, 1] += v * (1 + .6 * x)
    bell = lambda f, d: (lambda x: (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * d) * np.minimum(x / .004, 1))
    foot = lambda x: np.sin(2 * np.pi * 110 * x) * np.exp(-x * 34) + .25 * rg.standard_normal(len(x)) * np.exp(-x * 115)
    thump = lambda x: np.sin(2 * np.pi * (120 * x - 140 * x * x)) * np.exp(-x * 15) + .35 * rg.standard_normal(len(x)) * np.exp(-x * 42)
    pop_s = lambda x: np.sin(2 * np.pi * (380 * x + 1500 * x * x)) * np.exp(-x * 20)
    q = .2
    while q < T["today"] - .4:
        f = 2500 + 500 * rg.random()
        for j in range(3): hit(q + j * .11, .08, lambda x, f=f: np.sin(2 * np.pi * (f * x + 5000 * x * x)) * np.sin(np.pi * np.minimum(x / .08, 1)), .014)
        q += .9 + .5 * rg.random()
    for a0, b0 in ((.15, T["ask"] - .3), (T["walk"] + .1, T["today"] - .3)):
        q = a0
        while q < b0: hit(q, .14, foot, .12); q += math.pi / 9.
    hit(W(3, "dropped") + .28, .28, thump, .24, 0.)
    hit(W(5, "swung") + .08, .18, pop_s, .14, -.2)
    for i, f in enumerate((784, 988, 1175)): hit(W(6, "happily") + i * .12, 1.4, bell(f, 2.8), .024)
    out += noise(60, 320) * env(T["today"], DUR + 1) * .022
    hit(W(9, "down") + .28, .24, thump, .16, -.4)
    out += noise(300, 1100) * np.maximum(0, np.sin(np.pi * np.clip((t - W(9, "one")) / 1.0, 0, 1))) * .018
    for i, f in enumerate((1046, 1318, 1568, 2093)): hit(E[10] + .55 + i * .1, 1.4, bell(f, 3.2), .022)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1) + pan
