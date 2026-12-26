"""Clay film "Except him" (Reciting Sutras, 101 Zen Stories, 24). A farmer (8, straw hat), the priest (0), the rude neighbor (3), villagers (9, 11); today: a loving person (7) and that one from work (2)."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, crew, ease, jitter, mix, pop
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and w["w"].lower().strip('".,?!:') == key][n]
def talk(t, a, b, o=0): return .22 + .66 * abs(math.sin(t * 11.3 + o + 1.7 * math.sin(t * 5.1 + o))) if a - .02 <= t <= b else 0.
T = dict(pray=L[1] - .2, bless=W(1, "this") - .12, ask=L[2] - .25, all=L[3] - .18, fine=L[4] - .25, but=L[5] - .15, him=L[6] - .2, look=E[6] + .15, today=L[7] - .3, exc=L[8] - .2, like=L[9] - .3, wish=L[10] - .2, close=L[11] - .3)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
TITLE = dict(rows=[("EXCEPT", (244, 232, 206)), ("HIM", (238, 92, 62))], t0=0.0, t1=T["pray"] - .1, y=205)
END_CAM = ((.0, 1.72, 5.05), (.0, 1.72, -.2), 1.48); MID = (0., 1.62, -.2)
def project(cam, tgt, fov, p):
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, MID); ENSO = (round(_x), round(_y), 430)

PALMS = dict(lh=(.035, .42, .52), rh=(-.035, .42, .52), le=(.50, .10, .26), re=(-.50, .10, .26), pl=0, pr=0)
LAP = dict(lh=(.12, .02, .50), rh=(-.12, .02, .50), le=(.50, .16, .16), re=(-.50, .16, .16))
DOWN_ = dict(lh=(.42, -.06, .22), rh=(-.42, -.06, .22), le=(.50, .20, .0), re=(-.50, .20, .0))
FA = dict(DOWN_, ty=8, pos=(-.72, .66, .0), yaw=.35, lid=.25, low=.25, smile=.1, mw=.14, brow=.3, ang=-.3); PR = dict(LAP, ty=0, pos=(.80, .30, .05), yaw=-.35, lid=.45, low=.4, smile=.35, mw=.13, brow=.2)
NE = dict(DOWN_, ty=3, pos=(0, .66, .6), lid=.25, low=.1, ang=1.1, brow=-.2, smile=-.8, mw=.17)
ARMSX = dict(lh=(-.06, .22, .50), le=(.48, .16, .30), rh=(.10, .30, .50), re=(-.48, .16, .30), pl=1, pr=1)
WOW = dict(lid=-.05, low=0, brow=1., ang=-.3)
KNEE = dict(lh=(.36, .10, .62), rh=(-.36, .10, .62), le=(.54, .14, .20), re=(-.54, .14, .20), pl=0, pr=0)
PA = dict(ty=7, pos=(0, .62, -.42), lid=.25, low=.3, mw=.15, smile=.6, brow=.3); CO = dict(ty=2, pos=(.80, .62, -.42), yaw=-.10, lid=.35, low=.2, mw=.14, smile=-.7, ang=.7)
WIDE = dict(lh=(.74, .74, .42), le=(.66, .30, .12), rh=(-.74, .74, .42), re=(-.66, .30, .12))
def fly(t, at, a, b, dur=.55, size=.34, arc=.5):                                           # a heart from a to b
    if t < at: return (0, 0, 0, 0)
    k = ease((t - at) / dur); p = mix(a, b, k); return (p[0], p[1] + arc * math.sin(math.pi * k) + .03 * math.sin(t * 3 + a[0]), p[2] + .15 * math.sin(math.pi * k), size * pop((t - at) / .3))
def burst(h, z):                                                                           # swells and is gone
    return h if z < 0 else (h[0], h[1], h[2], h[3] * (1 + 1.6 * z / .16) if z < .16 else 0.)


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=0, apr=.022); a = b = d = e_ = None; p = {}; s = sc.update; g = lambda k: t - T[k]
    def c(cam, tgt, fov=1.6, foc=None): s(cam=cam, tgt=tgt, fov=fov, foc=foc or math.dist(cam, tgt) - .4)
    if t < T["pray"]:                                                                      # please pray for her
        a = act(t, {**FA, **PALMS, "smile": -.5, "ang": -.8, "gx": .3}, (W(0, "wife") - .1, .5, dict(hp=.22, gy=-.5, lid=.45, lean=.10), ease)); b = act(t, {**PR, "gx": -.3, "gy": .15}, (W(0, "died"), .5, dict(hp=.14, lid=.7, smile=.1, ang=-.4), ease)); b["lid"] = max(b["lid"], blink(t, 1.3)); k = t / T["pray"]; c((.0, 1.80, 5.35 - .35 * k), (.0, 1.80, 0), 1.52)
    elif t < T["bless"]:                                                                   # he prays
        q = g("pray"); a = act(t, {**FA, "pos": (0, -9, 0)}); b = act(t, {**PR, **PALMS, "pos": (0, .30, .05), "yaw": 0, "lid": .98, "smile": .4, "hp": .10}); b["hp"] += .03 * math.sin(t * 4); c((.0, 1.58, 3.35 - .12 * q), (0, 1.42, .1), 1.60)
    elif t < T["ask"]:                                                                     # for every living being
        q = g("bless"); s(scn=8); a = act(t, {**PR, **PALMS, "pos": (0, .54, -1.0), "yaw": 0, "lid": .95, "smile": .6}, (W(1, "every") - .15, .35, dict(**WIDE, lid=.4, smile=.9))); o = (0, 1.35, -.45); v = W(1, "every") - .1
        X = [((-1.22, .66, .35), .5, 9), ((1.22, .66, .35), -.5, 11), ((-.0, .66, .95), 0, 8)]; w = lambda i: v + .12 * i + .5
        b = act(t, {**DOWN_, "ty": 9, "pos": X[0][0], "yaw": .45, "lid": .25, "smile": .2, "gy": .3}, (w(0), .25, dict(smile=1., brow=.6, gy=.5))); d = act(t, {**DOWN_, "ty": 11, "pos": X[1][0], "yaw": -.45, "lid": .25, "smile": .2, "gy": .3}, (w(1), .25, dict(smile=1., brow=.6, gy=.5)))
        p.update(hearts=[fly(t, v, o, (-1.05, 3.12, .35)), fly(t, v + .12, o, (1.05, 3.12, .35)), fly(t, v + .24, o, (-.50, 3.42, .35), .5, .28), fly(t, v + .36, o, (.50, 3.42, .35), .5, .28), fly(t, v + .48, o, (0, 3.14, .35), .5, .34)]); c((.0, 1.85, 5.9 - .2 * q), (0, 1.90, -.3), 1.50, 5.6)
    elif t < T["all"]:                                                                     # every ... living being?
        q = g("ask"); a = act(t, {**FA, "pos": (0, .66, .1), "yaw": .20, "gx": .3}, (W(2, "living") - .1, .25, dict(brow=.8, ang=.2, lid=.42, hr=.10, smile=-.2)), (W(2, "asks"), .3, dict(rh=(-.10, .50, .56), re=(-.54, .20, .32), lh=(.10, .36, .54), le=(.52, .14, .30)))); a["open"] = talk(t, L[2], W(2, "asks") - .06); b = act(t, {**PR, "pos": (0, -9, 0)}); c((.0, 1.78, 3.35 - .12 * q), (0, 1.80, .1), 1.60)
    elif t < T["fine"]:                                                                    # everyone
        q = g("all"); a = act(t, {**FA, "pos": (0, -9, 0)}); b = act(t, {**PR, "pos": (0, .30, .05), "yaw": -.12, "gx": -.15, "smile": .5}, (L[3] - .08, .3, dict(**WIDE, smile=.9, brow=.6)), (W(3, "says"), .4, dict(hp=.10, lid=.7))); b["open"] = talk(t, L[3], W(3, "says") - .06); v = L[3] + .05; o = (0, .9, .6)
        p.update(hearts=[fly(t, v, o, (-.62, 1.75, .25), .4, .26, .2), fly(t, v + .1, o, (.62, 1.75, .25), .4, .26, .2), fly(t, v + .2, o, (0, 2.22, -.1), .4, .30, .1)]); c((.0, 1.58, 3.45 - .12 * q), (0, 1.48, .1), 1.60)
    elif t < T["him"]:                                                                     # beautiful. but.
        lean = t >= T["but"]; q = g("fine"); a = act(t, {**FA, "gx": .3, "yaw": .45, "smile": .5}, (L[4] - .08, .3, dict(lh=(-.02, .42, .46), le=(.46, .18, .30), smile=.95, lid=.6, brow=.6)), (T["but"] + .02, .35, dict(pos=(-.42, .66, .12), lean=.16, yaw=.62, lid=.3, low=.4, smile=.3, rh=(-.46, .84, .46), re=(-.66, .36, .20), hr=.10, gx=.45)), (W(5, "one") - .05, .2, dict(brow=.8)))
        a["open"] = talk(t, L[4], E[4]) + .7 * talk(t, L[5], E[5]); b = act(t, {**PR, "gx": -.3, "gy": .2, "smile": .6}, (W(4, "beautiful"), .3, dict(hp=.10, lid=.6)), (T["but"] + .1, .3, dict(hp=0, hy=.12, hr=.10, lid=.35, brow=.6, smile=.3, gx=-.5)))
        c((.0, 1.78, 4.95 - .10 * q), (.05, 1.78, 0), 1.52) if not lean else c((.10, 1.78, 3.95 - .10 * g("but")), (.15, 1.72, .05), 1.52)
    elif t < T["look"]:                                                                    # him
        q = g("him"); s(scn=8); r = W(6, "rude"); w = math.sin(n * 2.4); a = act(t, {**NE, **ARMSX}, (L[6] + .1, .25, dict(gx=.3)), (W(6, "he") - .05, .25, dict(gx=0, lh=(.56, .92, .46), le=(.68, .44, .18), rh=(-.42, -.02, .24), re=(-.56, .22, .0), open=.6, brow=-.35, lid=.12, flush=.7, lean=.08)))
        if t > W(6, "he"): a["lh"] = (.56, .92 + .07 * w, .46); a["open"] = .45 + .25 * w
        h_ = (0, 2.86, .5, .40 * pop((q + .1) / .3)); p.update(hearts=[burst(h_, t - r - .05)]); c((.0, 1.70, 4.05 - .14 * q), (0, 1.90, .4), 1.55, 3.4)
    elif t < T["today"]:                                                                   # the priest has no words
        q = g("look"); a = act(t, {**FA, "pos": (-.60, .66, .10), "yaw": .55, "smile": .95, "low": .5, "brow": .6, "gx": .4, **PALMS}, (T["look"] + .5, .25, dict(lean=.12)), (T["look"] + .8, .25, dict(lean=0))); b = act(t, {**PR, "yaw": -.12, "gx": -.5, "lid": .3, "brow": .5, "smile": 0}, (T["look"] + .45, .25, dict(gx=0, lid=.35, smile=-.25, brow=.2, hy=.08))); b["lid"] = max(b["lid"], blink(t, T["look"] + .85, T["look"] + 1.15)); c((.05, 1.78, 4.55 - .10 * q), (.08, 1.76, 0), 1.52)
    else:                                                                                  # ---- today ----
        s(scn=9)
        SPOT = [(-.92, 2.35, -.1), (.95, 2.45, -.1), (0, 3.10, -.5)]; vv = W(7, "love") - .1; o = (0, 1.3, .2)
        if t < T["exc"]:                                                                   # love and light to everyone!
            q = g("today"); a = act(t, PA, (vv, .3, dict(**WIDE, lid=.95, smile=1., hp=-.14, brow=.6))); a["open"] = talk(t, W(7, "love"), E[7]); p.update(hearts=[fly(t, vv + .15 + .2 * i, o, SPOT[i], .45, .40, .2) for i in range(3)]); c((.0, 1.75, 5.15 - .2 * q), (0, 1.95, -.2), 1.50, 5.0)
        elif t < T["like"]:                                                                # pop. pop. pop.
            q = g("exc"); at = [W(8, "him"), W(8, "her"), W(8, "work")]; a = act(t, {**PA, **WIDE, "smile": .8, "lid": .3}, (W(8, "except") - .05, .15, dict(gx=-.6, gy=.45, hy=-.25, lid=.35, ang=.8, smile=-.3, lh=KNEE["lh"], le=KNEE["le"], rh=(-.66, .92, .44), re=(-.68, .42, .16))), (W(8, "except", 1) - .05, .15, dict(gx=.6, hy=.25, rh=KNEE["rh"], re=KNEE["re"], lh=(.66, .98, .44), le=(.68, .46, .16))), (W(8, "that") - .05, .2, dict(gx=0, hy=0, gy=.6, hp=-.12, ang=1.1, brow=-.1, smile=-.7)), (at[2] + .15, .3, dict(lh=(-.06, .22, .50), le=(.48, .16, .30), rh=(.10, .30, .50), re=(-.48, .16, .30), gy=0, hp=0, pl=1, pr=1, lid=.4)))
            p.update(hearts=[burst((SPOT[i][0], SPOT[i][1] + .03 * math.sin(t * 3 + i), SPOT[i][2], .40), t - at[i] - .05) for i in range(3)]); c((.0, 1.75, 5.0 - .1 * q), (0, 1.95, -.2), 1.50, 4.8)
        elif t < T["wish"]:                                                                # you don't have to like them
            q = g("like"); a = act(t, {**PA, "pos": (-.80, .62, -.42), **ARMSX, "yaw": .05, "smile": -.5, "ang": .6, "gx": -.4, "hy": -.3}, (W(9, "like"), .3, dict(gx=.6, hy=.1, ang=.2, smile=-.3))); b = act(t, {**CO, **ARMSX, "gx": .5, "hy": .3}, (W(9, "like") + .1, .25, dict(gx=-.5, hy=-.1))); c((.0, 1.75, 5.1 - .12 * q), (0, 1.72, -.2), 1.50, 4.9)
        else:                                                                              # one good day
            v = W(10, "wish") - .1; f = fly(t, v, (-.62, 1.15, .25), (.80, 2.92, -.35), 1.15, .36, .55); lv = v + 1.1
            a = act(t, {**PA, "pos": (-.80, .62, -.42), **ARMSX, "yaw": .05, "smile": -.3, "ang": .2, "gx": .5, "hy": .1}, (T["wish"] + .1, .35, dict(KNEE, lid=.95, ang=-.4, smile=0, hp=.08, gx=0)), (v - .05, .35, dict(lh=(.42, .50, .72), le=(.60, .20, .30), lid=.3, hp=0, smile=.6, brow=.6, gx=.4, gy=.3, hy=.25)))
            b = act(t, {**CO, **ARMSX, "gx": .5, "hy": .3}, (lv - .25, .25, dict(gx=0, gy=.6, hy=0, hp=-.10, ang=-.2, brow=.8, lid=.05, smile=-.1)), (lv + .45, .4, dict(KNEE, smile=.6, gy=.1, hp=0, lid=.25)))
            if t < T["close"]: p.update(hearts=[f]); q = g("wish"); c((.0, 1.75, 5.05 - .1 * q), (0, 1.80, -.2), 1.50, 4.9)
            else:
                q = g("close"); a = act(t, a, (T["close"] + .1, .35, dict(KNEE, gx=0, gy=0, hy=0, smile=.8)), (W(11, "exception") - .1, .35, dict(hr=.12, brow=.7)), (W(11, "no") - .08, .3, dict(hr=0, lh=(-.02, .74, .60), le=(.50, .32, .36), smile=.5, brow=.9)), (E[11] + 1.0, .5, dict(KNEE, brow=.4, smile=.9), ease)); b = act(t, b, (T["close"] + .2, .35, dict(gx=0, gy=0, hy=0, ang=-.2)), (W(11, "no"), .3, dict(gx=-.6, hy=-.2)), (E[11] + 1.0, .4, dict(gx=0, hy=0, smile=.8)))
                a["lid"] = max(a["lid"], blink(t, L[11] + .3, E[11] + .8)); b["lid"] = max(b["lid"], blink(t, L[11] + .7, E[11] + 1.4)); p.update(hearts=[f]); cam, tg, fv = END_CAM; k = 1 - ease(q / 2.2); c((cam[0], cam[1], cam[2] - .20 * k), tg, fv, 4.8)
    J = [jitter(x, n + 50 * i) if x else None for i, x in enumerate((a, b, d, e_))]
    return crew(sc, *J, **p)


def cover():
    a = act(9, {**NE, "pos": (.56, .66, .35), "yaw": -.15, **ARMSX, "gx": -.4, "flush": .4}); b = act(9, {**FA, "pos": (-.66, .66, .2), "yaw": .30, "gx": .5, "lid": .3, "low": .45, "smile": .5, "brow": .5, "lh": (.02, .40, .54), "le": (.50, .16, .30), "rh": (-.50, .84, .44), "re": (-.68, .36, .18), "hr": .08})
    return crew(dict(time=9., scn=8, apr=.012, cam=(.0, 1.80, 4.75), tgt=(.0, 2.08, .1), fov=1.52, foc=4.4), a, b, hearts=[(-.66, 2.98, .3, .36)])


def ambience(sr):
    """a temple bell, birds, bright little notes for each heart, pops when they burst, an awkward cricket, a quiet street, one last heart."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(24); out = np.zeros(N)
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.2): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: x = np.arange(m) / sr; out[i:i + m] += g * fn(x)
    bell = lambda f, d: (lambda x: (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * d) * np.minimum(x / .004, 1))
    hit(.05, 3.0, bell(262, 1.1), .06); hit(W(1, "prays") - .05, 2.6, bell(392, 1.4), .06)
    for a0, b0 in ((T["bless"], T["ask"]), (T["him"], T["look"])):
        q = a0 + .1
        while q < b0 - .3:
            f = 2600 + 500 * rg.random()
            for j in range(3): hit(q + j * .11, .08, lambda x, f=f: np.sin(2 * np.pi * (f * x + 5200 * x * x)) * np.sin(np.pi * np.minimum(x / .08, 1)), .013)
            q += .8 + .5 * rg.random()
    ding = [(W(1, "every") - .1 + .12 * i, f) for i, f in enumerate((784, 988, 1175, 1318, 1568))] + [(L[3] + .05 + .1 * i, f) for i, f in enumerate((988, 1175, 1568))] + [(W(7, "love") + .05 + .2 * i, f) for i, f in enumerate((784, 988, 1318))]
    for q, f in ding: hit(q, 1.0, bell(f, 4.5), .040)
    burstn = lambda x: np.sin(2 * np.pi * (880 * x - 2400 * x * x)) * np.exp(-x * 34) + .4 * rg.standard_normal(len(x)) * np.exp(-x * 90)
    for q in (W(6, "rude"), W(8, "him"), W(8, "her"), W(8, "work")): hit(q + .14, .14, burstn, .15)
    cr = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 27 * t) > .1) * (np.mod(t - T["look"], .75) < .32); out += cr * env(T["look"] + .3, T["today"], .06) * .018
    out += noise(80, 420) * env(T["today"], DUR + 1) * .022; v = W(10, "wish") - .1
    for i, f in enumerate((523, 659, 784, 1046, 1318)): hit(v + i * .22, 1.4, bell(f, 3.0), .034)
    for i, f in enumerate((1046, 1318, 1568, 2093)): hit(E[11] + .5 + i * .1, 1.5, bell(f, 3.2), .022)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1)
