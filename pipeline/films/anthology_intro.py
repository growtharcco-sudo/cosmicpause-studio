"""Host Intro for '5 Funny Zen Stories' anthology. Old master (0) warmly welcomes viewers in temple (0) with no closing seal (SEAL_T=999)."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, crew, ease, jitter
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def talk(t, a, b, o=0): return .24 + .64 * abs(math.sin(t * 11.7 + o + 1.6 * math.sin(t * 5.2 + o))) if a - .02 <= t <= b else 0.
T = dict(sofa=L[1] - .2, ch1=L[2] - .2)
CUTS = list(T.values()); SEAL_T = 999.0
TITLE = dict(rows=[("FIVE", (244, 232, 206)), ("TALES", (242, 186, 68))], t0=0.0, t1=T["sofa"] - .1, y=205)
END_CAM = ((.0, 1.50, 3.35), (.0, 1.34, .0), 1.52)
ENSO = (540, 960, 430)

LAP = dict(lh=(.14, .02, .50), rh=(-.14, .02, .50), le=(.50, .16, .16), re=(-.50, .16, .16))
MA = dict(LAP, ty=0, pos=(.0, .30, .05), yaw=.0, lid=.24, low=.20, brow=.3, mw=.15, smile=.85)


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=0, apr=.022); p = {}; s = sc.update; g = lambda k: t - T[k]
    def cam(c, tg, fov=1.54, foc=None): s(cam=c, tgt=tg, fov=fov, foc=foc or math.dist(c, tg) - .4)
    if t < T["sofa"]:
        q = t / T["sofa"]
        a = act(t, MA, (L[0] + .4, .35, dict(lh=(.34, .36, .48), le=(.48, .22, .18), pl=1, brow=.5)))
        a["open"] = talk(t, L[0], E[0]); a["lid"] = max(a["lid"], blink(t, 1.8))
        cam((.0, 1.62, 4.10 - .25 * q), (.0, 1.46, .0), 1.54, 3.7)
    elif t < T["ch1"]:
        q = g("sofa")
        a = act(t, {**MA, "smile": .95, "brow": .5, "lh": (.34, .36, .48), "rh": (-.34, .36, .48), "le": (.48, .22, .18), "re": (-.48, .22, .18)})
        a["open"] = talk(t, L[1], E[1]); a["lid"] = max(a["lid"], blink(t, L[1] + .8))
        cam((.0, 1.52, 3.35 - .20 * q), (.0, 1.38, .0), 1.56, 3.1)
    else:
        q = g("ch1")
        a = act(t, {**MA, "smile": 1.0, "brow": .6, "rh": (-.38, .48, .52), "re": (-.48, .24, .18), "pr": 1})
        a["open"] = talk(t, L[2], E[2]); p.update(hearts=[(.68, 2.05, .15, .62)])
        cam((.0, 1.48, 2.95 - .15 * q), (.0, 1.36, .0), 1.58, 2.75)
    return crew(sc, jitter(a, n), None, **p)


def cover():
    a = act(10, {**MA, "smile": 1.0, "brow": .6, "rh": (-.38, .48, .52), "re": (-.48, .24, .18), "pr": 1})
    return crew(dict(time=10.1, scn=0, apr=.012, cam=(.0, 1.54, 3.35), tgt=(.0, 1.40, .0), fov=1.54, foc=3.1), a, None, hearts=[(.68, 2.05, .15, .68)])


def ambience(sr):
    import numpy as np
    N = int(DUR * sr); t = np.arange(N) / sr; out = np.zeros(N)
    bell = lambda f, d: (lambda x: (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * d) * np.minimum(x / .004, 1))
    for i, f in enumerate((784, 988, 1175)):
        i0 = int((.2 + i * .12) * sr); m = min(int(1.6 * sr), N - i0)
        if m > 0: k = np.arange(m) / sr; out[i0:i0 + m] += .022 * bell(f, 2.5)(k)
    for i, f in enumerate((1046, 1318)):
        i0 = int((L[2] + i * .1) * sr); m = min(int(1.4 * sr), N - i0)
        if m > 0: k = np.arange(m) / sr; out[i0:i0 + m] += .024 * bell(f, 3.0)(k)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1)
