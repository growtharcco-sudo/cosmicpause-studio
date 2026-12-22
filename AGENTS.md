# The Cosmic Pause: rules for any AI agent (Antigravity, Claude, others)

This repo makes and posts Reels for The Cosmic Pause (Instagram and YouTube @thecosmicpause_daily), a calm,
faceless spirituality channel: "things your soul already knows". GitHub Actions posts every queued Reel.

## Read first
1. `ROUTINE.md`: the full routine and house style (the source of truth).
2. `CLAUDE.md`: the hard rules in short. They apply to every agent, not only Claude.
3. The top of `pipeline/kit.py` and the example briefs `briefs/001_moon_sun.json` (pause), `briefs/000_kit_example.json` (cosmic).

## Formats and slots (IST, every day)
- 08:00 `morning`: **pause** (ink on paper), voice af_heart, 24 to 42 s.
- 14:00 `midday`: **story** (wisdom tale + "you, today"). Built by hand with the owner. Do not make these unless the owner asks.
- 20:00 `evening`: **cosmic** (stardust, space fact), voice am_michael, 26 to 48 s.

## Make a Reel
```bash
python3 pipeline/kit.py briefs/<id>.json
python3 pipeline/make_reel.py specs/<id>.json --check
python3 pipeline/make_reel.py specs/<id>.json --sheet     # look at queue/<id>/sheet.png once
python3 pipeline/make_reel.py specs/<id>.json             # full render into queue/<id>/
```
Never edit `specs/` or `pipeline/` by hand: change the brief and rebuild.

## Schedule it, or post it now (one command)
```bash
python3 tools/queue_reel.py --slots          # which 08:00 / 14:00 / 20:00 slots are empty
python3 tools/queue_reel.py <id>             # schedule at the post_at in the brief (slot must be empty and in the future)
python3 tools/queue_reel.py <id> --now       # post right away (GitHub posts it within a few minutes)
python3 tools/queue_reel.py <id> --skip      # cancel a queued Reel
```
It checks the rules, puts the video on the `media` branch, commits only that Reel's files and pushes to `main`.
Show the owner the video and get an OK before scheduling, and always before `--now` (that goes live publicly).

## Never
- Never post to Instagram or YouTube directly, and never touch GitHub Secrets (IG_TOKEN, IG_USER_ID, YT_CLIENT_ID,
  YT_CLIENT_SECRET, YT_REFRESH_TOKEN). Never write, print, ask for or commit a password, token or key: this repo is public.
- Never take a slot another Reel has, never edit another Reel's `queue/` folder, never `git push --force`.
- Never commit video.mp4, cover.png, sheet.png or `work/` to `main`.
- No em or en dashes. Every fact from a reputable source fetched today, every number in `math`. No health promises.

Storage rule (owner, 22 Dec 2026): once a Reel is live on BOTH Instagram and YouTube for 1 hour, its video, cover and sheet leave the Mac.
`tools/clean_posted.py` does this with safety checks (`--yes` to delete); `tools/queue_reel.py` runs it after every use when `.autoclean` exists. Never delete waiting Reels.
