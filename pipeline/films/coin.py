"""Clay film "Both heads" (In the Hands of Destiny, 101 Zen Stories, 62). Warrior Nobunaga (1) faces an army ten times his size; his shaking soldiers (8, 10, 3) find instant courage when his golden coin lands heads, only to reveal afterward that both sides of the coin have smiling heads; today: a person (2) on the sofa (1) flipping confidence onto both sides."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, crew, ease, jitter, mix, pop
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and w["w"].lower().strip('".,?!:') == key][n]
def talk(t, a, b, o=0): return .24 + .64 * abs(math.sin(t * 11.7 + o + 1.6 * math.sin(t * 5.2 + o))) if a - .02 <= t <= b else 0.
T = dict(
    coin=W(1, "wait") - .12,
    toss=L[2] - .2,
    spin=L[3] - .2,
    land=W(3, "landed") - .05,
    charge=L[4] - .2,
    after=L[5] - .2,
    flip=L[6] - .2,
    punch=L[7] - .10,
    today=L[8] - .35,
    show=L[9] - .25,
    close=L[10] - .25,
)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
TITLE = dict(rows=[("BOTH", (244, 232, 206)), ("HEADS", (242, 186, 68))], t0=0.0, t1=T["coin"] - .1, y=205)
END_CAM = ((.0, 1.72, 4.55), (.0, 1.54, -.2), 1.52); MID = (0., 1.54, -.2)
def project(cam, tgt, fov, p):
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, MID); ENSO = (round(_x), round(_y), 430)

REST = dict(lh=(.34, .06, .34), rh=(-.34, .06, .34), le=(.52, .16, .18), re=(-.52, .16, .18), pl=0, pr=0)
WOW = dict(lid=-.05, low=0, brow=1., ang=-.3)
SAM = dict(REST, ty=1, pos=(-.95, .66, .20), yaw=.35, lid=.24, low=.22, brow=.2, mw=.16, smile=.55)
S1 = dict(REST, ty=8, pos=(-.05, .66, .30), yaw=-.22, **WOW, open=.28, gx=-.4)
S2 = dict(REST, ty=10, pos=(.62, .66, .05), yaw=-.30, **WOW, open=.22, gx=-.4)
S3 = dict(REST, ty=3, pos=(1.22, .66, -.20), yaw=-.35, **WOW, open=.25, gx=-.4)
ME = dict(REST, ty=2, pos=(0, .62, -.42), lid=.26, low=.22, mw=.15, smile=-.15)


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=8, apr=.022); a = b = c0 = d0 = None; p = {}; s = sc.update; g = lambda k: t - T[k]
    def cam(c, tg, fov=1.54, foc=None): s(cam=c, tgt=tg, fov=fov, foc=foc or math.dist(c, tg) - .4)
    away = dict(pos=(0, -9, 0)); shk = lambda k: jitter(k, n * 3 + 17, 3.2) if k else None

    if t < T["coin"]:                                                                      # warrior faces 10x army, shaking squad
        q = t / T["coin"]; a = act(t, {**SAM, "rh": (-.42, .14, .22), "re": (-.56, .22, .08)})
        a["lid"] = max(a["lid"], blink(t, 1.4, 3.6))
        b = shk(act(t, {**S1, "lh": (.30, .42, .42), "rh": (-.30, .42, .42)}))
        c0 = shk(act(t, {**S2, "lh": (.30, .42, .42), "rh": (-.30, .42, .42)}))
        d0 = shk(act(t, {**S3})); cam((.12, 1.88, 5.65 - .25 * q), (.12, 1.70, .05), 1.50, 5.3)
    elif t < T["toss"]:                                                                    # wait! watch this coin
        q = g("coin"); a = act(t, {**SAM, "pos": (-.36, .66, .28), "yaw": .28, "smile": .75, "gx": .35, "rh": (-.46, .58, .48), "re": (-.54, .24, .18), "pr": 1})
        a["open"] = talk(t, L[1], E[1]); b = act(t, {**S1, "pos": (.82, .66, .20), "gx": -.55, "open": .22}); c0 = act(t, {**S2, **away}); d0 = act(t, {**S3, **away})
        p.update(coin=(-.86, 1.94, .68, .55, .15 * math.sin(t * 3.))); cam((.08, 1.84, 4.05 - .20 * q), (.08, 1.70, .20), 1.54, 3.7)
    elif t < T["spin"]:                                                                    # heads we win! tails we lose!
        q = g("toss"); fl = ease((t - W(2, "tails")) / .35) if t > W(2, "tails") else 0.
        a = act(t, {**SAM, "pos": (.0, .66, .28), "yaw": .0, "smile": .85, "rh": (-.44, .58, .52), "re": (-.52, .26, .18), "pr": 1},
                (W(2, "tails") - .06, .2, dict(rh=(-.42, .85, .44), hp=-.18)))
        a["open"] = talk(t, L[2], E[2]); b = act(t, {**S1, **away}); c0 = act(t, {**S2, **away}); d0 = act(t, {**S3, **away})
        p.update(coin=(-.46, 1.96 + 1.15 * fl, .66, .58, t * 14. if fl > .02 else .1)); cam((-.06, 1.86, 3.35 - .15 * q), (-.06, 1.74, .28), 1.56, 3.0)
    elif t < T["land"]:                                                                    # golden coin spun high in the air...
        q = g("spin"); y = 2.68 + .32 * math.sin(q * 2.1)
        a = act(t, {**SAM, "pos": (-.62, .66, .20), "yaw": .22, "hp": -.36, "gy": .75, "brow": .6})
        b = act(t, {**S1, "pos": (.66, .66, .20), "yaw": -.22, "hp": -.38, "gy": .80, "open": .42})
        c0 = act(t, {**S2, **away}); d0 = act(t, {**S3, **away})
        p.update(coin=(.0, y, .45, .82, t * 13.)); cam((.0, 2.15, 4.15 - .15 * q), (.0, 2.10, .25), 1.52, 3.8)
    elif t < T["charge"]:                                                                  # ...and landed heads!
        q = g("land"); bo = .14 * math.exp(-q * 11.) * abs(math.sin(q * 18.))
        a = act(t, {**SAM, "pos": (-.86, .66, -.10), "yaw": .25, "smile": 1.0, "lh": (.46, .68, .44), "rh": (-.46, .68, .44)})
        b = act(t, {**S1, "pos": (.86, .66, -.10), "yaw": -.25, "smile": 1.0, "brow": .8, "open": .45, "lh": (.46, .74, .44), "rh": (-.46, .74, .44)})
        c0 = act(t, {**S2, **away}); d0 = act(t, {**S3, **away})
        p.update(coin=(.0, 1.48 + bo, .85, .82, .12)); cam((.0, 1.82, 3.85 - .15 * q), (.0, 1.66, .35), 1.54, 3.4)
    elif t < T["after"]:                                                                   # fearless tiny squad charged forward and won!
        q = g("charge"); k = ease(q / (T["after"] - T["charge"])); dx = mix(-1.45, 1.95, k)
        hp_b = lambda ph: .10 * abs(math.sin(t * 11. + ph))
        a = act(t, {**SAM, "pos": (dx + .80, .66 + hp_b(0), .30), "yaw": .82, "smile": .95, "brow": -.2, "lh": (.46, .58, .44), "rh": (-.42, .42, .46)})
        b = act(t, {**S1, "pos": (dx + .02, .66 + hp_b(1), .20), "yaw": .82, "smile": .95, "brow": -.1, "open": .35, "lh": (.46, .60, .44)})
        c0 = act(t, {**S2, "pos": (dx - .76, .66 + hp_b(2), -.05), "yaw": .82, "smile": .95, "lh": (.46, .56, .44)})
        d0 = act(t, {**S3, "pos": (dx - 1.52, .66 + hp_b(3), -.30), "yaw": .82, "smile": .95})
        for x0, ph in ((a, 0), (b, 1), (c0, 2), (d0, 3)): x0["roll"] = .05 * math.sin(t * 11. + ph)
        cam((.0, 1.84, 5.45 - .12 * q), (.0, 1.66, .05), 1.50, 5.1)
    elif t < T["flip"]:                                                                    # "Nobody can change destiny!" attendant gasped
        q = g("after")
        a = act(t, {**SAM, "pos": (.74, .66, .20), "yaw": -.35, "smile": .90, "lid": .42, "gx": -.5, "rh": (-.36, .44, .44)})
        b = act(t, {**S1, "pos": (-.74, .66, .25), "yaw": .35, **WOW, "smile": .5, "gx": .5, "lh": (.34, .46, .48), "rh": (-.34, .46, .48)})
        b["open"] = talk(t, L[5], W(5, "attendant")); c0 = act(t, {**S2, **away}); d0 = act(t, {**S3, **away})
        p.update(coin=(.22, 1.48, .62, .48, .15)); cam((.0, 1.84, 4.25 - .16 * q), (.0, 1.70, .20), 1.54, 3.85)
    elif t < T["punch"]:                                                                   # "Indeed not," warrior slowly flipping coin over
        q = g("flip"); fl = ease((t - W(6, "slowly")) / 1.45) if t > W(6, "slowly") else 0.
        a = act(t, {**SAM, "pos": (.46, .66, .15), "yaw": -.22, "smile": 1.0, "lid": .42, "brow": .4, "gx": -.4, "rh": (-.42, .56, .52), "re": (-.50, .26, .18), "pr": 1})
        a["open"] = talk(t, L[6], W(6, "warrior") + .15); b = act(t, {**S1, **away}); c0 = act(t, {**S2, **away}); d0 = act(t, {**S3, **away})
        p.update(coin=(-.34, 1.72, .90, .78, .15 + 1.35 * fl)); cam((.05, 1.84, 3.45 - .16 * q), (.02, 1.72, .35), 1.56, 2.9)
    elif t < T["today"]:                                                                   # Both sides were heads! -> 180 deg flip reveals 2nd smiling face!
        q = g("punch"); ang = mix(1.50, math.pi, ease(min(1., q / .95)))
        a = act(t, {**SAM, "pos": (-.92, .66, -.05), "yaw": .30, "smile": 1.0, "lid": .46, "brow": .45, "gx": .3})
        b = act(t, {**S1, "pos": (.92, .66, -.05), "yaw": -.30, **WOW, "open": .62, "gx": -.35, "lh": (.34, .34, .44), "rh": (-.34, .34, .44)})
        b["lid"] = blink(t, E[7] + .95); c0 = act(t, {**S2, **away}); d0 = act(t, {**S3, **away})
        p.update(coin=(.0, 1.54, .95, .86, ang)); cam((.0, 1.84, 4.15 - .16 * q), (.0, 1.66, .30), 1.54, 3.5)
    else:                                                                                  # ---- today: sofa decision -> flip heads on both sides ----
        s(scn=1)
        if t < T["show"]:
            q = g("today"); s(phone=1)
            a = act(t, {**ME, "lh": (.26, .42, .44), "rh": (-.16, .34, .46), "le": (.52, .16, .18), "re": (-.48, .18, .22), "gy": -.45, "hp": .12, "brow": .65, "smile": -.45})
            a["lid"] = blink(t, L[8] + .8); cam((.0, 1.76, 4.35 - .18 * q), (.0, 1.54, -.35), 1.54, 4.0)
        elif t < T["close"]:
            q = g("show"); s(phone=2); p.update(phoff=(.44, .56, .10))
            fl = ease((t - W(9, "either")) / .95) if t > W(9, "either") else 0.
            a = act(t, {**ME, "smile": .88, "lid": .35, "brow": .4, "lh": (.44, .50, .44), "le": (.54, .22, .18), "pl": 1, "rh": (-.30, .10, .44)})
            a["lid"] = max(a["lid"], blink(t, L[9] + 1.0))
            p.update(coin=(.60, 1.74, .12, .60, math.pi * fl)); cam((.0, 1.76, 4.20 - .16 * q), (.0, 1.54, -.30), 1.54, 3.85)
        else:
            q = g("close"); g_end = E[10] + .55; s(phone=2); p.update(phoff=(.44, .56, .10))
            fl = ease((t - g_end) / .75) if t > g_end else 0.
            a = act(t, {**ME, "smile": .96, "lid": .32, "brow": .45, "lh": (.44, .50, .44), "le": (.54, .22, .18), "pl": 1},
                    (W(10, "scary"), .28, dict(hr=.09)),
                    (g_end, .25, dict(hr=0, brow=.8, lid=.05, smile=1.0)),
                    (g_end + .8, .28, dict(brow=.45, lid=.38, smile=1.0)))
            a["lid"] = max(a["lid"], blink(t, L[10] + .5, g_end + 1.5))
            p.update(coin=(.64, 1.66, .10, .58, math.pi * (1 + fl)))
            c0_cam, tg, fv = END_CAM; k = 1 - ease(q / 2.2); cam((c0_cam[0], c0_cam[1], c0_cam[2] - .20 * k), tg, fv, 4.3)
    J = [jitter(x, n + 50 * i) if x else None for i, x in enumerate((a, b, c0, d0))]
    return crew(sc, *J, **p)


def cover():
    a = act(10, {**SAM, "pos": (-.92, .66, -.05), "yaw": .30, "smile": 1.0, "lid": .44, "brow": .45, "gx": .3})
    b = act(10, {**S1, "pos": (.92, .66, -.05), "yaw": -.30, **WOW, "open": .62, "gx": -.35, "lh": (.34, .34, .44), "rh": (-.34, .34, .44)})
    return crew(dict(time=10.1, scn=8, apr=.012, cam=(.0, 1.84, 4.10), tgt=(.0, 1.68, .30), fov=1.54, foc=3.5),
                a, b, None, None, coin=(.0, 1.56, .95, .86, 3.12))


def ambience(sr):
    """wind & drums before battle, bright coin ping + spin flutter, marching footsteps, dramatic flip chime, sofa quiet & closing bells."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(62); out = np.zeros(N); pan = np.zeros((N, 2))
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.2): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g, x=0.):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: k = np.arange(m) / sr; v = g * fn(k); pan[i:i + m, 0] += v * (1 - .6 * x); pan[i:i + m, 1] += v * (1 + .6 * x)
    bell = lambda f, d: (lambda x: (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * d) * np.minimum(x / .004, 1))
    foot = lambda x: np.sin(2 * np.pi * 115 * x) * np.exp(-x * 32) + .25 * rg.standard_normal(len(x)) * np.exp(-x * 110)
    ping = lambda f: (lambda x: (np.sin(2 * np.pi * f * x) + .4 * np.sin(2 * np.pi * f * 2.41 * x)) * np.exp(-x * 8.5) * np.minimum(x / .002, 1))
    out += noise(180, 620) * env(0, T["coin"], .3) * .018
    hit(W(1, "coin"), .7, ping(1760), .028, -.2)
    hit(W(2, "tails"), .8, ping(2093), .030, -.1)
    hit(T["spin"] + .2, .6, ping(2349), .022, 0.)
    hit(T["land"], .9, bell(1318, 4.0), .032, 0.)
    q = T["charge"] + .1
    while q < T["after"] - .25: hit(q, .12, foot, .12); q += math.pi / 11.
    hit(W(6, "slowly"), .7, ping(1568), .022, 0.)
    for i, f in enumerate((988, 1318, 1568)): hit(T["punch"] + .2 + i * .10, 1.2, bell(f, 3.2), .026, 0.)
    out += noise(60, 320) * env(T["today"], DUR + 1) * .022
    hit(W(9, "either"), .8, ping(1975), .024, .3)
    for i, f in enumerate((1046, 1318, 1568, 2093)): hit(E[10] + .55 + i * .1, 1.4, bell(f, 3.2), .022)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1) + pan
