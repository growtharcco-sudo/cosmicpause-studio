"""Clay film "Is that so?" (101 Zen Stories, 3). Hakuin again (type 0), a young woman (9), her father (10) and mother (11), a baby; today: the person on the bench (7)."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import PUP, act, blink, crew, ease, jitter, mix, pop, world
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and w["w"].lower().strip('".,?!') == key][n]
def talk(t, line, a, b): return .22 + .66 * abs(math.sin(t * 11.3 + 1.7 * math.sin(t * 5.1))) if a - .02 <= t <= b else 0.
T = dict(baby=L[1] - .15, his=W(1, "and") - .10, isnt=L[2] - .15, run=L[3] - .18, shout=W(3, "this") - .12, so=L[4] - .18, nobody=L[5] - .2, milk=L[6] - .15, rock=W(6, "and") - .12, truth=L[7] - .2, never=W(7, "he") - .15, sorry=L[8] - .2, hands=W(8, "and") - .12, so2=L[9] - .2,
         today=L[10] - .25, win=L[11] - .2, know=L[12] - .2, close=L[13] - .25)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
TITLE = dict(rows=[("IS THAT", (238, 92, 62)), ("SO?", (244, 232, 206))], t0=0.0, t1=T["baby"] - .1, y=205)
END_CAM = ((.0, 1.75, 5.6), (.0, 2.02, 0), 1.45); FACE = (0., 1.92, -.30)
def project(cam, tgt, fov, p):
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, FACE); ENSO = (round(_x), round(_y), round(_s * .98))

HK = dict(ty=0, pos=(0, .54, -1.05), lh=(.12, .02, .50), rh=(-.12, .02, .50), le=(.50, .16, .16), re=(-.50, .16, .16), lid=.45, low=.35, smile=.35, mw=.13)
HOLD = dict(lh=(.24, .04, .66), rh=(-.24, .04, .66), le=(.58, .08, .30), re=(-.58, .08, .30))   # the baby lies on his hands
WOM = dict(ty=9, pos=(-1.35, .66, .15), lid=.15, low=.2, brow=.2, ang=-.3, smile=.3, mw=.12); FA = dict(ty=10, pos=(1.35, .66, .15), lid=.2, low=.2, mw=.17); MO = dict(ty=11, pos=(-.4, .66, .5), lid=.2, low=.25, mw=.14)
ARMS = dict(lh=(-.06, .20, .52), le=(.46, .14, .30), rh=(.10, .28, .50), re=(-.46, .14, .30))   # standing, baby in the arms
SP = dict(ty=7, pos=(0, .62, -.42), le=(.52, .10, .20), re=(-.52, .10, .20), lh=(.30, .12, .44), rh=(-.30, .12, .44), lid=.2, smile=-.2, brow=.2, ang=-.4, mw=.13)


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=8, apr=.022); a = b = d = e_ = None; p = {}; s = sc.update; g = lambda k: t - T[k]
    def c(cam, tgt, fov=1.6, foc=None): s(cam=cam, tgt=tgt, fov=fov, foc=foc or math.dist(cam, tgt) - .4)
    def lay(who, at, roll=1.25, size=1.25, **k): p.update(baby=world(who, at), size=size, broll=roll, **k)
    hop = lambda f, amp=.12: amp * abs(math.sin(t * f))
    if t < T["baby"]:                                                                      # everybody bows
        q = lambda off: ease((t - .35 - off) / .7) * (1 - .55 * ease((t - 1.75 - off) / .5))
        a = act(t, HK, (.9, .5, dict(smile=.8, hp=.10))); b = act(t, {**WOM, "pos": (-1.62, .66, .1), "yaw": 1.05, "lean": .62 * q(0), "smile": .8}); d = act(t, {**FA, "pos": (1.62, .66, .1), "yaw": -1.05, "lean": .62 * q(.12), "smile": .8, "low": .5}); e_ = act(t, {**MO, "pos": (-1.95, .66, -1.15), "yaw": 1.15, "lean": .62 * q(.2), "smile": .8})
        k = t / T["baby"]; c((.05, 1.95, 6.3 - .5 * k), (0, 1.90, -.6), 1.55, 6.4)
    elif t < T["his"]:                                                                     # a young woman has a baby
        a = act(t, {**WOM, **ARMS, "pos": (-.1, .66, .8), "yaw": .10, "hp": .22, "gy": -.55, "gx": -.1, "smile": .5}, (W(1, "baby") + .15, .3, dict(gy=0, hp=0, smile=-.6, brow=.6, gx=.35))); lay(a, (.02, .44, .66), 1.15 + .06 * math.sin(t * 3), cry=0, sleep=0); q = g("baby"); c((.15, 1.62, 4.05 - .16 * q), (-.02, 1.24, .8), 1.60, 2.8)
    elif t < T["isnt"]:                                                                    # she says it is his
        a = act(t, {**WOM, **ARMS, "pos": (-.92, .66, .75), "yaw": .5, "smile": -.5, "brow": .5, "open": talk(t, 1, W(1, "she"), E[1]) * .6}, (W(1, "says") - .1, .25, dict(lh=(.52, .62, .42), le=(.56, .28, .22), hy=.5, gx=.4))); a["pl"] = 2 if t > W(1, "says") - .1 else 0
        lay(a, (-.06, .42, .62), 1.15); b = act(t, {**HK, "pos": (.62, .54, -1.05), "yaw": -.25}, (W(1, "his") + .1, .15, dict(lid=-.05, low=0, brow=1., smile=0, mw=.07, open=.35, gx=-.2))); q = g("his"); c((.12, 1.75, 4.7 - .2 * q), (.02, 1.60, -.2), 1.56, 4.5)
    elif t < T["run"]:                                                                     # it isn't
        a = act(t, {**HK, "lid": .30, "low": .3, "smile": 0, "brow": .35, "gx": 0}, (W(2, "isn't") + .1, .3, dict(hy=.12)), (W(2, "isn't") + .3, .25, dict(hy=-.24)), (W(2, "isn't") + .55, .25, dict(hy=.12))); a["lid"] = max(a["lid"], blink(t, L[2])); q = g("isnt"); c((.05, 1.62, 1.95 - .12 * q), (0, 1.60, -1.0), 1.62, 2.35)
    elif t < T["shout"]:                                                                   # here come the parents
        k = g("run") / (T["shout"] - T["run"]); w = math.sin(t * 15); up = dict(ang=1.1, brow=-.2, smile=-.8, lid=.2, flush=.35 + .4 * k)
        a = act(t, {**FA, **up, "pos": (mix(4.1, 3.55, k), .66 + hop(15), mix(-3.0, .9, k)), "roll": .09 * w, "lean": .14, "lh": (.50, .62 + .2 * w, .40), "rh": (-.50, .62 - .2 * w, .40), "le": (.60, .30, .12), "re": (-.60, .30, .12), "pl": 1, "pr": 1, "open": .5 + .3 * w})
        b = act(t, {**MO, **up, **ARMS, "pos": (mix(3.0, 2.45, k), .66 + hop(14.2), mix(-3.4, .55, k)), "roll": -.08 * w, "lean": .10}); lay(b, (0, .42, .64), 1.15, cry=.7 + .3 * w); c((3.0, 1.65, 5.0), (3.0, 1.60, 0), 1.55, 5.2 - 2.0 * k)
    elif t < T["so"]:                                                                      # this is your child!
        o = talk(t, 3, W(3, "this"), E[3]); a = act(t, {**FA, "pos": (.18, .66, .55), "yaw": -.18, "ang": 1.2, "brow": -.3, "smile": -.6, "lid": .12, "flush": .95, "open": max(o, .12), "mw": .20, "lh": (.40, .85, .50), "le": (.62, .42, .20), "pl": 1, "rh": (-.26, .56, .86), "re": (-.50, .28, .40), "pr": 2, "hp": .06}); a["hy"] += .05 * math.sin(n * 2.3)
        b = act(t, {**MO, **ARMS, "pos": (-.82, .66, .05), "yaw": .25, "ang": .9, "smile": -.8, "flush": .5}); lay(b, (0, .42, .62), 1.15, cry=.8 + .2 * math.sin(t * 13)); q = g("shout"); c((-.12, 1.68, 3.75 - .25 * q), (-.12, 1.62, .4), 1.60, 2.9)
    elif t < T["nobody"]:                                                                  # is that so?
        a = act(t, {**HK, **HOLD, "lid": .40, "smile": .0, "brow": .2, "open": talk(t, 4, L[4], W(4, "so") + .28) * .7}, (W(4, "he") - .05, .45, dict(hp=.24, gy=-.55, smile=.6, brow=.4))); a["lid"] = max(a["lid"], blink(t, L[4] - .02)); q = g("so"); lay(a, (.04, .27, .72), 1.2, cry=.75 * (1 - ease((t - W(4, "he")) / .5))); c((.05, 1.60, 2.65 - .12 * q), (.0, 1.20, -.9), 1.58, 2.85)
    elif t < T["milk"]:                                                                    # nobody bows now
        q = g("nobody"); k = ease((q - .15) / .6); a = act(t, {**HK, **HOLD, "gx": -.35, "smile": .1, "brow": .4, "ang": -.4}, (W(5, "bows"), .3, dict(gx=.35))); lay(a, (.04, .27, .72), 1.2)
        up = dict(lid=.75, low=.5, brow=.5, smile=-.7, hp=-.28); b = act(t, {**WOM, **up, "pos": (-1.5 - .35 * k, .66 + hop(9, .05), .3), "yaw": -1.2 * k}); d = act(t, {**FA, **up, "pos": (1.5 + .35 * k, .66 + hop(9.6, .05), .3), "yaw": 1.2 * k}); e_ = act(t, {**MO, **up, "pos": (1.95 + .3 * k, .66 + hop(8.7, .05), -.9), "yaw": 1.3 * k}); c((.05, 1.75, 5.8 + .25 * q), (0, 1.75, -.6), 1.55, 5.7)
    elif t < T["rock"]:                                                                    # but he finds milk
        q = g("milk"); a = act(t, {**HK, "rh": (-.30, .06, .62), "re": (-.58, .08, .30), "lh": (.36, .34, .72), "le": (.60, .20, .34), "hp": .22, "gy": -.5, "gx": .1, "smile": .5, "lid": .3, "brow": .4}, (W(6, "milk") - .15, .35, dict(lh=(.24, .36, .82)))); lay(a, (-.10, .27, .70), .75, 1.35, cry=.55 * (t > W(6, "milk") - .2)); w = world(a, a["lh"]); p.update(bowl=(w[0] - .05, w[1] + .13, w[2] + .10), bowls=.95); c((.20, 1.38, 1.75 - .12 * q), (.02, .98, -.45), 1.55, 1.75)
    elif t < T["truth"]:                                                                   # and rocks the baby to sleep
        w = math.sin(t * 2.3); s(scn=3, night=1., lamp=.60, lampp=(.98, 1.15, .75), aux=0); a = act(t, {**HK, **HOLD, "pos": (0, .30, .1), "roll": .10 * w, "hp": .22, "gy": -.5, "smile": .7, "lid": .55, "low": .5}, (W(6, "sleep"), .8, dict(lid=.95, hr=.12), ease)); lay(a, (.04, .27, .72), 1.2 + .10 * w, 1.3, sleep=1 if t > W(6, "baby") - .1 else 0); q = g("rock"); c((-.12, 1.42, 4.15 - .22 * q), (.06, .98, .1), 1.58, 3.5)
    elif t < T["never"]:                                                                   # she tells the truth
        q = g("truth"); tr = W(7, "tells") - .1; a = act(t, {**WOM, "pos": (0, .66, .75), "hp": .24, "gy": -.6, "smile": -.7, "ang": -.9, "lid": .35, "lh": (.10, .34, .46), "rh": (-.10, .34, .46)}, (tr, .35, dict(hp=-.02, gy=0, brow=.7, open=.35, lid=.1))); a["open"] = talk(t, 7, tr + .1, E[7]) * .7 if t > tr + .1 else 0
        b = act(t, {**FA, "pos": (1.12, .66, .0), "yaw": -.55, "ang": .3, "smile": -.3}, (W(7, "truth") - .05, .2, dict(lid=-.05, low=0, brow=1., ang=-.2, open=.5, mw=.10))); d = act(t, {**MO, "pos": (-1.12, .66, .0), "yaw": .55, "ang": .2, "smile": -.3}, (W(7, "truth") + .05, .2, dict(lid=-.05, low=0, brow=1., ang=-.2, open=.5, mw=.09))); c((.0, 1.72, 4.55 - .2 * q), (0, 1.58, .2), 1.58, 3.8)
    elif t < T["sorry"]:                                                                   # he was never the father
        q = g("never"); o = dict(lid=-.05, low=0, brow=1., ang=-.4, open=.75, mw=.12); a = act(t, {**FA, **o, "pos": (.52, .66, .5), "yaw": -.1}, (W(7, "never"), .2, dict(hy=-.5, gx=-.4)), (W(7, "father") - .05, .2, dict(hy=.1, gx=0, open=.1, smile=-1., lid=.2, lh=(.12, .92, .52), le=(.52, .50, .32)))); b = act(t, {**MO, **o, "pos": (-.50, .66, .45), "yaw": .1}, (W(7, "never") + .06, .2, dict(hy=.5, gx=.4)), (W(7, "father"), .2, dict(hy=-.1, gx=0, open=.1, smile=-1., lid=.2, lh=(.18, .96, .50), rh=(-.18, .96, .50), le=(.50, .50, .30), re=(-.50, .50, .30)))); c((0, 1.75, 3.55 - .15 * q), (0, 1.68, .4), 1.62, 2.75)
    elif t < T["hands"]:                                                                   # so sorry
        q = g("sorry"); a = act(t, {**HK, **HOLD, "smile": .45, "lid": .35}, (W(8, "back"), .3, dict(brow=.5, gx=.0))); lay(a, (.04, .27, .72), 1.2, 1.5); bw = lambda o: .72 * ease((t - W(8, "back") - o) / .45); hp = 1 - ease(q / .5); b = act(t, {**FA, "pos": (1.48 + .5 * hp, .66 + hop(12, .08) * hp, .25), "yaw": -1.0, "lean": bw(0), "smile": -.7, "ang": -1., "lid": .35, "lh": (.08, .40, .50), "rh": (-.08, .40, .50)}); d = act(t, {**MO, "pos": (-1.48 - .5 * hp, .66 + hop(11, .08) * hp, .25), "yaw": 1.0, "lean": bw(.1), "smile": -.7, "ang": -1., "lid": .35, "lh": (.08, .40, .50), "rh": (-.08, .40, .50)}); c((.05, 1.75, 5.2 - .2 * q), (0, 1.50, -.4), 1.56, 5.0)
    elif t < T["so2"]:                                                                     # he hands them the child
        q = g("hands"); k = ease((t - W(8, "hands") + .1) / .55); a = act(t, {**HK, **HOLD, "pos": (.52, .54, -.75), "yaw": -.75, "smile": .6, "hp": .14, "gy": -.35}, (W(8, "hands") - .1, .55, dict(lh=(.24, .30, .98), rh=(-.24, .30, .98), le=(.52, .16, .46), re=(-.52, .16, .46), brow=.4), ease)); b = act(t, {**WOM, "pos": (-.72, .66, .10), "yaw": .85, "smile": -.2, "ang": -1., "brow": .5, "lh": (.22, .30, .62), "rh": (-.22, .30, .62), "le": (.50, .16, .30), "re": (-.50, .16, .30), "gy": -.3, "hp": .1}, (W(8, "child") - .1, .4, dict(smile=.8)))
        z = ease((t - W(8, "them")) / .55); p.update(baby=(mix(.14, -.16, z), 1.02 + .10 * math.sin(math.pi * z), mix(.02, .34, z)), size=1.15, broll=1.25, byaw=.1, sleep=0 if t > W(8, "them") else 1); c((.0, 1.68, 3.75 - .15 * q), (-.08, 1.42, -.2), 1.56, 3.4)
    elif t < T["today"]:                                                                   # is that so?
        a = act(t, {**HK, "lid": .40, "smile": .0, "brow": .2, "open": talk(t, 9, L[9], W(9, "so") + .28) * .7}, (W(9, "he") - .05, .5, dict(smile=.55, ang=-.5, gx=-.35, hy=-.12)), (E[9] + .35, .6, dict(gx=0, hy=0, smile=.8, lid=.6, low=.55, hp=.06), ease)); a["lid"] = max(a["lid"], blink(t, L[9] - .02, E[9] + .25)); q = g("so2"); c((.05, 1.60, 2.55 - .12 * q), (.0, 1.44, -.9), 1.58, 2.75)
    else:                                                                                  # ---- today: stories about you ----
        s(scn=9); B = [0.] * 5; st = [W(10, "stories") - .15, W(10, "stories") + .15, W(10, "about"), W(10, "you"), W(10, "too")]
        for i in range(5): B[i] = max(0., pop((t - st[i]) / .3)) * (1. if i % 2 else 1.05) if t > st[i] else 0.
        if t >= T["know"]:                                                                 # one by one they go
            for i in range(5): z = (t - W(12, "you") - .16 * i) / .16; B[i] *= 1 + .25 * max(0, min(1, z * 2)) if z < .5 else 0.
        p["bub5"] = tuple(B)
        if t < T["win"]: q = g("today"); a = act(t, SP, (st[0], .2, dict(gx=-.5, gy=.25, brow=.6, lid=.05)), (st[1], .2, dict(gx=.5)), (st[3], .25, dict(gx=0, gy=0, smile=-.8, ang=-.9, lid=.25, hp=.10))); c((.05, 1.75, 5.35 - .25 * q), (0, 1.98, -.2), 1.50, 5.2)
        elif t < T["know"]: q = g("win"); a = act(t, {**SP, "smile": -.8, "ang": -.9, "brow": .4}, (W(11, "win") - .1, .25, dict(open=.0, gx=-.5)), (W(11, "every") - .05, .25, dict(gx=.45)), (E[11] + .05, .5, dict(gx=0, lid=.98, low=.5, smile=0, ang=-.3, hp=-.06), ease)); c((.05, 1.85, 3.55 - .15 * q), (0, 1.95, -.3), 1.60, 3.4)
        elif t < T["close"]: q = g("know"); a = act(t, {**SP, "lid": .98, "low": .5, "smile": .1, "ang": -.3, "hp": -.06}, (T["know"] + .1, .8, dict(smile=.7, lh=(.10, .36, .44), rh=(-.02, .34, .48), le=(.52, .16, .26), re=(-.50, .16, .26)), ease), (E[12] + .25, .35, dict(lid=.2, low=.45, brow=.4))); c((.03, 1.80, 3.35 - .18 * q), (0, 1.88, -.3), 1.60, 3.2)
        else: q = g("close"); a = act(t, {**SP, "lid": .2, "low": .45, "brow": .4, "smile": .8, "ang": -.3, "lh": (.10, .36, .44), "rh": (-.02, .34, .48), "le": (.52, .16, .26), "re": (-.50, .16, .26)}, (W(13, "stop"), .5, dict(hr=.10)), (E[13] + .6, .6, dict(hr=-.06, gx=.2))); a["lid"] = max(a["lid"], blink(t, L[13] + .1, E[13] + .9)); cam, tg, fv = END_CAM; k = 1 - ease(q / 2.2); c((cam[0], cam[1], cam[2] - .35 * k), tg, fv, 5.5)
    J = [jitter(x, n + 50 * i) if x else None for i, x in enumerate((a, b, d, e_))]
    return crew(sc, *J, **p)


def cover():
    a = act(9, {**HK, **HOLD, "pos": (.0, .54, -.55), "lid": .42, "smile": 0, "brow": .3, "gx": 0}); b = act(9, {**FA, "pos": (1.18, .66, -.30), "yaw": -.55, "ang": 1.2, "brow": -.3, "smile": -.6, "lid": .1, "flush": 1., "open": .9, "mw": .2, "rh": (-.40, .70, .62), "re": (-.58, .34, .30), "pr": 2, "lh": (.42, .2, .3)}); d = act(9, {**MO, "pos": (-1.18, .66, -.30), "yaw": .55, "ang": 1., "brow": -.2, "smile": -.7, "lid": .1, "flush": .8, "open": .7, "lh": (.40, .70, .62), "le": (.58, .34, .30), "pl": 2, "rh": (-.42, .2, .3)})
    return crew(dict(time=9., scn=8, apr=.015, cam=(.0, 1.70, 4.55), tgt=(.0, 1.98, -.5), fov=1.52, foc=4.7), a, b, d, baby=world(a, (.04, .27, .72)), size=1.4, broll=1.2, cry=.9)


def ambience(sr):
    """birds, hurried feet, a door knock, a baby, night crickets, a far street, five little bubble pops coming and going."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(13); out = np.zeros(N)
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.25): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: x = np.arange(m) / sr; out[i:i + m] += g * fn(x)
    tick = lambda f, d: (lambda x: np.sin(2 * np.pi * f * x) * np.exp(-x * d))
    def cry(at, dur, g): hit(at, dur, lambda x: np.sin(np.pi * np.minimum(x / dur, 1)) ** .6 * np.tanh(1.4 * np.sin(2 * np.pi * (430 * x + 55 * np.sin(2 * np.pi * 1.1 * x + .6) / 6) + 1.1 * np.sin(2 * np.pi * 860 * x))) * (.7 + .3 * np.sin(2 * np.pi * 9 * x)), g)
    q = .3
    while q < T["today"]:
        if not T["rock"] - .3 < q < T["truth"]:
            f = 2600 + 500 * rg.random()
            for j in range(3): hit(q + j * .11, .08, lambda x, f=f: np.sin(2 * np.pi * (f * x + 5200 * x * x)) * np.sin(np.pi * np.minimum(x / .08, 1)), .012)
        q += 1.7 + 1.4 * rg.random()
    for i in range(int((T["shout"] - T["run"]) / .11)): hit(T["run"] + i * .11, .07, tick(150 + 40 * (i % 3), 58), .13)
    for i in range(3): hit(T["shout"] - .34 + i * .11, .10, tick(210, 40), .16)
    for a_, d_ in ((T["run"] + .15, .55), (T["run"] + .9, .5), (T["shout"] + .1, .6), (T["shout"] + .85, .6), (T["so"] + .05, .6)): cry(a_, d_, .020)
    hit(W(2, "isn't") + .35, .14, lambda x: np.sin(2 * np.pi * (300 * x + 420 * x * x)) * np.exp(-x * 20), .10); hit(W(7, "truth"), .3, lambda x: np.sin(2 * np.pi * (700 * x - 700 * x * x)) * np.exp(-x * 9), .06)
    cr = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 27 * t) > .1) * (np.mod(t, 1.15) < .42); out += cr * env(T["rock"], T["truth"], .25) * .007
    for i, f in enumerate((523, 659, 784, 1046, 784, 659)): hit(T["rock"] + .25 + i * .36, 1.3, lambda x, f=f: (np.sin(2 * np.pi * f * 2 * x) + .3 * np.sin(2 * np.pi * f * 4 * x)) * np.exp(-x * 4.2) * np.minimum(x / .006, 1), .024)
    out += noise(50, 300) * env(T["today"], DUR + 1, .3) * .040
    for q in (W(10, "stories") - .15, W(10, "stories") + .15, W(10, "about"), W(10, "you"), W(10, "too")): hit(q, .12, lambda x: np.sin(2 * np.pi * (380 * x + 1500 * x * x)) * np.exp(-x * 26), .12)
    for i in range(5): hit(W(12, "you") + .16 * i + .08, .07, lambda x: np.sin(2 * np.pi * (900 * x - 2600 * x * x)) * np.exp(-x * 45), .13)
    for i, f in enumerate((1046, 1318, 1568, 2093)): hit(T["close"] + .3 + i * .1, 1.5, lambda x, f=f: np.sin(2 * np.pi * f * x) * np.exp(-x * 3.2) * np.minimum(x / .01, 1), .024)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1)
