# Cosmic Pause Studio

Fully automatic, free pipeline for The Cosmic Pause (Instagram and YouTube @thecosmicpause_daily).

| Time (IST) | What happens | Where |
|---|---|---|
| ~14:00 | Write, fact-check, voice (Kokoro) and build tonight's Cosmic Reel (20:00) and tomorrow's Pause Reel (08:00), queue them, send them to the owner | Claude scheduled task, `ROUTINE.md` section A |
| until post time | The owner can reply "skip" or ask for changes | Claude |
| 20:00 / 08:00 | Post to Instagram Reels (official API, AI label on) and YouTube Shorts (official API, public, synthetic-content disclosure on, cover as thumbnail) | GitHub Actions `post.yml` (waits for the exact minute itself) |

Nothing needs a laptop. Setup: see `SETUP.md`.

## Folders
- `pipeline/` the two looks (`ink_template.py` + `inklib.py` = Pause, `cosmic_template.py` = Cosmic), music (`music_gen.py`, `audiolib.py`), voice + word alignment (`voice.py`), Reel kit (`kit.py`), builder and rules checker (`make_reel.py`), font (Libre Baskerville, SIL OFL)
- `briefs/` one short brief per Reel (what Claude writes); `kit.py` turns it into `specs/<id>.json`
- `queue/` Reels waiting to post (`post.json`); videos and covers live on the `media` branch (GitHub Pages)
- `posted/` what went out, with Instagram and YouTube links in `result.json`
- `poster/` Instagram and YouTube posting, media branch handling; `tools/` key checks and the YouTube token helper
- `IDEAS.md` idea bank; `ROUTINE.md` the instructions Claude follows

## Manual commands
```
python pipeline/kit.py briefs/<id>.json                 # brief -> spec, with a layout check
python pipeline/make_reel.py specs/<id>.json --check    # rules only
python pipeline/make_reel.py specs/<id>.json --sheet    # ONE check image: 7 key frames + the cover
python pipeline/make_reel.py specs/<id>.json            # build video + cover into queue/<id>/
python poster/media_branch.py add <id> queue/<id>/video.mp4 queue/<id>/cover.png
python poster/publish_due.py --dry-run                  # show what would post now
```
Voice: Kokoro v1.0 (Apache 2.0), downloaded on first use. Word timing: pocketsphinx (BSD). Font: Libre Baskerville (SIL OFL).
