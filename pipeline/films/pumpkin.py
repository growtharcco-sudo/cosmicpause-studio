"""Clay film "Lucky bonk" (The Great Pumpkin, Sufism/Nasrudin, 27). An old man (0) resting in the village (8) complains that tiny walnuts grow on giant trees while huge pumpkins grow on skinny vines; he nods off (zzz), gets bonked on the forehead by a walnut (bump, stars), and trembles in relief imagining a giant pumpkin overhead; today: a person (7) fuming at delays (steam) until realizing a small delay may be protecting her."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, crew, ease, jitter, mix, pop
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and w["w"].lower().strip('".,?!:') == key][n]
def talk(t, a, b, o=0): return .24 + .64 * abs(math.sin(t * 11.7 + o + 1.6 * math.sin(t * 5.2 + o))) if a - .02 <= t <= b else 0.
T = dict(
    grumble=L[1] - .15,
    vine=L[2] - .15,
    nap=L[3] - .2,
    drop=L[4] - .15,
    bonk=W(5, "bonk") - .02,
    thank=L[6] - .15,
    imagine=L[7] - .15,
    today=L[8] - .35,
    spare=L[9] - .25,
    close=L[10] - .25,
)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
TITLE = dict(rows=[("LUCKY", (244, 232, 206)), ("BONK", (242, 136, 54))], t0=0.0, t1=T["grumble"] - .1, y=205)
END_CAM = ((.0, 1.72, 4.55), (.0, 1.54, -.2), 1.52); MID = (0., 1.54, -.2)
def project(cam, tgt, fov, p):
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, MID); ENSO = (round(_x), round(_y), 430)

LAP = dict(lh=(.14, .02, .50), rh=(-.14, .02, .50), le=(.50, .16, .16), re=(-.50, .16, .16))
REST = dict(lh=(.34, .06, .34), rh=(-.34, .06, .34), le=(.52, .16, .18), re=(-.52, .16, .18), pl=0, pr=0)
WOW = dict(lid=-.05, low=0, brow=1., ang=-.3)
NA = dict(LAP, ty=0, pos=(-.28, .30, .20), yaw=.08, lid=.28, low=.24, brow=.2, mw=.15, smile=.1)
ME = dict(REST, ty=7, pos=(0, .62, -.42), lid=.24, low=.20, mw=.15, smile=.10)


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=8, apr=.022); a = b = None; p = {}; s = sc.update; g = lambda k: t - T[k]
    def cam(c, tg, fov=1.54, foc=None): s(cam=c, tgt=tg, fov=fov, foc=foc or math.dist(c, tg) - .4)
    away = dict(pos=(0, -9, 0)); shk = lambda k: jitter(k, n * 3 + 11, 2.8) if k else None

    if t < T["grumble"]:                                                                   # old man resting beside big pumpkin under walnut tree
        q = t / T["grumble"]; a = act(t, {**NA, "hp": -.22, "gy": .55, "brow": -.1, "smile": .25})
        a["lid"] = max(a["lid"], blink(t, 1.4, 2.8))
        p.update(gourd=(.82, .44, .30, 1.18, 0)); cam((.10, 1.66, 4.65 - .20 * q), (.12, 1.46, .20), 1.52, 4.3)
    elif t < T["vine"]:                                                                    # complains about tiny walnuts up high
        q = g("grumble")
        a = act(t, {**NA, "pos": (.10, .30, .20), "yaw": -.15, "hp": -.32, "gy": .75, "ang": .6, "brow": -.4, "smile": -.45, "rh": (-.42, .72, .38), "re": (-.54, .22, .16), "pr": 1})
        a["open"] = talk(t, L[1], E[1]); p.update(gourd=(-.46, 1.88, .55, .44, 1))
        cam((.0, 1.66, 3.35 - .15 * q), (-.02, 1.52, .25), 1.56, 3.0)
    elif t < T["nap"]:                                                                     # gestures at big pumpkin sitting on the ground
        q = g("vine")
        a = act(t, {**NA, "pos": (-.34, .30, .20), "yaw": .22, "hp": .12, "gx": .55, "gy": -.35, "ang": .55, "brow": -.35, "smile": -.45, "lh": (.48, .38, .44), "le": (.56, .20, .18), "pl": 1})
        a["open"] = talk(t, L[2], E[2]); p.update(gourd=(.82, .46, .35, 1.24, 0))
        cam((.12, 1.62, 4.25 - .16 * q), (.15, 1.38, .20), 1.54, 3.9)
    elif t < T["drop"]:                                                                    # yawns and drifts off to sleep -> zzz rises
        q = g("nap"); yw = W(3, "yawned"); sl = ease((t - W(3, "drifted")) / .55) if t > W(3, "drifted") else 0.
        a = act(t, {**NA, "pos": (.0, .30, .20), "yaw": .0, "hp": -.05, "smile": .15},
                (yw, .25, dict(open=.74, lid=.6, hp=-.18)),
                (yw + .45, .45, dict(open=.12, lid=.96, low=.45, hp=.18, lean=-.12, smile=.3)))
        p.update(zzz=(.38, 1.58, .30, sl)); cam((.0, 1.60, 3.75 - .14 * q), (.0, 1.44, .20), 1.56, 3.4)
    elif t < T["bonk"]:                                                                    # walnut snaps off high branch and drops down toward head!
        q = g("drop"); dur_f = T["bonk"] - T["drop"]
        a = act(t, {**NA, "pos": (.0, .30, .20), "yaw": .0, "lid": .96, "low": .45, "hp": .18, "lean": -.12, "smile": .3, "open": .10})
        kf = ease(min(1., max(0., q - .25) / (dur_f - .25))); ny = mix(2.85, 1.74, kf * kf)
        p.update(zzz=(.38, 1.58, .30, 1. - kf), gourd=(-.14, ny, .28, .44, 1))
        cam((.0, mix(2.25, 1.64, kf), 3.75), (.0, mix(2.15, 1.52, kf), .20), 1.54, 3.5)
    elif t < T["thank"]:                                                                   # BONK! red bump & swirling gold stars!
        q = g("bonk"); bk = pop(q / .24); bx = mix(-.14, .88, ease(min(1., q / .42))); by = mix(1.74, .28, ease(min(1., q / .42))) + .25 * math.sin(math.pi * min(1., q / .42))
        a = shk(act(t, {**NA, "pos": (.0, .30, .20), "yaw": .0, **WOW, "open": .72, "lh": (.44, .56, .34), "rh": (-.44, .56, .34)}))
        p.update(bump=bk, stars=min(1., q / .25), gourd=(bx, by, .36, .42, 1))
        cam((.0, 1.66, 3.45 - .12 * q), (.0, 1.50, .20), 1.56, 3.1)
    elif t < T["imagine"]:                                                                 # "Thank goodness!" holding sore bump & tiny walnut
        q = g("thank")
        a = act(t, {**NA, "pos": (.0, .30, .20), "yaw": .0, "smile": .98, "lid": .40, "brow": .5, "rh": (-.28, .88, .34), "re": (-.54, .34, .16), "pr": 1, "lh": (.34, .34, .48)})
        a["open"] = talk(t, L[6], W(6, "bump") + .1); p.update(bump=1.0, stars=.45, gourd=(.42, 1.05, .64, .34, 1))
        cam((.0, 1.66, 3.35 - .14 * q), (.0, 1.50, .20), 1.56, 3.0)
    elif t < T["today"]:                                                                   # GIANT PUMPKIN overhead!! terrified comic reaction (cover!)
        q = g("imagine"); pk = pop(min(1., q / .30))
        a = shk(act(t, {**NA, "pos": (.0, .30, .20), "yaw": .0, **WOW, "hp": -.20, "gy": .82, "open": .58, "lh": (.42, .48, .36), "rh": (-.42, .48, .36)}))
        a["lid"] = max(a["lid"], blink(t, E[7] + .95)); p.update(bump=.95, gourd=(.0, 2.40, .28, 1.24 * pk, 0))
        cam((.0, 1.76, 4.45 - .15 * q), (.0, 1.66, .20), 1.52, 4.0)
    else:                                                                                  # ---- today: fuming at tiny delays -> protected ----
        s(scn=1)
        if t < T["spare"]:
            q = g("today"); s(phone=1, steam=max(.01, q * .85))
            a = act(t, {**ME, "lh": (.26, .42, .44), "rh": (-.16, .34, .46), "le": (.52, .16, .18), "re": (-.48, .18, .22), "gy": -.45, "hp": .12, "ang": .72, "brow": -.4, "smile": -.65})
            a["lid"] = blink(t, L[8] + .8); cam((.0, 1.76, 4.35 - .18 * q), (.0, 1.54, -.35), 1.54, 4.0)
        elif t < T["close"]:
            q = g("spare"); s(phone=2); p.update(phoff=(.44, .56, .10))
            a = act(t, {**ME, "ang": .5, "brow": -.2, "smile": -.3},
                    (L[9], .35, dict(lid=.90, low=.45, ang=0, brow=.3, smile=.75)),
                    (W(9, "sparing") - .1, .35, dict(lid=.32, smile=.96, brow=.45, gx=.4)))
            p.update(gourd=(.84, .92, -.05, .60, 0)); cam((.0, 1.72, 3.95 - .16 * q), (.0, 1.52, -.35), 1.56, 3.6)
        else:
            q = g("close"); g_end = E[10] + .55; s(phone=2); p.update(phoff=(.44, .56, .10))
            k_drop = ease(min(1., max(0., t - g_end) / .38)); ny = mix(2.95, 1.12, k_drop * k_drop) if t > g_end else 9.0
            a = act(t, {**ME, "smile": .96, "lid": .32, "brow": .4},
                    (W(10, "delay"), .28, dict(hr=.09)),
                    (g_end + .35, .22, dict(hr=0, gx=-.55, brow=.85, lid=.05, smile=1.0)))
            a["lid"] = max(a["lid"], blink(t, L[10] + .4, g_end + 1.4))
            if t > g_end: p.update(gourd=(-.62, ny, .02, .38, 1))
            c0_cam, tg, fv = END_CAM; k = 1 - ease(q / 2.2); cam((c0_cam[0], c0_cam[1], c0_cam[2] - .20 * k), tg, fv, 4.3)
    J = [jitter(x, n + 50 * i) if x else None for i, x in enumerate((a, b))]
    return crew(sc, *J, **p)


def cover():
    a = act(10, {**NA, "pos": (.0, .30, .20), "yaw": .0, **WOW, "hp": -.20, "gy": .82, "open": .58, "lh": (.42, .48, .36), "rh": (-.42, .48, .36)})
    return crew(dict(time=10.1, scn=8, apr=.012, cam=(.0, 1.82, 4.55), tgt=(.0, 1.80, .20), fov=1.52, foc=4.1),
                a, bump=.95, gourd=(.0, 2.38, .28, 1.22, 0))


def ambience(sr):
    """peaceful orchard birds, comical snore/yawn, branch snap & walnut BONK!, gasp chime, cartoon steam hiss, sofa quiet & closing walnut pop."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(27); out = np.zeros(N); pan = np.zeros((N, 2))
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.2): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g, x=0.):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: k = np.arange(m) / sr; v = g * fn(k); pan[i:i + m, 0] += v * (1 - .6 * x); pan[i:i + m, 1] += v * (1 + .6 * x)
    bell = lambda f, d: (lambda x: (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * d) * np.minimum(x / .004, 1))
    bonk = lambda x: np.sin(2 * np.pi * (240 * x - 260 * x * x)) * np.exp(-x * 16) + .35 * rg.standard_normal(len(x)) * np.exp(-x * 55)
    crack = lambda x: rg.standard_normal(len(x)) * np.exp(-x * 90) * .9
    q = .2
    while q < T["today"] - .4:
        f = 2450 + 500 * rg.random()
        for j in range(3): hit(q + j * .11, .08, lambda x, f=f: np.sin(2 * np.pi * (f * x + 4800 * x * x)) * np.sin(np.pi * np.minimum(x / .08, 1)), .012)
        q += 1.0 + .5 * rg.random()
    hit(L[4] + .05, .10, crack, .16, -.1)
    hit(T["bonk"] + .04, .25, bonk, .26, 0.)
    for i, f in enumerate((880, 1175, 1480)): hit(T["bonk"] + .12 + i * .08, .9, bell(f, 4.2), .024, 0.)
    hit(T["imagine"] + .10, 1.0, bell(587, 3.0), .028, 0.)
    out += noise(60, 320) * env(T["today"], DUR + 1) * .022
    out += noise(1600, 3600) * env(T["today"] + .2, T["spare"] - .1) * .026
    hit(E[10] + .88, .18, bonk, .16, -.4)
    for i, f in enumerate((1046, 1318, 1568, 2093)): hit(E[10] + .55 + i * .1, 1.4, bell(f, 3.2), .022)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1) + pan
