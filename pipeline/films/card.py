"""Clay film "No titles" (Calling Card, 101 Zen Stories, 30). Proud Governor Kitagaki (1), Master Keichu (0); the card starts as an oversized shiny gold title plaque and shrinks to a plain cream slip when the title is scratched out; today: two friends (2, 7) on the sofa."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, crew, ease, jitter, mix, pop
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and w["w"].lower().strip('".,?!:') == key][n]
def talk(t, a, b, o=0): return .22 + .66 * abs(math.sin(t * 11.3 + o + 1.7 * math.sin(t * 5.1 + o))) if a - .02 <= t <= b else 0.
T = dict(hand=L[1] - .2, out=L[2] - .2, wait=L[3] - .2, scratch=L[4] - .2, again=L[5] - .2, in_=L[6] - .2, today=L[7] - .35, wait_=L[8] - .2, drop=L[9] - .25, close=L[10] - .30)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
TITLE = dict(rows=[("NO", (238, 92, 62)), ("TITLES", (244, 232, 206))], t0=0.0, t1=T["hand"] - .1, y=205)
END_CAM = ((.0, 1.66, 4.70), (.0, 1.56, -.2), 1.50); MID = (0., 1.52, -.2)
def project(cam, tgt, fov, p):
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, MID); ENSO = (round(_x), round(_y), 430)

LAP = dict(lh=(.12, .02, .50), rh=(-.12, .02, .50), le=(.50, .16, .16), re=(-.50, .16, .16))
HOLD = dict(lh=(.34, .32, .58), rh=(-.34, .32, .58), le=(.54, .14, .24), re=(-.54, .14, .24), pl=1, pr=1)
WOW = dict(lid=-.05, low=0, brow=1., ang=-.3)
KNEE = dict(lh=(.32, .10, .58), rh=(-.32, .10, .58), le=(.54, .14, .20), re=(-.54, .14, .20), pl=0, pr=0)
GO = dict(HOLD, ty=1, pos=(-.68, .66, .20), yaw=.35, lid=.40, low=.20, smile=-.35, mw=.15, brow=.1, ang=.4, tw=.5, hp=-.14, lean=-.04)
KE = dict(LAP, ty=0, pos=(.80, .30, .05), yaw=-.35, lid=.42, low=.4, smile=.3, mw=.13, brow=.2)
SOFA1 = dict(HOLD, ty=2, pos=(-.54, .62, -.42), yaw=.18, lid=.25, low=.2, smile=-.2, mw=.14, brow=.4)
SOFA2 = dict(KNEE, ty=7, pos=(.72, .62, -.42), yaw=-.38, lid=.25, low=.25, smile=.5, mw=.15, brow=.3)


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=0, apr=.022); a = b = None; p = {}; s = sc.update; g = lambda k: t - T[k]
    def c(cam, tgt, fov=1.58, foc=None): s(cam=cam, tgt=tgt, fov=fov, foc=foc or math.dist(cam, tgt) - .4)
    away = dict(pos=(0, -9, 0))
    if t < T["hand"]:                                                                      # governor marches proudly in holding huge gold plaque
        q = t / T["hand"]; k = ease((t - .1) / (T["hand"] - .5)); x = mix(-1.45, -.68, k); st = 0 < k < 1
        a = act(t, {**GO, "pos": (x, .66 + .09 * abs(math.sin(t * 9.5)) * st, .20), "yaw": .85 if st else .35, "gx": .35}); a["roll"] = .05 * math.sin(t * 9.5) * st
        b = act(t, {**KE, "gx": -.4, "brow": .4}, (W(0, "temple"), .3, dict(lid=.5, smile=.2)))
        p.update(card=(x + .28, 1.15, .82, .92, 1.0)); c((.0, 1.82, 5.60 - .25 * q), (.0, 1.72, .05), 1.50, 5.2)
    elif t < T["out"]:                                                                     # hands over huge gold card: Governor of Kyoto
        q = g("hand"); f = ease((t - W(1, "hands")) / .55)
        a = act(t, {**GO, "pos": (-.72, .66, .20), "yaw": .38, "gx": .4, "smile": .4}, (L[1], .3, dict(lh=(.20, .38, .72), rh=(-.20, .38, .72), lean=.08, hp=-.10)))
        b = act(t, {**KE, "pos": (.82, .30, .05), "yaw": -.35, "gx": -.5, "gy": .1}, (W(1, "card"), .3, dict(brow=.8, lid=.15, smile=-.1, hp=-.08)))
        p.update(card=(mix(-.15, .20, f), 1.12, .84, 1.00, 1.0)); c((.05, 1.70, 4.45 - .14 * q), (.05, 1.55, .15), 1.54, 4.0)
    elif t < T["wait"]:                                                                    # master takes one look: tell him to get out
        q = g("out"); v_out = W(2, "tell") - .08; sh = ease((t - v_out) / .55)
        a = act(t, {**GO, **away}); b = act(t, {**KE, "pos": (.0, .30, .05), "yaw": -.10, "gx": -.2, "ang": .7, "brow": -.1, "smile": -.5}, (v_out, .22, dict(ang=1.1, brow=-.2, smile=-.7, lh=(.58, .58, .66), le=(.64, .22, .22), hr=-.12)))
        b["open"] = talk(t, W(2, "tell"), E[2]); p.update(card=(mix(-.08, -2.4, sh), 1.06, .74, .95, 1.0) if sh < .98 else (0, 0, 0, 0, 0)); c((.0, 1.58, 3.25 - .12 * q), (0, 1.44, .15), 1.60, 2.8)
    elif t < T["scratch"]:                                                                 # wait! just a second
        q = g("wait"); a = act(t, {**GO, "pos": (.0, .66, .10), "yaw": .12, **WOW, "hp": 0, "lean": 0, "flush": .45}, (L[3], .22, dict(rh=(-.46, .76, .58), re=(-.62, .30, .20), pr=2, open=.45)), (W(3, "governor"), .3, dict(gy=-.45, hp=.12, smile=-.2)))
        a["open"] = talk(t, L[3], W(3, "says") - .06); p.update(card=(.04, 1.12, .78, .92, 1.0)); c((.0, 1.72, 3.50 - .12 * q), (.0, 1.62, .15), 1.58, 3.1)
    elif t < T["again"]:                                                                   # scratches out title -> shrinks to plain small card
        q = g("scratch"); t_sc = W(4, "scratches"); t_lv = W(4, "leaving") - .08; sw = math.sin(t * 22) * (t_sc <= t < t_lv)
        is_small = t >= t_lv; sc_pop = mix(.92, .68, pop((t - t_lv) / .25)) if is_small else .92
        a = act(t, {**GO, "pos": (.0, .66, .12), "yaw": .08, "hp": .18, "gy": -.55, "brow": .7, "lid": .25, "smile": -.1}, (t_sc, .2, dict(rh=(-.10 + .22 * sw, .42, .82), re=(-.54, .18, .28), lh=(.42, .32, .56), ang=.3)), (t_lv, .3, dict(HOLD, hp=.06, gy=-.35, smile=.6, flush=0, brow=.6)))
        p.update(card=(.0, 1.12, .70, sc_pop, 0.0 if is_small else 1.0)); c((.0, 1.64, 3.30 - .14 * q), (.0, 1.48, .20), 1.58, 2.9)
    elif t < T["in_"]:                                                                     # ask your teacher again
        q = g("again"); a = act(t, {**GO, "pos": (-.66, .66, .20), "yaw": .38, "hp": .04, "gx": .4, "smile": .5, "brow": .7, "lid": .2}, (L[5], .25, dict(lh=(.18, .36, .66), rh=(-.18, .36, .66), lean=.08))); a["open"] = talk(t, L[5], E[5])
        b = act(t, {**KE, "pos": (.78, .30, .05), "yaw": -.35, "gx": -.4, "gy": -.1, "brow": .6}); p.update(card=(.05, 1.06, .74, .64, 0.0)); c((.02, 1.68, 4.35 - .14 * q), (.02, 1.52, .15), 1.54, 3.9)
    elif t < T["today"]:                                                                   # oh, Kitagaki! come right in!
        q = g("in_"); r_ = E[6] + .15
        a = act(t, {**GO, "pos": (-.68, .66, .20), "yaw": .35, "gx": .45, "smile": .6, "brow": .6}, (W(6, "come"), .3, dict(smile=1.0, flush=0, brow=.7, lid=.35, lean=.05)))
        b = act(t, {**KE, "pos": (.74, .30, .05), "yaw": -.30, "gx": -.45, "smile": .5}, (L[6] - .05, .25, dict(**WOW, smile=1.0, lh=(.58, .56, .52), rh=(-.58, .56, .52), le=(.64, .22, .18), re=(-.64, .22, .18), hp=-.08))); b["open"] = talk(t, L[6], E[6])
        if t > W(6, "come"): p.update(hearts=((.02, 1.80 + .12 * math.sin(t * 4), .10, .28), (.18, 2.02 + .10 * math.cos(t * 4), .10, .20)))
        p.update(card=(-.22, 1.06, .72, .56, 0.0)); c((.02, 1.72, 4.45 - .12 * q), (.02, 1.58, .15), 1.54, 4.0)
    else:                                                                                  # ---- today: holding titles like shields on the sofa ----
        s(scn=1)
        if t < T["drop"]:
            q = g("today") if t < T["wait_"] else g("wait_")
            a = act(t, {**SOFA1, "gx": .35, "hp": -.04, "brow": .5, "smile": -.15}, (L[8], .3, dict(hp=-.10, smile=-.35, lid=.38, ang=.3)))
            b = act(t, {**SOFA2, "gx": -.55, "hy": -.35, "brow": .5, "smile": .5}, (W(7, "shields"), .3, dict(lh=(.48, .52, .52), le=(.60, .22, .20), brow=.8, lid=.15)), (L[8] + .4, .35, dict(KNEE, hy=-.4, gx=-.5, smile=.2, brow=.6)))
            b["lid"] = max(b["lid"], blink(t, L[8] + .6))
            p.update(card=(-.38, 1.14, .34, .92, 1.0))
            if t < T["wait_"]: c((.04, 1.72, 4.70 - .14 * q), (.04, 1.52, -.3), 1.54, 4.3)
            else: c((-.18, 1.66, 3.85 - .16 * q), (-.12, 1.48, -.25), 1.56, 3.5)
        elif t < T["close"]:                                                               # set the badge down. let people meet the real you.
            q = g("drop"); t_dn = W(9, "down") - .05; d_ = ease((t - t_dn) / .45)
            a = act(t, {**SOFA1, "gx": .35, "smile": -.2}, (t_dn, .28, dict(KNEE, hp=0, hy=.35, gx=.55, yaw=.28, smile=.95, brow=.6, lid=.30)))
            b = act(t, {**SOFA2, "hy": -.35, "gx": -.55, "brow": .5, "smile": .4}, (t_dn + .1, .3, dict(smile=1.0, brow=.6, lid=.30, lean=.06)))
            if t_dn < t: p.update(hearts=((.05, 1.96 + .10 * math.sin(t * 4), .08, .24 * ease((t - t_dn) / .35)), (.18, 2.18 + .08 * math.cos(t * 4), .08, .18 * ease((t - t_dn) / .35))))
            p.update(card=(mix(-.38, -2.5, d_), mix(1.14, .35, d_), .34, .92 * (1 - .4 * d_), 1.0) if d_ < .95 else (0, 0, 0, 0, 0))
            c((.04, 1.72, 4.55 - .12 * q), (.04, 1.52, -.25), 1.54, 4.1)
        else:                                                                              # who are you without your titles?
            q = g("close"); g_end = E[10] + .75
            a = act(t, {**SOFA1, **KNEE, "pos": (-.54, .62, -.42), "yaw": .12, "smile": .95, "brow": .4, "lid": .30}, (W(10, "titles"), .3, dict(hr=.08)), (g_end, .25, dict(hr=0, hy=-.45, gx=-.6, gy=-.4, brow=.7)), (g_end + .7, .3, dict(hy=0, gx=0, gy=0, smile=1.0, lid=.45)))
            b = act(t, {**SOFA2, "pos": (.68, .62, -.42), "yaw": -.14, "smile": .95, "brow": .4, "lid": .30}, (g_end + .1, .25, dict(hy=-.45, gx=-.6, gy=-.3, brow=.7)), (g_end + .7, .3, dict(hy=0, gx=0, gy=0, smile=1.0, lid=.45)))
            a["lid"] = max(a["lid"], blink(t, L[10] + .3, g_end + 1.4)); b["lid"] = max(b["lid"], blink(t, L[10] + .45, g_end + 1.5))
            p.update(hearts=((.05, 1.98 + .08 * math.sin(t * 3.5), .08, .24),))
            cam, tg, fv = END_CAM; k = 1 - ease(q / 2.2); c((cam[0], cam[1], cam[2] - .20 * k), tg, fv, 4.4)
    J = [jitter(x, n + 50 * i) if x else None for i, x in enumerate((a, b))]
    return crew(sc, *J, **p)


def cover():
    a = act(9, {**GO, "pos": (-.64, .66, .20), "yaw": .32, **WOW, "hp": -.06, "gx": .5, "flush": .3})
    b = act(9, {**KE, "pos": (.74, .30, .15), "yaw": -.35, "ang": 1.0, "brow": -.2, "smile": -.6, "gx": -.5, "lh": (.56, .58, .62), "le": (.62, .22, .20)})
    return crew(dict(time=9.1, scn=0, apr=.012, cam=(.04, 1.76, 4.55), tgt=(.04, 1.88, .15), fov=1.52, foc=4.2), a, b, card=(-.20, 1.20, .82, .88, 1.0))


def ambience(sr):
    """proud steps, heavy gold card clunk, scratch zip, tiny paper pop, joyous bell, sofa hum, hearts pop, warm chimes."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(30); out = np.zeros(N); pan = np.zeros((N, 2))
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.2): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g, x=0.):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: k = np.arange(m) / sr; v = g * fn(k); pan[i:i + m, 0] += v * (1 - .6 * x); pan[i:i + m, 1] += v * (1 + .6 * x)
    bell = lambda f, d: (lambda x: (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * d) * np.minimum(x / .004, 1))
    foot = lambda x: np.sin(2 * np.pi * 112 * x) * np.exp(-x * 34) + .25 * rg.standard_normal(len(x)) * np.exp(-x * 115)
    clunk = lambda x: (np.sin(2 * np.pi * 240 * x) + .5 * np.sin(2 * np.pi * 410 * x)) * np.exp(-x * 24)
    pop_s = lambda x: np.sin(2 * np.pi * (420 * x + 1500 * x * x)) * np.exp(-x * 22)
    q = .15
    while q < T["hand"] - .45: hit(q, .14, foot, .14, -.4); q += math.pi / 9.5
    hit(W(1, "card"), .18, clunk, .16, .1)
    hit(W(2, "tell") - .05, .20, clunk, .18, -.3)
    for k in range(5): hit(W(4, "scratches") + k * .22, .08, lambda x: rg.standard_normal(len(x)) * np.exp(-x * 85) * .8, .08)
    hit(W(4, "leaving") - .08, .16, pop_s, .16, 0.)
    for i, f in enumerate((784, 988, 1175)): hit(L[6] + i * .12, 1.5, bell(f, 2.8), .030)
    out += noise(60, 320) * env(T["today"], DUR + 1) * .022
    hit(W(9, "down") - .05, .20, clunk, .14, -.5)
    hit(W(9, "down") + .25, .16, pop_s, .11, 0.)
    for i, f in enumerate((1046, 1318, 1568, 2093)): hit(E[10] + .75 + i * .1, 1.4, bell(f, 3.2), .022)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1) + pan
