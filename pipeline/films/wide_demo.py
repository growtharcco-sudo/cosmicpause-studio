"""Example chapter for WIDE (16:9) long videos: copy this file to start a chapter. Shows wide staging: people far apart,
a close-up to one side, the living room, and a chapter without the closing ring (SEAL_T = 999; only the last chapter has it)."""
import math
from timing import LINES, WORDS, DUR
from films.puppets import act, blink, crew, jitter
SHADER, STEP, CAPTIONS, SPP = "clay3d.metal", 12, "pop", 4
L = [l["start"] for l in LINES]; E = [l["end"] for l in LINES]
def W(line, key, n=0): return [w["t"] for w in WORDS if w["line"] == line and w["w"].lower().strip('".,?!:') == key][n]
def talk(t, a, b, o=0): return .24 + .64 * abs(math.sin(t * 11.7 + o + 1.6 * math.sin(t * 5.2 + o))) if a - .02 <= t <= b else 0.
T = dict(close1=L[1] - .2, today=L[2] - .3, me=L[3] - .2)
CUTS = list(T.values()); SEAL_T = 999.0                     # last chapter: SEAL_T = E[-1] + .9
END_TEXT = "subscribe for the next story"                   # shown only in the last chapter
TITLE = dict(rows=[("TOO FULL", (244, 232, 206))], t0=0.0, t1=T["close1"] - .1, y=30)
ENSO = (960, 500, 340)

LAP = dict(lh=(.14, .02, .50), rh=(-.14, .02, .50), le=(.50, .16, .16), re=(-.50, .16, .16))
REST = dict(lh=(.34, .06, .34), rh=(-.34, .06, .34), le=(.52, .16, .18), re=(-.52, .16, .18), pl=0, pr=0)
MA = dict(LAP, ty=0, pos=(1.15, .30, .0), yaw=-.35, lid=.24, low=.20, brow=.2, mw=.15, smile=.5)
GUEST = dict(REST, ty=1, pos=(-1.25, .66, .1), yaw=.45, lid=.20, low=.15, brow=.2, mw=.16, smile=.1)
ME = dict(REST, ty=7, pos=(0, .62, -.42), lid=.24, low=.20, mw=.15, smile=.1)


def frame(t):
    n = round(t * STEP); t = n / STEP; sc = dict(time=t, seed=float(n % 3), scn=0, apr=.018); a = b = None; s = sc.update; g = lambda k: t - T[k]
    def cam(c, tg, fov=2.5, foc=None): s(cam=c, tgt=tg, fov=fov, foc=foc or math.dist(c, tg) - .4)
    if t < T["close1"]:                                     # wide two-shot: one person on each side, the window between them
        q = t / T["close1"]
        a = act(t, MA); a["lid"] = max(a["lid"], blink(t, 1.3))
        b = act(t, GUEST, (L[0] + .5, .3, dict(rh=(-.44, .50, .46), brow=.8))); b["open"] = talk(t, L[0], E[0])
        cam((.0, 1.62, 5.5 - .2 * q), (.0, 1.42, .0))
    elif t < T["today"]:                                    # close-up, the face on the right third, empty wall on the left
        q = g("close1"); a = act(t, MA, (L[1], .3, dict(smile=.9, brow=.5))); a["open"] = talk(t, L[1], E[1]); a["lid"] = max(a["lid"], blink(t, L[1] + 1.2))
        cam((.45, 1.58, 3.7 - .05 * q), (.60, 1.40, .0), 2.5)
    elif t < T["me"]:                                       # today: the whole living room
        q = g("today"); s(scn=1, phone=1); a = act(t, {**ME, "lh": (.16, .18, .50), "rh": (-.16, .18, .50), "gy": -.5}); a["lid"] = max(a["lid"], blink(t, T["today"] + 1.))
        cam((.0, 1.75, 4.9 - .1 * q), (.0, 1.30, -.3), 2.3)
    else:                                                   # closer, they look up at us
        q = g("me"); s(scn=1); a = act(t, ME, (L[3] + .2, .3, dict(smile=.8, brow=.6))); a["lid"] = max(a["lid"], blink(t, L[3] + 1.1))
        cam((-.35, 1.72, 3.7 - .05 * q), (-.30, 1.52, -.3), 2.5)
    return crew(sc, jitter(a, n), jitter(b, n) if b else None)


def cover():                                                # the thumbnail picture: one big face, room for words on the left
    return crew(dict(time=5, scn=0, apr=.012, cam=(.35, 1.58, 3.1), tgt=(.45, 1.46, .0), fov=2.5, foc=2.7), act(5, dict(MA, smile=1., brow=.9, lid=.0, low=0)), None)


def ambience(sr):
    import numpy as np
    N = int(DUR * sr); out = np.zeros(N)
    for i, f in enumerate((784, 988, 1175)):
        i0 = int((.2 + i * .12) * sr); m = min(int(1.6 * sr), N - i0); k = np.arange(m) / sr; out[i0:i0 + m] += .022 * np.sin(2 * np.pi * f * k) * np.exp(-k * 2.5)
    return np.stack([out, out], 1)
