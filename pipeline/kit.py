"""Reel kit: a short brief -> a full spec, built from the two tested looks. No coordinates, no scene code.

Usage:  python pipeline/kit.py briefs/<id>.json      -> writes specs/<id>.json, exits 1 on LAYOUT PROBLEMS

Brief (briefs/<id>.json):
{
  "id": "012_moon_sun",
  "format": "pause" | "cosmic",          # pause = ink on paper, morning;  cosmic = stardust, evening
  "lines": [                             # one line = one spoken phrase = one caption (6 to 12 lines; a story up to 16)
    {"say": "Look at the moon tonight.", "gap": 0.9},      # gap = silence AFTER the line (0.3 to 2.5 s; last line up to 3.5)
    {"say": "Every atom in you is thirteen point eight billion years old.",
     "cap": "Every atom in you is 13.8 billion years old."},   # cap only when it differs from say
    ...],
  "turn": 5,                              # index of the line where the reel turns (the reveal); >= 3
  "close": 8,                             # index of the line where the closing image starts; > turn
  "cover": {"title": "The moon doesn't\\ncompete with the sun"},   # 2 short lines, \\n between them
  "sources": [...], "math": [...], "post": {...}             # copied as-is (see ROUTINE.md)
}
Optional: "combo" and "palette" to force a look. Otherwise the kit picks the next scene combination that the
last reels of the same format did not use, so consecutive reels never look the same.

Scene combinations (hook, develop, turn[, close]):
  pause:  hook enso|line|dot,  develop scribbles|knot|wave,  turn figure|breath|release   (ends on ensō + red seal)
  cosmic: hook orb|swirl,  develop figure|galaxy,  turn mandala|supernova,  close eye|ocean
Fit the turn to the script: figure = "you are...", breath = breathing / calm, release = letting go,
mandala = unity / sacred, supernova = death, rebirth, origin, eye = awareness, ocean = vastness / belonging.
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

PAUSE_COMBOS = [["enso", "scribbles", "figure"], ["dot", "knot", "release"], ["line", "wave", "breath"],
                ["enso", "knot", "breath"], ["dot", "scribbles", "figure"], ["line", "scribbles", "release"],
                ["enso", "wave", "figure"], ["dot", "wave", "breath"], ["line", "knot", "figure"], ["enso", "scribbles", "release"]]
COSMIC_COMBOS = [["orb", "figure", "mandala", "eye"], ["swirl", "galaxy", "supernova", "ocean"],
                 ["orb", "galaxy", "mandala", "ocean"], ["swirl", "figure", "supernova", "eye"],
                 ["orb", "figure", "supernova", "ocean"], ["swirl", "galaxy", "mandala", "eye"]]
PALETTES = [[[0.13, 0.07, 0.34], [0.03, 0.20, 0.34]], [[0.30, 0.06, 0.22], [0.05, 0.12, 0.35]],
            [[0.05, 0.16, 0.30], [0.18, 0.05, 0.30]], [[0.20, 0.10, 0.04], [0.06, 0.08, 0.30]]]
# caption geometry, identical to the renderers (inklib.caption_layer / cosmic_template.caption_layer)
CAPTION = {"pause": ("semibold", 74, 880), "cosmic": ("semibold", 80, 900), "story": ("semibold", 74, 880)}
MAX_ROWS = 3
COVER = ("semibold", 84, 960)


def recent(fmt, n=3, skip=None):
    """combos and palettes of the latest reels of this format (specs/ is the history)."""
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "specs", "*.json"))):
        try:
            s = json.load(open(p))
        except Exception:
            continue
        if s.get("format") == fmt and not s["id"].startswith("000") and s["id"] != skip: out.append((s.get("combo"), s.get("palette")))
    return out[-n:]


def rows(text, f, width):
    from PIL import Image, ImageDraw
    d = ImageDraw.Draw(Image.new("L", (10, 10))); space = d.textlength(" ", font=f)
    out, row, wsum = [], [], 0
    for tok in text.split():
        tw = d.textlength(tok, font=f)
        if row and wsum + space + tw > width: out.append((" ".join(row), wsum)); row, wsum = [], 0
        wsum += (space if row else 0) + tw; row.append(tok)
    out.append((" ".join(row), wsum))
    return out


def layout_check(spec):
    if spec.get("film") and spec.get("captions") == "pop": return []        # clay films: own shots, 2 to 4 words at a time
    from fonts import font
    probs = []
    fmt = spec.get("format")
    if fmt not in CAPTION: return [f"format must be pause or cosmic, not {fmt!r}"]
    L = spec.get("lines", [])
    mx = 16 if fmt == "story" else 12                    # a story = the tale + a short "you, today" part
    if not 6 <= len(L) <= mx: probs.append(f"{len(L)} lines: write 6 to {mx}")
    style, size, width = CAPTION[fmt]; f = font(style, size)
    for i, ln in enumerate(L):
        if not ln.get("say"): probs.append(f"line {i} has no say"); continue
        cap = ln.get("cap", ln["say"])
        r = rows(cap, f, width)
        if len(r) > MAX_ROWS: probs.append(f"line {i} caption needs {len(r)} rows (max {MAX_ROWS}): split it into two lines")
        for txt, w in r:
            if w > width + 1: probs.append(f"line {i}: the word(s) {txt!r} are too wide for the screen")
        if len(cap.split()) > 16: probs.append(f"line {i} has {len(cap.split())} words: keep each line under 16")
        g, top = float(ln.get("gap", 0.6)), (3.5 if i == len(L) - 1 else 2.5)
        if not 0.3 <= g <= top: probs.append(f"line {i} gap {g}: use 0.3 to {top} s")
    if fmt == "story":
        kinds = set(re.findall(r'"(\w+)": sc_', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "story_template.py")).read()))
        sc = spec.get("scenes") or []
        if not sc or sc[0].get("at") != 0: probs.append("story: scenes must start with one at line 0")
        for s_ in sc:
            if s_.get("kind") not in kinds: probs.append(f"story: unknown scene kind {s_.get('kind')!r} (have {sorted(kinds)})")
            if not isinstance(s_.get("at"), int) or not 0 <= s_["at"] < len(L): probs.append(f"story: scene at {s_.get('at')!r} is not a line index")
    t, c = spec.get("turn"), spec.get("close")
    if not isinstance(t, int) or not 3 <= t < len(L) - 1: probs.append("turn must be a line index from 3 to the second-to-last line")
    if not isinstance(c, int) or not (isinstance(t, int) and t < c <= len(L) - 1): probs.append("close must be a line index after turn")
    title = spec.get("cover", {}).get("title", "")
    tl = title.split("\n")
    if not title: probs.append("cover.title is missing")
    elif len(tl) > 2: probs.append("cover.title: at most 2 lines")
    else:
        cf = font(COVER[0], COVER[1])
        for x in tl:
            w = rows(x, cf, 10_000)[0][1]
            if w > COVER[2]: probs.append(f"cover line {x!r} is {w:.0f}px wide (max {COVER[2]}): shorten it")
    yt = spec.get("post", {}).get("youtube_title", "")
    if len(yt) > 70: probs.append(f"YouTube title is {len(yt)} characters (max 70)")
    return probs


def build(brief_path):
    b = json.load(open(brief_path))
    spec = dict(b)
    fmt = b.get("format")
    rec = recent(fmt, skip=b["id"])
    prev = os.path.join(ROOT, "specs", b["id"] + ".json")
    if os.path.exists(prev):          # rebuilding the same reel keeps its look
        p = json.load(open(prev))
        for k in ("combo", "palette"):
            if p.get(k) and not b.get(k): b[k] = spec[k] = p[k]
    if fmt == "pause" and not b.get("combo"):
        used = [r[0] for r in rec]
        spec["combo"] = next((c for c in PAUSE_COMBOS if c not in used), PAUSE_COMBOS[0])
    if fmt == "cosmic":
        if not b.get("combo"):
            used = [r[0] for r in rec]
            spec["combo"] = next((c for c in COSMIC_COMBOS if c not in used), COSMIC_COMBOS[0])
        if not b.get("palette"):
            usedp = [r[1] for r in rec[-2:]]
            spec["palette"] = next((p for p in PALETTES if p not in usedp), PALETTES[0])
    probs = layout_check(spec)
    os.makedirs(os.path.join(ROOT, "specs"), exist_ok=True)
    out = os.path.join(ROOT, "specs", b["id"] + ".json")
    json.dump(spec, open(out, "w"), indent=1, ensure_ascii=False)
    print(f"spec: {out}  combo={spec.get('combo')}")
    if probs: print("LAYOUT PROBLEMS:\n  " + "\n  ".join(probs)); sys.exit(1)
    print("layout ok")


if __name__ == "__main__":
    build(sys.argv[1])
