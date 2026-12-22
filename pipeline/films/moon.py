"""Clay film "Nothing to steal" (The Moon Cannot Be Stolen, 101 Zen Stories). Puppet a: thief / street person, puppet b: the monk."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, ease, h, jitter, mix, pop, uniforms
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 8
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and key in w["w"].lower()][n]
def talk(t, line, a=None, b=None):
    ws = [w["t"] for w in WORDS if w["line"] == line]; a = ws[0] if a is None else a; b = E[line] if b is None else b
    return .22 + .66 * abs(math.sin(t * 11.3 + 1.7 * math.sin(t * 5.1))) if a - .02 <= t <= b else 0.
T = dict(chest=L[1] - .22, droop=W(1, "steal") - .12, hear=L[2] - .25, home=W(2, "monk") - .12, kind=L[3] - .2, empty=W(3, "should") - .25, please=L[4] - .2, gift=W(4, "take") - .1, stare=E[4] + .7, run=W(5, "takes") - .16,
         sit=L[6] - .35, look=W(6, "looks") - .08, poor=L[7] - .25, wish=W(7, "wish") - .2, street=L[8] - .35, plan=L[9] - .15, job=W(9, "job") - .15, mood=W(9, "good") - .12, up=L[10] - .3, face=L[11] - .3, close=L[12] - .4)
CUTS = list(T.values()); SEAL_T = E[-1] + .9
TITLE = dict(rows=[("NOTHING", (250, 188, 36)), ("TO STEAL", (238, 226, 200))], t0=0.0, t1=T["chest"] - .1, y=205)
NIGHT = dict(night=1., apr=.022)
MOON = (0., 5.0, -4.7); END_CAM = ((.0, 1.25, 6.6), (.0, 2.78, 0), 1.42); MR = 1.30
def project(cam, tgt, fov, p):
    def sub(a, b): return tuple(x - y for x, y in zip(a, b))
    def dot(a, b): return sum(x * y for x, y in zip(a, b))
    def nrm(a): n = math.sqrt(dot(a, a)); return tuple(x / n for x in a)
    def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    f = nrm(sub(tgt, cam)); r = nrm(cross(f, (0, 1, 0))); u = cross(r, f); d = sub(p, cam); z = dot(d, f) / fov; return 540 + dot(d, r) / z * 960, 960 - dot(d, u) / z * 960, 960 / z
_x, _y, _s = project(*END_CAM, MOON); ENSO = (round(_x), round(_y), round(_s * MR * 1.30))
def hill(x, z): return -2.6 + 2.62 * math.sqrt(max(0, 1 - (x / 7) ** 2 - ((z + .6) / 3.6) ** 2))

TH = dict(ty=3, pos=(-.95, .62, -1.02), lid=.22, brow=.1, ang=.3, mw=.17); MK = dict(ty=4, pos=(1.08, .66, -.75), yaw=-.35, lid=.36, low=.35, smile=.7, mw=.18, brow=.3)
LAN = dict(rh=(-.40, .52, .52), re=(-.52, .20, .20), pr=1, lh=(.40, -.02, .20), le=(.50, .20, .02))
UND = dict(MK, ty=5); SIT = dict(UND, ty=6, lh=(.42, .0, .40), rh=(-.42, .0, .40), le=(.50, .20, .10), re=(-.50, .20, .10))
SP = dict(ty=7, pos=(0, .62, -.42), le=(.52, .10, .20), re=(-.52, .10, .20), lh=(.38, .30, .50), rh=(-.38, .30, .50), lid=.42, smile=-.45, brow=.1, ang=-.55, mw=.13, hp=.14, gy=-.35)
STREET = dict(scn=5, lamp=1.5, lampp=(1.5, 2.85, -.95), cloth=3, moonr=MR, **NIGHT)


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=3, **NIGHT); a = b = None; s = sc.update; g = lambda k: t - T[k]
    def c(cam, tgt, fov=1.7, foc=None): s(cam=cam, tgt=tgt, fov=fov, foc=foc or math.dist(cam, tgt) - .35)
    def lamp(p, k=1.): s(lamp=.62 * k * (.96 + .04 * math.sin(n * 2.1)), lampp=p)
    if t < T["chest"]:                                                                     # tiptoe through the door
        k = min(1, (t + .35) / 2.7); ph = 1.6 + k * 15; x, z = mix(1.05, -.25, k), mix(-1.15, .25, k); st = abs(math.cos(ph)); w = math.sin(ph)
        a = act(t, {**TH, "pos": (x, .62 + .05 * st, z), "yaw": -.42, "tw": ph, "lean": .16, "roll": .07 * w, "lh": (.30, .60 + .10 * w, .46), "rh": (-.30, .60 - .10 * w, .46), "le": (.52, .26, .22), "re": (-.52, .26, .22), "smile": .55, "gx": .45 * (1 if math.sin(t * 5) > 0 else -1), "hy": .16 * math.sin(t * 5), "lid": .15, "ang": .5})
        s(aux=min(1, .45 + t * 2.2)); e = t / T["chest"]; c((-.05, 1.55, 5.5 - .6 * e), (.12, 1.72, -.3), 1.58, 5.2)
    elif t < T["droop"]:                                                                   # the chest: a moth
        o = pop((t - W(1, "is") + .1) / .45); m = (t - W(1, "nothing") - .1) / 2.2
        a = act(t, {**TH, "lean": .16, "hp": .20, "gy": -.5, "smile": .9, "mw": .20, "lid": .08, "lh": (.42, .02, .44), "rh": (-.42, .02, .44)}, (W(1, "is"), .4, dict(lh=(.50, .50, .50), rh=(-.50, .50, .50), le=(.58, .20, .20), re=(-.58, .20, .20), lean=.24)), (W(1, "in", 1), .35, dict(gy=.1, hp=0, smile=.1, lid=0, low=0, brow=.5, ang=-.1)))
        s(aux=1 + max(0, min(1.05, o)), steam=max(0, m)); c((-.62, 1.92, 3.15), (-.94, 1.32, -.2), 1.62)
    elif t < T["hear"]:                                                                    # nothing
        m = (t - W(1, "nothing") - .1) / 2.2; a = act(t, {**TH, "yaw": .08, "lid": .0, "low": .0, "brow": .5, "ang": -.2, "smile": .0, "gy": .30, "gx": -.1, "mw": .12}, (T["droop"] + .1, .35, dict(smile=-1., ang=-.8, gy=-.1, lid=.45, brow=.2, hp=.08)))
        s(aux=2, steam=m); c((-.80, 1.80, 1.45), (-.95, 1.74, -.8), 1.62)
    elif t < T["home"]:                                                                    # a warm light behind him
        k = pop(g("hear") / .3); a = act(t, {**TH, "pos": (-.55, .62, .30), "yaw": -.55, "tw": 1.57, "lean": .1, "lid": .3, "smile": -.2}, (T["hear"] + .12, .18, dict(lid=-.05, low=-.02, brow=.7, ang=-.3, gx=.6, lh=(.42, .95, .30), rh=(-.42, .95, .30), le=(.62, .52, .10), re=(-.62, .52, .10), mw=.08, open=.3)))
        lamp((.75, 1.5, -.3), max(.03, min(1, k))); s(aux=2); c((-.35, 1.60, 2.95), (-.52, 1.58, .3), 1.62)
    elif t < T["kind"]:                                                                    # the monk is home
        a = act(t, {**TH, "pos": (-.72, .62, .55), "yaw": -.55, "tw": 1.57, "lid": 0, "low": 0, "brow": .7, "ang": -.3, "gx": -.1, "lh": (.42, .95, .30), "rh": (-.42, .95, .30), "le": (.62, .52, .10), "re": (-.62, .52, .10), "mw": .10, "open": .3}, (W(2, "comes"), .2, dict(gx=.75, hy=.30)), (E[2] + .15, .35, dict(smile=.9, open=0, mw=.2, low=.4)), (E[2] + .3, .25, dict(rh=(-.50, .82, .42), pr=0)))
        b = act(t, {**MK, "pos": (1.02, .66, -1.0), "yaw": -.42, "lid": .1, "brow": .8, "smile": .1, **LAN}, (W(2, "home"), .3, dict(smile=.9, lid=.35, hr=.08)))
        b["lid"] = max(b["lid"], blink(t, W(2, "comes") + .05)); lamp((.52, 1.10, -.45)); s(aux=2); e = g("home"); c((.05, 1.55, 5.0 - .25 * e), (.12, 1.40, -.2), 1.62, 4.9)
    elif t < T["empty"]:                                                                   # you came a long way to see me
        b = act(t, {**MK, "pos": (1.02, .66, -.6), "yaw": -.22, "open": talk(t, 3, None, W(3, "he")), "smile": .85, **LAN}, (W(3, "long") - .1, .35, dict(hr=.10, brow=.7, lh=(.10, .36, .44), le=(.52, .20, .20))), (W(3, "see"), .4, dict(hr=-.06, lid=.55, low=.6)))
        b["lid"] = max(b["lid"], blink(t, W(3, "came") + .1)); lamp((.50, 1.32, .12)); s(aux=1); e = g("kind"); c((.72, 1.72, 2.35 - .10 * e), (.96, 1.52, -.4), 1.62)
    elif t < T["please"]:                                                                  # empty hands
        a = act(t, {**TH, "pos": (-.70, .62, .20), "yaw": .62, "lid": .05, "low": .1, "brow": .5, "ang": -.4, "smile": .1, "gx": .1, "mw": .11}, (W(3, "leave"), .3, dict(lh=(.36, .46, .58), rh=(-.36, .46, .58), le=(.54, .16, .24), re=(-.54, .16, .24), gy=-.6, hp=.2)), (W(3, "hands") + .1, .3, dict(gy=.0, hp=0, smile=-.8, brow=.6, lid=.2, ang=-.8)))
        b = act(t, {**MK, "pos": (.98, .66, -.05), "yaw": -.66, "open": talk(t, 3, W(3, "should")), **LAN, "gx": -.1}, (W(3, "empty") - .1, .25, dict(gy=-.4, hp=.14, brow=.6)), (E[3], .3, dict(gy=0, hp=0, smile=1., hr=.1)))
        lamp((.40, .98, .62)); s(aux=1); e = g("empty"); c((.10, 1.60, 4.55 - .2 * e), (.14, 1.42, 0), 1.66)
    elif t < T["gift"]:                                                                    # please
        b = act(t, {**MK, "pos": (1.02, .66, -.4), "yaw": -.18, "open": talk(t, 4, None, W(4, "take") - .1), "lid": .1, "brow": .7, "lh": (.12, .30, .46), "le": (.52, .16, .2), **{k: LAN[k] for k in ("rh", "re", "pr")}}, (T["please"] + .05, .2, dict(lh=(.42, .98, .52), le=(.64, .46, .28), pl=2)))
        lamp((.50, 1.32, .30)); s(aux=1); c((.80, 1.75, 2.45), (1.0, 1.55, -.2), 1.66)
    elif t < T["stare"]:                                                                   # take my clothes
        b = act(t, {**UND, "pos": (1.02, .66 + .06 * max(0, math.sin(g("gift") * 9)) * (g("gift") < .7), -.3), "yaw": -.42, "open": talk(t, 4, T["gift"]), "smile": 1., "mw": .2, "lh": (.13, .20, .46), "rh": (-.13, .20, .46)}, (T["gift"], .3, dict(lh=(.13, .30, .74), rh=(-.13, .30, .74), le=(.44, .14, .30), re=(-.44, .14, .30), brow=.7)), (E[4] + .1, .3, dict(hr=.12, lid=.5, low=.6)))
        a = act(t, {**TH, "pos": (-.78, .62, .15), "yaw": .72, "lid": .0, "low": .0, "brow": .9, "ang": -.4, "mw": .09, "gy": -.15}, (W(4, "clothes") - .1, .2, dict(open=.8, mw=.12)))
        lamp((1.75, .28, .35), .9); s(aux=1, cloth=2); e = g("gift"); c((.16, 1.45, 4.75 - .25 * e), (.14, 1.28, 0), 1.66)
    elif t < T["run"]:                                                                     # so confused
        m = W(5, "confused"); a = act(t, {**TH, "pos": (-.78, .62, .15), "yaw": .22, "lid": .0, "low": .0, "brow": .8, "ang": -.3, "open": .75, "mw": .11, "gy": -.45, "gx": .3}, (W(5, "thief") + .1, .15, dict(gy=.05)), (W(5, "is") + .05, .15, dict(gy=-.45)), (W(5, "so"), .15, dict(gy=.05, open=.1)), (m, .3, dict(hr=.24, ang=.7, lid=.3, smile=-.3, brow=.3)))
        a["lid"] = max(a["lid"], blink(t, W(5, "is") - .05, m + .35, m + .6)); lamp((.9, 1.1, .8), .8); s(aux=1); e = g("stare"); c((-.52, 1.78, 2.35 - .15 * e), (-.76, 1.68, .15), 1.62)
    elif t < T["sit"]:                                                                     # and runs
        k = g("run") / (T["sit"] - T["run"]); x = mix(-1.75, 2.35, k); ph = 1.6 + t * 17; z = .35; a = act(t, {**TH, "pos": (x, hill(x, z) + .60 + .16 * abs(math.cos(ph)), z), "yaw": 1.05, "tw": ph, "lean": .26, "roll": .06 * math.sin(ph), "lh": (.16, .24, .50), "rh": (-.16, .24, .50), "le": (.46, .10, .20), "re": (-.46, .10, .20), "lid": 0, "low": 0, "brow": .8, "ang": -.3, "open": .6, "mw": .16, "smile": .2, "hy": -.35})
        s(scn=4, moonr=1.35, cloth=1); c((.15 + .25 * k, 1.35, 5.4), (.25 + .25 * k, 1.75, 0), 1.45, 4.9)
    elif t < T["look"]:                                                                    # he sits down with nothing
        d = W(6, "sits"); k = min(1, max(0, (t - d + .1) / .28)); y = hill(.1, .7) + .245 + .62 * (1 - k * k) - .05 * math.exp(-((t - d - .22) / .07) ** 2); bs = SIT if k > .35 else {**UND, "le": SIT["le"], "re": SIT["re"]}
        b = act(t, {**bs, "pos": (.1, y if k > .35 else hill(.1, .7) + .655, .7), "yaw": -.30, "smile": .3, "gx": -.1}, (W(6, "nothing") - .1, .3, dict(lh=(.60, .34, .46), rh=(-.60, .34, .46), le=(.60, .12, .20), re=(-.60, .12, .20), brow=.8, smile=.5)), (W(6, "left") + .15, .3, dict(lh=(.42, .0, .40), rh=(-.42, .0, .40), smile=.8, low=.5)))
        b["lid"] = max(b["lid"], blink(t, W(6, "with"))); s(scn=4, moonr=0); e = g("sit"); c((-.38, 1.35, 4.25 - .35 * e), (.04, 1.02, .7), 1.62)
    elif t < T["poor"]:                                                                    # and looks up at the moon
        e = g("look") / (T["poor"] - T["look"]); b = act(t, {**SIT, "pos": (-.30, hill(-.3, .7) + .245, .7), "yaw": 2.95, "hp": .12}, (W(6, "up") - .1, .5, dict(hp=-.30, hy=.10)))
        s(scn=4, moonr=mix(1.32, 1.42, ease(e))); c((-.12, 1.10, 4.9 - .4 * ease(e)), (.18, 1.95 + .15 * ease(e), 0), 1.42, 4.2)
    elif t < T["wish"]:                                                                    # poor man
        b = act(t, {**SIT, "pos": (.1, hill(.1, .7) + .245, .7), "yaw": -.18, "open": talk(t, 7, None, W(7, "he")), "ang": -.6, "brow": .5, "smile": .1, "mw": .14, "gx": .45, "hy": .18}, (W(7, "he") - .05, .4, dict(hy=-.12, gx=-.25, gy=.45, hp=-.14, smile=.5)))
        b["lid"] = max(b["lid"], blink(t, W(7, "he") + .1)); s(scn=4, moonr=0); e = g("poor"); c((-.10, 1.28, 2.95 - .12 * e), (.08, 1.14, .8), 1.62)
    elif t < T["street"]:                                                                  # this beautiful moon: he holds it up like a gift
        e = g("wish") / (T["street"] - T["wish"]); r = dict(lh=(.80, 1.16, .22), le=(.74, .56, .08), rh=(-.80, 1.16, .22), re=(-.74, .56, .08), hp=-.34, pl=0, pr=0)
        b = act(t, {**SIT, "pos": (.33, hill(.33, .9) + .245, .9), "yaw": 3.10, "hp": -.25}, (W(7, "give") - .15, .6, r)); s(scn=4, moonr=mix(1.40, 1.62, ease(e))); c((.42, .92, 5.2 - .55 * ease(e)), (.50, 1.98, 0), 1.42, 4.3)
    elif t < T["plan"]:                                                                    # today
        a = act(t, SP, (W(8, "takes") - .1, .5, dict(hp=.26, lean=.08, smile=-.7), ease)); a["lid"] = max(a["lid"], blink(t, L[8] + .5)); s(**STREET); e = g("street"); c((.22, 1.62, 5.7 - .22 * e), (.06, 1.62, 0), 1.45, 5.7)
    elif t < T["job"]:
        a = act(t, {**SP, "hp": .05, "gy": -.1}, (W(9, "plan") - .05, .25, dict(smile=-.75, lid=.52))); s(**STREET); c((.12, 1.72, 2.25), (.0, 1.55, -.3), 1.60)
    elif t < T["mood"]:                                                                    # the box from the desk
        a = act(t, {**SP}); s(**STREET); c((-.45, 1.85, 1.75), (.0, 1.02, .05), 1.62, 1.72)
    elif t < T["up"]:
        a = act(t, {**SP, "hp": .05, "gy": -.1, "smile": -.75, "lid": .52, "mw": .14}, (W(9, "good") + .05, .3, dict(smile=-1.15, ang=-1., brow=.35, low=.35, mw=.17)), (E[9] + .1, .4, dict(cheek=.8, open=.12, hp=.12))); a["hy"] += .02 * math.sin(n * 2.3)
        s(**STREET); e = g("mood"); c((.05, 1.70, 2.05 - .10 * e), (.0, 1.56, -.3), 1.62)
    elif t < T["face"]:                                                                    # but look up: the cloud slides off the moon
        k = ease((t - W(10, "look") + .25) / 1.0); a = act(t, {**SP, "smile": -.6}, (W(10, "look") - .1, .4, dict(hp=-.38, gy=.55, lid=.05, brow=.7, smile=0, ang=-.3)))
        s(**STREET); s(aux=ease((t - W(10, "look")) / 1.35)); c((.0, 1.30, 5.0), (.0, mix(1.55, 3.55, k), 0), 1.45, 4.9)
    elif t < T["close"]:                                                                   # nobody took the moon
        a = act(t, {**SP, "yaw": .12, "hp": -.22, "gy": .45, "gx": -.15, "lid": .02, "low": 0, "brow": .8, "ang": -.35, "smile": 0, "open": .25, "mw": .08}, (W(11, "took") - .1, .6, dict(open=0, smile=.85, mw=.17, low=.45, lid=.12)))
        a["lid"] = max(a["lid"], blink(t, L[11] + .1)); s(**STREET); s(aux=1, lamp=1.1); e = g("face"); c((.10, 1.50, 2.35 - .15 * e), (.0, 1.62, -.3), 1.60)
    else:                                                                                  # what can no one steal?
        a = act(t, {**SP, "yaw": .25, "hy": 1.0, "hp": -.42, "gy": .3, "gx": .3, "lid": .08, "low": .3, "smile": .7, "ang": -.3, "brow": .5, "mw": .17}, (W(12, "no") - .1, .5, dict(hy=-.15, hp=-.02, gx=0, gy=0, yaw=0, smile=.95, low=.5, lid=.25)))
        a["lid"] = max(a["lid"], blink(t, W(12, "steal") + .4, E[12] + 1.6)); s(**STREET); s(aux=1, lamp=1.2); cam, tg, fv = END_CAM; k = 1 - ease(g("close") / 2.2); c((cam[0], cam[1] + .06 * k, cam[2] + .28 * k), tg, fv, 6.4)
    return uniforms(sc, jitter(a, n) if a else None, jitter(b, n + 50) if b else None)


def cover():
    a = act(9, {**TH, "pos": (-.66, .62, .15), "yaw": .42, "lid": 0, "low": 0, "brow": .9, "ang": -.4, "open": .8, "mw": .12, "gy": -.12, "gx": .3, "lh": (.40, .55, .46), "rh": (-.40, .55, .46), "le": (.55, .2, .2), "re": (-.55, .2, .2)})
    b = act(9, {**UND, "pos": (.72, .66, .1), "yaw": -.42, "smile": 1., "mw": .2, "lh": (.13, .28, .72), "rh": (-.13, .28, .72), "le": (.44, .14, .30), "re": (-.44, .14, .30), "brow": .6, "gx": -.1})
    return uniforms(dict(NIGHT, time=9., scn=3, aux=1, cloth=2, lamp=.75, lampp=(.08, .24, .62), cam=(.03, 1.72, 4.25), tgt=(.03, 1.98, 0), fov=1.60, foc=3.95), a, b)


def ambience(sr):
    """night sounds: tiptoe, a wooden lid, a moth, crickets, running feet, a small shimmer for the moon, a far street."""
    import numpy as np; from scipy.signal import butter, sosfilt
    N = int(DUR * sr); t = np.arange(N) / sr; rg = np.random.default_rng(11); out = np.zeros(N)
    def S(a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
    def env(a, b, f=.25): return S(a - f, a + f) * (1 - S(b - f, b + f))
    def noise(lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), rg.standard_normal(N))
    def hit(at, dur, fn, g):
        i = int(at * sr); m = min(int(dur * sr), N - i)
        if i >= 0 and m > 0: x = np.arange(m) / sr; out[i:i + m] += g * fn(x)
    tick = lambda f, d: (lambda x: np.sin(2 * np.pi * f * x) * np.exp(-x * d))
    for i in range(6): hit(.12 + i * .39, .09, tick(260 + 40 * (i % 2), 48), .075)
    creak = lambda x: np.sin(2 * np.pi * (190 * x + 26 * np.sin(2 * np.pi * 5.5 * x))) * np.sign(np.sin(2 * np.pi * 38 * x)) * np.sin(np.pi * np.minimum(x / .42, 1)); hit(W(1, "is") - .05, .42, creak, .035); hit(W(1, "is") + .42, .1, tick(150, 36), .13)
    fl = np.abs(np.sin(2 * np.pi * 13 * t)); out += noise(1200, 5200) * fl * env(W(1, "nothing") + .1, T["hear"] - .1, .15) * .020
    for x_, f_ in ((T["hear"] + .12, 880), (T["gift"] + .02, 520), (T["gift"] + .10, 780), (W(6, "sits") + .16, 140)): hit(x_, .14, lambda x, f=f_: np.sin(2 * np.pi * (f * x + f * 1.4 * x * x)) * np.exp(-x * 28), .10)
    for i in range(int((T["sit"] - T["run"]) / .185)): hit(T["run"] + i * .185, .07, tick(170 + 50 * (i % 2), 60), .15)
    cr = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 27 * t) > .1) * (np.mod(t, 1.15) < .42); cr2 = np.sin(2 * np.pi * 3850 * t) * (np.sin(2 * np.pi * 23 * t) > .1) * (np.mod(t + .6, 1.6) < .5)
    out += (cr * .55 + cr2 * .45) * (.0055 * env(-1, T["run"], .3) + .010 * env(T["run"], T["street"], .3)); out += noise(150, 520) * env(T["run"], T["street"], .4) * .016 + noise(50, 260) * env(T["street"], DUR + 1, .4) * .050
    for base, g in ((T["look"] + .15, .030), (W(7, "give"), .026), (W(10, "look") + .55, .034)):
        for i, f in enumerate((1046, 1318, 1568, 2093, 2637)): hit(base + i * .11, 1.6, lambda x, f=f: np.sin(2 * np.pi * f * x) * np.exp(-x * 3.2) * np.minimum(x / .01, 1), g)
    return np.stack([out, np.roll(out, int(.0006 * sr))], 1)
