"""Grand Finale Outro for '5 Funny Zen Stories' anthology. Master (0) in temple (0) -> sofa viewer (7) inside final white circle + red seal."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, crew, ease, jitter
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def talk(t, a, b, o=0): return .24 + .64 * abs(math.sin(t * 11.7 + o + 1.6 * math.sin(t * 5.2 + o))) if a - .02 <= t <= b else 0.
T = dict(close=L[1] - .25)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
END_CAM = ((.0, 1.72, 4.55), (.0, 1.54, -.2), 1.52); MID = (0., 1.54, -.2)
def project(cam, tgt, fov, p):
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, MID); ENSO = (round(_x), round(_y), 430)

LAP = dict(lh=(.14, .02, .50), rh=(-.14, .02, .50), le=(.50, .16, .16), re=(-.50, .16, .16))
REST = dict(lh=(.34, .06, .34), rh=(-.34, .06, .34), le=(.52, .16, .18), re=(-.52, .16, .18), pl=0, pr=0)
MA = dict(LAP, ty=0, pos=(.0, .30, .05), yaw=.0, lid=.24, low=.20, brow=.3, mw=.15, smile=.92)
ME = dict(REST, ty=7, pos=(0, .62, -.42), lid=.24, low=.20, mw=.15, smile=.95)


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=0, apr=.022); p = {}; s = sc.update; g = lambda k: t - T[k]
    def cam(c, tg, fov=1.54, foc=None): s(cam=c, tgt=tg, fov=fov, foc=foc or math.dist(c, tg) - .4)
    if t < T["close"]:
        q = t / T["close"]
        a = act(t, MA, (L[0] + .5, .35, dict(hr=.06, brow=.5, smile=1.0)))
        a["open"] = talk(t, L[0], E[0]); a["lid"] = max(a["lid"], blink(t, 1.5))
        p.update(halos=[(.0, 2.15, .05, .72)])
        cam((.0, 1.52, 3.65 - .22 * q), (.0, 1.38, .0), 1.54, 3.3)
    else:
        q = g("close"); g_end = E[1] + .55; s(scn=1, phone=2); p.update(phoff=(.44, .56, .10))
        a = act(t, {**ME, "brow": .4}, (L[1] + .4, .3, dict(hr=.08)), (g_end, .25, dict(hr=0, smile=1.0, brow=.6)))
        a["lid"] = max(a["lid"], blink(t, L[1] + .4, g_end + 1.3))
        p.update(halos=[(.0, 2.52, -.42, .72)])
        c0_cam, tg, fv = END_CAM; k = 1 - ease(q / 2.2); cam((c0_cam[0], c0_cam[1], c0_cam[2] - .20 * k), tg, fv, 4.3)
    return crew(sc, jitter(a, n), None, **p)


def cover():
    a = act(10, {**ME, "smile": 1.0, "brow": .6})
    return crew(dict(time=10.1, scn=1, phone=2, apr=.012, cam=(.0, 1.72, 4.55), tgt=(.0, 1.54, -.2), fov=1.52, foc=4.3), a, None, phoff=(.44, .56, .10), halos=[(.0, 2.52, -.42, .76)])


def ambience(sr):
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(67); out = np.zeros(N)
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.2): return S(a - f, a + f) * (1 - S(b - f, b + f))
    noise = lambda lo, hi: sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    bell = lambda f, d: (lambda x: (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * d) * np.minimum(x / .004, 1))
    out += noise(60, 320) * env(T["close"], DUR + 1) * .022
    for i, f in enumerate((1046, 1318, 1568, 2093)):
        i0 = int((E[1] + .55 + i * .10) * sr); m = min(int(1.4 * sr), N - i0)
        if m > 0: k = np.arange(m) / sr; out[i0:i0 + m] += .022 * bell(f, 3.2)(k)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1)
