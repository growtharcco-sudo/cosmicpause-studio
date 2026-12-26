"""Clay film "Nothing exists?" (101 Zen Stories, 82). Student (15) and the old monk (0) with his bamboo pipe in the temple; today: a calm friend (7) on the sofa, left on read."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, crew, ease, jitter, local, mix, pop
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and w["w"].lower().strip('".,?!:') == key][n]
def talk(t, a, b): return .22 + .66 * abs(math.sin(t * 11.3 + 1.7 * math.sin(t * 5.1))) if a - .02 <= t <= b else 0.
HIT = round(W(3, "bonk") * STEP + .4) / STEP
T = dict(mind=L[1] - .2, quiet=L[2] - .2, then=L[3] - .35, ouch=HIT + .34, mad=L[4] - .2, asks=L[5] - .2, where=L[6] - .2, oh=E[6] + .1, today=L[7] - .25, read=L[8] - .2, okay=L[9] - .25, close=L[11] - .3)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
TITLE = dict(rows=[("NOTHING", (244, 232, 206)), ("EXISTS?", (238, 92, 62))], t0=0.0, t1=T["mind"] - .1, y=205)
END_CAM = ((.0, 1.74, 4.55), (.0, 1.62, -.2), 1.48); MID = (0., 1.72, -.2)
def project(cam, tgt, fov, p):
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, MID); ENSO = (round(_x), round(_y), 440)

ST = dict(ty=15, pos=(-.80, .30, .10), yaw=.40, lh=(.12, .02, .50), rh=(-.12, .02, .50), le=(.50, .16, .16), re=(-.50, .16, .16), lid=.3, low=.3, smile=.5, mw=.14)
OPENARMS = dict(lh=(.66, .50, .46), le=(.62, .20, .14), rh=(-.66, .50, .46), re=(-.62, .20, .14))
FISTS = dict(lh=(.44, .42, .56), le=(.62, .14, .24), rh=(-.44, .42, .56), re=(-.62, .14, .24), pl=1, pr=1)
MAD = dict(ang=1.25, brow=-.2, lid=.24, smile=-.8, flush=1., mw=.18)
WOW = dict(lid=-.05, low=0, brow=1., ang=-.3)
PUFF = dict(rh=(-.10, .74, .72), re=(-.52, .22, .42), pr=1); PUFF_D = (-.40, -.42, .80)          # the pipe at his mouth
SHO = dict(rh=(-.46, .36, .50), re=(-.56, .10, .18), pr=1); SHO_D = (-.20, .95, -.22)           # upright at his side
TE = dict(ty=0, pos=(.82, .30, .10), yaw=-.45, lh=(.12, .02, .50), le=(.50, .16, .16), lid=.5, low=.4, smile=.25, mw=.12, **PUFF)
SOFA = dict(ty=7, pos=(0, .62, -.42), lid=.3, low=.3, mw=.14); PH = dict(lh=(.10, .32, .54), rh=(-.10, .32, .54), le=(.47, .12, .22), re=(-.47, .12, .22), pl=1, pr=1)
KNEE = dict(lh=(.36, .10, .62), rh=(-.36, .10, .62), le=(.54, .14, .20), re=(-.54, .14, .20), pl=0, pr=0)
HEAD = (-.72, 1.99, .22)                                                                         # where the pipe lands (top of his head)
def unit(v): n = math.sqrt(sum(x * x for x in v)); return tuple(x / n for x in v)
def aim(d, p): return unit(tuple(a - b for a, b in zip(local(d, p), d["rh"])))


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=0, apr=.022); a = b = None; p = dict(pipe=(2, *PUFF_D)); s = sc.update; g = lambda k: t - T[k]
    def c(cam, tgt, fov=1.6, foc=None): s(cam=cam, tgt=tgt, fov=fov, foc=foc or math.dist(cam, tgt) - .4)
    if t < T["mind"]:                                                                      # nothing exists!
        a = act(t, {**ST, "lid": .55, "hp": -.08}, (W(0, "nothing") - .12, .3, dict(**OPENARMS, brow=.6, lid=.2, smile=.8, hp=-.14)), (W(0, "says"), .4, dict(lid=.75, smile=.9, brow=.4))); a["open"] = talk(t, L[0], W(0, "says") - .06)
        b = act(t, {**TE, "gx": -.2}, (W(0, "exists") + .1, .3, dict(gx=-.5, brow=.4, lid=.35))); b["lid"] = max(b["lid"], blink(t, 1.9)); k = t / T["mind"]; c((.0, 1.62, 5.15 - .35 * k), (.0, 1.78, 0), 1.55)
    elif t < T["quiet"]:                                                                   # no this, no that
        q = g("mind"); a = act(t, {**ST, "yaw": .22, "lid": .75, "brow": .5, "smile": .6, "hp": -.08}, (W(1, "no") - .1, .25, dict(rh=(-.62, .98, .30), re=(-.68, .46, .16), hy=-.12)), (W(1, "buddha") - .15, .25, dict(lh=(.62, .80, .46), le=(.66, .32, .18), hy=.14)), (W(1, "give") - .25, .3, dict(lh=(.42, .40, .86), le=(.56, .14, .34), rh=(-.42, .40, .86), re=(-.56, .14, .34), hy=0, lid=.45)), (W(1, "receive") - .1, .3, dict(lh=(.14, .34, .48), rh=(-.14, .34, .48), le=(.54, .14, .22), re=(-.54, .14, .22), lid=.95, smile=.9, hp=-.16)))
        a["open"] = talk(t, L[1], E[1]) * .8; b = act(t, TE); c((-.42, 1.66, 3.35 - .12 * q), (-.72, 1.62, .1), 1.60)
    elif t < T["then"]:                                                                    # he just sits, with his pipe
        q = g("quiet"); a = act(t, {**ST, "lid": .95}); b = act(t, {**TE, "yaw": -.20, "gx": -.1, "lid": .55, "smile": .1}, (W(2, "pipe"), .3, dict(gx=-.55, lid=.35, brow=.3, hy=-.08)), (W(2, "nothing"), .35, dict(gx=.0, lid=.30, brow=.55, hy=0, smile=.3))); b["lid"] = max(b["lid"], blink(t, W(2, "sits"), W(2, "says"))); b["hp"] += .03 * math.sin(t * 2.4)
        c((.50, 1.58, 3.30 - .12 * q), (.72, 1.55, .15), 1.60)
    elif t < T["ouch"]:                                                                    # up it goes ... bonk
        up = L[3] - .12; a = act(t, {**ST, **OPENARMS, "lid": .98, "smile": .9, "hp": -.10, "brow": .4}, (HIT, .10, dict(hp=.14, hy=.05, lid=1.0, smile=-.7, brow=-.2, ang=.2, open=.6)), (HIT + .10, .2, dict(hp=.04)))
        b = act(t, {**TE, "gx": -.45, "lid": .35, "smile": .3}, (up, .45, dict(rh=(-.46, 1.36, .30), re=(-.70, .74, .10), brow=.5, hr=.05)), (HIT - .17, .17, dict(rh=(-.62, 1.42, .62), re=(-.66, .82, .26), lean=.16, hy=-.12), lambda x: min(1, max(0, x)) ** 1.6))
        k1 = pop((t - up) / .45); k2 = min(1, max(0, (t - HIT + .17) / .17)) ** 1.6; UPD = (.15, .97, -.18); d = unit(mix(PUFF_D, UPD, k1)) if t < HIT - .17 else unit(mix(UPD, aim(b, HEAD), k2)); p.update(pipe=(2, *d), stars=pop((t - HIT - .12) / .25) if t >= HIT + .12 else 0, bump=.25 if t >= HIT else 0)
        sh = .05 * math.sin((t - HIT) * 60) * max(0, 1 - (t - HIT) / .3) if t >= HIT else 0; c((.0, 1.72 + sh, 4.85 - .25 * ease(g("then") / 1.2)), (-.05, 1.88 + sh, 0), 1.52)
    elif t < T["mad"]:                                                                     # a bump grows
        q = g("ouch"); a = act(t, {**ST, "yaw": .16, **WOW, "smile": -.4, "mw": .10, "open": .45, "gy": .1}, (T["ouch"] + .45, .25, dict(gy=.7, open=.12, lid=.05)), (T["ouch"] + .8, .3, dict(ang=.7, brow=.1, lid=.2, smile=-.8, gy=.1, flush=.4, open=0)))
        b = act(t, TE); p.update(pipe=(2, *PUFF_D), bump=pop(q / .5 + .15), stars=1. if q < .85 else max(0, 1 - (q - .85) / .2)); c((-.56, 1.86, 2.95 - .12 * q), (-.76, 1.80, .1), 1.62)
    elif t < T["asks"]:                                                                    # furious
        q = g("mad"); f = W(4, "furious"); a = act(t, {**ST, "yaw": .30, "gx": .25, **MAD, "flush": .5, **FISTS}, (f - .15, .3, dict(flush=1., open=.75, lean=.08, brow=-.35, lid=.12)), (E[4] + .3, .3, dict(open=.25)))
        a["hy"] += .04 * math.sin(n * 2.4); w = .05 * math.sin(n * 2.9); a["lh"] = (.44, .42 + w, .56); a["rh"] = (-.44, .42 - w, .56); b = act(t, TE); p.update(bump=1.); s(steam=max(.001, t - f + .15) if t > f - .15 else 0); c((-.50, 1.74, 3.05 - .14 * q), (-.76, 1.70, .1), 1.60)
    elif t < T["where"]:                                                                   # so the teacher asks
        q = g("asks"); a = act(t, {**ST, **MAD, **FISTS}); b = act(t, {**TE, **SHO, "yaw": -.22, "gx": -.25, "smile": .35, "lid": .42, "brow": .2}, (W(5, "if") - .1, .3, dict(lh=(.44, .52, .66), le=(.58, .18, .26), pl=0, brow=.6, hr=.06))); b["lid"] = max(b["lid"], blink(t, W(5, "teacher"))); b["open"] = talk(t, W(5, "if"), E[5]); p.update(pipe=(2, *SHO_D), bump=1.); c((.50, 1.58, 3.30 - .12 * q), (.74, 1.55, .15), 1.60)
    elif t < T["oh"]:                                                                      # where did this anger come from?
        q = g("where"); k = W(6, "anger"); a = act(t, {**ST, "yaw": .45, **MAD, **FISTS, "gx": .3}, (k, .3, dict(ang=.2, brow=.5, lid=.05, smile=-.3))); w = .04 * math.sin(n * 2.9) * (t < k); a["lh"] = (.44, .42 + w, .56)
        b = act(t, {**TE, **SHO, "gx": -.4, "smile": .35, "lid": .4, "brow": .5, "lh": (.44, .52, .66), "le": (.58, .18, .26), "pl": 0}, (k - .1, .3, dict(hr=.10, lh=(.30, .56, .82), le=(.54, .20, .36)))); b["open"] = talk(t, L[6], E[6]); p.update(pipe=(2, *SHO_D), bump=1.); c((.0, 1.66, 4.75 - .16 * q), (.0, 1.66, 0), 1.55)
    elif t < T["today"]:                                                                   # ... oh.
        q = g("oh"); a = act(t, {**ST, "yaw": .14, **FISTS, "flush": .9, **WOW, "smile": -.2, "mw": .11, "ang": 0}, (T["oh"] + .12, .3, dict(gy=-.6, hp=.14, flush=.4)), (T["oh"] + .62, .3, dict(gy=.1, hp=0, flush=.1, ang=-.6, brow=.6, lid=.15, smile=.7, mw=.15, rh=(-.20, 1.52, .34), re=(-.70, .92, .20))))
        a["pl"] = 1 if q < .62 else 0; a["pr"] = 1 if q < .62 else 0; b = act(t, {**TE, **SHO}); p.update(pipe=(2, *SHO_D), bump=1.); c((-.56, 1.80, 2.95 - .12 * q), (-.76, 1.72, .1), 1.60)
    elif t < T["read"]:                                                                    # ---- today: nothing bothers me anymore ----
        p.clear(); q = g("today"); m = W(7, "nothing"); a = act(t, {**SOFA, **KNEE, "lid": .5, "smile": .4}, (m - .25, .4, dict(lid=1., smile=.9, brow=.4, hp=-.10, lh=(.46, .42, .60), rh=(-.46, .42, .60), le=(.60, .16, .24), re=(-.60, .16, .24)), ease)); a["open"] = talk(t, m, E[7]) * .7; a["hp"] += .02 * math.sin(t * 2.6)
        s(scn=1, phone=2); c((.22 - .05 * q, 1.78, 4.35 - .14 * q), (.0, 1.55, -.3), 1.60)
    elif t < T["okay"]:                                                                    # left on read
        p.clear(); r = W(8, "not"); y = W(8, "reply"); a = act(t, {**SOFA, **PH, "hp": .12, "gy": -.5, "lid": .35, "smile": .7, "brow": .3}, (W(8, "reads"), .25, dict(lid=-.02, low=.05, brow=.9, smile=.2)), (r - .1, .3, dict(ang=.9, brow=.0, lid=.25, smile=-.6, flush=.5)), (y - .05, .25, dict(ang=1.25, brow=-.3, smile=-.95, flush=1., mw=.18, hp=.05)))
        a["hy"] += .04 * math.sin(n * 2.4) * (t > y); s(scn=1, phone=1, glow=.7, steam=max(.001, t - y) if t > y else 0, pfire=.9 * ease((t - y) / .4)); c((.10, 1.78, 3.05 - .07 * g("read")), (.0, 1.66, -.2), 1.58)
    else:                                                                                  # ---- the old monk sits down beside them ----
        look = L[10] - .15; e = g("okay"); A0 = {**SOFA, **KNEE, "pos": (-.66, .62, -.42), "yaw": .10}; B0 = {**TE, **SHO, "pos": (.70, .84, -.30), "yaw": -.22, "smile": .6, "lid": .4}; s(scn=1, phone=0)
        if t < T["close"]:
            a = act(t, {**A0, **MAD, "smile": -.7, "gx": -.1, "gy": -.2}, (W(9, "not") - .2, .9, dict(flush=0, ang=-.5, brow=.5, smile=-.3, lid=.3, hy=.40, gx=.4, gy=.1), ease), (W(10, "shows") + .1, .35, dict(hy=.12, hp=.20, gx=.1, gy=-.6, smile=.0, lid=.25)), (W(10, "look") + .1, .4, dict(smile=.6)))
            b = act(t, {**B0, "gx": -.5, "hy": -.35}, (T["okay"] + .15, .4, dict(lh=(.10, .36, .60), le=(.50, .14, .26), hr=.10, brow=.5)), (W(10, "just"), .4, dict(rh=(-.44, .46, .74), re=(-.58, .12, .28), smile=.8))); k = pop((t - W(10, "just")) / .4); p.update(pipe=(2, *unit(mix(SHO_D, aim(b, (-.52, 1.02, .12)), k)))); c((.08, 1.80, 4.55 - .10 * e), (.0, 1.58, -.2), 1.52)
        else:
            q = g("close"); a = act(t, {**A0, "hy": .12, "hp": .12, "gy": -.4, "smile": .6, "lid": .3, "yaw": .12}, (T["close"] + .1, .35, dict(hp=0, hy=.06, gy=0, smile=.7, brow=.4)), (W(11, "gets"), .3, dict(rh=(-.18, .40, .46), re=(-.54, .14, .26), brow=.7, smile=.85)), (E[11] + 1.2, .3, dict(gx=.5, hy=.2)))
            b = act(t, {**B0, "hy": -.2, "gx": -.3}, (T["close"] + .1, .35, dict(hy=.10, gx=0, brow=.4)), (W(11, "still") - .1, .35, dict(lh=(.42, .46, .74), le=(.58, .16, .30), brow=.8, hr=.08)), (E[11] + 1.1, .4, dict(lh=(.12, .02, .50), le=(.50, .16, .16), hr=0, smile=.8), ease)); a["lid"] = max(a["lid"], blink(t, L[11] + .25, E[11] + 1.)); b["lid"] = max(b["lid"], blink(t, L[11] + .5, E[11] + 1.6))
            p.update(pipe=(2, *SHO_D)); cam, tg, fv = END_CAM; k = 1 - ease(q / 2.2); c((cam[0], cam[1], cam[2] - .25 * k), tg, fv, 4.3)
    J = [jitter(x, n + 50 * i) if x else None for i, x in enumerate((a, b))]
    return crew(sc, *J, **p)


def cover():
    a = act(9, {**ST, "pos": (-.70, .30, .10), "yaw": .22, **MAD, **FISTS, "open": .5, "gx": .3, "brow": -.1}); b = act(9, {**TE, **SHO, "pos": (.84, .30, .0), "yaw": -.30, "gx": -.5, "lid": .42, "smile": .5, "brow": .4})
    return crew(dict(time=9.1, scn=0, steam=.62, apr=.012, cam=(.0, 1.72, 4.55), tgt=(.02, 1.95, 0), fov=1.52, foc=4.3), a, b, pipe=(2, *SHO_D), bump=1.)


def ambience(sr):
    """a temple garden, a whoosh, a hollow bamboo bonk, twinkling stars, steam, a quiet room, a phone that stays silent, a warm chime."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(82); out = np.zeros(N)
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.2): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: x = np.arange(m) / sr; out[i:i + m] += g * fn(x)
    bell = lambda f, d: (lambda x: (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * d) * np.minimum(x / .004, 1))
    hit(.05, 2.4, bell(392, 1.5), .06); q = .8
    while q < T["then"] - .3:
        f = 2600 + 500 * rg.random()
        for j in range(3): hit(q + j * .11, .08, lambda x, f=f: np.sin(2 * np.pi * (f * x + 5200 * x * x)) * np.sin(np.pi * np.minimum(x / .08, 1)), .014)
        q += 1.1 + .6 * rg.random()
    hit(L[3] - .12, .35, lambda x: np.sin(2 * np.pi * (220 * x + 420 * x * x)) * np.sin(np.pi * np.minimum(x / .35, 1)), .05); out += noise(700, 3200) * env(HIT - .14, HIT - .02, .04) * .10
    hit(HIT, .22, lambda x: (np.sin(2 * np.pi * 410 * x) + .6 * np.sin(2 * np.pi * 935 * x)) * np.exp(-x * 26), .34); hit(HIT, .10, lambda x: np.sin(2 * np.pi * 150 * x) * np.exp(-x * 34), .22)
    for i in range(9): hit(HIT + .18 + i * .13, .35, bell((1568, 1976, 2349)[i % 3], 9), .030)
    hit(T["ouch"] + .02, .40, lambda x: np.sin(2 * np.pi * (260 * x + 620 * x * x)) * np.sin(np.pi * np.minimum(x / .40, 1)), .07)
    out += noise(2500, 8000) * (env(W(4, "furious"), T["asks"], .12) + .8 * env(W(8, "reply") + .05, T["okay"], .1)) * .028
    hit(T["oh"] + .62, .14, lambda x: np.sin(2 * np.pi * (420 * x - 600 * x * x)) * np.exp(-x * 18), .10)
    out += noise(60, 320) * env(T["today"], DUR + 1) * .024
    for i, f in enumerate((523, 659)): hit(W(7, "nothing") - .1 + i * .16, 1.4, bell(f, 2.6), .024)
    hit(W(8, "reads"), .10, lambda x: np.sin(2 * np.pi * 1250 * x) * np.exp(-x * 40), .08)
    for i, f in enumerate((523, 784, 1046)): hit(W(10, "shows") + i * .16, 1.8, bell(f, 2.4), .028)
    for i, f in enumerate((1046, 1318, 1568, 2093)): hit(E[11] + .5 + i * .1, 1.5, bell(f, 3.2), .022)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1)
