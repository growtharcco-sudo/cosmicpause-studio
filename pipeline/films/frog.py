"""3D film "The frog in the well": camera and character animation, timed to the voice. frame(t) -> uniforms for frog3d.metal."""
import math
from timing import LINES, WORDS, DUR
SHADER = "frog3d.metal"
KEYS = dict(time=0, scn=0, cam=(0, 1, 4), tgt=(0, 0, 0), fov=1.7, foc=4, apr=0, roll=0, frog=(0, .66, 0), froga=0, hop=0, gape=0, blink=0, puff=0, turt=(0, 0, 0), turta=0,
            walk=0, reach=0, nod=0, troll=0, pers=(0, -2.12, -.1), persa=0, slump=1, phone=0, heart=0, suna=.8, sune=.6, coast=0, storm=0, shaft=0, pgaze=0, depth=0, fsc=1.,
            splash=0, expo=1., onf=1, ont=0, onp=0, dusk=0, boat=0, ftilt=0, ring=0)
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, d=None): return next((w["t"] for w in WORDS if w["line"] == line and key in w["w"].lower()), d)
def sm(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
def mix(a, b, k): return tuple(p + (q - p) * k for p, q in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * k
def dist(a, b): return math.dist(a, b)
def blinks(t, *ts): return max([0] + [max(0, 1 - abs(t - b) / .09) for b in ts])
def arc(a, b, k, h): q = mix(a, b, k); return (q[0], q[1] + h * math.sin(math.pi * k), q[2])

T = dict(rim=L[1] - .35, come=L[2] - .15, try_=L[3] - .25, tell=L[4] - .3, sea=W(4, "sea", L[4] + 1.9) - .45, deep=L[5] - .2, flood=L[6] - .3, dry=W(6, "drought", L[6] + 1.9) - .35,
         hush=L[7] - .3, today=L[8] - .45, rise=L[9] + .3, out=L[11] - .3, shore=L[12] - .35)
CUTS = [T[k] for k in ("rim", "come", "try_", "tell", "sea", "deep", "flood", "hush", "today", "shore")]
SEAL_T = E[-1] + .5; ENSO = (540, 850, 440); COVER_T = 8.75
LEDGE = (-.70, -1.345, -.34); RIM = (-.98, .665, .52); GOLDEN = dict(dusk=.62, suna=-.9, sune=.42)


def frame(t):
    k = dict(KEYS, time=t); s = lambda **q: k.update(q)
    if t < T["rim"]:                                                                       # inside the well: he leaps out of the water, looks around, then up to the rim
        j1 = min(1, max(0, (t + .28) / .75)); up = min(1, max(0, (t - T["rim"] + .75) / .8)); p = arc((.25, -2.25, .15), LEDGE, j1, .55); p = mix(p, (-.55, 1.2, .1), up * up)
        look = .85 + .35 * sm(1.0, 1.4, t) - .55 * sm(1.9, 2.3, t); c = mix((.50, -1.62, .60), (.34, -1.36, .74), sm(0, T["rim"], t))
        tg = mix((-.46, -1.2, -.2), (-.5, .2, -.1), up ** 2 * .8)
        s(cam=c, tgt=tg, fov=1.35, frog=p, froga=look, ftilt=.5 * (1 - j1) + .9 * up, hop=max(math.sin(math.pi * j1) ** .6 if j1 < 1 else 0, sm(0, .3, up)), puff=.5 + .5 * math.sin(t * 9) if 0 < j1 >= 1 else 0,
          blink=blinks(t, .95, 1.75), shaft=.20, suna=1.0, sune=1.17, splash=1.3 * math.exp(-max(0, t) * .8), foc=dist(c, p), apr=.010, expo=1.0)
    elif t < T["come"]:                                                                    # golden meadow: he boasts, the turtle walks up
        e = (t - T["rim"]) / (T["come"] - T["rim"]); c = mix((-.30, 1.75, 5.3), (-.22, 1.45, 4.5), sm(0, 1, e)); walk = sm(-.2, .75, e)
        s(cam=c, tgt=(-.05, .72, -.35), fov=1.62, frog=(RIM[0], RIM[1] + .03 * abs(math.sin(t * 5)) * (1 - e), RIM[2]), froga=2.35 - .5 * sm(.0, .15, e), puff=.9 * abs(math.sin(t * 4.2)), ftilt=.12, blink=blinks(t, T["rim"] + 1.1, T["rim"] + 2.9),
          ont=1, turt=mix((1.7, 0, -3.9), (.95, 0, -2.55), walk), turta=-.42, walk=t * .9 if e < .74 else 0, nod=.05 * math.sin(t * 2), foc=dist(c, RIM) + .3, apr=.016, **GOLDEN)
    elif t < T["try_"]:                                                                    # close on the proud frog
        e = (t - T["come"]) / (T["try_"] - T["come"]); hp = max(0, math.sin((t - T["come"]) * 7.5)) * (1 if t < T["come"] + .85 else 0); f = (RIM[0], RIM[1] + .16 * hp, RIM[2]); c = mix((-.38, 1.0, 1.85), (-.45, .96, 1.62), e)
        s(cam=c, tgt=(-.94, .90, .52), fov=1.5, frog=f, froga=.75, hop=.55 * hp, gape=.75 * abs(math.sin((t - T["come"]) * 8)) * (1 - sm(1.0, 1.15, t - T["come"])), blink=blinks(t, T["come"] + 1.2), foc=dist(c, f), apr=.014, **GOLDEN)
    elif t < T["tell"]:                                                                    # the turtle tries, one leg in, stuck; it rocks and the frog watches
        e = t - T["try_"]; n = T["tell"] - T["try_"]; r = sm(.7, 1.7, e); stuck = sm(1.8, 2.3, e); c = mix((-.65, 1.95, 2.35), (-.42, 1.62, 2.0), sm(0, n, e))
        s(cam=c, tgt=(-.06, .74, -.75), fov=1.30, frog=(-.92, .665, -.66), froga=1.9, blink=blinks(t, T["try_"] + 1.6, T["try_"] + 3.1), ont=1, turt=(.04, .42 * r, -2.2 + .36 * r), turta=0, walk=t * .9 if e < .7 else 0, reach=r,
          troll=.10 * stuck * math.sin(t * 13) * math.exp(-((e - 2.7) ** 2) * .5), nod=-.05 * r + .07 * stuck * math.sin(t * 6.5), foc=3.2, apr=.012, **GOLDEN)
    elif t < T["sea"]:                                                                     # it backs out and leans in to tell him
        e = (t - T["tell"]) / (T["sea"] - T["tell"]); c = mix((-.95, 1.22, .75), (-.62, 1.18, .45), sm(0, 1, e))
        s(cam=c, tgt=(.22, .92, -1.35), fov=1.62, onf=0, ont=1, turt=(.2, .1 * (1 - sm(0, .6, e)), -2.55 - .1 * e), turta=-.25, nod=.10 + .05 * math.sin(t * 5), foc=dist(c, (.15, .95, -1.2)), apr=.018, **GOLDEN)
    elif t < T["deep"]:                                                                    # the sea
        e = (t - T["sea"]) / (T["deep"] - T["sea"]); s(scn=1, onf=0, cam=(-3.5 + .4 * e, .75 + 1.5 * sm(0, 1, e), -9 + 9 * e), tgt=(-3.4, 1.0 + .9 * e, 30), fov=1.15, dusk=1, suna=-.02, sune=.10, expo=.95, roll=.02 * (1 - e))
    elif t < T["flood"]:                                                                   # down, and no bottom
        e = (t - T["deep"]) / (T["flood"] - T["deep"]); a = -2.35 + .5 * e
        s(scn=2, onf=0, ont=1, cam=(-1.5 + .7 * e, .35 + .7 * e, 4.7 - .5 * e), tgt=(.42, .25 - .25 * e, .1), fov=1.40, turt=(0, .25 - .5 * e, 0), turta=.95, troll=.10 * math.sin(t * 1.5), walk=t * .55, nod=-.18, depth=sm(.05, 1.0, e) * .93, expo=1.05)
    elif t < T["hush"]:                                                                    # flood, then drought: the same waterline
        d = sm(T["dry"], T["dry"] + .7, t); e = (t - T["flood"]) / (T["hush"] - T["flood"]); c = mix((-.2, 1.5, -2.6), (.25, 1.35, -1.4), e)
        s(scn=1, onf=0, cam=c, tgt=(2.0, 1.55, 8), fov=1.35, storm=1 - d, dusk=.85 * d, suna=-.12, sune=.42 - .19 * d, expo=1 - .05 * d, roll=.02 * math.sin(t * 1.2) * (1 - d))
    elif t < T["today"]:                                                                   # the frog has nothing to say
        e = t - T["hush"]; c = mix((-.62, 1.02, 1.55), (-.72, 1.0, 1.24), sm(0, 2.8, e)); f = RIM
        s(cam=c, tgt=(-.97, .945, .52), fov=1.45, frog=f, froga=.42, gape=.85 * sm(.1, .5, e), blink=blinks(e, .75, 1.0, 2.2), foc=dist(c, (f[0], .95, f[2] + .12)), apr=.010, **GOLDEN)
    elif t < T["shore"]:                                                                   # today: a well with a phone in it; the camera climbs out, and there is the sea
        r = sm(T["rise"], T["out"] - .5, t); o = sm(T["out"], T["shore"] - .1, t); z = sm(T["today"], T["rise"] + .4, t); P = (0, -2.05, -.12)
        c = mix((.40, -1.12, .72), (.50, -1.02, .76), z); c = mix(c, (.12, 2.35, -.62), r); c = (c[0] + .32 * math.sin(math.pi * r) * -.6, c[1], c[2]); c = mix(c, (0, 3.0, -3.3), o)
        g = mix((.02, -1.38, .12), (0, -1.45, 0), z); g = mix(g, (0, -1.9, .05), r); g = mix(g, (0, 1.9, 8), o)
        s(cam=c, tgt=g, fov=mix(mix(.98, .90, z), 1.25, r), onf=0, onp=1, pers=P, persa=.35, slump=1, phone=1 - .6 * o, heart=sm(L[9] - .2, L[9] + .4, t) * (1 - sm(T["out"] - .1, T["out"] + .5, t)), coast=1, dusk=1, suna=.02, sune=.10 + .0 * o,
          expo=1.25 - .28 * o, foc=dist(c, (0, -1.4, .1)), apr=.008 * (1 - r))
    else:                                                                                  # on the edge, looking out; the frog comes to sit beside them
        e = t - T["shore"]; n = DUR - T["shore"]; h0 = L[13] - .15; u = min(1, max(0, (t - h0) / .7)); F0, F1 = (1.13, .665, -.1), (.60, .665, .98); c = mix((.10, 1.42, -2.35), (-.04, 1.72, -3.75), sm(0, n * .8, e))
        s(cam=c, tgt=(.04, 1.40, 2), fov=1.5, onp=1, pers=(-.13, .635, .97), persa=0, slump=.05, pgaze=1, onf=1 if t > h0 - 1.2 else 0, frog=arc(F0, F1, u, .5), froga=-.45 * (1 - u) - .12, hop=math.sin(math.pi * u) ** .7 if 0 < u < 1 else 0, blink=0,
          coast=1, dusk=1, suna=.0, sune=.085, foc=dist(c, (0, 1.2, .97)), apr=.008)
    v = [k[q] for q in KEYS]; out = []
    for q in v: out += list(q) if isinstance(q, tuple) else [float(q)]
    return out


def ambience(sr):
    """quiet natural sound under the voice: splash, sea, underwater, rain."""
    import numpy as np; from scipy.signal import butter, sosfilt
    n = int(DUR * sr); t = np.arange(n) / sr; g = np.random.default_rng(5); S = lambda a, b: (lambda x: x * x * (3 - 2 * x))(np.clip((t - a) / (b - a), 0, 1))
    def band(lo, hi, seed): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), np.random.default_rng(seed).standard_normal((n, 2)), axis=0)
    env = lambda a, b, f=.35: S(a - f, a + f) * (1 - S(b - f, b + f)); swell = .6 + .4 * np.sin(t * 2 * np.pi / 5.2)
    sea = band(180, 1500, 1) * ((env(T["sea"], T["deep"]) + .8 * env(T["dry"], T["hush"]) + .85 * env(T["out"], DUR + 1)) * swell)[:, None] * .075
    deep = band(40, 220, 2) * env(T["deep"], T["flood"])[:, None] * .20; rain = band(900, 7000, 3) * env(T["flood"], T["dry"] + .3)[:, None] * .055
    spl = band(400, 5000, 4) * (np.exp(-np.maximum(t - .02, 0) * 7) * S(0, .02) + .35 * np.exp(-np.maximum(t - .5, 0) * 30) * S(.48, .5))[:, None] * .13
    wind = band(200, 700, 6) * env(T["rim"], T["sea"])[:, None] * .022
    return sea + deep + rain + spl + wind
