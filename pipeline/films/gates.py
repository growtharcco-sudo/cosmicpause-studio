"""Clay film "Heaven or hell?" (The Gates of Paradise, 101 Zen Stories). Posed 12 times a second, like stop motion."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, ease, h, jitter, mix, pop, uniforms
SHADER, STEP, CAPTIONS = "clay3d.metal", 12, "pop"
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and key in w["w"].lower()][n]
def talk(t, line, a=None, b=None):                       # mouth shapes while the voice speaks these words
    ws = [w["t"] for w in WORDS if w["line"] == line]; a = ws[0] if a is None else a; b = E[line] if b is None else b
    if not a - .02 <= t <= b: return 0.
    return .22 + .70 * abs(math.sin(t * 11.3 + 1.7 * math.sin(t * 5.1)))
I0 = W(0, "is"); SAM = W(1, "\"i"); FACE = W(2, "face"); GRAB = W(3, "grabs"); DULL = W(4, "it's"); HERE = W(6, "here"); PUTS = W(7, "puts"); BOWS = W(7, "bows"); OPEN = W(8, "open"); FITS = W(9, "it"); THUMB = W(10, "thumb", 0); YOUR = W(10, "your", 1); PUT = W(12, "put")
T = dict(ask=I0 - .12, who=L[1] - .22, sam=SAM - .12, you=L[2] - .25, face=FACE - .1, red=L[3] - .3, grab=GRAB - .1, oh=L[4] - .2, dull=DULL - .12, up=L[5] - .22, soft=L[6] - .35, here=HERE - .1, stop=L[7] - .35, puts=PUTS - .15, bows=BOWS - .25,
         heaven=L[8] - .45, both=OPEN - .1, sofa=L[9] - .5, fits=FITS - .1, hot=L[10] - .3, thumb=YOUR - .1, gate=L[11] - .25, breath=L[12] - .45, put=PUT - .1, close=L[13] - .55)
CUTS = list(T.values()); SEAL_T = E[-1] + .9; SPP = 8; ENSO = (540, 700, 440); COVER_T = SAM + .75
TITLE = dict(rows=[("HEAVEN", (74, 168, 228)), ("OR HELL?", (226, 62, 34))], t0=0.0, t1=T["ask"] - .1, y=215)
S = dict(pos=(-.92, .65, .05), yaw=.75, ty=1, ang=.35, smile=-.35, lid=.30, tw=.2)
M = dict(pos=(1.0, .30, .1), yaw=-.75, ty=0, lh=(.12, .02, .50), rh=(-.12, .02, .50), lid=.45, smile=.25, pl=1, pr=1)
P = dict(pos=(0, .62, -.42), ty=2, lh=(.10, .32, .54), rh=(-.10, .32, .54), le=(.47, .12, .22), re=(-.47, .12, .22), hp=.22, gy=-.45, pl=1, pr=1, lid=.42, mw=.14)
RAISE = dict(le=(.70, .34, .02), lh=(.80, .66, .26), re=(-.72, .72, .10), rh=(-.62, 1.26, .30), pl=1, pr=1); GRIP = dict(rh=(.27, .16, .50), re=(-.30, .06, .46), pr=1, lh=(.34, .0, .34), le=(.52, .18, .02), pl=1)
UP_ = dict(swon=1, swp=(-.63, 1.36, .33), swd=(-.22, .95, -.20))
def norm(v): n = math.sqrt(sum(x * x for x in v)); return tuple(x / n for x in v)
UP_["swd"] = norm(UP_["swd"]); SHEATH = dict(swp=(.34, .14, .44), swd=norm((.09, -.28, -.96)))


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3)); a = b = None; s = sc.update; g = lambda k: (t - T[k])
    def c(cam, tgt, fov=1.7, foc=None, apr=.03): s(cam=cam, tgt=tgt, fov=fov, foc=foc or math.dist(cam, tgt) - .35, apr=apr)
    if t < T["ask"]:                                                                       # he stomps in; the monk does not even open his eyes
        k = min(1, max(0, (t + .45) / 1.35)); st = abs(math.sin(k * 3 * math.pi)) * (k < 1); x = mix(-2.3, -.92, k)
        a = act(t, {**S, "pos": (x, .65 + .13 * st, .05), "roll": .10 * math.sin(k * 3 * math.pi) * (k < 1), "le": (.56, .22, .0), "re": (-.56, .22, .0), "lh": (.50, .0, .22), "rh": (-.50, .0, .22), "pl": 1, "pr": 1}, (1.0, .3, dict(hp=.12, ang=.8)))
        b = act(t, {**M, "lid": 1.02, "low": .3, "smile": .15}, (1.15, .2, dict(lid=.62, gx=-.1)))
        e = ease(t / T["ask"]); c((-.1 + .1 * e, 1.75, 5.6 - .7 * e), (.02, 1.62, 0), 1.62)
    elif t < T["who"]:                                                                     # heaven? hell?
        a = act(t, {**S, "yaw": .22, "open": talk(t, 0, I0), "mw": .15, "smile": -.1, "lid": .12, "brow": .4, "ang": .1}, (W(0, "heaven") - .15, .25, dict(gy=.55, gx=.1, hp=-.16, brow=.55, lid=.0)), (W(0, "hell") - .2, .25, dict(gy=-.55, hp=.16, brow=-.1, lid=.35, ang=.6)))
        e = g("ask") / (T["who"] - T["ask"]); c((-.62, 1.92, 2.75 - .35 * e), (-.88, 1.72, .1), 1.72)
    elif t < T["sam"]:                                                                     # who are you?
        b = act(t, {**M, "yaw": -.30, "lid": .92, "open": talk(t, 1, None, W(1, "asks")), "mw": .12, "smile": 0}, (T["who"] + .12, .25, dict(lid=.40, brow=.45, gx=-.18, hr=.10)), (W(1, "asks"), .3, dict(smile=.45, ang=-.2)), )
        b["lid"] = max(b["lid"], blink(t, W(1, "monk") + .05)); e = g("who") / 2; c((.70, 1.52, 2.75 - .3 * e), (.98, 1.33, .1), 1.72)
    elif t < T["you"]:                                                                     # I am a samurai: chest out, fist on the chest
        a = act(t, {**S, "yaw": .30, "open": talk(t, 1, SAM), "mw": .18, "ang": .55, "lid": .32}, (T["sam"], .3, dict(lean=-.10, hp=-.16, brow=.35, smile=.35, tw=1.3, rh=(-.02, .34, .44), re=(-.58, .22, .22), lh=(.40, .06, .10), le=(.66, .24, -.06), pr=1, pl=1)), (W(1, "samurai") + .35, .15, dict(tw=.5)), (W(1, "samurai") + .5, .15, dict(tw=1.4)))
        e = g("sam"); c((-.55 - .05 * e, 1.05, 3.05 - .15 * e), (-.88, 1.45, .1), 1.62)
    elif t < T["face"]:                                                                    # you? a soldier? he laughs and points
        o = talk(t, 2, None, W(2, "face")); sh = .05 * math.sin(t * 24) * (t > W(2, "soldier") + .3)
        b = act(t, {**M, "yaw": -.36, "open": o, "mw": .20, "smile": .7, "lid": .30, "brow": .5}, (T["you"] + .1, .25, dict(rh=(-.28, .42, .80), re=(-.50, .26, .36), pr=2, hr=-.10, hp=-.05)), (W(2, "soldier") + .1, .25, dict(hp=-.20, lid=.75, low=.7, smile=1.)))
        b["pos"] = (1.0, .30 + sh, .1); e = g("you"); c((.55, 1.48, 2.95 - .1 * e), (.95, 1.25, .1), 1.66)
    elif t < T["red"]:                                                                     # the insult lands
        tw = .35 * (h(n) > .2) * (t > W(2, "beggar")); a = act(t, {**S, "yaw": .16, "lid": .05, "low": .05, "ang": 0, "brow": .8, "smile": -.2, "gx": .12, "mw": .12}, (W(2, "beggar") - .05, .2, dict(smile=-.9, ang=.7, brow=.1, open=.15, tw=-.6)), (E[2] + .1, .3, dict(open=0, lid=.3 + tw)))
        e = g("face"); c((-.78, 1.88, 2.05 - .22 * e), (-.90, 1.80, .1), 1.72)
    elif t < T["grab"]:                                                                    # red, and steam
        a = act(t, {**S, "yaw": .16, "lid": .28, "ang": .8, "brow": 0, "smile": -.9, "gx": .1, "mw": .19}, (W(3, "goes") - .35, .9, dict(flush=1, cheek=.7), ease), (W(3, "red") - .1, .2, dict(ang=1.25, brow=-.35, open=.32, smile=-.7)))
        a["hy"] += .035 * math.sin(n * 2.4) * (t > W(3, "red")); s(steam=max(.001, t - W(3, "red") + .1) if t > W(3, "red") - .1 else 0, hell=.12 * ease(g("red") / 1.2)); c((-.72, 1.84, 2.35), (-.90, 1.84, .1), 1.62)
    elif t < T["oh"]:                                                                      # the hand on the sword
        a = act(t, {**S, "yaw": .45, "flush": 1, "ang": 1.2, "smile": -.8, "rh": (-.30, .22, .46), "pr": 0}, (T["grab"] + .05, .3, GRIP)); q = .012 * math.sin(n * 2.6) * (g("grab") > .4); a["rh"] = (a["rh"][0] + q, a["rh"][1], a["rh"][2])
        s(hell=.16); c((-.12, 1.12, 1.85), (-.52, .90, .38), 1.62, 1.55, .03)
    elif t < T["dull"]:                                                                    # oh, you have a sword!
        b = act(t, {**M, "yaw": -.32, "open": talk(t, 4, None, W(4, "it's") - .1), "mw": .15, "smile": .3, "lid": .35}, (T["oh"] + .1, .25, dict(lid=-.05, low=0, brow=1.0, gx=-.2, gy=-.25, hp=.06)), (W(4, "sword"), .3, dict(smile=.8, hr=.12)))
        s(hell=.10); c((.62, 1.55, 2.75), (.97, 1.34, .1), 1.70)
    elif t < T["up"]:                                                                      # too dull to cut off my head: pat, pat
        pat = .09 * abs(math.sin((t - T["dull"]) * 8.5)); b = act(t, {**M, "yaw": -.20, "open": talk(t, 4, DULL), "mw": .15, "smile": .6, "lid": .55, "low": .5, "brow": .3}, (T["dull"], .3, dict(hr=.10, lh=(.10, 1.84, .24), le=(.68, 1.30, .20), pl=0)))
        if t > T["dull"] + .3: b["lh"] = (b["lh"][0], b["lh"][1] + pat, b["lh"][2])
        s(hell=.12); c((.74, 1.60, 3.05), (1.02, 1.48, .1), 1.68)
    elif t < T["soft"]:                                                                    # up goes the sword
        k = pop(g("up") / .45); a = act(t, {**S, "yaw": .30, "flush": 1, "ang": 1.25, "brow": -.2, "open": .5, "smile": -.5, "mw": .20, **GRIP}, (T["up"], .45, {**RAISE, "open": 1., "hp": -.08, "lean": -.12})); s(**{q: mix(SHEATH[q], UP_[q], k) if q != "swon" else 1 for q in UP_}); s(swd=norm(sc["swd"]))
        s(steam=t - T["up"] + .2, hell=mix(.2, .72, ease(g("up") / 1.1))); c((-.30, .72, 3.7), (-.92, 1.72, .1), 1.42)
    elif t < T["here"]:                                                                    # very softly
        b = act(t, {**M, "yaw": -.10, "lid": .50, "smile": .05, "open": .0, "mw": .10, "gx": -.10}, (W(6, "softly") - .1, .4, dict(lid=.62, brow=-.1, smile=.18), ease)); b["lid"] = max(b["lid"], blink(t, T["soft"] + .9)); e = g("soft") / (T["here"] - T["soft"])
        s(hell=.72); c((.86, 1.50, 2.35 - .5 * ease(e)), (1.0, 1.42, .1), 1.72)
    elif t < T["stop"]:                                                                    # here open the gates of hell
        a = act(t, {**S, "yaw": .48, "flush": 1, "ang": 1.25, "open": .85 + .15 * math.sin(n * 2.), "smile": -.5, "mw": .2, **RAISE, "lean": -.10}, (T["here"] + .9, .5, dict(lid=.0, low=.0, ang=.6, brow=.5))); a["roll"] += .02 * math.sin(n * 2.7); s(**UP_)
        b = act(t, {**M, "lid": .55, "open": .5 * talk(t, 6, HERE), "mw": .11}); e = g("here") / (T["stop"] - T["here"]); s(hell=mix(.72, 1., ease(e * 3)), steam=t, roll=.05 * (1 - ease(e))); c((.10, 1.30, 5.7 - 1.15 * ease(e)), (-.02, 1.55, 0), 1.58)
    elif t < T["puts"]:                                                                    # he stops, he sees it
        r = ease((t - W(7, "sees") + .35) / 1.1); a = act(t, {**S, "yaw": .14, "flush": 1 - r, "ang": .6, "open": .8, "smile": -.4, "mw": .18, "lid": 0, "low": 0, "brow": .5, **RAISE}, (T["stop"] + .35, .5, dict(open=.12, mw=.10)), (W(7, "sees") - .1, .6, dict(ang=-.55, brow=.75, open=0, smile=-.05, lid=.15, gx=.2)))
        a["lid"] = max(a["lid"], blink(t, W(7, "stops") + .42, W(7, "stops") + .62)); s(**UP_); s(hell=1 - .82 * r); c((-.76, 1.86, 2.25), (-.92, 1.86, .1), 1.55)
    elif t < T["heaven"]:                                                                  # sword away, and he bows
        k = pop(g("puts") / .5); a = act(t, {**S, "yaw": .62, "ang": -.4, "brow": .35, "lid": .4, "smile": 0, **RAISE}, (T["puts"], .5, GRIP), (T["bows"], .28, dict(rh=(-.10, .12, .52), lh=(.10, .12, .52), re=(-.46, .12, .24), le=(.46, .12, .24), pr=0, pl=0)), (T["bows"] + .1, .7, dict(lean=.78, hp=.30, lid=1.0, smile=.2), ease))
        s(**{q: mix(UP_[q], SHEATH[q], min(1, k)) if q != "swon" else (1 if k < .95 else 0) for q in UP_}); s(swd=norm(sc["swd"]))
        b = act(t, {**M, "lid": .55, "smile": .3}); s(hell=.18 * (1 - ease(g("puts") / .8))); c((.10, 1.55, 5.1), (-.05, 1.28, 0), 1.60)
    elif t < T["both"]:                                                                    # and here
        k = ease(g("heaven") / 2.2); a = act(t, {**S, "yaw": .62, "lean": .78, "hp": .30, "lid": 1., "smile": .3, "rh": (-.10, .12, .52), "lh": (.10, .12, .52), "ang": -.4}, (T["heaven"] + .9, .6, dict(lean=.1, hp=.0, lid=.05, low=.05, brow=.9, gy=-.2)))
        b = act(t, {**M, "open": talk(t, 8, None, W(8, "says")), "mw": .13, "smile": .7, "lid": .5}); s(heav=.62 * k); c((.05, 1.75 - .15 * k, 5.1), (.02, 1.30, 0), 1.58)
    elif t < T["sofa"]:                                                                    # open the gates of heaven
        k = ease((g("both") + .5) / 2.2); a = act(t, {**S, "yaw": .30, "ang": -.45, "brow": .9, "lid": .08, "low": .1, "smile": .75, "mw": .2, "gy": .3}, (OPEN + .5, .3, dict(open=.45, gx=.4, hy=.2)), (OPEN + 1.2, .3, dict(gx=-.3, hy=-.25, open=.6, tw=1.3)))
        b = act(t, {**M, "yaw": -.42, "open": talk(t, 8, OPEN), "mw": .15, "smile": 1., "lid": .62, "low": .6}, (E[8] + .1, .3, dict(lh=(.62, .66, .42), le=(.70, .22, .20), rh=(-.62, .66, .42), re=(-.70, .22, .20), pl=0, pr=0))); s(heav=.62 + .38 * k); e = g("both") / (T["sofa"] - T["both"]); c((.05, 1.42, 4.6 + .7 * ease(e)), (.04, 1.45, 0), 1.55)
    elif t < T["fits"]:                                                                    # today
        b = None; a = act(t, {**P, "smile": .1}, (T["sofa"] + .5, .3, dict(smile=.3, brow=.2))); a["lid"] = max(a["lid"], blink(t, L[9] + .7)); s(scn=1, phone=1, glow=.6); e = g("sofa"); c((.55 - .1 * e, 1.75, 4.75 - .2 * e), (.02, 1.42, -.3), 1.62)
    elif t < T["hot"]:                                                                     # it fits in your pocket
        a = act(t, {**P, "lh": (.10, .36, .60), "rh": (-.10, .36, .60)}); s(scn=1, phone=1, glow=.8); e = g("fits"); c((.72 - .1 * e, 1.80, 1.80), (.0, 1.12, .15), 1.55, 1.75, .035)
    elif t < T["thumb"]:                                                                   # one rude message
        f = ease((t - W(10, "face") + .3) / .9); a = act(t, {**P, "hp": .08, "gy": -.5, "lid": .30}, (W(10, "rude") - .05, .25, dict(lid=-.02, low=.0, brow=.8, open=.2, mw=.10)), (W(10, "face") - .1, .4, dict(ang=1.1, brow=-.2, lid=.32, smile=-.9, open=0, cheek=.6, mw=.16)))
        a["flush"] = f; a["hy"] += .03 * math.sin(n * 2.4) * (f > .8); s(scn=1, phone=1, glow=.7, pfire=1.3 * ease((t - W(10, "hot") + .1) / .4), steam=max(0, t - W(10, "hot"))); c((.22, 1.62, 1.85), (.0, 1.60, -.1), 1.55)
    elif t < T["gate"]:                                                                    # thumb over send
        e = g("thumb"); s(scn=2, thumb=mix(.75, .22, pop(e / .6)) + .02 * math.sin(n * 2.3), pfire=.55 + .45 * ease(e), bub=pop((e + .3) / .4)); c((-.35, -.5, 5.3), (.05, -.05, 0), 1.72, 5.1, .05)
    elif t < T["breath"]:                                                                  # that is the gate
        e = g("gate") / (T["breath"] - T["gate"]); s(scn=2, thumb=.20 - .09 * ease(e * 1.2) + .016 * math.sin(n * 2.9), pfire=1.); c((-.55 + .2 * e, -1.95, 2.5 - .25 * e), (.42, -.92, .22), 1.62, 2.55, .05)
    elif t < T["put"]:                                                                     # one breath
        q = ease((t - T["breath"]) / .75); r = ease((t - W(12, "breath")) / .7); a = act(t, {**P, "flush": 1 - r, "hp": .0, "gy": -.2, "ang": .5 - .8 * r, "lid": .35, "smile": -.5}, (T["breath"] + .1, .6, dict(cheek=1.6, lid=1.0, mw=.08, smile=0, lean=-.08, hp=-.10), ease), (W(12, "breath") + .05, .5, dict(cheek=0, open=.35, mw=.07, lean=.03, hp=.02, brow=.3), ease))
        s(scn=1, phone=1, pfire=1.1 * (1 - r), glow=.5); c((.15, 1.68, 2.05), (.0, 1.58, -.1), 1.58)
    else:                                                                                  # down; a flower; which gate?
        dn = t > PUT + .30; a = act(t, {**P, "hp": .05, "smile": .1, "brow": .3, "lid": .45, "gx": .3}, (T["put"], .35, dict(lh=(.52, .06, .52), le=(.56, .16, .22), hy=.35, gx=.45, gy=-.45, pl=0, rh=(-.18, .02, .44))), (PUT + .5, .4, dict(smile=.75, brow=.5, low=.5, hy=.22)), (T["close"] + .35, .5, dict(hy=0, gx=0, gy=.0, hp=0, lh=(.20, .04, .50), hr=.05)), (E[13] + .7, .4, dict(smile=.95, low=.6)))
        a["lid"] = max(a["lid"], blink(t, L[13] + .3, L[13] + 1.4, E[13] + 1.5)); s(scn=1, phone=2 if dn else 1, pbloom=min(1.2, max(0, (t - PUT - .75) / .7)))
        if t < T["close"]: c((.55, 1.70, 3.5), (.22, 1.20, -.2), 1.62)
        else: e = ease(g("close") / 4); c((.12, 1.62, 3.9 + .45 * e), (.02, 1.50 - .05 * e, -.3), 1.60)
    return uniforms(sc, jitter(a, n) if a else None, jitter(b, n + 50) if b else None)


def cover():
    """the cover: one furious, one perfectly calm."""
    a = act(9, {**S, "pos": (-.56, .65, .1), "yaw": .34, "flush": 1, "ang": 1.25, "brow": -.2, "lid": .26, "smile": -.8, "open": .45, "mw": .2, "tw": .6, **GRIP, "hy": .1, "gx": .35})
    b = act(9, {**M, "pos": (.66, .36, .1), "yaw": -.36, "lid": .52, "smile": .35, "gx": -.25})
    return uniforms(dict(time=9., steam=.62, hell=.12, cam=(.04, 1.80, 4.15), tgt=(.04, 2.03, 0), fov=1.62, foc=3.75, apr=.03), a, b)


def ambience(sr):
    """toy theatre sounds: steps, steam, steel, fire, pops, birds."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(9); out = np.zeros(N)
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.2): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: x = np.arange(m) / sr; out[i:i + m] += g * fn(x)
    for k in (0.0, .45, .88): hit(k, .16, lambda x: np.sin(2 * np.pi * (95 * x - 130 * x * x)) * np.exp(-x * 26), .17)
    steel = lambda x: sum(np.sin(2 * np.pi * f * x) / (i + 1) for i, f in enumerate((2350, 3720, 5180, 6900))) * np.exp(-x * 5.5) * np.minimum(x / .03, 1)
    hit(T["up"] + .05, .9, steel, .050); hit(T["puts"] + .42, .35, lambda x: steel(x) * np.exp(-x * 14), .045); hit(T["puts"] + .48, .12, lambda x: np.sin(2 * np.pi * 180 * x) * np.exp(-x * 40), .15)
    for a in (T["dull"] + .37, T["dull"] + .74, T["dull"] + 1.11): hit(a, .08, lambda x: np.sin(2 * np.pi * (420 * x - 900 * x * x)) * np.exp(-x * 50), .10)
    out += noise(2500, 8000) * (env(W(3, "red"), T["grab"], .12) + .6 * env(W(10, "hot"), T["thumb"], .1)) * .030
    crack = (rg.random(N) > .99972) * rg.random(N); crack = sosfilt(butter(1, [900, 6000], "band", fs=sr, output="sos"), crack); fire = noise(60, 420) * .16 + crack * 1.6
    out += fire * (env(T["up"] + .5, W(7, "sees") + .3, .4) + .40 * env(W(10, "hot"), T["breath"] + .7, .3)) * .55
    for i in range(16): a = T["heaven"] + .25 + i * .15 + .05 * h(i); f = 520 * 2 ** (((i * 5) % 12) / 12); hit(a, .12, lambda x, f=f: np.sin(2 * np.pi * (f * x + f * 2.2 * x * x)) * np.exp(-x * 34), .055)
    hit(PUT + .85, .16, lambda x: np.sin(2 * np.pi * (600 * x + 1500 * x * x)) * np.exp(-x * 26), .09); hit(PUT + .28, .1, lambda x: np.sin(2 * np.pi * 150 * x) * np.exp(-x * 38), .16)
    for i in range(7): a = T["both"] + .2 + i * .31; hit(a, .16, lambda x, i=i: np.sin(2 * np.pi * (2900 + 260 * (i % 3)) * x + 5 * np.sin(2 * np.pi * 24 * x)) * np.sin(np.pi * np.minimum(x / .16, 1)), .016)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1)
