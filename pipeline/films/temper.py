"""Clay film "Show me" (Temper, 101 Zen Stories, 75). The student (13), Master Bankei (0), a mother (9) with a newborn; today: a person (2) on a sofa. The temper is a small furious red creature that sits on heads and hides when asked for."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, crew, ease, jitter, mix, pop, world
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 6
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and w["w"].lower().strip('".,?!:') == key][n]
def talk(t, a, b, o=0): return .22 + .66 * abs(math.sin(t * 11.3 + o + 1.7 * math.sin(t * 5.1 + o))) if a - .02 <= t <= b else 0.
T = dict(ask=L[1] - .25, odd=L[2] - .2, seek=E[2] + .15, cant=L[3] - .2, when=L[4] - .18, pops=L[5] - .18, isnt=L[6] - .3, born=L[7] - .2, today=L[8] - .45, visit=L[9] - .22, leave=L[10] - .25, close=L[11] - .35)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
TITLE = dict(rows=[("SHOW", (244, 232, 206)), ("ME", (238, 92, 62))], t0=0.0, t1=T["ask"] - .1, y=205)
END_CAM = ((.0, 1.66, 4.55), (.0, 1.56, -.2), 1.50); MID = (0., 1.52, -.2)
def project(cam, tgt, fov, p):
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, MID); ENSO = (round(_x), round(_y), 430)

LAP = dict(lh=(.12, .02, .50), rh=(-.12, .02, .50), le=(.50, .16, .16), re=(-.50, .16, .16))
PALMS = dict(lh=(.035, .42, .52), rh=(-.035, .42, .52), le=(.50, .10, .26), re=(-.50, .10, .26), pl=0, pr=0)
FISTS = dict(lh=(.62, .60, .46), le=(.66, .26, .16), rh=(-.62, .60, .46), re=(-.66, .26, .16), pl=1, pr=1)
ST = dict(LAP, ty=13, pos=(-.74, .30, .10), yaw=.35, lid=.2, low=.2, smile=-.2, mw=.15, brow=.3); BK = dict(LAP, ty=0, pos=(.78, .30, .05), yaw=-.35, lid=.45, low=.4, smile=.35, mw=.13, brow=.2)
MAD = dict(ang=1.2, brow=-.3, smile=-.9, lid=.12, low=.2, flush=.85, mw=.19)
WOW = dict(lid=-.05, low=0, brow=1., ang=-.3)
HOLD = dict(lh=(-.06, .20, .52), le=(.46, .14, .30), rh=(.10, .28, .50), re=(-.46, .14, .30))
KNEE = dict(lh=(.32, .10, .58), rh=(-.32, .10, .58), le=(.54, .14, .20), re=(-.54, .14, .20), pl=0, pr=0)
PH = dict(lh=(.10, .32, .54), rh=(-.10, .32, .54), le=(.47, .12, .22), re=(-.47, .12, .22), pl=1, pr=1)
ME = dict(ty=2, pos=(-.45, .62, -.42), yaw=.05, lid=.25, low=.2, mw=.15, smile=.2)
def rage(t, f=8.): return abs(math.sin(t * f))                                             # stamping
def on(d, size=.55, yaw=0., gx=0., mood=1., arms=1., hop=0., dy=0.): x, y, z = world(d, (0, 1.70, -.03)); return (x, y + hop + dy, z, size, d["yaw"] + yaw, gx, mood, arms)


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=0, apr=.022); a = b = None; p = {}; s = sc.update; g = lambda k: t - T[k]
    def c(cam, tgt, fov=1.6, foc=None): s(cam=cam, tgt=tgt, fov=fov, foc=foc or math.dist(cam, tgt) - .4)
    away = dict(pos=(0, -9, 0))
    if t < T["ask"]:                                                                       # it stamps on the student's head
        w = math.sin(t * 13); w2 = ease((t - W(0, "and") + .1) / .4); a = act(t, {**ST, **MAD, **FISTS, "pos": (0, .30, .1), "yaw": 0, "open": .55 + .3 * w}, (W(0, "and") - .1, .35, dict(LAP, lid=.3, ang=-.7, brow=.7, smile=-.7, gy=.7, open=0, flush=.45, hp=-.06)))
        if w2 < .5: a["lh"] = (.62, .60 + .10 * w, .46); a["rh"] = (-.62, .60 - .10 * w, .46)
        a["hy"] += .05 * w * (1 - w2); a["hp"] += .05 * rage(t); s(steam=.35 + .5 * (t % 1.6) / 1.6 if t < W(0, "and") else 0); p.update(temper=on(a, .56, hop=.12 * rage(t))); k = t / T["ask"]; c((.0, 1.80, 4.75 - .30 * k), (0, 1.84, 0), 1.54)
    elif t < T["odd"]:                                                                     # master, how do I fix it?
        q = g("ask"); a = act(t, {**ST, **PALMS, "ang": -.7, "smile": -.4, "brow": .6, "gx": .3}, (W(1, "fix") - .1, .3, dict(lean=.12))); a["open"] = talk(t, L[1], E[1]); b = act(t, {**BK, "gx": -.3, "gy": .25}, (W(1, "how"), .3, dict(gy=.7, brow=.6, lid=.3))); b["lid"] = max(b["lid"], blink(t, L[1] + .3)); p.update(temper=on(a, .52, gx=.8, hop=.08 * rage(t, 7), arms=.6 + .4 * rage(t, 3.5))); c((.0, 1.80, 5.05 - .14 * q), (.0, 1.80, 0), 1.52)
    elif t < T["seek"]:                                                                    # how strange. show it to me
        q = g("odd"); a = act(t, {**ST, **away}); b = act(t, {**BK, "pos": (0, .30, .05), "yaw": -.12, "gx": -.2}, (L[2] - .08, .3, dict(brow=.8, lid=.3, hr=.12, rh=(-.04, .30, .60), re=(-.50, .16, .30))), (W(2, "show") - .12, .35, dict(hr=0, lean=.12, lid=.5, smile=.7, lh=(.32, .34, .80), le=(.58, .12, .36), gx=-.1))); b["open"] = talk(t, L[2], W(2, "says") - .1) + talk(t, W(2, "show"), E[2]); c((.0, 1.58, 3.40 - .12 * q), (0, 1.42, .1), 1.60)
    elif t < T["cant"]:                                                                    # where is it?
        q = g("seek"); z = q; st = dict(rh=(-.44, .98, .20), re=(-.70, .50, .02), lh=(.44, .98, .20), le=(.70, .50, .02))
        a = act(t, {**ST, "pos": (0, .30, .1), "yaw": 0, "ang": -.2, "smile": 0}, (T["seek"] + .10, .25, dict(gy=.9, hp=-.10, brow=.9, **st)), (T["seek"] + .60, .25, dict(LAP, gy=0, hp=0, hy=.6, gx=.8)), (T["seek"] + 1.15, .25, dict(hy=-.6, gx=-.8)), (T["seek"] + 1.62, .2, dict(hy=0, gx=0, **WOW)))
        x = -.74 if z < 1.12 else .74; up = pop((z - .66) / .22) * (1 - ease((z - 1.02) / .12)) if z < 1.14 else pop((z - 1.24) / .22) * (1 - ease((z - 1.54) / .12)); p.update(temper=(x, .10 + .62 * up, -.42, .60, -.25 * x, -.9 * x, -.3, .2) if up > .02 else (0, 0, 0, 0, 0, 0, 0, 0)); c((.0, 1.62, 4.0 - .10 * q), (0, 1.36, .0), 1.58)
    elif t < T["when"]:                                                                    # I can't, not right now
        q = g("cant"); a = act(t, {**ST, "pos": (0, .30, .1), "yaw": .2, "gx": .3, "ang": -.6, "brow": .7}, (L[3] - .1, .3, dict(lh=(.62, .40, .50), le=(.64, .14, .16), rh=(-.62, .40, .50), re=(-.64, .14, .16), hr=.10)), (W(3, "right"), .3, dict(gx=-.4, hr=-.06))); a["open"] = talk(t, L[3], E[3]) * .8; c((.0, 1.55, 3.45 - .12 * q), (0, 1.40, .1), 1.60)
    elif t < T["pops"]:                                                                    # then when?
        q = g("when"); a = act(t, {**ST, **away}); b = act(t, {**BK, "pos": (0, .30, .05), "yaw": -.12, "gx": -.2, "lid": .4}, (L[4] - .08, .2, dict(brow=1., lid=.12, hp=.06, lean=.14, hr=-.08))); b["open"] = talk(t, L[4], E[4]); c((.0, 1.60, 2.80 - .12 * q), (0, 1.50, .1), 1.62)
    elif t < T["isnt"]:                                                                    # it just shows up!
        q = g("pops"); v = W(5, "shows") - .02; a = act(t, {**ST, "pos": (0, .30, .1), "yaw": .1, "gx": .2, "ang": -.5, "brow": .6}, (L[5] - .1, .3, dict(hr=.12, lh=(.60, .44, .46), le=(.64, .16, .14), rh=(-.60, .44, .46), re=(-.64, .16, .14))), (v + .06, .12, dict(**{**MAD, "mw": .17}, **FISTS, hp=.14, hr=0)), (v + .22, .2, dict(hp=0))); a["open"] = talk(t, L[5], E[5]) if t < v else .75 + .2 * math.sin(t * 13)
        if t > v: p.update(temper=on(a, .58, hop=.10 * rage(t - v) if t > v + .3 else 0, dy=.9 * (1 - ease((t - v) / .17)))); s(steam=.3 + .4 * min(1., t - v))
        c((.0, 1.70, 4.15 - .10 * q), (0, 1.68, .1), 1.58)
    elif t < T["born"]:                                                                    # then it is not who you are
        q = g("isnt"); v = W(6, "not") - .05; a = act(t, {**ST, "gx": .3, "ang": -.3, "brow": .5}, (v, .3, dict(gx=.5, gy=-.7, hp=.12, brow=.9, lid=.05)), (W(6, "who") + .1, .3, dict(smile=.2))); b = act(t, {**BK, "gx": -.3}, (L[6] - .1, .3, dict(rh=(-.40, .22, .72), re=(-.60, .10, .30), smile=.6)), (v, .3, dict(gx=-.4, gy=-.6, hp=.10)))
        b["open"] = talk(t, L[6], E[6]); top = on(a, .52); k = ease((t - T["isnt"] - .05) / .40); fl = (.02, .0, 1.42); P = mix(top[:3], fl, k); p.update(temper=(P[0], P[1] + .45 * math.sin(math.pi * k), P[2], mix(.52, .60, k), mix(.3, 0., k), .8 * math.sin(max(0, t - v) * 4.2) if t > v else 0, mix(1., -.6, ease((t - v) / .4)), 1 - k)); c((.0, 1.72, 4.95 - .12 * q), (.0, 1.55, 0), 1.52)
    elif t < T["today"]:                                                                   # you were not born with it
        q = g("born"); s(scn=8); a = act(t, {**HOLD, "ty": 9, "pos": (-.28, .66, .75), "yaw": .12, "lid": .35, "low": .4, "smile": .8, "brow": .3, "ang": -.3, "mw": .12, "hp": .22, "gy": -.55, "gx": -.1}, (W(7, "born"), .4, dict(hr=.10))); a["roll"] = .03 * math.sin(t * 2.4); p.update(baby=world(a, (.02, .44, .66)), size=1.25, broll=1.15 + .05 * math.sin(t * 2.4), cry=0, sleep=1)
        v = W(7, "not"); p.update(temper=(.78, .0, 1.00, .66, .55, -.7, mix(.6, -.8, ease((t - v) / .4)), .7 * (1 - ease((t - v) / .4)))); c((.12, 1.60, 4.55 - .14 * q), (.10, 1.02, .8), 1.56, 3.4)
    else:                                                                                  # ---- today ----
        s(scn=1)
        if t < T["visit"]:                                                                 # a message, and there it is
            q = g("today"); v = W(8, "angry") - .05; dn = W(8, "don't") - .05; s(phone=1, glow=.6); a = act(t, {**ME, **PH, "pos": (0, .62, -.42), "hp": .18, "gy": -.5, "smile": .3}, (v - .5, .2, dict(brow=.8, lid=0, smile=-.2)), (v + .08, .12, dict(**MAD, hp=.24)), (v + .22, .2, dict(hp=.10)), (dn, .3, dict(gy=0, hp=0, brow=.1, ang=.7)), (W(8, "angry", 1), .25, dict(gy=.8, hp=-.06, ang=-.5, brow=.7, flush=.5, smile=-.6)))
            if t > W(8, "i") - .02: a["open"] = talk(t, W(8, "i"), E[8]) * .7
            if v < t < dn + .3: a["hy"] += .04 * math.sin(t * 13)
            if t > v: p.update(temper=on(a, .54, hop=.10 * rage(t - v) if t > v + .3 else 0, dy=1.0 * (1 - ease((t - v) / .17)))); s(steam=.3 + .5 * ((t - v) % 1.6) / 1.6 if t < dn else 0)
            c((.0, 1.80, 4.65 - .13 * q), (.0, 1.80, -.3), 1.54)
        else:
            s(phone=2); seat = (.62, .52, .02)
            if t < T["leave"]:                                                             # anger is visiting
                q = g("visit"); k = ease((t - T["visit"] - .12) / .45); a = act(t, {**ME, **KNEE, "gy": .6, "brow": .6}, (T["visit"] + .2, .35, dict(hy=.45, gx=.6, gy=-.4, smile=.3)), (W(9, "visiting"), .3, dict(hr=.12, lh=(.56, .50, .50), le=(.62, .20, .16)))); top = on(a, .56); P = mix(top[:3], seat, k); p.update(temper=(P[0], P[1] + .40 * math.sin(math.pi * k), P[2], .60, -.35 * k, -.7 * k, mix(1., .15, ease((t - W(9, "is")) / .4)), 1 - k)); c((.05, 1.70, 4.60 - .12 * q), (.05, 1.56, -.3), 1.54)
            elif t < T["close"]:                                                           # and visitors leave
                q = g("leave"); v = W(10, "leave") - .15; k = ease((t - v) / 1.35); a = act(t, {**ME, **KNEE, "hy": .45, "gx": .6, "gy": -.4, "smile": .5}, (v, .3, dict(lh=(.62, .74, .44), le=(.66, .30, .16), hy=.6, gx=.8, gy=-.1, smile=.8)), (v + 1.35, .4, dict(KNEE, hy=0, gx=0, gy=0, lid=.5)))
                if t > v + .2 and t < v + 1.35: a["lh"] = (a["lh"][0] + .07 * math.sin(t * 12), a["lh"][1], a["lh"][2])
                p.update(temper=(mix(.62, 2.6, k), .52 + .20 * abs(math.sin(k * 9.4)) - .1 * k, mix(.02, .2, k), .60, mix(-.35, -1.2, ease((t - v) / .3)), -.6, -.7, 0) if k < .99 else (0, 0, 0, 0, 0, 0, 0, 0)); c((.05, 1.70, 4.55 - .10 * q), (.05, 1.56, -.3), 1.54)
            else:                                                                          # it peeks from behind the sofa
                q = g("close"); v = W(11, "show") - .1; a = act(t, {**ME, **KNEE, "smile": .7, "brow": .4, "lid": .25}, (W(11, "small"), .3, dict(hr=.10)), (v + .75, .25, dict(hr=0, hy=.45, gx=.8, gy=.1, brow=.8)), (v + 1.5, .35, dict(hy=0, gx=0, gy=0, brow=.4, lid=.45, smile=.9))); a["lid"] = max(a["lid"], blink(t, L[11] + .4, E[11] + 1.5))
                up = pop((t - v) / .3) * (1 - ease((t - v - 1.15) / .25)); p.update(temper=(.72, .88 + .30 * up, -1.12, .70, -.15, -.8, .1, .25) if up > .02 else (0, 0, 0, 0, 0, 0, 0, 0)); cam, tg, fv = END_CAM; k = 1 - ease(q / 2.2); c((cam[0], cam[1], cam[2] - .20 * k), tg, fv, 4.3)
    return crew(sc, jitter(a, n) if a else None, jitter(b, n + 50) if b else None, **p)


def cover():
    a = act(9, {**ST, **LAP, "pos": (-.66, .30, .25), "yaw": .22, "gx": .3, "gy": .7, "ang": -.6, "brow": .7, "smile": -.6, "flush": .4}); b = act(9, {**BK, "pos": (.70, .30, .15), "yaw": -.30, "gx": -.5, "gy": .6, "brow": .7, "lid": .25, "rh": (-.36, .30, .74), "re": (-.60, .12, .30)})
    return crew(dict(time=9.1, scn=0, apr=.012, cam=(.0, 1.80, 4.55), tgt=(.0, 1.86, .1), fov=1.52, foc=4.3), a, b, temper=on(a, .74, gx=.3))


def ambience(sr):
    """grumbles and stamps of the creature, quick peeks, a quiet temple, birds, a phone buzz, small hops walking away, one last peek."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(75); out = np.zeros(N)
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.1): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: x = np.arange(m) / sr; out[i:i + m] += g * fn(x)
    bell = lambda f, d: (lambda x: (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * d) * np.minimum(x / .004, 1))
    boing = lambda x: np.sin(2 * np.pi * (240 * x + 900 * x * x)) * np.exp(-x * 16); thud = lambda x: np.sin(2 * np.pi * 95 * x) * np.exp(-x * 26); pk = lambda x: np.sin(2 * np.pi * (520 * x + 1600 * x * x)) * np.exp(-x * 24)
    gr = np.sign(np.sin(2 * np.pi * (150 + 35 * np.sin(2 * np.pi * 5.3 * t)).cumsum() / sr)) * (.55 + .45 * np.sin(2 * np.pi * 7.1 * t)); gr = sosfilt(butter(2, [220, 1300], "band", fs=sr, output="sos"), gr)
    vs, va, dn = W(5, "shows"), W(8, "angry") - .05, W(8, "don't")
    out += gr * (env(.05, W(0, "and")) * .030 + env(vs + .1, T["isnt"] - .05) * .034 + env(va + .1, dn) * .030)
    for a0, b0, r in ((.1, T["ask"], 8.), (vs + .3, T["isnt"], 8.), (va + .3, dn, 8.)):
        q = a0
        while q < b0: hit(q, .14, thud, .12); q += math.pi / r
    for q in (vs, va): hit(q - .02, .22, boing, .16); hit(q + .15, .16, thud, .24)
    for q in (.66, 1.24): hit(T["seek"] + q, .12, pk, .09)
    for q in (T["isnt"] + .05, T["visit"] + .12): hit(q, .2, boing, .10); hit(q + .42, .14, thud, .14)
    hit(W(2, "show") - .1, 2.4, bell(392, 1.5), .035)
    q = T["born"] + .1
    while q < T["today"] - .3:
        f = 2600 + 500 * rg.random()
        for j in range(3): hit(q + j * .11, .08, lambda x, f=f: np.sin(2 * np.pi * (f * x + 5200 * x * x)) * np.sin(np.pi * np.minimum(x / .08, 1)), .013)
        q += .8 + .4 * rg.random()
    for i, f in enumerate((1046, 1318, 1568)): hit(W(7, "born") + i * .16, 1.4, bell(f, 3.), .020)
    out += noise(60, 320) * env(T["today"], DUR + 1, .2) * .022; hit(va - .55, .30, lambda x: np.sin(2 * np.pi * 165 * x) * (np.sin(2 * np.pi * 24 * x) > -.3) * np.minimum(1, (.30 - x) * 20), .06)
    v = W(10, "leave") - .15
    for i in range(4): hit(v + .10 + i * .28, .13, pk, .07 * (1 - .18 * i)); hit(v + .24 + i * .28, .1, thud, .10 * (1 - .18 * i))
    hit(W(11, "show") - .1, .14, pk, .09)
    for i, f in enumerate((1046, 1318, 1568, 2093)): hit(E[11] + .5 + i * .1, 1.5, bell(f, 3.2), .022)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1)
