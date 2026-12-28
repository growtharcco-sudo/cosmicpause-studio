"""Clay film "Tight fist" (Mokusen's Hand, 101 Zen Stories, 33). Wife (9) clutches gold coins in tight fists, Husband (8) begs, Master Mokusen (0) shoves a fist then flat open palm in her face; today: a person (7) squeezing gold coins tightly on the sofa before unclenching."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, crew, ease, jitter, mix, pop
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and w["w"].lower().strip('".,?!:') == key][n]
def talk(t, a, b, o=0): return .22 + .66 * abs(math.sin(t * 11.3 + o + 1.7 * math.sin(t * 5.1 + o))) if a - .02 <= t <= b else 0.
T = dict(visit=L[1] - .2, forever=L[2] - .2, def_=L[3] - .2, open_=L[4] - .2, another=L[5] - .2, share=L[6] - .2, today=L[7] - .35, cling=L[8] - .2, unclench=L[9] - .25, close=L[10] - .30)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
TITLE = dict(rows=[("TIGHT", (238, 92, 62)), ("FIST", (244, 232, 206))], t0=0.0, t1=T["visit"] - .1, y=205)
END_CAM = ((.0, 1.66, 4.55), (.0, 1.56, -.2), 1.50); MID = (0., 1.52, -.2)
def project(cam, tgt, fov, p):
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, MID); ENSO = (round(_x), round(_y), 430)

LAP = dict(lh=(.12, .02, .50), rh=(-.12, .02, .50), le=(.50, .16, .16), re=(-.50, .16, .16))
CLENCH = dict(lh=(.20, .38, .58), rh=(-.20, .38, .58), le=(.54, .14, .22), re=(-.54, .14, .22), pl=1, pr=1)
PALMS = dict(lh=(.34, .32, .58), rh=(-.34, .32, .58), le=(.54, .16, .20), re=(-.54, .16, .20), pl=0, pr=0)
KNEE = dict(lh=(.32, .10, .58), rh=(-.32, .10, .58), le=(.54, .14, .20), re=(-.54, .14, .20), pl=0, pr=0)
WOW = dict(lid=-.05, low=0, brow=1., ang=-.3)
WF = dict(CLENCH, ty=9, pos=(-.62, .66, .35), yaw=.32, lid=.25, low=.2, smile=-.5, mw=.14, brow=.2, ang=.7)
HB = dict(PALMS, ty=8, pos=(.66, .66, .35), yaw=-.35, lid=.25, low=.2, smile=-.3, mw=.14, brow=.5, ang=-.6)
MK = dict(LAP, ty=0, pos=(.72, .30, .42), yaw=-.38, lid=.45, low=.4, smile=.4, mw=.13, brow=.3)
ME = dict(ty=7, pos=(0, .62, -.42), lid=.25, low=.2, mw=.15, smile=-.3)


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=8, apr=.022); a = b = d = None; p = {}; s = sc.update; g = lambda k: t - T[k]
    def c(cam, tgt, fov=1.56, foc=None): s(cam=cam, tgt=tgt, fov=fov, foc=foc or math.dist(cam, tgt) - .4)
    away = dict(pos=(0, -9, 0))
    if t < T["visit"]:                                                                     # wife clings to gold coins while husband begs
        q = t / T["visit"]; sh = .03 * math.sin(t * 22); a = act(t, {**WF, "flush": .35, "gx": .4, "lh": (.20 + sh, .38, .58), "rh": (-.20 + sh, .38, .58)})
        b = act(t, {**HB, "gx": -.5, "lean": .08}, (W(0, "share"), .3, dict(lh=(.22, .42, .68), rh=(-.22, .42, .68), hp=.12)))
        p.update(coins=(-.42 + sh * .5, 1.04, .88, .92)); c((.0, 1.72, 5.20 - .25 * q), (.0, 1.62, .25), 1.50, 4.7)
    elif t < T["forever"]:                                                                 # Mokusen enters and shoves tight fist forward
        q = g("visit"); v = W(1, "shoved") - .06; sh = .025 * math.sin(t * 24) * (t > v)
        a = act(t, {**WF, "pos": (-.78, .66, .35), "yaw": .38, "gx": .45, "smile": -.3}, (v, .2, {**WOW, "lean": -.08, "flush": .2, "lh": (.40, .06, .30), "rh": (-.40, .06, .30), "le": (.54, .18, .08), "re": (-.54, .18, .08)}))
        b = act(t, {**MK, "pos": (.76, .30, .42), "yaw": -.35, "gx": -.5}, (v, .22, dict(rh=(-.46 + sh, .72, .82), re=(-.58, .28, .28), pr=1, lid=.2, brow=.6)))
        if t < v: p.update(coins=(-.54, 1.04, .86, .88))
        c((.0, 1.68, 4.65 - .18 * q), (.0, 1.54, .30), 1.54, 4.1)
    elif t < T["def_"]:                                                                    # close-up: tight fist right in front of her face!
        q = g("forever"); sh = .022 * math.sin(t * 24)
        a = act(t, {**WF, **WOW, "pos": (-.78, .66, .35), "yaw": .35, "gx": .5, "lean": -.06, "lh": (.40, .06, .30), "rh": (-.40, .06, .30), "le": (.54, .18, .08), "re": (-.54, .18, .08)})
        b = act(t, {**MK, "pos": (.72, .30, .42), "yaw": -.40, "gx": -.5, "rh": (-.50 + sh, .78, .86), "re": (-.62, .32, .26), "pr": 1, "brow": .7})
        b["open"] = talk(t, L[2], E[2]); c((-.04, 1.62, 3.70 - .14 * q), (-.06, 1.52, .35), 1.58, 3.2)
    elif t < T["open_"]:                                                                   # deformed!
        q = g("def_"); a = act(t, {**WF, "pos": (.0, .66, .15), "yaw": .12, "ang": .7, "brow": .3, "smile": -.6, "flush": .2, "gx": .2}, (L[3], .2, dict(hp=-.08, brow=.5))); a["open"] = talk(t, L[3], W(3, "she") - .06); b = act(t, {**MK, **away}); c((.0, 1.68, 2.95 - .12 * q), (.0, 1.66, .15), 1.60, 2.6)
    elif t < T["another"]:                                                                 # popped his palm wide open! and like this?
        q = g("open_"); v = W(4, "popped") - .05
        a = act(t, {**WF, "pos": (-.78, .66, .35), "yaw": .35, "gx": .5, "smile": -.3, "lh": (.40, .06, .30), "rh": (-.40, .06, .30), "le": (.54, .18, .08), "re": (-.54, .18, .08)}, (v, .2, {**WOW, "brow": .8}))
        b = act(t, {**MK, "pos": (.72, .30, .42), "yaw": -.40, "gx": -.5, "rh": (-.50, .78, .86), "re": (-.62, .32, .26), "pr": 1}, (v, .15, dict(rh=(-.52, .80, .88), pr=0, brow=.8, smile=.7)))
        b["open"] = talk(t, W(4, "and"), E[4]); c((-.04, 1.62, 3.65 - .14 * q), (-.06, 1.52, .35), 1.58, 3.2)
    elif t < T["share"]:                                                                   # another kind of deformity, she laughed
        q = g("another"); a = act(t, {**WF, "pos": (.0, .66, .15), "yaw": .10, "brow": .7, "smile": .6, "ang": -.2, "gx": .2}, (L[5], .2, dict(hr=.12, smile=.85))); a["open"] = talk(t, L[5], W(5, "she") - .06); b = act(t, {**MK, **away}); c((.0, 1.68, 2.95 - .12 * q), (.0, 1.66, .15), 1.60, 2.6)
    elif t < T["today"]:                                                                   # good, smiled Mokusen. and she started sharing.
        q = g("share"); sh_ = W(6, "started") - .05; sh_k = ease((t - sh_) / .55)
        a = act(t, {**WF, "pos": (-.80, .66, .35), "yaw": .32, "gx": .4, "smile": .6, "brow": .5, "ang": 0}, (sh_, .3, dict(PALMS, smile=.95, yaw=.42, lh=(.40, .34, .62), rh=(-.40, .34, .62))))
        b = act(t, {**MK, "pos": (.62, .30, .25), "yaw": -.25, "gx": -.4, "smile": 1.0, "brow": .5, "lid": .55}, (L[6], .3, dict(hp=.08)), (sh_, .4, dict(pos=(2.8, .30, .25)))); b["open"] = talk(t, L[6], W(6, "know"))
        if t >= sh_ - .1:
            d = act(t, {**HB, "pos": (.74, .66, .35), "yaw": -.38, "smile": .9, **WOW}, (sh_ + .15, .3, dict(PALMS, smile=1.0, lid=.15, brow=.7)))
            p.update(coins=(mix(-.35, .15, sh_k), 1.02 + .18 * math.sin(math.pi * sh_k), .78, .85), hearts=((.0, 1.72 + .10 * math.sin(t * 4), .2, .25 * ease((t - sh_) / .3)),))
        c((.0, 1.70, 4.75 - .12 * q), (.0, 1.56, .25), 1.54, 4.3)
    else:                                                                                  # ---- today: squeezing coins tightly on the sofa -> unclench ----
        s(scn=1)
        if t < T["unclench"]:
            q = g("today") if t < T["cling"] else g("cling"); sh = .028 * math.sin(t * 25)
            a = act(t, {**ME, **CLENCH, "lh": (.20 + sh, .38, .58), "rh": (-.20 + sh, .38, .58), "lid": .88, "low": .6, "ang": .9, "brow": -.2, "smile": -.6, "hp": .14, "flush": .35})
            p.update(coins=(sh * .5, .98, .12, .85))
            if t < T["cling"]: c((.0, 1.72, 4.70 - .14 * q), (.0, 1.48, -.3), 1.54, 4.3)
            else: c((.0, 1.64, 3.60 - .16 * q), (.0, 1.44, -.25), 1.58, 3.2)
        elif t < T["close"]:                                                               # unclench your hands. nothing good grows in a tight fist.
            q = g("unclench"); u_ = ease((t - L[9]) / .60); c_pos = mix((.0, .98, .12), (-.72, .56, .10), u_); c_sz = mix(.85, .64, u_)
            a = act(t, {**ME, **CLENCH, "lid": .85, "ang": .8, "smile": -.5, "hp": .14}, (L[9] - .05, .40, dict(KNEE, pl=0, pr=0, lh=(.48, .30, .62), rh=(-.48, .30, .62), le=(.58, .16, .20), re=(-.58, .16, .20), hp=0, lid=.25, low=.25, ang=-.2, brow=.5, smile=.85, flush=0)))
            a["lid"] = max(a["lid"], blink(t, L[9] + .75)); p.update(coins=(*c_pos, c_sz)); c((.0, 1.70, 4.45 - .12 * q), (.0, 1.48, -.2), 1.54, 4.1)
        else:                                                                              # what are you holding too tight today?
            q = g("close"); g_end = E[10] + .55; p.update(coins=(-.72, .56, .10, .64))
            a = act(t, {**ME, **KNEE, "pl": 0, "pr": 0, "lh": (.48, .30, .62), "rh": (-.48, .30, .62), "smile": .9, "lid": .3, "brow": .4}, (W(10, "tight"), .3, dict(hr=.10)), (g_end, .25, dict(hr=0, hy=.45, gx=.6, gy=-.3, brow=.6)), (g_end + .7, .3, dict(hy=0, gx=0, gy=0, smile=1.0, lid=.45)))
            a["lid"] = max(a["lid"], blink(t, L[10] + .35, g_end + 1.4)); cam, tg, fv = END_CAM; k = 1 - ease(q / 2.2); c((cam[0], cam[1], cam[2] - .20 * k), tg, fv, 4.3)
    J = [jitter(x, n + 50 * i) if x else None for i, x in enumerate((a, b, d))]
    return crew(sc, *J, **p)


def cover():
    a = act(9, {**WF, **WOW, "pos": (-.76, .66, .30), "yaw": .34, "gx": .5, "lean": -.08, "flush": .25, "lh": (.40, .06, .30), "rh": (-.40, .06, .30), "le": (.54, .18, .08), "re": (-.54, .18, .08)})
    b = act(9, {**MK, "pos": (.76, .30, .35), "yaw": -.40, "gx": -.5, "rh": (-.48, .78, .86), "re": (-.60, .32, .26), "pr": 1, "brow": .8, "smile": .5})
    return crew(dict(time=9.1, scn=8, apr=.012, cam=(.0, 1.66, 4.35), tgt=(.0, 1.72, .25), fov=1.54, foc=4.0), a, b)


def ambience(sr):
    """village birds, coin clink, wooden block on fist/open pop, playful laugh chime, tense hum, gentle sigh & warm ending chimes."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(33); out = np.zeros(N); pan = np.zeros((N, 2))
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.2): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g, x=0.):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: k = np.arange(m) / sr; v = g * fn(k); pan[i:i + m, 0] += v * (1 - .6 * x); pan[i:i + m, 1] += v * (1 + .6 * x)
    bell = lambda f, d: (lambda x: (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * d) * np.minimum(x / .004, 1))
    wood = lambda x: (np.sin(2 * np.pi * 760 * x) + .5 * np.sin(2 * np.pi * 1240 * x)) * np.exp(-x * 36)
    pop_s = lambda x: np.sin(2 * np.pi * (380 * x + 1600 * x * x)) * np.exp(-x * 20)
    clink = lambda x: (np.sin(2 * np.pi * 2400 * x) + .4 * np.sin(2 * np.pi * 3800 * x)) * np.exp(-x * 16)
    q = .2
    while q < T["today"] - .4:
        f = 2500 + 500 * rg.random()
        for j in range(3): hit(q + j * .11, .08, lambda x, f=f: np.sin(2 * np.pi * (f * x + 5000 * x * x)) * np.sin(np.pi * np.minimum(x / .08, 1)), .014)
        q += .9 + .5 * rg.random()
    hit(W(0, "coin"), .3, clink, .08, -.2)
    hit(W(1, "shoved") - .06, .18, wood, .14, .2)
    hit(W(4, "popped") - .05, .18, pop_s, .16, .2)
    hit(W(6, "started"), .3, clink, .10, 0.)
    for i, f in enumerate((784, 988, 1175)): hit(W(6, "started") + .15 + i * .12, 1.4, bell(f, 2.8), .026)
    out += noise(60, 320) * env(T["today"], DUR + 1) * .022
    hit(L[9] - .05, .20, pop_s, .12, 0.); hit(L[9] + .35, .3, clink, .08, -.4)
    for i, f in enumerate((1046, 1318, 1568, 2093)): hit(E[10] + .55 + i * .1, 1.4, bell(f, 3.2), .022)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1) + pan
