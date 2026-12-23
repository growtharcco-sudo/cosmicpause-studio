"""Clay film "Two tigers" (A Parable, 101 Zen Stories). Puppet a: the traveller / the person at the desk; tigers, mice, vine and berry are props."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import PUP, act, blink, ease, jitter, mix, pop, props, uniforms, world
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and w["w"].lower().strip('".,?!') == key][n]
T = dict(edge=L[1] - .15, swing=W(1, "swings") - .10, above=L[2] - .2, below=L[3] - .2, mice=L[4] - .15, gulp=E[4] + .12, up=L[5] - .15, down=W(5, "he", 1) - .10, see=L[6] - .2, berry=W(6, "sees") + .10, pick=L[7] - .2, eat=W(7, "he", 1) - .10, sweet=L[8] - .15, puzzled=E[8] - .05,
         today=L[9] - .2, yest=W(9, "what") - .12, tom=W(9, "what", 1) - .12, clock=L[10] - .15, minute=L[11] - .2, still=W(11, "has") - .10, close=L[12] - .3)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
TITLE = dict(rows=[("TWO", (250, 150, 30)), ("TIGERS", (240, 228, 204))], t0=0.0, t1=T["edge"] - .1, y=205)
END_CAM = ((.0, 2.05, 6.3), (.0, 2.12, 0), 1.68); CLOCK = (0., 3.12, -1.40)
def project(cam, tgt, fov, p):
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, CLOCK); ENSO = (round(_x), round(_y), round(_s * .575 * 1.36))

FREE = (-.55, 1.6, .75)                                                                    # where the vine hangs before he grabs it
HANG = dict(ty=8, lean=0, roll=0, yaw=0, pos=(.05, .80, .72), rh=(-.52, 1.22, .34), re=(-.66, .80, .10), lh=(-.46, .80, .44), le=(.15, .52, .50), pl=1, pr=1, lid=.05, low=.05, brow=.6, ang=-.5, smile=-.5, mw=.13)
ONE = dict(lh=(.44, .10, .26), le=(.52, .22, .08), pl=0)                                   # one hand on the vine
TA = dict(pos=(.15, 4.62, .42), pitch=-.50, stride=-1, gy=-.45); TB = dict(pos=(.15, -.42, 1.7), pitch=.55, gy=.35)
MAN = dict(ty=8, lid=0, low=0, brow=.8, ang=-.4, mw=.16)
DESK = dict(ty=2, pos=(0, .62, -.30), lh=(.34, .43, .62), rh=(-.34, .43, .62), le=(.50, .22, .2), re=(-.50, .22, .2), smile=-.35, lid=.2, low=.2, brow=.2, ang=-.4, mw=.14)
PLATE = (.40, 1.22, .92); OA = dict(pos=(-1.25, 2.42, -.35), hy=-.25, gx=.4); OB = dict(pos=(1.28, 2.24, -.35), hy=.30, gx=-.4)


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=6, apr=.022); a = None; p = dict(grip=FREE, plant=1 if t >= T["see"] else 0); s = sc.update; g = lambda k: t - T[k]
    def c(cam, tgt, fov=1.6, foc=None): s(cam=cam, tgt=tgt, fov=fov, foc=foc or math.dist(cam, tgt) - .5)
    def hang(sw=0., **k):                                                                  # hangs and dangles; the vine follows the hand
        w = sw * math.sin(t * 3.1); d = dict(PUP); d.update(HANG, tw=1.57 + .9 * math.sin(t * 5.3)); d.update(k); x, y, z = d["pos"]; d["pos"] = (x + .35 * w, y + .04 * abs(w), z); d["roll"] = d.get("roll", 0) + .16 * w; return d
    def grip(d): p["grip"] = world(d, d["rh"])
    look = .10 * math.sin(t * 9); roar = lambda t0, d=.7: max(0., math.sin(math.pi * min(1, max(0, (t - t0) / d)))) ** .6
    if t < T["edge"]:                                                                      # he runs, the tiger is right behind
        e = (t + .3) / (T["edge"] + .3); ph = 1.2 + t * 17; w = math.sin(ph); z = mix(-5.0, -3.9, e)
        a = act(t, {**MAN, "pos": (-.42, 4.68 + .13 * abs(math.cos(ph)), z), "tw": ph, "lean": .16, "roll": .07 * w, "yaw": -.05, "open": .75 + .2 * math.sin(t * 13), "smile": -.3, "lh": (.60, .95 + .22 * w, .30), "rh": (-.60, .95 - .22 * w, .30), "le": (.62, .50, .12), "re": (-.62, .50, .12)}, (W(0, "from") - .1, .15, dict(hy=-.75, gx=-.5)), (W(0, "tiger") + .15, .15, dict(hy=.05, gx=0, brow=1.)))
        p["ta"] = dict(pos=(.72, 5.85 + .12 * math.sin(t * 13), z - 1.35 + .30 * e), stride=1 + t * 14, mouth=.45 + .5 * roar(W(0, "tiger") - .15, .9), gx=-.5, gy=-.35, hy=-.18, pitch=.05); c((.05, 5.15, -.15), (.05, 5.98, -4), 1.42, 3.9)
    elif t < T["swing"]:                                                                   # brakes at the edge, arms like a windmill, then the vine
        k = pop(g("edge") / .35); gr = W(1, "grabs") - .15; w = t * 15 * (t < gr); a = act(t, {**MAN, "pos": (.10, 4.66, mix(-1.5, .02, k)), "lean": .10 + .14 * math.sin(t * 9) * (t < gr), "tw": 1.57 * (1 - k), "open": .5, "gy": -.5, "hp": .2, "lh": (.62 + .1 * math.cos(w), .75 + .45 * math.sin(w), .30), "rh": (-.62 - .1 * math.cos(w), .75 - .45 * math.sin(w), .30), "le": (.60, .46, .12), "re": (-.60, .46, .12)}, (gr, .3, dict(rh=(-.62, -.10, .56), re=(-.60, .24, .30), lh=(.30, .20, .50), lean=.34, hy=-.35, gx=-.4, gy=-.6, pr=1, open=.2)))
        p["ta"] = dict(pos=(.95, mix(5.9, 5.75, k), mix(-4.6, -2.0, min(1, g("edge") / 2.0))), stride=1 + t * 12, mouth=.5 + .3 * math.sin(t * 6), hy=-.2, gx=-.3, gy=-.2); e = g("edge"); c((-.25, 5.05, 4.6 - .2 * e), (.05, 4.95, -.3), 1.62, 4.4)
    elif t < T["above"]:                                                                   # down he goes
        q = g("swing"); k = pop(q / .5); w = math.exp(-q * 1.3) * math.cos(q * 6.2); a = act(t, hang(0, pos=(.05 + .55 * w, mix(2.3, .80, k), .85), roll=.24 * w, open=.9, brow=.9, lid=0, low=0, tw=1.57 + 1.2 * math.sin(t * 9)), (W(1, "edge"), .3, dict(open=.2)))
        grip(a); p["ta"] = {**TA, "mouth": .5}; c((.1, 2.9, 7.2 - .3 * q), (.05, 2.55, 0), 1.72, 6.6)
    elif t < T["below"]:                                                                   # above him
        a = act(t, hang(.2, hp=-.25)); grip(a); q = g("above"); p["ta"] = {**TA, "pos": (.15, 4.62 - .10 * ease(q / 1.2), .42 + .06 * ease(q / 1.2)), "mouth": .15 + .75 * roar(W(2, "tiger") - .1, .75), "hy": .16 * math.sin(t * 3), "lid": .15}; c((.45, 2.85, 3.5 - .2 * q), (.12, 4.42, .2), 1.62, 3.0)
    elif t < T["mice"]:                                                                    # below him, with a napkin on
        a = act(t, hang(.5, gy=-.6, hp=.18, pos=(.05, 1.02, .72))); grip(a); q = g("below"); p["tb"] = {**TB, "pos": (.15, -.42 + .10 * abs(math.sin(t * 5)), 1.7), "mouth": .12 + .8 * roar(W(3, "tiger") - .1, .7), "hy": .15 * math.sin(t * 4)}; c((.45, -.35, 5.9 - .25 * q), (.12, .42, 1), 1.62, 4.0)
    elif t < T["gulp"]:                                                                    # two mice
        a = act(t, hang(.05, gy=.6, hp=-.3)); grip(a); q = g("mice"); p.update(ta=TA, mice=1, chew=ease((t - W(4, "eating")) / 1.1) * .85); c((-.42, 3.42, 2.75 - .22 * q), (-.53, 3.22, .35), 1.72, 2.1)
    elif t < T["up"]:                                                                      # gulp
        q = g("gulp"); a = act(t, hang(.1, gy=.65, gx=-.25, hp=-.22, lid=-.05, low=-.02, brow=.9, mw=.09, smile=0, open=.15), (T["gulp"] + .30, .15, dict(gy=0, gx=0, hp=.05, smile=-.8, mw=.17, open=0))); grip(a); c((.12, 2.02, 2.85), (.0, 1.92, .7), 1.62, 1.75)
    elif t < T["down"]:                                                                    # can't go up
        a = act(t, hang(.15, brow=.8, lid=0, open=.1), (T["up"] + .05, .25, dict(gy=.7, hp=-.35, hy=.1)), (W(5, "up") + .05, .2, dict(smile=-.9))); grip(a); p.update(ta={**TA, "mouth": .25, "hy": .25 * math.sin(t * 5)}, mice=1, chew=.85); c((.35, 1.75, 4.6), (.0, 3.0, .3), 1.50, 3.9)
    elif t < T["see"]:                                                                     # can't go down: the whole trap
        a = act(t, hang(.35, gy=-.6, hp=.2, brow=.8, smile=-.9)); grip(a); q = g("down"); p.update(ta={**TA, "mouth": .3 + .3 * math.sin(t * 7), "hy": .2 * math.sin(t * 3)}, tb={**TB, "mouth": .3 + .3 * math.sin(t * 6 + 1), "hy": .2 * math.sin(t * 3 + 2)}, mice=1, chew=.88); c((.1, 2.1, 8.9 - .25 * q), (.1, 1.78, 0), 1.86, 8.2)
    elif t < T["berry"]:                                                                   # and right there...
        a = act(t, hang(.1, brow=.4, smile=-.6, gy=-.2), (W(6, "right") + .05, .35, dict(hy=.62, gx=.45, gy=0, lid=-.05, low=0, brow=.9, smile=0, open=.3, mw=.08))); grip(a); c((.42, 2.05, 3.35 - .15 * g("see")), (.42, 1.92, .5), 1.55, 2.5)
    elif t < T["pick"]:                                                                    # a strawberry
        a = hang(.05, hy=.6, gx=.5, smile=.6, open=0); grip(a); q = g("berry"); p["plant"] = 1 + .05 * math.sin(t * 7); c((1.02 + .10 * q, 1.86, 2.15 - .28 * ease(q / 1.2)), (1.06, 1.84, .4), 1.62, 1.55)
    elif t < T["eat"]:                                                                     # one hand on the vine, one for the berry
        k0 = W(7, "picks"); a = act(t, hang(.10, hy=.55, gx=.45, smile=.5, lid=.05, brow=.7, **ONE), (T["pick"] + .05, .25, dict(lh=(.94, .70, .02), le=(.76, .34, .16), lean=.02)), (k0 + .20, .25, dict(lh=(.66, .64, .46), le=(.70, .22, .24), hy=.35, smile=.9, brow=.9))); grip(a); a["pl"] = 1 if t > k0 - .05 else 0
        got = t > k0 + .17; h_ = world(a, a["lh"]); p.update(plant=0 if got else 1, bs=1 if got else 0, berry=(h_[0], h_[1] + .25, h_[2] + .10)); c((.42, 1.95, 3.7), (.40, 1.72, .5), 1.55, 2.9)
    elif t < T["sweet"]:                                                                   # chomp
        k0 = W(7, "eats"); a = act(t, hang(.05, **{**ONE, "lh": (.52, .62, .56), "le": (.66, .20, .26)}, smile=.6, brow=.7), (T["eat"], .22, dict(lh=(.10, .56, .62), le=(.56, .20, .34), open=.95, mw=.15, gy=-.3)), (k0 + .10, .10, dict(open=0, cheek=1.2, smile=.2, mw=.12)), (k0 + .45, .3, dict(lh=ONE["lh"], le=ONE["le"], gy=0, lid=.3))); grip(a); a["pl"] = 1 if t < k0 + .5 else 0
        if t > k0 + .25: a["mw"] = .11 + .03 * math.sin(n * 2.1); a["cheek"] = 1. + .3 * math.sin(n * 2.1)
        h_ = world(a, a["lh"]); p.update(plant=0, bs=1 if t < k0 + .10 else 0, berry=(h_[0] - .02, h_[1] + .25, h_[2] + .08)); c((.18, 1.98, 2.75 - .12 * g("eat")), (.05, 1.88, .7), 1.62, 1.65)
    elif t < T["puzzled"]:                                                                 # oh, how sweet it is
        a = act(t, hang(.06, **ONE, lid=.95, low=.7, brow=.7, ang=-.6, smile=1., mw=.20, cheek=.5, hp=-.08), (T["sweet"] + .1, .9, dict(hr=.09, hp=-.16), ease), (W(8, "sweet"), .9, dict(hr=-.09), ease)); grip(a); p["plant"] = 0; q = g("sweet"); c((.08, 1.95, 2.95 - .12 * q), (.03, 1.95, .7), 1.62, 1.95)
    elif t < T["today"]:                                                                   # the tigers have no idea what is going on
        a = act(t, hang(.45, **ONE, lid=.9, low=.7, brow=.7, ang=-.6, smile=1., mw=.20, cheek=.4)); grip(a); q = g("puzzled"); y = .35 if (n // 5) % 2 else -.35
        p.update(ta={**TA, "mouth": .06, "lid": -.1, "hy": y}, tb={**TB, "mouth": .06, "lid": -.1, "hy": -y}, mice=1, chew=.9, plant=0); c((.1, 2.1, 8.5 - .2 * q), (.1, 1.78, 0), 1.86, 7.8)
    else:                                                                                  # ---- today: a desk, two piles, two tigers ----
        s(scn=7); p.update(berry=PLATE, bs=.8, mice=1, clock=.6 + t * .9, grip=(0, 0, 0)); rise = pop((t - W(9, "tigers") + .1) / .35)
        A = {**OA, "pos": (-1.25, mix(1.2, 2.42, rise), -.35), "mouth": .25}; B = {**OB, "pos": (1.28, mix(1.0, 2.24, rise), -.35), "mouth": .2}
        if t < T["yest"]:
            a = act(t, DESK, (W(9, "tigers"), .2, dict(lid=-.05, low=0, brow=.9, smile=-.7, gx=-.4)), (W(9, "too"), .2, dict(gx=.4))); c((0, 2.0, 5.9 - .2 * g("today")), (0, 2.02, 0), 1.45, 5.9)
        elif t < T["tom"]:                                                                 # yesterday
            a = act(t, {**DESK, "hy": -.5, "gx": -.3, "lid": 0, "brow": .8, "smile": -.8, "roll": -.12}); A.update(mouth=.2 + .75 * roar(W(9, "yesterday") - .1, .8), hy=.18, gx=0, pos=(-1.12, 2.50, -.22)); c((-.62, 2.42, 3.3 - .15 * g("yest")), (-.88, 2.24, -.3), 1.62, 3.1)
        elif t < T["clock"]:                                                               # tomorrow
            a = act(t, {**DESK, "hy": .5, "gx": .3, "lid": 0, "brow": .8, "smile": -.8, "roll": .12}); B.update(mouth=.2 + .75 * roar(W(9, "tomorrow") - .1, .8), hy=-.18, gx=0, pos=(1.14, 2.36, -.22)); c((.62, 2.32, 3.3 - .15 * g("tom")), (.90, 2.12, -.3), 1.62, 3.1)
        elif t < T["minute"]:                                                              # the clock
            a = act(t, {**DESK, "hp": -.3}); p["clock"] = t * 5.; c((.12, 3.30, 1.75 - .16 * g("clock")), (0, 3.28, -1.4), 1.72, 2.85)
        elif t < T["still"]:                                                               # but this minute
            a = act(t, {**DESK, "smile": -.6}, (W(11, "minute") - .05, .35, dict(gy=-.6, gx=.35, hp=.16, hy=.18, brow=.7, lid=.0)), (W(11, "still"), .4, dict(smile=.55))); a["lid"] = max(a["lid"], blink(t, L[11] + .15)); c((.18, 1.88, 3.2 - .12 * g("minute")), (.10, 1.66, 0), 1.60, 2.95)
        elif t < T["close"]:                                                               # a strawberry in it
            q = g("still"); a = act(t, {**DESK, "gy": -.6, "gx": .35, "hp": .18, "hy": .18, "brow": .7, "smile": .7}, (E[11] - .15, .35, dict(lh=(.38, .42, .98), le=(.56, .25, .55)))); c((.46 + .06 * q, 1.55, 3.05 - .22 * ease(q / 1.6)), (.38, 1.30, .8), 1.70, 2.0)
        else:                                                                              # which one is yours? he holds it out to you
            q = g("close"); k0 = T["close"]; a = act(t, {**DESK, "lh": (.38, .52, .88), "le": (.56, .25, .55), "smile": .8, "brow": .6, "lid": .15, "ang": -.3, "pl": 1}, (k0 + .1, .4, dict(lh=(.60, .56, .86), le=(.72, .22, .36), hp=-.04)), (W(12, "strawberry"), .35, dict(lh=(.64, .66, .98), smile=1., low=.45, hr=.08))); a["lid"] = max(a["lid"], blink(t, k0 + .6, E[12] + .7)); h_ = world(a, a["lh"]); p["berry"] = (h_[0], h_[1] + .22, h_[2] + .06); z = ease((q - .2) / .8)
            A.update(pos=(-1.25, 2.42 - .12 * z, -.35), lid=.12 + .85 * z, mouth=.05, pitch=-.25 * z); B.update(pos=(1.28, 2.24 - .10 * z, -.35), lid=.12 + .85 * z, mouth=.05, pitch=-.25 * z); p.update(clock=.6 + t * .35, mice=0); cam, tg, fv = END_CAM; k = 1 - ease(q / 2.2); c((cam[0], cam[1] - .04 * k, cam[2] - .30 * k), tg, fv, 5.9)
        if "ta" not in p: p.update(ta=A, tb=B)
    return uniforms(sc, jitter(a, n) if a else None, props(**p))


def cover():
    a = act(9, {**HANG, "tw": 2.3, "pos": (.05, 1.02, .72), "gx": .45, "hy": .28, "open": .55, "brow": .9, "lid": 0, "low": 0}); q = dict(grip=world(a, a["rh"]), ta={**TA, "pos": (.15, 4.55, .42), "mouth": .8}, tb={**TB, "mouth": .9, "pos": (.15, -.02, 1.6)}, mice=1, chew=.8)
    return uniforms(dict(time=9., scn=6, cam=(.12, 2.35, 7.6), tgt=(.12, 3.16, 0), fov=1.44, foc=6.9, apr=.02), a, props(**q))


def ambience(sr):
    """running, wind, growls, a creaking vine, nibbling, one bright sparkle for the berry, a crunch, an office clock."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(12); out = np.zeros(N)
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.25): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: x = np.arange(m) / sr; out[i:i + m] += g * fn(x)
    tick = lambda f, d: (lambda x: np.sin(2 * np.pi * f * x) * np.exp(-x * d))
    def growl(at, dur, f, g):
        def fn(x): e = np.sin(np.pi * np.minimum(x / dur, 1)) ** .7; ph = 2 * np.pi * (f * x + 1.6 * np.sin(2 * np.pi * 3 * x) / 3); return e * (np.tanh(2.2 * np.sin(ph) + .8 * np.sin(2.02 * ph)) * (.6 + .4 * np.sin(2 * np.pi * 27 * x)))
        hit(at, dur, fn, g)
    for i in range(int(T["edge"] / .185)): hit(i * .185, .07, tick(165 + 45 * (i % 2), 60), .15)
    growl(W(0, "tiger") - .15, .8, 78, .050); growl(W(2, "tiger") - .1, .75, 70, .055); growl(W(3, "tiger") - .1, .7, 62, .055); growl(W(9, "yesterday") - .1, .8, 72, .045); growl(W(9, "tomorrow") - .1, .8, 64, .045)
    hit(T["edge"] + .02, .35, lambda x: rg.standard_normal(len(x)) * np.exp(-x * 9) * .5, .05)
    hit(T["swing"], .7, lambda x: np.sin(2 * np.pi * (900 * x - 520 * x * x)) * np.exp(-x * 2.4), .045)
    creak = lambda x: np.sin(2 * np.pi * (170 * x + 22 * np.sin(2 * np.pi * 5 * x))) * np.sign(np.sin(2 * np.pi * 34 * x)) * np.sin(np.pi * np.minimum(x / .4, 1))
    for q in (T["swing"] + .5, T["gulp"] + .02, T["down"] + .5, T["puzzled"] + .3): hit(q, .4, creak, .028)
    out += noise(200, 900) * env(-1, T["today"], .3) * .012
    for a_, b_, g_ in ((T["mice"] + .1, T["gulp"] - .05, .09), (T["up"], T["see"], .03), (T["puzzled"], T["today"], .03), (T["clock"] + .1, T["minute"], .09)):
        q = a_; i = 0
        while q < b_: hit(q, .03, tick(2100 + 500 * (i % 3), 160), g_); q += .075 + .05 * (i % 4 == 3); i += 1
    hit(T["gulp"] + .32, .16, lambda x: np.sin(2 * np.pi * (240 * x + 500 * x * x)) * np.exp(-x * 14), .12)
    for base, g in ((T["berry"] + .05, .034), (W(8, "sweet"), .026), (W(11, "strawberry"), .032), (T["close"] + .3, .022)):
        for i, f in enumerate((1046, 1318, 1568, 2093, 2637)): hit(base + i * .09, 1.4, lambda x, f=f: np.sin(2 * np.pi * f * x) * np.exp(-x * 3.4) * np.minimum(x / .01, 1), g)
    hit(W(7, "picks") + .17, .10, tick(620, 34), .14)
    for q in (.10, .42, .70): hit(W(7, "eats") + q, .08, lambda x: rg.standard_normal(len(x)) * np.exp(-x * 55), .075)
    hit(W(9, "tigers") - .08, .14, lambda x: np.sin(2 * np.pi * (420 * x + 600 * x * x)) * np.exp(-x * 22), .10)
    q = T["today"] + .3; i = 0
    while q < DUR - .3: hit(q, .03, tick(1500 if i % 2 else 1150, 150), .055 if T["clock"] < q < T["minute"] else .022); q += .5; i += 1
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1)
