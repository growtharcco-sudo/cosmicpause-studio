# Cosmic Pause Studio

This repo makes and posts two Reels a day for The Cosmic Pause (Instagram and YouTube @thecosmicpause_daily).
For every run, follow `ROUTINE.md` step by step. Never post directly: queue it, and GitHub Actions posts at `post_at`.
Hard rules: brief + `pipeline/kit.py` only (never hand-edit specs or the drawing code); read only the one sheet.png;
every fact from a reputable source fetched the same day; every number in `math`, checked in Python;
no em dashes or en dashes; Instagram caption ends with a real question, then exactly 5 hashtags including
#thecosmicpause; YouTube description has a Sources list and exactly 3 hashtags including #Shorts; no health promises;
voices Kokoro af_heart (pause) and am_michael (cosmic); 1080x1920; Instagram AI label and YouTube
synthetic-content disclosure stay on.
If the owner replies "skip", create `queue/<id>/SKIP`, commit and push.
Never put tokens or passwords in files or chat: they live only in GitHub Secrets.

Storage rule (owner, 22 Dec 2026): once a Reel is live on BOTH Instagram and YouTube for 1 hour, its video, cover and sheet leave the Mac.
`tools/clean_posted.py` does this with safety checks (`--yes` to delete); `tools/queue_reel.py` runs it after every use when `.autoclean` exists. Never delete waiting Reels.
