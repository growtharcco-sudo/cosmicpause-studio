import numpy as np, subprocess
from scipy.signal import fftconvolve, butter, sosfilt
SR = 48000
def note(s): return 432.0 * 2 ** (s / 12)
def sm(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
class Track:
    def __init__(self, dur, seed=1):
        self.n = int(dur * SR); self.t = np.arange(self.n) / SR; self.out = np.zeros(self.n)
        self.rng = np.random.default_rng(seed); self.dur = dur
    def add(self, sig, t0, gain=1.0):
        i0 = int(t0 * SR); m = min(len(sig), self.n - i0)
        if m > 0 and i0 >= 0: self.out[i0:i0 + m] += gain * sig[:m]
def kalimba(f, vel=1.0, dur=4.0):
    tt = np.arange(int(dur * SR)) / SR
    s = (np.sin(2*np.pi*f*tt)*np.exp(-tt/1.3) + 0.35*np.sin(2*np.pi*f*2*tt)*np.exp(-tt/0.5)
         + 0.12*np.sin(2*np.pi*f*5.4*tt)*np.exp(-tt/0.12) + 0.05*np.sin(2*np.pi*f*8.9*tt)*np.exp(-tt/0.05))
    return vel * s * (1 - np.exp(-tt * 400))
def bowl(f0, dur=10.0):
    tt = np.arange(int(dur * SR)) / SR; out = np.zeros_like(tt)
    for p, (m, d, a) in enumerate([(1, 9, 1), (2.71, 6, .5), (5.15, 4, .25), (8.1, 2.5, .12)]):
        out += a*np.exp(-tt/d)*(np.sin(2*np.pi*f0*m*tt) + np.sin(2*np.pi*(f0*m+0.9+p*0.4)*tt))
    return out * (1 - np.exp(-tt * 80)) / 2
SIGNATURE = lambda: bowl(note(-14))          # series sound at t=0
def drop():
    tt = np.arange(int(1.2 * SR)) / SR
    return np.sin(2*np.pi*np.cumsum(700 + 1400*(1 - np.exp(-tt*35)))/SR) * np.exp(-tt/0.09)
def whoosh(rng, length=1.0, lo=500, hi=2500):
    tw = np.arange(int(length * SR)) / SR
    return sosfilt(butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), rng.standard_normal(len(tw))) * np.sin(np.pi * tw / length) ** 2
def pad(tr, notes, env, lfo=0.08):
    p = np.zeros(tr.n)
    for k, s_ in enumerate(notes):
        for det in (-0.12, 0.12):
            p += np.sin(2*np.pi*note(s_)*(1+det/100)*tr.t + k) / (1 + 0.4*k)
    p *= env * (0.8 + 0.2*np.sin(2*np.pi*lfo*tr.t))
    return p / (np.abs(p).max() + 1e-9)
def melody(tr, t0, t1, pent, gap=(1.0, 1.7), vel=(0.35, 0.3), octave_after=None):
    tc, prev = t0, len(pent) // 2
    while tc < t1:
        prev = int(np.clip(prev + tr.rng.integers(-2, 3), 0, len(pent) - 1))
        up = 12 if octave_after is not None and tc > octave_after and tr.rng.random() < .4 else 0
        tr.add(kalimba(note(pent[prev] + up), vel[0] + vel[1] * tr.rng.random()), tc)
        tc += gap[0] + (gap[1] - gap[0]) * tr.rng.random()
def finish(tr, music, out="audio.wav", rev=1.6, voice_rev=0.10, music_gain=0.40):
    rng = tr.rng; n = tr.n
    Lr = int(5 * SR); ir = rng.standard_normal(Lr) * np.exp(-np.arange(Lr) / SR / rev)
    ir = sosfilt(butter(1, 4500, 'low', fs=SR, output='sos'), ir); ir /= np.sqrt((ir ** 2).sum())
    music = music / (np.abs(music).max() + 1e-9)
    music = 0.6 * music + 0.9 * fftconvolve(music, ir)[:n]; music /= np.abs(music).max()
    room = sosfilt(butter(1, 900, 'low', fs=SR, output='sos'), rng.standard_normal(n)); music += 0.012 * room / np.abs(room).max()
    v = np.fromfile("tmp/voice.f32", np.float32).astype(np.float64); v = np.pad(v, (0, max(0, n - len(v))))[:n]
    irv = rng.standard_normal(int(2 * SR)) * np.exp(-np.arange(int(2 * SR)) / SR / 0.5); irv /= np.sqrt((irv ** 2).sum())
    v = v + voice_rev * fftconvolve(v, irv)[:n]; v /= np.abs(v).max()
    env = np.convolve(np.abs(v), np.ones(int(.25*SR)) / int(.25*SR), 'same'); env = np.clip(env / env.max() * 4, 0, 1)
    mix = 0.95 * v + music_gain * music * (1 - 0.35 * env)
    mix = np.tanh(mix * 1.1) / np.tanh(1.1); mix /= np.abs(mix).max() * 1.05
    st = np.stack([mix + 0.03*np.roll(music, 280), mix + 0.03*np.roll(music, -280)], 1)
    (st / np.abs(st).max() * 0.95).astype(np.float32).tofile("tmp/mix.f32")
    subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","tmp/mix.f32","-af","loudnorm=I=-14:TP=-1.0:LRA=11","-ar","48000","-c:a","pcm_s16le",out], check=True)
    print("audio ok", tr.dur)
