"""Clay film "You obey" (Obedience, 101 Zen Stories, 4). A proud visitor (1), Master Bankei (0), two listeners (12, 14); today: a person (7) and a phone that rings left, right, left."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, crew, ease, jitter, mix, pop
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and w["w"].lower().strip('".,?!:') == key][n]
def talk(t, a, b, o=0): return .22 + .66 * abs(math.sin(t * 11.3 + o + 1.7 * math.sin(t * 5.1 + o))) if a - .02 <= t <= b else 0.
T = dict(cant=L[1] - .2, come=L[2] - .2, step=E[2] + .08, see=L[5] - .22, sit=L[6] - .15, today=L[7] - .35, ding=W(8, "ding") - .30, wait=L[9] - .25, close=L[10] - .35)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
TITLE = dict(rows=[("YOU", (244, 232, 206)), ("OBEY", (238, 92, 62))], t0=0.0, t1=T["cant"] - .1, y=205)
END_CAM = ((.0, 1.66, 4.55), (.0, 1.56, -.2), 1.50); MID = (0., 1.52, -.2)
def project(cam, tgt, fov, p):
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, MID); ENSO = (round(_x), round(_y), 430)

LAP = dict(lh=(.12, .02, .50), rh=(-.12, .02, .50), le=(.50, .16, .16), re=(-.50, .16, .16))
ARMSX = dict(lh=(-.06, .22, .50), le=(.48, .16, .30), rh=(.10, .30, .50), re=(-.48, .16, .30), pl=1, pr=1)
HIPS = dict(lh=(.34, .04, .22), le=(.68, .20, -.02), rh=(-.34, .04, .22), re=(-.68, .20, -.02), pl=1, pr=1)
WOW = dict(lid=-.05, low=0, brow=1., ang=-.3)
KNEE = dict(lh=(.36, .10, .62), rh=(-.36, .10, .62), le=(.54, .14, .20), re=(-.54, .14, .20), pl=0, pr=0)
SA = dict(HIPS, ty=1, pos=(.95, .66, .35), yaw=-.35, lid=.45, low=.25, smile=-.4, mw=.15, brow=.1, ang=.5, tw=.6, hp=-.12, lean=-.05)
BK = dict(LAP, ty=0, pos=(0, .30, -.35), lid=.45, low=.4, smile=.35, mw=.13, brow=.2)
A1 = dict(LAP, ty=12, pos=(-.98, .30, -1.05), yaw=.2, lid=.2, low=.2, smile=.2, brow=.3, mw=.12); A2 = dict(LAP, ty=14, pos=(.98, .30, -1.05), yaw=-.2, lid=.2, low=.2, smile=.2, brow=.3, mw=.14)
ME = dict(ty=7, pos=(0, .62, -.42), lid=.3, low=.3, mw=.15, smile=.3, brow=.2)
LEFT, RIGHT = (W(3, "left") - .05, 1.05), (W(4, "right") + .10, 1.25)
def walk(t):                                                                               # the visitor's path: enters, steps up, left, right
    x, st = 2.05, 0
    for (at, du), x0, x1 in (((.15, W(0, "teacher") - .05), 2.05, 1.10), ((T["step"] + .1, .65), 1.45, .92), (LEFT, .92, -.98), (RIGHT, -.98, .98)):
        if t >= at: k = ease((t - at) / du); x = mix(x0, x1, k); st = (0 < (t - at) / du < 1) * (x1 - x0) / abs(x1 - x0) * (1 if abs(x1 - x0) > .3 else .5)
    return x, st


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=0, apr=.022); a = b = d = e_ = None; p = {}; s = sc.update; g = lambda k: t - T[k]
    def c(cam, tgt, fov=1.6, foc=None): s(cam=cam, tgt=tgt, fov=fov, foc=foc or math.dist(cam, tgt) - .4)
    away = dict(pos=(0, -9, 0))
    def man(**k):                                                                          # he walks with his chin up, one hop per step
        x, st = walk(t); d = act(t, {**SA, "pos": (x, .66 + .09 * abs(math.sin(t * 9.5)) * abs(st), .35), "yaw": .95 * st if st else (-.35 if x > 0 else .35), **k}); d["roll"] = .07 * math.sin(t * 9.5) * abs(st); return d
    def look(base, x, gain=.5): h_ = max(-.8, min(.8, (x - base["pos"][0]) * gain)); return {**base, "hy": h_, "gx": h_}
    if t < T["cant"]:                                                                      # here he comes
        p.update(four=1); a = man(); x = walk(t)[0]; b = act(t, {**look(BK, x, .35), "gy": .2}, (W(0, "great"), .3, dict(smile=.6))); d = act(t, look(A1, x, .3), (W(0, "walks"), .2, dict(brow=.9, lid=0))); e_ = act(t, look(A2, x, .3), (W(0, "walks") + .1, .2, dict(brow=.9, lid=0))); k = t / T["cant"]; c((.0, 1.85, 5.55 - .3 * k), (.0, 1.82, -.2), 1.50, 5.2)
    elif t < T["come"]:                                                                    # you can't make me obey
        q = g("cant"); a = act(t, {**SA, "pos": (0, .66, .1), "yaw": -.18, "gx": -.2}, (L[1] - .1, .3, dict(lh=(.66, .62, .46), le=(.68, .28, .16), rh=(-.66, .62, .46), re=(-.68, .28, .16), hp=-.04)), (W(1, "but") - .1, .25, dict(ARMSX, hp=.08, ang=1.0, lean=.10)), (W(1, "obey") - .05, .25, dict(hp=-.16, lean=-.06, lid=.7))); a["open"] = talk(t, L[1], E[1]); a["pl"] = a["pr"] = 1 if t > W(1, "but") - .1 else 0; b = act(t, {**BK, **away}); c((.0, 1.75, 3.30 - .12 * q), (0, 1.84, .1), 1.60)
    elif t < T["step"]:                                                                    # come here and I will show you
        q = g("come"); a = act(t, {**SA, **away}); b = act(t, {**BK, "pos": (0, .30, .05), "gx": .3, "yaw": .1}, (L[2] - .08, .3, dict(lh=(.50, .62, .56), le=(.62, .26, .20), smile=.7, brow=.5)), (W(2, "and"), .3, dict(LAP, hr=.10, lid=.6, smile=.9))); w = max(0, 1 - abs(t - W(2, "come") - .35) / .5); b["lh"] = (b["lh"][0], b["lh"][1] + .10 * w * math.sin(t * 13), b["lh"][2]); b["open"] = talk(t, L[2], W(2, "says") - .06) + talk(t, W(2, "and"), E[2]); c((.0, 1.58, 3.40 - .12 * q), (0, 1.44, .1), 1.60)
    elif t < T["see"]:                                                                     # left ... no, right
        p.update(four=1); a = man(); x = walk(t)[0]; b = act(t, {**look(BK, x, .45), "gy": .2, "smile": .5}, (W(3, "little"), .3, dict(rh=(-.62, .42, .50), re=(-.66, .16, .16))), (LEFT[0] + 1.0, .3, dict(rh=LAP["rh"], re=LAP["re"])), (L[4] - .1, .3, dict(hr=.18, brow=.8, lid=.6)), (W(4, "right") - .1, .3, dict(hr=0, brow=.3, lh=(.62, .42, .50), le=(.66, .16, .16))), (W(4, "better") + .5, .4, dict(lh=LAP["lh"], le=LAP["le"], smile=.95, lid=.6))); b["open"] = talk(t, L[3], E[3]) + talk(t, L[4], W(4, "hmm") + .15) + talk(t, W(4, "no"), E[4])
        d = act(t, look(A1, x, .4), (RIGHT[0], .3, dict(smile=.9, low=.5))); e_ = act(t, look(A2, x, .4), (RIGHT[0], .3, dict(smile=.9, low=.5))); q = g("step"); c((.0, 1.85, 5.40 - .05 * q), (.0, 1.72, -.2), 1.50, 5.1)
    elif t < T["sit"]:                                                                     # you see? you obey very well
        q = g("see"); v = W(5, "obey"); a = act(t, {**SA, "pos": (.62, .66, .10), "yaw": -.30, "gx": -.5}, (v - .02, .15, dict(**WOW, hp=0, lean=0, smile=-.1, mw=.08, open=.45, tw=-.4, gx=0)), (v + .55, .25, dict(gy=-.7, hp=.14, open=0, mw=.14, flush=.45))); b = act(t, {**BK, "pos": (-.66, .30, .10), "yaw": .35, "gx": .4, "gy": .4, "smile": .6}, (L[5] - .1, .25, dict(hr=.10, brow=.6)), (W(5, "very"), .3, dict(hp=.10, lid=.7, smile=.95))); b["open"] = talk(t, L[5], E[5]); c((.0, 1.80, 4.30 - .14 * q), (.0, 1.78, 0), 1.54)
    elif t < T["today"]:                                                                   # now sit down, and listen
        q = g("sit"); v = W(6, "down") - .12; st = {**SA, "pos": (.66, .66, .10), "yaw": -.30, "gx": -.5, "hp": .06, "lean": 0, "flush": .45, "ang": -.6, "brow": .7, "smile": -.2, "tw": -.4}; z = (t - v) / .22
        if z < .5: a = act(t, st, (v - .1, .25, dict(gy=-.4)))
        else: a = act(t, {**st, **LAP, "pos": (.70, .30 + .18 * max(0, 1 - (z - .5) / .8) + .05 * max(0, math.sin((z - 1.3) * 2.2)) * (1.3 < z < 2.7), .10), "tw": -9., "pl": 0, "pr": 0, "gx": -.4, "lid": .15}, (W(6, "listen"), .35, dict(hr=-.12, smile=.5, ang=-.3, flush=.2, gy=.1)))
        b = act(t, {**BK, "pos": (-.66, .30, .10), "yaw": .35, "gx": .4, "smile": .6}, (W(6, "sit") - .1, .3, dict(lh=(.42, .30, .66), le=(.60, .10, .26))), (E[6] + .1, .4, dict(LAP, smile=1., lid=.7, hp=.06))); b["open"] = talk(t, L[6], E[6]); b["lid"] = max(b["lid"], blink(t, E[6] + .6)); c((.0, 1.75, 4.45 - .10 * q), (.0, 1.62, 0), 1.54)
    else:                                                                                  # ---- today: the phone says left, right, left ----
        s(scn=1, phone=2); D = [W(8, "ding") + .02, W(8, "ding") + .88, W(8, "ding") + 1.70]; X = [.98, -.98, .98]; i = max([0] + [k for k in range(3) if t >= D[k] - .16]); px = X[i]
        if i and t < D[i] + .10: k = ease((t - D[i] + .16) / .26); px = mix(X[i - 1], X[i], k); hop = .75 * math.sin(math.pi * k)
        else: hop = 0
        ring = lambda q: max(0., 1 - q / .75) if q > 0 else 0.
        dg = max(ring(t - x) for x in D); sh = .025 * math.sin(n * 2.6) * (dg > .15)
        if t < T["ding"]:                                                                  # nobody tells us what to do
            q = g("today"); a = act(t, {**ME, **ARMSX, "lid": .5, "hp": -.10, "smile": .5}, (W(7, "nobody") - .05, .3, dict(hr=.10, brow=.6)), (W(7, "what"), .3, dict(hr=-.10, lid=.8)), (L[8], .3, dict(hr=0, lid=.4, hp=0))); a["lid"] = max(a["lid"], blink(t, L[8] + .4)); c((.0, 1.72, 4.65 - .12 * q), (.0, 1.56, -.3), 1.52)
        elif t < T["wait"]:                                                                # ding. ding. ding.
            q = g("ding"); x = 0; st = 0
            for k in range(3):
                z = (t - D[k] - .10) / .42
                if z > 0: x0 = [0, .34, -.34][k]; x = mix(x0, [.34, -.34, .34][k], ease(z)); st = z < 1
            r = 1 if px > 0 else -1; on_ = t > D[0]; a = act(t, {**ME, **ARMSX, "lid": .4, "pos": (x, .62 + .10 * abs(math.sin(t * 9)) * st, -.42)}, (D[0] + .02, .12, dict(**WOW, smile=.1, open=.3, mw=.10)))
            if on_: f = pop((t - D[i] - .02) / .16); r0 = r if i == 0 else -r; hd = mix(r0 * .62, r * .62, f) if i else r * .62 * f; a.update(hy=hd, gx=hd * 1.3, gy=-.35, pl=0, pr=0, lean=.10); hi = (.66, .36, .56); lo = (.36, .10, .62); a["lh"], a["rh"] = (hi if r > 0 else lo), ((-.36, .10, .62) if r > 0 else (-.66, .36, .56)); a["le"], a["re"] = (.62, .14, .20), (-.62, .14, .20)
            p.update(phoff=(px - .62 + sh, hop, .10), ding=dg); c((.0, 1.74, 4.75 - .08 * q), (.0, 1.52, -.3), 1.50)
        elif t < T["close"]:                                                               # wait one breath, then you choose
            q = g("wait"); br = W(9, "wait"); a = act(t, {**ME, **KNEE, "pos": (0, .62, -.42), "hy": .5, "gx": .7, "gy": -.3, "lid": 0, "brow": .7}, (br - .1, .35, dict(hy=0, gx=0, gy=0, lid=.98, smile=.2, brow=.4, hp=-.06, lh=(.10, .30, .50), le=(.56, .16, .24), rh=(-.10, .26, .50), re=(-.56, .16, .24))), (W(9, "breath") + .1, .5, dict(hp=.05, smile=.5), ease), (W(9, "then"), .3, dict(KNEE, lid=.25, hp=0, smile=.8, brow=.5)), (W(9, "choose"), .3, dict(hr=.12)))
            r2 = max(ring((t - T["wait"] - .05 - .8 * k) * 1.1) for k in range(3)) * (t < W(9, "then") + .1); p.update(phoff=(.36 + .02 * math.sin(n * 2.6) * (r2 > .15), 0, .10), ding=r2); c((.0, 1.72, 4.60 - .10 * q), (.0, 1.56, -.3), 1.52)
        else:                                                                              # one more ding: only a glance
            q = g("close"); v = E[10] + .45; a = act(t, {**ME, **KNEE, "smile": .7, "brow": .4, "lid": .25, "hr": .12}, (W(10, "obey"), .35, dict(hr=-.08)), (v + .05, .2, dict(hr=0, gx=.9, hy=.12, brow=.8)), (v + .75, .3, dict(gx=0, hy=0, smile=.95, lid=.5, brow=.4))); a["lid"] = max(a["lid"], blink(t, L[10] + .5, v + 1.5)); p.update(phoff=(.36 + .02 * math.sin(n * 2.6) * (ring(t - v) > .15), 0, .10), ding=ring(t - v)); cam, tg, fv = END_CAM; k = 1 - ease(q / 2.2); c((cam[0], cam[1], cam[2] - .20 * k), tg, fv, 4.3)
    J = [jitter(x, n + 50 * i) if x else None for i, x in enumerate((a, b, d, e_))]
    return crew(sc, *J, **p)


def cover():
    a = act(9, {**SA, **ARMSX, "pos": (.68, .66, .15), "yaw": -.10, "gx": .3, "lid": .55, "hp": -.10}); b = act(9, {**BK, "pos": (-.66, .30, .25), "yaw": .22, "gx": .8, "gy": .4, "smile": .95, "low": .5, "brow": .5, "lh": (.52, .42, .56), "le": (.62, .18, .20)})
    return crew(dict(time=9.1, scn=0, apr=.012, cam=(.0, 1.80, 4.70), tgt=(.0, 1.96, .1), fov=1.52, foc=4.4), a, b)


def ambience(sr):
    """proud footsteps left and right, a small wood block for each order, a plop, then a phone that dings on both sides."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(4); out = np.zeros(N); pan = np.zeros((N, 2))
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.2): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g, x=0.):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: k = np.arange(m) / sr; v = g * fn(k); pan[i:i + m, 0] += v * (1 - .6 * x); pan[i:i + m, 1] += v * (1 + .6 * x)
    bell = lambda f, d: (lambda x: (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * d) * np.minimum(x / .004, 1))
    foot = lambda x: np.sin(2 * np.pi * 110 * x) * np.exp(-x * 34) + .25 * rg.standard_normal(len(x)) * np.exp(-x * 120); wood = lambda x: (np.sin(2 * np.pi * 820 * x) + .5 * np.sin(2 * np.pi * 1310 * x)) * np.exp(-x * 38)
    for a0, d0 in ((.15, W(0, "teacher") - .05), (T["step"] + .1, .65), LEFT, RIGHT):
        q = a0 + .12
        while q < a0 + d0: hit(q, .16, foot, .17, max(-1, min(1, walk(q)[0]))); q += math.pi / 9.5
    for q, x in ((W(3, "left"), -.7), (W(4, "right"), .7), (W(5, "obey"), 0)): hit(q - .05, .2, wood, .06, x)
    hit(W(6, "down"), .2, lambda x: np.sin(2 * np.pi * (150 * x - 160 * x * x)) * np.exp(-x * 18), .22); hit(T["today"] - 1.1, 1.8, bell(392, 1.8), .035)
    ding = lambda x: (np.sin(2 * np.pi * 1568 * x) + .4 * np.sin(2 * np.pi * 3136 * x)) * np.exp(-x * 7) * np.minimum(x / .002, 1)
    w = W(8, "ding")
    for q, x in ((w + .02, .8), (w + .88, -.8), (w + 1.70, .8), (T["wait"] + .05, .6), (T["wait"] + .85, .6), (E[10] + .45, .6)): hit(q, .7, ding, .075, x); hit(q + .12, .7, lambda y: ding(y) * 1., .045, x)
    for q in (w + 1.0, w + 1.35, w + 1.82, w + 2.1): hit(q, .14, foot, .10)
    out += noise(60, 320) * env(T["today"], DUR + 1) * .024; out += noise(300, 1200) * np.maximum(0, np.sin(np.pi * np.clip((t - W(9, "wait")) / 1.1, 0, 1))) * .020
    for i, f in enumerate((784, 1046, 1318)): hit(W(9, "choose") + i * .12, 1.5, bell(f, 3.), .022)
    for i, f in enumerate((1046, 1318, 1568, 2093)): hit(E[10] + 1.35 + i * .1, 1.4, bell(f, 3.2), .020)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1) + pan
