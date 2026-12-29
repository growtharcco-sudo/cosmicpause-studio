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

# props for sets 6 (cliff) and 7 (office): they live in the slot of puppet b, so b must stay empty there
TIGER = dict(pos=(0, -99, 0), yaw=0, pitch=0, mouth=0, stride=0, gx=0, gy=0, lid=.12, hy=0)
def rot(x, y, a): return math.cos(a) * x - math.sin(a) * y, math.sin(a) * x + math.cos(a) * y
def world(d, v):                                         # a point of the upper body of pose d, in world space
    x, y, z = v; x, y = rot(x, y, -d["roll"]); y, z = rot(y, z, d["lean"]); x, z = rot(x, z, -d["yaw"]); return tuple(p + q for p, q in zip(d["pos"], (x, y, z)))
def local(d, p):                                         # the inverse of world()
    x, y, z = (q - o for q, o in zip(p, d["pos"])); x, z = rot(x, z, d["yaw"]); y, z = rot(y, z, -d["lean"]); x, y = rot(x, y, d["roll"]); return x, y, z
def props(berry=(0, 0, 0), bs=0, grip=(0, 0, 0), chew=0, ta=None, tb=None, mice=0, plant=1, clock=0):
    return dict(berry=berry, bs=bs, grip=grip, chew=chew, **{"a_" + k: v for k, v in {**TIGER, **(ta or {})}.items()}, **{"b_" + k: v for k, v in {**TIGER, **(tb or {})}.items()}, mice=mice, plant=plant, clock=clock, z1=0, z2=0, ty=-1)

# sets 8 (village) and 9 (street by day), and the hut (3): up to four puppets (hut: four=1, with a low step at the back), a baby, a bowl and speech bubbles. Types 12 to 15 are seated monks: round, thin, wide, small
def crew(scene, a=None, b=None, c=None, d=None, baby=(0, 0, 0), size=0, byaw=0, broll=0, cry=0, sleep=0, bowl=(0, 0, 0), bowls=0, bub5=(0, 0, 0, 0, 0), four=0, pipe=(0, 0, 1, 0), bump=0, stars=0, stone=(0, 0, 0, 0, 0), sizes=(1, 1, 1, 1), zzz=(0, 0, 0, 0), phoneb=0, hearts=(), temper=(0, 0, 0, 0, 0, 0, 0, 0), phoff=(0, 0, 0), ding=0, key=(0, 0, 0, 0), card=(0, 0, 0, 0, 0), coins=(0, 0, 0, 0), sack=(0, 0, 0, 0), halos=(), coin=(0, 0, 0, 0, 0), gourd=(0, 0, 0, 0, 0)):
    return uniforms(scene, a, b) + flat(c or PUP) + flat(d or PUP) + flat(dict(baby=baby, size=size, byaw=byaw, broll=broll, cry=cry, sleep=sleep, bowl=bowl, bowls=bowls, bub5=bub5, four=four, pipe=pipe, bump=bump, stars=stars, stone=stone, sizes=sizes, zzz=zzz, phoneb=phoneb, hearts=tuple(v for q in (list(hearts) + [(0, 0, 0, 0)] * 5)[:5] for v in q), temper=temper, phoff=phoff, ding=ding, key=key, card=card, coins=coins, sack=sack, halos=tuple(v for q in (list(halos) + [(0, 0, 0, 0)] * 3)[:3] for v in q), coin=coin, gourd=gourd))   # pipe: (1 puppet a / 2 puppet b, direction in the upper body's frame)
