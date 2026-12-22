"""Clay puppets for clay3d.metal: the uniform layout, a pose book and a tiny acting helper. Films import this."""
import math
KEYS = dict(time=0, scn=0, cam=(0, 1.6, 5), tgt=(0, 1.2, 0), fov=1.7, foc=5, apr=.03, roll=0, hell=0, heav=0, expo=1, seed=0, swon=0, swp=(.34, .14, .44), swd=(.09, -.28, -.96), steam=0,
            thumb=.3, pfire=0, pbloom=0, phone=0, flcx=-.92, flcz=.05, glow=0, bub=1,
            night=0, moonr=0, lamp=0, lampp=(0, 0, 0), aux=0, cloth=0)
PUP = dict(pos=(0, .62, 0), yaw=0, lean=0, roll=0, hy=0, hp=0, hr=0, gx=0, gy=0, lid=.25, low=.25, brow=0, ang=0, smile=0, open=0, mw=.17, tw=0, cheek=0,
           le=(.50, .18, .10), lh=(.42, -.02, .36), re=(-.50, .18, .10), rh=(-.42, -.02, .36), pl=0, pr=0, flush=0, ty=-1)
N_SCENE = 40
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def pop(x):                                              # quick move with a small overshoot, like a hand-posed puppet
    x = min(1, max(0, x)); return 1 - (1 - x) ** 3 * math.cos(x * 7.5)
def mix(a, b, k): return tuple(p + (q - p) * k for p, q in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * k
def act(t, base, *moves):
    """moves: (start, seconds, {changes}[, curve]); each one blends the pose towards its changes."""
    d = dict(PUP); d.update(base)
    for m in moves:
        k = (m[3] if len(m) > 3 else pop)((t - m[0]) / m[1]) if t > m[0] else 0
        if k:
            for q, v in m[2].items(): d[q] = v if q in ("pl", "pr", "ty") else mix(d[q], v, k)
    return d
def blink(t, *ts): return max([0] + [max(0., 1 - abs(t - b) / .13) for b in ts])
def h(n): return math.modf(math.sin(n * 127.1) * 43758.5453)[0]
def jitter(d, n, a=1.):                                  # the tiny shake of a puppet touched between frames
    d = dict(d); d["hy"] += .010 * a * h(n + .1); d["hp"] += .008 * a * h(n + .2); d["roll"] += .004 * a * h(n + .3)
    for q, s in (("lh", .4), ("rh", .5)): d[q] = tuple(v + .006 * a * h(n + s + i) for i, v in enumerate(d[q]))
    return d
def flat(d, n=0):
    o = []
    for v in d.values(): o += list(v) if isinstance(v, tuple) else [float(v)]
    return o + [0.] * max(0, n - len(o))
def uniforms(scene, a=None, b=None):
    d = dict(KEYS); d.update(scene); return flat(d, N_SCENE) + flat(a or PUP) + flat(b or PUP)
