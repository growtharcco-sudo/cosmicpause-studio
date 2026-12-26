"""Clay film "Who talked?" (Learning To Be Silent, 101 Zen Stories, 71). Four seated friends: round (12), thin (13), wide (14), small (15); today: two friends on a sofa (2, 7); the old monk (0) with his lamp."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, crew, ease, jitter, mix, pop
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and w["w"].lower().strip('".,?!') == key][n]
def talk(t, a, b): return .22 + .66 * abs(math.sin(t * 11.3 + 1.7 * math.sin(t * 5.1))) if a - .02 <= t <= b else 0.
T = dict(day=L[1] - .2, night=L[2] - .2, fix=L[3] - .22, shh=L[4] - .22, stupid=L[5] - .2, fourth=L[6] - .2, stare=E[7] + .22, easy=L[8] - .2, hard=L[9] - .2, lamp=L[10] - .25, close=L[11] - .25)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
TITLE = dict(rows=[("WHO", (238, 92, 62)), ("TALKED?", (244, 232, 206))], t0=0.0, t1=T["day"] - .1, y=205)
END_CAM = ((.0, 1.52, 4.5), (.0, 1.62, .1), 1.45); FACE = (0., 1.60, .22)
def project(cam, tgt, fov, p):
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, FACE); ENSO = (round(_x), round(_y), round(_s * .98))

SIT = dict(lh=(.12, .02, .50), rh=(-.12, .02, .50), le=(.50, .16, .16), re=(-.50, .16, .16), lid=.3, low=.3, smile=.4, mw=.13)
A = dict(SIT, ty=12, pos=(-.76, .30, .55)); B = dict(SIT, ty=13, pos=(.76, .30, .55), mw=.12); C = dict(SIT, ty=14, pos=(-.70, 1.18, -.95), mw=.17); D = dict(SIT, ty=15, pos=(.70, 1.18, -.95), mw=.12)
MED = dict(lid=.98, low=.5, smile=.5)                                              # eyes closed, content
COVER = dict(rh=(-.05, .80, .68), re=(-.44, .44, .48), pr=0)                       # hand over the mouth
WOW = dict(lid=-.05, low=0, brow=1., ang=-.3)
OLD = dict(ty=0, pos=(0, .30, .1), lh=(.12, .16, .62), rh=(-.12, .16, .62), le=(.50, .16, .22), re=(-.50, .16, .22), lid=.5, low=.45, smile=.6, mw=.13)
SOFA = dict(lid=.2, low=.25, mw=.14); PH = dict(lh=(.10, .32, .54), rh=(-.10, .32, .54), le=(.47, .12, .22), re=(-.47, .12, .22), pl=1, pr=1)
LP = (0., 2.96, -.15)


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=3, apr=.020, night=1., lamp=.62, lampp=LP, aux=0); a = b = d = e_ = None; p = dict(four=1); s = sc.update; g = lambda k: t - T[k]
    def c(cam, tgt, fov=1.55, foc=None): s(cam=cam, tgt=tgt, fov=fov, foc=foc or math.dist(cam, tgt) - .4)
    fl = 1 + .10 * math.sin(n * 2.1) + .06 * math.sin(n * 3.7); low = .20 * fl
    if t < T["day"]:                                                                       # the promise: hands up, then all go quiet
        up, q = W(0, "promise") - .1, W(0, "silence") + .15; P = lambda x, o, look: act(t, {**x, "smile": .8, "gx": look, "brow": .3}, (up + o, .3, dict(rh=(-.44, .86, .42), re=(-.60, .36, .20), gx=0, brow=.6)), (q + o * .6, .3, dict(rh=SIT["rh"], re=SIT["re"], **MED, brow=0)))
        a, b, d, e_ = P(A, 0, .4), P(B, .10, -.4), P(C, .18, .4), P(D, .26, -.4); k = t / T["day"]; s(night=.55, lamp=.62); c((.05, 2.0, 5.45 - .35 * k), (0, 1.86, -.2), 1.55, 5.0)
    elif t < T["night"]:                                                                   # day one, perfectly
        br = .03 * math.sin(t * 2.6); q = g("day"); P = lambda x, i: act(t, {**x, **MED, "smile": .7, "hp": -.05 + br * (1 if i % 2 else -1), "brow": .2}); a, b, d, e_ = P(A, 0), P(B, 1), P(C, 2), P(D, 3); s(night=0., lamp=.02); c((-.35 + .22 * q, 1.95, 4.75), (0, 1.80, -.2), 1.60, 4.3)
    elif t < T["fix"]:                                                                     # night, the lamp burns low
        q = g("night"); z = ease((t - W(2, "lamp")) / (W(2, "low") + .2 - W(2, "lamp"))); s(lamp=mix(.62, .15, z) * fl, expo=mix(1., .74, z)); P = lambda x, o, gx: act(t, {**x, **MED, "smile": .3}, (W(2, "burns") + o, .3, dict(lid=.15, low=.2, gy=.55, gx=gx, hp=-.14, brow=.5, smile=-.2)))
        a, b, d, e_ = P(A, .1, .3), P(B, .3, -.3), P(C, 0, .45), P(D, .2, -.45); c((.05, 2.35, 4.2 - .18 * q), (0, 2.42, -.4), 1.60, 3.9)
    elif t < T["shh"]:                                                                     # fix that lamp!
        q = g("fix"); s(lamp=low + .10, expo=.84); b = act(t, {**B, **MED}, (W(3, "lamp") - .1, .2, dict(lid=.05, low=.1, gx=-.8, brow=.7, smile=-.3))); d = act(t, {**C, **MED})
        a = act(t, {**A, **MED, "yaw": .08}, (T["fix"] + .05, .2, dict(lid=.05, low=.15, gy=.5, gx=.25, hp=-.16, ang=.9, brow=-.1, smile=-.4, lh=(.80, .90, .52), le=(.52, .44, .24), pl=2)), (E[3] + .02, .3, dict(gy=0, ang=-.2, brow=.7, open=0, hp=0))); a["open"] = talk(t, L[3], W(3, "says") - .06); c((-.30, 1.62, 3.55 - .14 * q), (-.58, 1.62, .4), 1.62, 2.9)
    elif t < T["stupid"]:                                                                  # we are not supposed to talk!
        q = g("shh"); s(lamp=low + .10, expo=.84); a = act(t, {**A, "yaw": .25, "hy": .35, "gx": .5, "lid": .1, "brow": .7, "smile": -.3}); e_ = act(t, {**D, **MED})
        b = act(t, {**B, "yaw": -.42, "hy": -.12, "gx": -.35, "lid": .15, "ang": .7, "brow": .3, "smile": -.5, "rh": (-.52, .74, .56), "re": (-.62, .26, .30), "pr": 0}, (W(4, "not") - .05, .15, dict(rh=(-.66, .78, .50))), (W(4, "supposed"), .15, dict(rh=(-.46, .76, .56))), (W(4, "talk") - .05, .15, dict(rh=(-.64, .84, .50)))); b["open"] = talk(t, L[4], W(4, "says") - .06); c((.32, 1.65, 3.55 - .14 * q), (.56, 1.62, .4), 1.62, 2.9)
    elif t < T["fourth"]:                                                                  # you two are stupid
        q = g("stupid"); s(lamp=low + .14, expo=.84); o = max(talk(t, L[5], W(5, "stupid") + .5), talk(t, W(5, "why"), W(5, "says") - .06)); up = dict(rh=(-.56, .52, .60), re=(-.62, .22, .22), lh=(.56, .52, .60), le=(.62, .22, .22), pl=0, pr=0)
        d = act(t, {**C, "ang": 1.1, "brow": -.2, "smile": -.6, "lid": .1, "gy": -.35, "flush": .55, "lean": .12, "lh": (.30, .50, .78), "le": (.56, .22, .34), "pl": 2, "mw": .18}, (W(5, "two") - .05, .15, dict(gx=.5, hy=.25)), (W(5, "stupid") - .05, .15, dict(gx=.1, hy=.08)), (W(5, "why") - .08, .2, {**up, "brow": .3})); d["open"] = o
        a = act(t, {**A, "yaw": .12, "hy": .42, "gx": .2, "gy": .3, "lid": .05, "brow": .8, "smile": -.6}, (W(5, "stupid"), .2, dict(hp=.16, roll=-.05))); b = act(t, {**B, "yaw": -.3, "hy": -.5, "gy": .4, "lid": .05, "brow": .8, "smile": -.6}, (W(5, "stupid") + .08, .2, dict(hp=.16, roll=.05))); e_ = act(t, {**D, **MED}); c((-.10, 2.35, 3.95 - .16 * q), (-.22, 1.98, -.4), 1.56, 3.9)
    elif t < T["stare"]:                                                                   # the fourth one, so pleased
        q = g("fourth"); s(lamp=low + .24, expo=.84); d = act(t, {**C, "ang": .8, "smile": -.5, "lid": .2, "gx": .1}, (L[7] + .15, .2, dict(hy=.6, gx=.6, ang=0, brow=.8, lid=0)))
        e_ = act(t, {**D, **MED, "smile": .1, "yaw": -.06}, (W(6, "smiles") - .15, .4, dict(smile=1., mw=.16, brow=.4), ease), (L[7] - .12, .25, dict(lid=.35, low=.45, hp=-.12, rh=(-.02, .44, .46), re=(-.48, .22, .24), pr=0)), (W(7, "only") - .05, .2, dict(lh=(.54, .72, .50), le=(.60, .28, .24), pl=0)), (W(7, "talked") + .1, .3, dict(hy=.10, lid=.5))); e_["open"] = talk(t, L[7], E[7]) * .8; c((.62, 2.42, 2.35 - .10 * q), (.60, 2.24, -.9), 1.60, 2.95)
    elif t < T["easy"]:                                                                    # ... three faces turn. oh.
        q = g("stare"); s(lamp=.42 * fl); a = act(t, {**A, "pos": (-.98, .30, .45), "yaw": .45, "hy": .70, "gx": .22, "gy": .4, "hp": -.15, **WOW, "brow": .5, "smile": -.1}); b = act(t, {**B, "pos": (1.12, .30, .45), "yaw": -.25, "hy": -.60, "gx": -.22, "gy": .4, "hp": -.12, **WOW, "brow": .5, "smile": -.1}); d = act(t, {**C, "yaw": .5, "hy": .7, "gx": .5, "lid": .2, "ang": .6, "smile": -.4})
        e_ = act(t, {**D, "smile": .9, "lid": .35, "lh": (.54, .72, .50), "le": (.60, .28, .24), "pl": 0}, (T["stare"] + .38, .15, dict(**WOW, smile=-.2)), (T["stare"] + .72, .2, dict(**COVER, lh=SIT["lh"], le=SIT["le"], pl=0, gx=-.4))); c((-.42, 2.55, 4.35 - .12 * q), (.16, 1.98, -.6), 1.58, 4.9)
    elif t < T["lamp"]:                                                                    # ---- today: phones away, we said ----
        p.clear(); s(scn=1, night=0, lamp=0, phone=1, glow=.6)
        if t < T["hard"]:
            q = g("easy"); a = act(t, {**SOFA, **PH, "ty": 7, "pos": (.64, .62, -.42), "yaw": -.12, "hp": .20, "gy": -.45, "lid": .4, "smile": .3}, (W(8, "easy"), .2, dict(hp=0, gy=.05, gx=-.8, hy=-.35, lid=.0, brow=.9, smile=-.5)))
            w = .06 * math.sin(t * 16) * (t > W(8, "catch") - .1); b = act(t, {**SOFA, "ty": 2, "pos": (-.66, .62, -.42), "yaw": .45, "smile": .1}, (W(8, "easy") - .22, .2, dict(yaw=.8, lh=(.16, .62 + w, .84), le=(.52, .30, .36), pl=2, ang=.8, brow=.3, lid=.15, gx=.15, open=.55, mw=.16)), (W(8, "someone"), .3, dict(open=0, smile=.7, ang=.2))); c((.10 - .06 * q, 1.80, 4.55 - .15 * q), (0, 1.52, -.3), 1.60, 4.3)
        else:
            q = g("hard"); y = W(9, "yourself"); a = act(t, {**SOFA, **PH, "ty": 2, "pos": (-.40, .62, -.42), "yaw": .10, "hp": .22, "gy": -.5, "lid": .42, "smile": .7}, (y + .05, .15, dict(**WOW, hp=.02, gy=0, gx=.0, smile=-.3, mw=.10)), (y + .55, .3, dict(gx=.7, smile=-.7, flush=.3)))
            b = act(t, {**SOFA, "ty": 7, "pos": (.80, .62, -.34), "yaw": -.18, "hy": -.62, "smile": -.2, "brow": .3}, (W(9, "hard"), .3, dict(lh=(-.10, .22, .46), rh=(.10, .30, .48), le=(.46, .14, .28), re=(-.46, .14, .28), brow=.8, ang=-.2, lid=.35, smile=.6))); c((.05, 1.78, 3.75 - .15 * q), (.10, 1.56, -.3), 1.58, 3.5)
    else:                                                                                  # ---- your own lamp ----
        p.update(four=2); q = g("lamp"); lx, ly, lz = -.80, .76, .72; s(lampp=(lx, ly + .01 * math.sin(t * 2), lz)); H = dict(OLD, rh=(-.76, .84, .54), re=(-.56, .52, .06), pr=1, lh=(.10, .06, .58), hy=-.12, gx=-.2)
        if t < T["close"]: a = act(t, {**H, "hp": .20, "gy": -.5, "lid": .45, "smile": .3}, (W(10, "watch") - .1, .7, dict(smile=.8, brow=.3), ease)); s(lamp=mix(.22, .60, ease((t - W(10, "watch") + .1) / .9)) * (1 + .03 * math.sin(n * 2.1))); c((.10, 1.46, 3.85 - .18 * q), (0, 1.26, .2), 1.56, 3.3)
        else:
            e = g("close"); a = act(t, {**H, "hp": .06, "gy": -.1, "lid": .3, "smile": .8}, (T["close"] + .05, .4, dict(hp=0, gy=0, brow=.3), ease), (W(11, "quietly") - .1, .35, dict(lh=(.07, .58, .84), le=(.34, .16, .62), pl=2, brow=.6, hy=0, gx=0)), (E[11] + 1.1, .5, dict(lh=H["lh"], le=H["le"], pl=0, brow=.2, lid=.55), ease)); a["lid"] = max(a["lid"], blink(t, L[11] + .2)); a["pl"] = 2 if W(11, "quietly") - .1 < t < E[11] + 1.35 else 0
            s(lamp=.60 * (1 + .03 * math.sin(n * 2.1))); cam, tg, fv = END_CAM; k = 1 - ease(e / 2.2); c((cam[0], cam[1], cam[2] - .4 * k), tg, fv, 4.7)
    J = [jitter(x, n + 50 * i) if x else None for i, x in enumerate((a, b, d, e_))]
    return crew(sc, *J, **p)


def cover():
    a = act(9, {**A, "yaw": .30, "hy": .3, "gx": .5, "lid": .05, "brow": .8, "ang": .6, "open": .8, "smile": -.4, "mw": .17, "lh": (.20, .56, .80), "le": (.52, .26, .40), "pl": 2}); b = act(9, {**B, "yaw": -.30, "hy": -.3, "gx": -.5, "lid": .05, "brow": .3, "ang": .9, "open": .8, "smile": -.5, "mw": .16, "rh": (-.20, .56, .80), "re": (-.52, .26, .40), "pr": 2})
    d = act(9, {**C, "ang": 1.2, "brow": -.2, "lid": .05, "gy": -.4, "open": 1., "smile": -.6, "flush": .8, "mw": .2, "lh": (.58, .60, .50), "le": (.62, .26, .2), "rh": (-.58, .60, .50), "re": (-.62, .26, .2)}); e_ = act(9, {**D, **MED, "smile": 1., "mw": .17, "brow": .5})
    return crew(dict(time=9., scn=3, night=.6, lamp=.55, lampp=(0., 1.9, 1.2), apr=.012, cam=(.0, 1.95, 4.75), tgt=(.0, 2.02, -.3), fov=1.52, foc=4.7), a, b, d, e_, four=1)


def ambience(sr):
    """morning birds, night crickets, a lamp that sputters, a small wooden 'tok' for each slip, a quiet room, a warm last chime."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(71); out = np.zeros(N)
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.2): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: x = np.arange(m) / sr; out[i:i + m] += g * fn(x)
    bell = lambda f, d: (lambda x: (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * d) * np.minimum(x / .004, 1))
    hit(W(0, "silence") + .2, 2.2, bell(392, 1.6), .06)
    q = T["day"]
    while q < T["night"] - .2:
        f = 2600 + 500 * rg.random()
        for j in range(3): hit(q + j * .11, .08, lambda x, f=f: np.sin(2 * np.pi * (f * x + 5200 * x * x)) * np.sin(np.pi * np.minimum(x / .08, 1)), .018)
        q += .7 + .4 * rg.random()
    cr = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 27 * t) > .1) * (np.mod(t, 1.15) < .42); st = T["stare"]; out += cr * (env(T["night"], T["fourth"]) + 2.2 * env(st + .1, T["easy"], .08) + env(T["lamp"], DUR + 1)) * .007
    for i in range(16): hit(W(2, "lamp") + .1 + rg.random() * 1.5, .03, lambda x: rg.standard_normal(len(x)) * np.exp(-x * 160), .07)
    for q, f in ((L[3] - .12, 520), (L[4] - .12, 590), (L[5] - .12, 460), (L[7] - .12, 700)): hit(q, .12, lambda x, f=f: np.sin(2 * np.pi * f * x) * np.exp(-x * 42), .13)
    hit(st + .38, .16, lambda x: np.sin(2 * np.pi * (320 * x + 900 * x * x)) * np.exp(-x * 18), .12); hit(st + .74, .10, lambda x: np.sin(2 * np.pi * 180 * x) * np.exp(-x * 45), .16)
    out += noise(60, 320) * env(T["easy"], T["lamp"]) * .030
    for q in (T["hard"] + .15, T["hard"] + .45, T["hard"] + .72): hit(q, .03, lambda x: np.sin(2 * np.pi * 1500 * x) * np.exp(-x * 170), .06)
    hit(W(9, "yourself") + .05, .16, lambda x: np.sin(2 * np.pi * (320 * x + 900 * x * x)) * np.exp(-x * 18), .11)
    for i, f in enumerate((523, 784, 1046)): hit(W(10, "watch") + i * .16, 1.8, bell(f, 2.4), .028)
    for i, f in enumerate((1046, 1318, 1568, 2093)): hit(E[11] + .5 + i * .1, 1.5, bell(f, 3.2), .022)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1)
