"""Free, offline voiceover with Kokoro v1.0 (Apache-2.0, commercial use allowed).

Each line is spoken separately, so we know exactly when it starts and ends, then force-aligned word by word
(pocketsphinx, offline) so the captions light up on the spoken word. A line that can't be aligned gets its
words spread by length (the captions still work, just less exactly).

Run with cwd = the reel's work folder:  python voice.py <voice> <speed>
Reads lines.json  [{"say": ..., "cap": ..., "gap": seconds of silence AFTER the line}]
Writes timing.json {"lines": [{i, text, start, end}], "words": [{t, d, w, line}], "duration"} and tmp/voice.f32 (48 kHz mono)
"""
import json, os, re, subprocess, sys, urllib.request
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.environ.get("KOKORO_DIR", os.path.join(HERE, "models"))
BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = ["kokoro-v1.0.onnx", "voices-v1.0.bin"]
SR_OUT = 48000
LEAD = 0.5


def ensure_model():
    os.makedirs(MODEL_DIR, exist_ok=True)
    for f in FILES:
        p = os.path.join(MODEL_DIR, f)
        if not os.path.exists(p) or os.path.getsize(p) < 1_000_000:
            print("downloading", f, flush=True)
            try:
                urllib.request.urlretrieve(BASE + f, p)
            except Exception:              # some sandboxes only allow curl through their proxy
                subprocess.run(["curl", "-sSL", "-o", p, BASE + f], check=True)
    return [os.path.join(MODEL_DIR, f) for f in FILES]


def _norm(w): return re.sub(r"[^a-z0-9']", "", w.lower())


_dec = None
def _align(a24, text):
    """(word, start, end) per spoken word, seconds from the line start, or None."""
    global _dec
    try:
        from pocketsphinx import Decoder
    except ImportError:
        return None
    words = [w for w in (_norm(x) for x in re.sub(r"[-/]", " ", text).split()) if w]
    if not words: return None
    try:
        if _dec is None: _dec = Decoder(bestpath=False)
        a16 = np.interp(np.arange(0, len(a24), 1.5), np.arange(len(a24)), a24)
        pcm = (np.clip(a16 / (np.abs(a16).max() + 1e-9) * 0.9, -1, 1) * 32767).astype(np.int16).tobytes()
        _dec.set_align_text(" ".join(words))
        _dec.start_utt(); _dec.process_raw(pcm, full_utt=True); _dec.end_utt()
        segs = [(s.word.split("(")[0], s.start_frame / 100, (s.end_frame + 1) / 100) for s in _dec.seg()
                if s.word not in ("<s>", "</s>", "<sil>", "(NULL)", "[NOISE]")]
    except Exception:
        return None
    return segs if len(segs) == len(words) else None


def _cap_words(cap, say, segs, dur):
    """Caption words with times. If cap and say have the same words, use the aligned times; else spread by length."""
    cw = cap.split()
    if segs and len(cw) == len(segs) and [_norm(w) for w in cw] == [_norm(w) for w in say.split()]:
        return [(w, s, e) for w, (_, s, e) in zip(cw, segs)]
    wts = [len(w) + 2 for w in cw]; tot = sum(wts); acc = 0.05; span = max(dur - 0.25, 0.3); out = []
    for w, wt in zip(cw, wts):
        d = span * wt / tot; out.append((w, acc, acc + d)); acc += d
    return out


def synth(lines, voice, speed):
    from kokoro_onnx import Kokoro
    k = Kokoro(*ensure_model())
    lang = "en-gb" if voice.startswith("b") else "en-us"
    os.makedirs("tmp", exist_ok=True)
    pcm, lines_meta, words, t, aligned = [np.zeros(int(SR_OUT * LEAD), np.float32)], [], [], LEAD, 0
    for i, ln in enumerate(lines):
        a, sr = k.create(ln["say"], voice=voice, speed=float(ln.get("speed", speed)), lang=lang)
        a = np.asarray(a, np.float32)
        nz = np.where(np.abs(a) > 0.01 * np.abs(a).max())[0]
        a = a[max(0, nz[0] - 240):min(len(a), nz[-1] + 480)]
        segs = _align(a, ln["say"]); aligned += segs is not None
        a48 = np.interp(np.arange(0, len(a), sr / SR_OUT), np.arange(len(a)), a).astype(np.float32)
        dur = len(a48) / SR_OUT
        cap = ln.get("cap", ln["say"])
        for w, s, e in _cap_words(cap, ln["say"], segs, dur):
            words.append({"t": round(t + s, 4), "d": round(e - s, 4), "w": w, "line": i})
        lines_meta.append({"i": i, "text": cap, "start": t, "end": t + dur})
        gap = float(ln.get("gap", 0.6))
        pcm += [a48, np.zeros(int(SR_OUT * gap), np.float32)]
        t += dur + gap
    full = np.concatenate(pcm); full = full / (np.abs(full).max() + 1e-9) * 0.9
    full.astype(np.float32).tofile("tmp/voice.f32")
    json.dump({"words": words, "lines": lines_meta, "duration": len(full) / SR_OUT, "voice": voice, "speed": speed},
              open("timing.json", "w"), indent=1)
    print(f"voice {voice}: {len(lines)} lines, {aligned} aligned word by word, {len(full) / SR_OUT:.1f}s", flush=True)


if __name__ == "__main__":
    synth(json.load(open("lines.json")), sys.argv[1], float(sys.argv[2]))
