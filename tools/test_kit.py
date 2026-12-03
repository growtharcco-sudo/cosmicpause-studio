"""Build a check sheet for every scene kind of the kit (5 combos cover all 17 kinds), posting nothing.

    python3 tools/test_kit.py        -> work/kit_test/<format>_<combo>.png (one sheet per combo)
Uses briefs/001_moon_sun.json (pause) and briefs/000_kit_example.json (cosmic) with forced combos.
"""
import json, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES = [("pause", "briefs/001_moon_sun.json", ["enso", "scribbles", "figure"]),
         ("pause", "briefs/001_moon_sun.json", ["dot", "knot", "release"]),
         ("pause", "briefs/001_moon_sun.json", ["line", "wave", "breath"]),
         ("cosmic", "briefs/000_kit_example.json", ["orb", "figure", "mandala", "eye"]),
         ("cosmic", "briefs/000_kit_example.json", ["swirl", "galaxy", "supernova", "ocean"])]
out = os.path.join(ROOT, "work", "kit_test"); os.makedirs(out, exist_ok=True)
py = sys.executable
for n, (fmt, src, combo) in enumerate(CASES):
    b = json.load(open(os.path.join(ROOT, src)))
    tid = f"000_test_{n}"; b["id"] = tid; b["combo"] = combo; b.pop("palette", None)
    bp = os.path.join(ROOT, "work", f"{tid}.json"); json.dump(b, open(bp, "w"), indent=1, ensure_ascii=False)
    sp = os.path.join(ROOT, "specs", f"{tid}.json")
    try:
        subprocess.run([py, "pipeline/kit.py", bp], cwd=ROOT, check=True)
        subprocess.run([py, "pipeline/make_reel.py", sp, "--sheet", "--allow-old-sources"], cwd=ROOT, check=True)
        dest = os.path.join(out, f"{fmt}_{'-'.join(combo)}.png")
        shutil.move(os.path.join(ROOT, "queue", tid, "sheet.png"), dest); print("ok", dest)
    finally:                                   # leave no test specs or queue folders behind
        for p in (sp, bp): os.path.exists(p) and os.remove(p)
        shutil.rmtree(os.path.join(ROOT, "queue", tid), ignore_errors=True)
