"""Clay film "Right too" (Of any two options choose the third, Mullah Nasrudin). Two shouting villagers (8, 9) bring their fight to Judge Nasrudin (0) in the courtyard (0); each time he says "You are right," a shiny golden clay halo pops over their head, until a listener (10) objects and gets the third golden halo; today: a person on the sofa (7) scrolling opposite videos and collecting stacked golden halos."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, crew, ease, jitter, mix, pop
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and w["w"].lower().strip('".,?!:') == key][n]
def talk(t, a, b, o=0): return .24 + .64 * abs(math.sin(t * 11.7 + o + 1.6 * math.sin(t * 5.2 + o))) if a - .02 <= t <= b else 0.
T = dict(
    shout1=L[1] - .2,
    right1=W(1, "nasrudin") - .10,
    shout2=L[2] - .2,
    right2=W(2, "nasrudin") - .10,
    jump=L[3] - .2,
    both=L[4] - .2,
    point3=L[5] - .2,
    too=W(6, "too") + .12,
    today=L[7] - .35,
    scroll=L[8] - .2,
    lesson=L[9] - .25,
    close=L[10] - .25,
)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
TITLE = dict(rows=[("RIGHT", (244, 232, 206)), ("TOO", (242, 186, 68))], t0=0.0, t1=T["shout1"] - .1, y=205)
END_CAM = ((.0, 1.72, 4.55), (.0, 1.54, -.2), 1.52); MID = (0., 1.54, -.2)
def project(cam, tgt, fov, p):
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, MID); ENSO = (round(_x), round(_y), 430)

LAP = dict(lh=(.12, .02, .50), rh=(-.12, .02, .50), le=(.50, .16, .16), re=(-.50, .16, .16))
REST = dict(lh=(.34, .06, .34), rh=(-.34, .06, .34), le=(.52, .16, .18), re=(-.52, .16, .18), pl=0, pr=0)
WOW = dict(lid=-.05, low=0, brow=1., ang=-.3)
NA = dict(LAP, ty=0, pos=(.0, .30, -.55), yaw=0.0, lid=.25, low=.22, brow=.2, mw=.15, smile=.15)
V1 = dict(REST, ty=8, pos=(-.98, .66, .20), yaw=.52, lid=.28, low=.25, mw=.16, ang=.55, brow=-.2, smile=-.55)
V2 = dict(REST, ty=9, pos=(.98, .66, .20), yaw=-.52, lid=.28, low=.25, mw=.16, ang=.55, brow=-.2, smile=-.55)
V3 = dict(REST, ty=10, pos=(.36, .66, .32), yaw=-.12, lid=.10, low=.10, mw=.16, brow=.7, smile=-.2)
ME = dict(REST, ty=7, pos=(0, .62, -.42), lid=.24, low=.20, mw=.15, smile=.10)


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=0, apr=.022); a = b = c0 = d0 = None; p = {}; s = sc.update; g = lambda k: t - T[k]
    def cam(c, tg, fov=1.54, foc=None): s(cam=c, tgt=tg, fov=fov, foc=foc or math.dist(c, tg) - .4)
    away = dict(pos=(0, -9, 0))
    wave = lambda ph: (.36 + .20 * math.sin(t * 14. + ph), .55 + .22 * math.sin(t * 12. + ph), .48)
    wave_r = lambda ph: (-.36 - .20 * math.sin(t * 14. + ph), .55 + .22 * math.sin(t * 12. + ph), .48)

    if t < T["shout1"]:                                                                    # two angry neighbors yelling, judge Nasrudin calm
        q = t / T["shout1"]; p.update(four=1)
        a = act(t, NA, (W(0, "judge") - .1, .25, dict(hr=.06, brow=.4)))
        a["lid"] = max(a["lid"], blink(t, 1.3, 3.0))
        b = act(t, {**V1, "lh": wave(0), "rh": wave_r(1.5), "le": (.56, .24, .18), "re": (-.56, .24, .18), "gx": .5})
        b["open"] = .28 + .42 * abs(math.sin(t * 11.))
        c0 = act(t, {**V2, "lh": wave(2.1), "rh": wave_r(.4), "le": (.56, .24, .18), "re": (-.56, .24, .18), "gx": -.5})
        c0["open"] = .28 + .42 * abs(math.cos(t * 10.))
        d0 = act(t, {**V3, **away}); cam((.0, 1.98, 5.45 - .25 * q), (.0, 1.72, -.05), 1.50, 5.1)
    elif t < T["right1"]:                                                                  # first neighbor yells his side
        q = g("shout1"); p.update(four=1)
        a = act(t, {**NA, "pos": (.0, .30, -.65)}); d0 = act(t, {**V3, **away})
        b = act(t, {**V1, "pos": (-.78, .66, .25), "yaw": .38, "lean": .14, "lh": wave(0), "rh": wave_r(.8), "le": (.56, .26, .20), "re": (-.56, .26, .20), "gx": .4})
        b["open"] = talk(t, L[1], W(1, "side") + .1)
        c0 = act(t, {**V2, "pos": (.98, .66, .20), "lid": .48, "ang": .75, "gx": -.6})
        cam((-.30, 1.92, 3.85 - .15 * q), (-.45, 1.78, .20), 1.56, 3.5)
    elif t < T["shout2"]:                                                                  # Nasrudin nods: "You are right." -> POP Halo 0!
        q = g("right1"); p.update(four=1); hy = W(1, "you") - .04; hk = pop((t - hy) / .28) if t > hy else 0.
        a = act(t, {**NA, "pos": (-.05, .30, -.55), "yaw": -.55}, (W(1, "nods") - .06, .22, dict(hp=.12, rh=(-.52, .62, .48), re=(-.46, .24, .18), pr=1, smile=.75)), (hy + .35, .25, dict(hp=0)))
        a["open"] = talk(t, hy, E[1])
        b = act(t, {**V1, "gx": -.2}, (hy + .05, .25, dict(smile=1.0, brow=.6, lid=.35, ang=-.3, lh=(.32, .28, .44), rh=(-.32, .28, .44))))
        c0 = act(t, {**V2, "gx": -.65}, (hy + .12, .2, dict(**WOW, open=.42, hy=-.15)))
        d0 = act(t, {**V3, **away}); p.update(halos=[(-.98, 2.66, .20, .86 * hk)])
        cam((-.12, 1.94, 4.65 - .12 * q), (-.22, 1.80, -.05), 1.52, 4.3)
    elif t < T["right2"]:                                                                  # second neighbor yells louder
        q = g("shout2"); p.update(four=1); a = act(t, {**NA, "pos": (.0, .30, -.65)}); d0 = act(t, {**V3, **away})
        b = act(t, {**V1, "smile": .95, "lid": .38, "ang": -.3, "gx": .5})
        c0 = act(t, {**V2, "pos": (.78, .66, .25), "yaw": -.38, "lean": .14, "lh": wave(.5), "rh": wave_r(1.3), "le": (.56, .26, .20), "re": (-.56, .26, .20), "gx": -.4})
        c0["open"] = talk(t, L[2], W(2, "louder") + .1); p.update(halos=[(-.98, 2.66, .20, .86)])
        cam((.30, 1.92, 3.85 - .15 * q), (.45, 1.78, .20), 1.56, 3.5)
    elif t < T["jump"]:                                                                    # Nasrudin smiles: "You are right." -> POP Halo 1!
        q = g("right2"); p.update(four=1); hy = W(2, "you") - .04; hk = pop((t - hy) / .28) if t > hy else 0.
        a = act(t, {**NA, "pos": (.05, .30, -.55), "yaw": .55}, (W(2, "smiles") - .06, .22, dict(smile=.95, lh=(.52, .62, .48), le=(.46, .24, .18), pl=1)))
        a["open"] = talk(t, hy, E[2])
        b = act(t, {**V1, "smile": .95, "lid": .38, "ang": -.3, "gx": .65}, (hy + .12, .2, dict(**WOW, smile=-.1, open=.38)))
        c0 = act(t, {**V2, "gx": .2}, (hy + .05, .25, dict(smile=1.0, brow=.6, lid=.35, ang=-.3, lh=(.32, .28, .44), rh=(-.32, .28, .44))))
        d0 = act(t, {**V3, **away}); p.update(halos=[(-.98, 2.66, .20, .86), (.98, 2.72, .20, .86 * hk)])
        cam((.12, 1.94, 4.75 - .12 * q), (.12, 1.80, -.05), 1.52, 4.4)
    elif t < T["point3"]:                                                                  # listener jumps up: "Both cannot be right!"
        q = g("jump"); p.update(four=1); j_up = ease(min(1., q / .35)); y3 = mix(.15, .66, j_up)
        a = act(t, {**NA, "pos": (-.46, .30, -.55), "smile": .3, "gx": .25})
        b = act(t, {**V1, "pos": (-1.32, .66, .15), "yaw": .38, **WOW, "gx": .45})
        c0 = act(t, {**V2, "pos": (1.34, .66, .15), "yaw": -.38, **WOW, "gx": -.45})
        d0 = act(t, {**V3, "pos": (.40, y3, .25), "lh": wave(1.0), "rh": wave_r(2.0), "le": (.56, .28, .18), "re": (-.56, .28, .18), "ang": .45, "gx": -.2})
        d0["open"] = max(talk(t, L[3], E[3]) * .6, talk(t, L[4], W(4, "right") + .1))
        p.update(halos=[(-1.32, 2.66, .15, .86), (1.34, 2.72, .15, .86)])
        cam((.08, 1.92, 5.45 - .35 * (q / (T["point3"] - T["jump"]))), (.05, 1.76, .05), 1.52, 5.0)
    elif t < T["too"]:                                                                     # Nasrudin points straight at him... "You are right,
        q = g("point3"); pt = W(5, "points") - .06
        a = act(t, {**NA, "pos": (.0, .30, -.30), "smile": .55, "brow": .3}, (pt, .22, dict(rh=(-.18, .60, .82), re=(-.30, .28, .22), pr=1, hr=-.08, smile=.95)))
        a["open"] = talk(t, L[6], W(6, "too"))
        b = act(t, {**V1, **away})
        cam((.0, 1.44, 2.15 - .18 * q), (.0, 1.26, -.30), 1.58, 2.2)
    elif t < T["today"]:                                                                   # too!" -> POP Halo 2! all 3 halos blink stunned
        q = g("too"); p.update(four=1); hk = pop((q) / .28)
        a = act(t, {**NA, "pos": (-.46, .30, -.52), "yaw": .12, "smile": 1.0, "lid": .40, "lh": (.35, .52, .56), "le": (.45, .24, .20), "pl": 1})
        b = act(t, {**V1, "pos": (-1.32, .66, .15), "yaw": .26, **WOW, "open": .35, "gx": .55}); b["lid"] = blink(t, T["too"] + .95)
        c0 = act(t, {**V2, "pos": (1.34, .66, .15), "yaw": -.26, **WOW, "open": .35, "gx": -.55}); c0["lid"] = blink(t, T["too"] + 1.0)
        d0 = act(t, {**V3, "pos": (.40, .66, .25), "yaw": -.05, **WOW, "open": .48, "gx": -.1, "lh": (.38, .22, .42), "rh": (-.38, .22, .42)}); d0["lid"] = blink(t, T["too"] + .92)
        p.update(halos=[(-1.32, 2.66, .15, .86), (1.34, 2.72, .15, .86), (.40, 2.56, .25, .86 * hk)])
        cam((.0, 1.96, 5.75 - .12 * q), (.0, 1.74, .0), 1.50, 5.4)
    else:                                                                                  # ---- today: on sofa scrolling -> double stacked halos ----
        s(scn=1)
        if t < T["scroll"]:
            q = g("today"); s(phone=1)
            a = act(t, {**ME, "lh": (.26, .42, .44), "rh": (-.16, .34, .46), "le": (.52, .16, .18), "re": (-.48, .18, .22), "gy": -.45, "hp": .12, "smile": .35})
            a["lid"] = blink(t, L[7] + .6); cam((.0, 1.76, 4.30 - .18 * q), (.0, 1.56, -.35), 1.54, 4.0)
        elif t < T["lesson"]:
            q = g("scroll"); s(phone=1)
            h1t = W(8, "true") - .05; h2t = W(8, "true", 1) - .05
            k1 = pop((t - h1t) / .26) if t > h1t else 0.
            k2 = pop((t - h2t) / .26) if t > h2t else 0.
            a = act(t, {**ME, "lh": (.26, .42, .44), "rh": (-.16, .34, .46), "le": (.52, .16, .18), "re": (-.48, .18, .22), "gy": -.40, "hp": .10, "smile": .65},
                    (h1t - .1, .22, dict(hp=.22, hr=.08, smile=.95)),
                    (W(8, "wait") - .05, .20, dict(hp=.04, hr=-.10, brow=.8, lid=.02, smile=.1)),
                    (h2t - .1, .22, dict(hp=.20, hr=-.08, smile=.95, brow=.5)),
                    (h2t + .45, .25, dict(**WOW, gy=0, hp=0, smile=.1, open=.32)))
            p.update(halos=[(-.04, 2.52, -.42, .76 * k1), (.08, 2.76, -.42, .72 * k2)])
            cam((.0, 1.94, 4.35 - .16 * q), (.0, 1.78, -.35), 1.54, 4.0)
        elif t < T["close"]:                                                               # sets phone down calmly
            q = g("lesson"); s(phone=2); p.update(phoff=(.44, .56, .10))
            a = act(t, {**ME, "smile": .85, "lid": .35, "brow": .35, "lh": (.32, .10, .44), "rh": (-.32, .10, .44)})
            a["lid"] = max(a["lid"], blink(t, L[9] + .8))
            cam((.0, 1.72, 3.15 - .16 * q), (.0, 1.54, -.40), 1.58, 2.9)
        else:                                                                              # which argument was not worth winning? + halo gag inside seal
            q = g("close"); g_end = E[10] + .55; s(phone=2); p.update(phoff=(.44, .56, .10))
            hk = pop((t - g_end) / .28) if t > g_end else 0.
            a = act(t, {**ME, "smile": .92, "lid": .32, "brow": .4},
                    (W(10, "argument"), .28, dict(hr=.09)),
                    (g_end, .25, dict(hr=0, brow=.85, lid=.05, smile=1.0)),
                    (g_end + .7, .28, dict(brow=.4, lid=.40, smile=1.0)))
            a["lid"] = max(a["lid"], blink(t, L[10] + .4, g_end + 1.4))
            p.update(halos=[(.0, 2.52, -.42, .78 * hk)])
            c0_cam, tg, fv = END_CAM; k = 1 - ease(q / 2.2); cam((c0_cam[0], c0_cam[1], c0_cam[2] - .20 * k), tg, fv, 4.3)
    J = [jitter(x, n + 50 * i) if x else None for i, x in enumerate((a, b, c0, d0))]
    return crew(sc, *J, **p)


def cover():
    a = act(10, {**NA, "pos": (-.46, .30, -.52), "yaw": .12, "smile": 1.0, "lid": .40, "lh": (.35, .52, .56), "le": (.45, .24, .20), "pl": 1})
    b = act(10, {**V1, "pos": (-1.32, .66, .15), "yaw": .26, **WOW, "open": .35, "gx": .55})
    c0 = act(10, {**V2, "pos": (1.34, .66, .15), "yaw": -.26, **WOW, "open": .35, "gx": -.55})
    d0 = act(10, {**V3, "pos": (.40, .66, .25), "yaw": -.05, **WOW, "open": .48, "gx": -.1, "lh": (.38, .22, .42), "rh": (-.38, .22, .42)})
    return crew(dict(time=10.1, scn=0, apr=.012, cam=(.0, 1.94, 5.65), tgt=(.0, 1.76, .0), fov=1.50, foc=5.3),
                a, b, c0, d0, four=1, halos=[(-1.32, 2.66, .15, .88), (1.34, 2.72, .15, .88), (.40, 2.56, .25, .88)])


def ambience(sr):
    """courtyard bustle, comic halo sparkle bells on each 'You are right', boing on jump, warm scroll + closing chimes."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(14); out = np.zeros(N); pan = np.zeros((N, 2))
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.2): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g, x=0.):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: k = np.arange(m) / sr; v = g * fn(k); pan[i:i + m, 0] += v * (1 - .6 * x); pan[i:i + m, 1] += v * (1 + .6 * x)
    bell = lambda f, d: (lambda x: (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * d) * np.minimum(x / .004, 1))
    pop_s = lambda f0: (lambda x: np.sin(2 * np.pi * (f0 * x + 1400 * x * x)) * np.exp(-x * 18))
    q = .2
    while q < T["today"] - .4:
        f = 2400 + 480 * rg.random()
        for j in range(3): hit(q + j * .11, .08, lambda x, f=f: np.sin(2 * np.pi * (f * x + 4800 * x * x)) * np.sin(np.pi * np.minimum(x / .08, 1)), .012)
        q += 1.0 + .5 * rg.random()
    hit(W(1, "you"), .8, bell(880, 4.2), .030, -.6)
    hit(W(2, "you"), .8, bell(988, 4.2), .030, .6)
    hit(L[3] + .15, .20, pop_s(340), .12, .2)
    for i, f in enumerate((784, 1046, 1318)): hit(T["too"] + i * .07, 1.1, bell(f, 3.5), .026, 0.)
    out += noise(60, 320) * env(T["today"], DUR + 1) * .022
    hit(W(8, "true"), .7, bell(880, 4.5), .024, 0.)
    hit(W(8, "true", 1), .7, bell(1046, 4.5), .024, 0.)
    for i, f in enumerate((1046, 1318, 1568, 2093)): hit(E[10] + .55 + i * .1, 1.4, bell(f, 3.2), .022)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1) + pan
