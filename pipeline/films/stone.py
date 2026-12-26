"""Clay film "Heavy head?" (The Stone Mind, 101 Zen Stories, 76). The old teacher (0) and four traveling monks (12 to 15) with a very big stone; today: someone (2) who carries one around too."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, crew, ease, jitter, local, mix, pop
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and w["w"].lower().strip('".,?!:') == key][n]
def talk(t, a, b, o=0): return .22 + .66 * abs(math.sin(t * 11.3 + o + 1.7 * math.sin(t * 5.1 + o))) if a - .02 <= t <= b else 0.
DROP = round(W(6, "heavy") * STEP + .4) / STEP; DOWN = round((W(11, "down") + .10) * STEP) / STEP
T = dict(point=L[1] - .2, ask=L[2] - .2, sure=L[3] - .25, mind=L[4] - .2, look=L[5] - .2, head=L[6] - .2, squash=E[6] + .28, today=L[7] - .25, phone=L[8] - .2, tues=W(8, "last") - .1, carry=L[9] - .2, win=L[10] - .3, put=L[11] - .25, close=L[12] - .5)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
TITLE = dict(rows=[("HEAVY", (244, 232, 206)), ("HEAD?", (238, 92, 62))], t0=0.0, t1=T["point"] - .1, y=205)
MOON = (0., 5.0, -4.7); END_CAM = ((.0, 1.25, 6.6), (.0, 2.78, 0), 1.42); MR = 1.30
def project(cam, tgt, fov, p):
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, MOON); ENSO = (round(_x), round(_y), round(_s * MR * 1.30))

SIT = dict(lh=(.12, .02, .50), rh=(-.12, .02, .50), le=(.50, .16, .16), re=(-.50, .16, .16), lid=.25, low=.25, smile=.2, mw=.14)
A = dict(SIT, ty=12, pos=(-1.02, .30, .85), yaw=.45); B = dict(SIT, ty=13, pos=(1.02, .30, .85), yaw=-.45, mw=.12); C = dict(SIT, ty=14, pos=(-.62, .54, -.85), mw=.17); D = dict(SIT, ty=15, pos=(.66, .54, -.85), mw=.13)
TE = dict(SIT, ty=0, lid=.42, low=.35, smile=.3, mw=.13)
WOW = dict(lid=-.05, low=0, brow=1., ang=-.3)
UPL = dict(lh=(.50, .74, .52), le=(.60, .30, .22)); UPR = dict(rh=(-.50, .74, .52), re=(-.60, .30, .22)); WIDE = dict(lh=(.72, .62, .40), le=(.64, .26, .12), rh=(-.72, .62, .40), re=(-.64, .26, .12))
ROCK = (.92, .60, -.15, .82, .3)                                                          # the big stone in the yard
KNEE = dict(lh=(.36, .10, .62), rh=(-.36, .10, .62), le=(.54, .14, .20), re=(-.54, .14, .20))
SP = dict(ty=2, pos=(0, .62, -.42), **KNEE, lid=.5, low=.35, smile=-.5, brow=.2, ang=-.6, mw=.13)
HR = .62                                                                                   # the stone on a head
def on(d, dx=0., dy=0., R=HR, h=1.70): return (d["pos"][0] + dx, d["pos"][1] + h + .70 * R + dy, d["pos"][2] + .06 + d.get("lean", 0) * 1.3)
def hold(d, st, w=.44, y=-.30):                                                            # both hands under the stone
    for q, e, sd in (("lh", "le", 1), ("rh", "re", -1)): p = local(d, (st[0] + sd * w, st[1] + y, st[2] + .10)); d[q] = p; d[e] = (sd * .66, .52 * p[1] + .30, .12)
    return d
STREET = dict(scn=5, night=1., lamp=1.5, lampp=(1.5, 2.85, -.95), moonr=MR, apr=.022)
GROUND = (1.12, .46, .62)                                                                  # where it is put down


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=8, apr=.022); a = b = d = e_ = None; p = {}; s = sc.update; g = lambda k: t - T[k]
    def c(cam, tgt, fov=1.6, foc=None): s(cam=cam, tgt=tgt, fov=fov, foc=foc or math.dist(cam, tgt) - .4)
    if t < T["point"]:                                                                     # everybody talks, nobody listens
        w = lambda o: .10 * math.sin(t * 9 + o); m = lambda o: talk(t, .12, T["point"] - .35, o)
        a = act(t, {**A, "ang": .5, "brow": .3, "open": m(0), "lh": (.46, .56 + w(0), .72), "le": (.60, .22, .30), "hr": .06}); b = act(t, {**B, "ang": .7, "brow": .2, "open": m(2.1), "rh": (-.46, .60 + w(2), .72), "re": (-.60, .22, .30), "hr": -.06})
        d = act(t, {**C, "yaw": .25, "gx": .3, "ang": .8, "brow": 0, "open": m(4.0), "lh": (.62, .62 + w(4), .42), "le": (.64, .24, .16)}); e_ = act(t, {**D, "yaw": -.25, "gx": -.3, "ang": .3, "brow": .6, "open": m(5.3), "rh": (-.60, .70 + w(5), .42), "re": (-.64, .28, .16)}); k = t / T["point"]; c((.05, 2.75, 5.75 - .35 * k), (0, 1.82, -.3), 1.53, 5.4)
    elif t < T["ask"]:                                                                     # a big stone
        q = g("point"); p.update(stone=ROCK); a = act(t, {**TE, "pos": (-.72, .54, -.75), "yaw": .20, "gx": .1}, (W(1, "points") - .15, .3, dict(lh=(.64, .48, .60), le=(.62, .46, .12), pl=2, hy=.30, gx=.45, brow=.5))); a["lid"] = max(a["lid"], blink(t, W(1, "teacher"))); a["pl"] = 2 if t > W(1, "points") - .1 else 0; c((.10, 1.70, 5.1 - .25 * q), (.02, 1.45, -.4), 1.55, 5.0)
    elif t < T["sure"]:                                                                    # inside, or outside?
        q = g("ask"); p.update(stone=(1.02, .60, -.35, .82, .3)); a = act(t, {**TE, "pos": (-.30, .54, -.75), "yaw": .10, "smile": .3}, (W(2, "inside") - .12, .3, dict(rh=(-.30, .74, .56), re=(-.60, .30, .24), hr=-.08, brow=.5)), (W(2, "outside") - .15, .3, dict(rh=(-.12, .02, .50), re=(-.50, .16, .16), lh=(.76, .56, .50), le=(.66, .26, .16), hr=.08, gx=.3, hy=.15)), (E[2] + .1, .3, dict(hy=0, gx=0, brow=.8, hr=0))); a["open"] = talk(t, L[2], E[2]); a["lid"] = max(a["lid"], blink(t, E[2] + .2)); c((.02, 1.68, 3.85 - .14 * q), (.0, 1.58, -.6), 1.58, 3.8)
    elif t < T["mind"]:                                                                    # one of them is very sure
        q = g("sure"); a = act(t, {**C, "pos": (0, .30, .5), "lid": .4, "smile": .2}, (W(3, "very") - .15, .35, dict(lid=.72, brow=.6, smile=.95, hp=-.14, lean=-.05, mw=.18))); b = act(t, {**A, "pos": (-1.15, .30, -.05), "yaw": .55, "gx": .3, "brow": .4}); d = act(t, {**B, "pos": (1.15, .30, -.05), "yaw": -.55, "gx": -.3, "brow": .4}); c((.0, 1.62, 4.2 - .14 * q), (0, 1.60, .3), 1.58, 3.5)
    elif t < T["look"]:                                                                    # it is all inside my mind
        q = g("mind"); tap = .05 * abs(math.sin(t * 9)) * (t > W(4, "inside")); a = act(t, {**C, "pos": (0, .30, .5), "lid": .6, "brow": .6, "smile": .7, "hp": -.10, "mw": .17}, (W(4, "everything") - .05, .3, dict(**WIDE, lid=.3)), (W(4, "stone") - .1, .3, dict(rh=(-.60, .52, .50), hy=.12, gx=.3)), (W(4, "inside") - .15, .3, dict(rh=SIT["rh"], re=SIT["re"], lh=(.64, 1.20, .28), le=(.76, .62, .14), hy=0, gx=0, lid=.85, smile=1.)))
        if t > W(4, "inside") + .1: a["lh"] = (a["lh"][0] - tap, a["lh"][1], a["lh"][2])
        a["open"] = talk(t, L[4], E[4]); b = act(t, {**A, "pos": (-1.15, .30, -.05), "yaw": .55, "gx": .3, "brow": .2}); d = act(t, {**B, "pos": (1.15, .30, -.05), "yaw": -.55, "gx": -.3, "brow": .6}); c((.0, 1.62, 3.75 - .06 * q), (0, 1.60, .3), 1.58, 3.1)
    elif t < T["head"]:                                                                    # he looks. and looks.
        q = g("look"); a = act(t, {**TE, "pos": (0, .54, -.75), "gx": -.1, "smile": .0, "lid": .45}, (W(5, "looks") - .1, .35, dict(gy=.50, brow=.7, lid=.18)), (E[5] - .02, .3, dict(gy=0, hr=.12, smile=.35, lid=.4))); a["lid"] = max(a["lid"], blink(t, W(5, "teacher"))); c((.03, 1.66, 2.55 - .12 * q), (.0, 1.62, -.65), 1.60, 2.75)
    elif t < T["squash"]:                                                                  # then your head must feel very ... heavy
        q = g("head"); z = t - DROP; f = max(0., 1 - (z + .25) / .25) if z < 0 else 0; k = min(1, max(0, (z + .25) / .25)); a = act(t, {**C, "pos": (-.80, .30, .25), "yaw": .30, "gx": .3, "lid": .55, "brow": .6, "smile": .9, "hp": -.08}, (DROP, .10, dict(**WOW, smile=-.6, mw=.13, open=.5, hp=.10, gx=0, gy=.5)))
        sq = math.exp(-max(0, z) * 6) * math.cos(max(0, z) * 22) if z >= 0 else 0; a["pos"] = (-.80, .30 - .05 * (z >= 0) - .05 * sq, .25)
        if z > -.25: x, y, zz = on(a); p.update(stone=(x + .02 * math.sin(t * 9) * (z > 0), y + 2.6 * (1 - k * k), zz, HR, .3))
        b = act(t, {**TE, "pos": (.86, .30, .15), "yaw": -.38, "gx": -.3, "smile": .35, "brow": .3, "lh": (.34, .46, .72), "le": (.56, .18, .30)}, (W(6, "head") - .1, .3, dict(rh=(-.44, .62, .66), re=(-.60, .24, .30), brow=.6)), (DROP, .25, dict(gy=.35, brow=.9, lid=.15))); b["open"] = talk(t, L[6], E[6]); sh = .05 * sq; c((.0, 1.90 + sh, 5.05 - .12 * q), (0, 1.98 + sh, 0), 1.52, 4.7)
    elif t < T["today"]:                                                                   # oh
        q = g("squash"); w = math.sin(t * 5.2); a = act(t, {**C, "pos": (0, .26, .5), **WOW, "gy": .6, "smile": -.9, "mw": .14, "hp": .06, "flush": .35}, (T["squash"] + .45, .25, dict(gy=0, gx=-.4, lid=.12)), (T["squash"] + .85, .25, dict(gx=.4, ang=-.8))); a["hr"] = .05 * w; x, y, z = on(a); st = (x - .05 * w, y, z, HR, .3 + .05 * w); a = hold(a, st); p.update(stone=st)
        b = act(t, {**A, "pos": (-1.12, .30, -.05), "yaw": .55, **WOW, "gx": .2, "gy": .45, "smile": 0, "open": .5, "mw": .10}); d = act(t, {**B, "pos": (1.12, .30, -.05), "yaw": -.55, **WOW, "gx": -.2, "gy": .45, "smile": 0, "open": .5, "mw": .10}); c((.0, 1.80, 4.55 - .12 * q), (0, 1.98, .3), 1.55, 3.9)
    elif t < T["phone"]:                                                                   # ---- today: we do this too ----
        q = g("today"); s(scn=1); w = math.sin(t * 3.4); a = act(t, {**SP, "smile": -.4, "gx": -.1}, (W(7, "this") - .1, .3, dict(gy=.5, lid=.2, brow=.7)), (W(7, "too") + .1, .3, dict(gy=0, lid=.5, smile=-.7))); a["hr"] = .04 * w; x, y, z = on(a, h=1.80); st = (x - .04 * w, y, z, HR, .3); p.update(stone=st); c((.18 - .05 * q, 1.80, 4.75 - .15 * q), (.0, 1.85, -.3), 1.52, 4.7)
    elif t < T["tues"]:                                                                    # one rude comment
        q = g("phone"); s(scn=2, thumb=.75 + .02 * math.sin(n * 2.3), pfire=.35 * ease((t - W(8, "rude")) / .3), bub=pop((t - W(8, "rude") + .1) / .3) * (1 + .03 * math.sin(n * 2.))); c((-.35, -.1, 5.2 - .3 * q), (.05, .10, 0), 1.72, 5.0, )
    elif t < T["carry"]:                                                                   # last Tuesday
        q = g("tues"); s(scn=1, phone=0); a = act(t, {**SP, "yaw": .1, "lid": .62, "low": .4}, (W(8, "tuesday") + .1, .25, dict(gx=.5)), (W(8, "tuesday") + .4, .25, dict(gx=-.5))); x, y, z = on(a, h=1.80); st = (x, y, z, HR, .3); a = hold(a, st, .46, -.26); p.update(stone=st); c((.05, 1.88, 3.35 - .15 * q), (.0, 1.94, -.3), 1.50, 3.3)
    elif t < T["win"]:                                                                     # still carrying it, at night too
        q = g("carry"); s(**STREET); w = math.sin(t * 2.6); a = act(t, {**SP, "hp": .10, "gy": -.35, "lid": .55}, (W(9, "still") - .1, .4, dict(smile=-.9, brow=.3)), (E[9] + .1, .4, dict(cheek=.7, open=.12, hp=.14))); a["hr"] = .04 * w; x, y, z = on(a, h=1.80); p.update(stone=(x - .04 * w, y - .02, z, HR, .3)); c((.22, 1.70, 5.5 - .2 * q), (.05, 1.85, 0), 1.45, 5.5)
    elif t < T["put"]:                                                                     # wrestling with it
        q = g("win"); s(**STREET); w = math.sin(n * 2.5); k = ease((t - W(10, "win") + .15) / .5); a = act(t, {**SP, "ang": 1.0, "brow": -.1, "smile": -.7, "lid": .3, "gy": .3, "mw": .17}, (W(10, "win") - .15, .4, dict(flush=.9, open=.35, lid=.85, ang=1.25, brow=-.3, cheek=.6)), (E[10] - .05, .3, dict(open=0, lid=.4, ang=-.6, flush=.35, brow=.4, cheek=0))); a["roll"] = .03 * w * k; x, y, z = on(a, h=1.80); lift = .10 * k * (t < E[10] - .05) + .02 * w * k; st = (x + .05 * w * k, y + lift, z, HR, .3 + .06 * w * k); a = hold(a, st, .46, -.26); p.update(stone=st); c((.05, 1.90, 3.75 - .12 * q), (.0, 1.98, -.3), 1.50, 3.6)
    else:
        s(**STREET); GR = (GROUND[0], .72 * HR, GROUND[2])
        if t < T["close"]:                                                                 # just put it down
            q = g("put"); k = ease((t - L[11] - .05) / (DOWN - L[11] - .05)); z = t - DOWN; a = act(t, {**SP, "ang": -.3, "brow": .4, "smile": -.2, "lid": .3, "flush": .3}, (L[11], .55, dict(roll=-.24, hy=.45, gy=-.3, gx=.4, lean=.12), ease), (DOWN + .10, .4, dict(roll=0, hy=0, gy=0, gx=0, lean=0, flush=0, lid=.1, brow=.8, smile=.2)), (DOWN + .55, .5, dict(lid=.98, smile=.9, brow=.4, hp=-.10, mw=.16)))
            P0 = on(SP, h=1.80); pt = mix(P0, GR, k); st = (pt[0] + .30 * math.sin(math.pi * k), pt[1] + .10 * math.sin(math.pi * k), pt[2] + .28 * math.sin(math.pi * k), HR, .3 + .5 * k); sq = math.exp(-max(0, z) * 9) * math.cos(z * 26) if z > 0 else 0; p.update(stone=st)
            if z < .08: a = hold(a, st, .46, .06 + -.32 * (1 - k))
            else:
                h0 = hold(dict(a), (GR[0], GR[1], GR[2], HR), .46, .06); kk = ease((z - .08) / .4)
                for q_ in ("lh", "rh", "le", "re"): a[q_] = mix(h0[q_], KNEE[q_], kk)
            s(aux=ease((z - .15) / 1.2) if z > 0 else 0); sh = .05 * sq; c((.30, 1.70 + sh, 5.5 - .1 * q), (.30, 1.55 + sh, 0), 1.45, 5.3)
        else:                                                                              # the moon was there all along
            q = g("close"); p.update(stone=(*GR, HR, .8)); a = act(t, {**SP, "lid": .5, "low": .4, "smile": .85, "brow": .4, "ang": -.3, "mw": .16, "hp": -.05}, (T["close"] + .1, .5, dict(hy=.45, gx=.45, gy=-.35, lid=.3)), (W(12, "still") - .1, .5, dict(hy=0, gx=0, gy=0, hp=0, lid=.2)), (E[12] + .7, .7, dict(hy=-.12, hp=-.24, gy=.45, lid=.12), ease)); a["lid"] = max(a["lid"], blink(t, L[12] + .1, E[12] + .5)); s(aux=1, lamp=1.2); cam, tg, fv = END_CAM; k = 1 - ease(q / 2.2); c((cam[0], cam[1] + .06 * k, cam[2] + .28 * k), tg, fv, 6.4)
    J = [jitter(x, n + 50 * i, 1. if i else .6) if x else None for i, x in enumerate((a, b, d, e_))]
    return crew(sc, *J, **p)


def cover():
    a = act(9, {**C, "pos": (0, .26, .45), **WOW, "gy": .1, "gx": 0, "smile": -.9, "mw": .15, "ang": -.8, "flush": .3}); st = (*on(a), HR, .3); a = hold(a, st); b = act(9, {**TE, "pos": (-1.15, .54, -.75), "yaw": .5, "gx": .4, "gy": .3, "brow": .8, "lid": .15, "smile": .5}); d = act(9, {**B, "pos": (1.12, .30, -.1), "yaw": -.55, **WOW, "gx": -.2, "gy": .4, "open": .6, "mw": .11})
    return crew(dict(time=9., scn=8, apr=.012, cam=(.0, 1.75, 5.0), tgt=(.0, 2.18, .2), fov=1.52, foc=4.5), a, b, d, stone=st)


def ambience(sr):
    """birds and mumbling, a falling whistle and a heavy thud, a creak while carrying, a phone pop, night crickets, the stone set down, a shimmer for the moon."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(76); out = np.zeros(N)
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.2): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: x = np.arange(m) / sr; out[i:i + m] += g * fn(x)
    bell = lambda f, d: (lambda x: (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * d) * np.minimum(x / .004, 1))
    q = T["point"] + .2
    while q < T["today"] - .3:
        f = 2600 + 500 * rg.random()
        for j in range(3): hit(q + j * .11, .08, lambda x, f=f: np.sin(2 * np.pi * (f * x + 5200 * x * x)) * np.sin(np.pi * np.minimum(x / .08, 1)), .013)
        q += 1.3 + .9 * rg.random()
    for i in range(16): f = (170, 230, 140, 300)[i % 4] * (1 + .15 * rg.random()); hit(.12 + i * .125, .11, lambda x, f=f: np.tanh(2 * np.sin(2 * np.pi * f * x)) * np.sin(np.pi * np.minimum(x / .11, 1)), .020)
    thud = lambda x: np.sin(2 * np.pi * (78 * x - 40 * x * x)) * np.exp(-x * 9) + .35 * np.sin(2 * np.pi * 190 * x) * np.exp(-x * 40)
    hit(DROP - .30, .30, lambda x: np.sin(2 * np.pi * (1250 * x - 1300 * x * x)) * np.minimum(x / .05, 1), .035); hit(DROP, .5, thud, .42); hit(DOWN, .5, thud, .36); hit(W(1, "stone") - .05, .4, thud, .12)
    creak = lambda x: np.sin(2 * np.pi * (150 * x + 20 * np.sin(2 * np.pi * 4.5 * x))) * np.sign(np.sin(2 * np.pi * 31 * x)) * np.sin(np.pi * np.minimum(x / .5, 1))
    for q in (T["squash"] + .15, T["squash"] + .8, T["today"] + .3, T["carry"] + .4, W(10, "win") - .1, W(10, "win") + .4): hit(q, .5, creak, .022)
    hit(W(8, "rude") - .06, .16, lambda x: np.sin(2 * np.pi * (520 * x + 1200 * x * x)) * np.exp(-x * 22), .11)
    out += noise(60, 320) * env(T["today"], T["carry"]) * .024 + noise(50, 260) * env(T["carry"], DUR + 1, .3) * .045
    cr = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 27 * t) > .1) * (np.mod(t, 1.15) < .42); out += cr * env(T["carry"], DUR + 1, .3) * .006
    for i, f in enumerate((1046, 1318, 1568, 2093, 2637)): hit(DOWN + .5 + i * .11, 1.6, bell(f, 3.2), .026)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1)
