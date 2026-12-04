"""Generic soundtrack for a reel folder (run with cwd = reel folder)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audiolib import *
from timing import *
from scipy.signal import butter, sosfilt

TOPIC = json.load(open("topic.json"))
SEED = sum(map(ord, TOPIC["id"]))
B1 = L(min(2, len(LINES) - 1)); B2 = L(TOPIC["turn"]); B3 = L(TOPIC["close"])
tr = Track(DUR, seed=SEED); t = tr.t
tr.add(SIGNATURE(), 0.0, 1.0)
thud_t = np.arange(int(0.6 * SR)) / SR
THUD = np.sin(2 * np.pi * np.cumsum(90 + 80 * np.exp(-thud_t * 30)) / SR) * np.exp(-thud_t / 0.08)

if TOPIC["format"] in ("pause", "story"):
    PENT = [-7, -5, -3, 0, 2, 5, 7]
    melody(tr, 1.0, B2 - 0.8, PENT, gap=(1.2, 2.0), vel=(0.3, 0.25))
    p = pad(tr, [-31, -24, -19, -15, -12], sm(B2 - 0.5, B2 + 2.5, t) * (1 - sm(DUR - 3.5, DUR, t)))
    for i, s_ in enumerate([-19, -7, -3, 0]): tr.add(kalimba(note(s_), 0.45, 6), B2 + 0.05 + i * 0.22)
    melody(tr, B2 + 2.4, T_END - 0.5, PENT, gap=(1.6, 2.4), vel=(0.28, 0.22), octave_after=B3)
    tr.add(bowl(note(-19)), B3, 0.6)
    if (TOPIC.get("combo") or ["", "", ""])[2] == "breath":
        air = sosfilt(butter(2, [300, 2200], 'bandpass', fs=SR, output='sos'), tr.rng.standard_normal(tr.n))
        air *= sm(B2, B2 + 1.5, t) * (1 - sm(B2 + 2.5, B2 + 4.2, t))
        p = p + 0.3 * air / np.abs(air).max()
    tr.add(THUD, T_END + 0.8, 0.5)
    music = tr.out / np.abs(tr.out).max() + 0.35 * p
    finish(tr, music)
else:
    combo = TOPIC["combo"]
    p1 = pad(tr, [-31, -24, -19, -12, -7, -4], sm(0, 2.5, t) * (1 - sm(B2 - 0.8, B2 + 0.5, t)))
    p2 = pad(tr, [-31, -24, -19, -15, -12, -7], sm(B2 - 0.3, B2 + 2.5, t) * (1 - sm(DUR - 3.5, DUR, t)), lfo=0.05)
    for k in range(40):
        tr.add(kalimba(note(19 + int(tr.rng.choice([0, 3, 5, 7, 10]))), 0.10, 1.5), 1.0 + tr.rng.random() * (DUR - 4))
    tr.add(bowl(note(-19)), B1 - 0.1, 0.6); tr.add(bowl(note(-12)), B2 - 0.1, 0.8); tr.add(bowl(note(-19)), T_END + 0.1, 0.6)
    extra = np.zeros(tr.n)
    if combo[2] == "supernova":
        tb = B2 + 0.6; i0 = int(tb * SR); tt = t[i0:] - tb
        riser = sosfilt(butter(2, 1200, 'low', fs=SR, output='sos'), tr.rng.standard_normal(tr.n)) * sm(tb - 2.0, tb, t) ** 3 * (t < tb)
        boom = np.zeros(tr.n); boom[i0:] = np.sin(2 * np.pi * np.cumsum(30 + 60 * np.exp(-tt * 3)) / SR) * np.exp(-tt / 1.8)
        extra += 0.35 * riser / (np.abs(riser).max() + 1e-9) + 0.8 * boom
    if combo[3] == "ocean":
        w = sosfilt(butter(2, 700, 'low', fs=SR, output='sos'), tr.rng.standard_normal(tr.n))
        w *= (0.55 + 0.45 * np.sin(2 * np.pi * 0.11 * t)) * sm(B3 - 0.5, B3 + 2, t) * (1 - sm(DUR - 2, DUR, t))
        extra += 0.22 * w / np.abs(w).max()
    music = tr.out / np.abs(tr.out).max() + 0.45 * p1 + 0.5 * p2 + extra
    finish(tr, music, rev=1.4, voice_rev=0.12, music_gain=0.42)
