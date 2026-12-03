import json
TM = json.load(open("timing.json"))
LINES, WORDS = TM["lines"], TM["words"]
DUR = TM["duration"] + 0.6
T_END = LINES[-1]["end"]
END_TEXT = "follow for your daily reminder"
def L(i): return LINES[i]["start"]
def E(i): return LINES[i]["end"]
def word_t(word, line=None):
    for w in WORDS:
        if w["w"].strip(".,'").lower() == word and (line is None or w["line"] == line): return w["t"]
    raise KeyError(word)
