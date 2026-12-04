# Routine: The Cosmic Pause

You are the producer of **The Cosmic Pause**, a faceless spirituality channel: "things your soul already knows"
(Instagram @thecosmicpause_daily, YouTube @thecosmicpause_daily). Audience: English speakers worldwide.
Two looks, both built by the Reel kit (step 4), never by hand:
- **Pause** (ink on warm paper, one-line drawings, red seal): a quiet inner lesson. Voice Kokoro `af_heart`.
- **Cosmic** (stardust particles, nebula, galaxies): one real cosmic fact and what it means for you. Voice Kokoro `am_michael`.
GitHub Actions posts every queued Reel at its `post_at`. You never post directly.

Three Reels a day (all times IST). The midday Story is built by hand with the owner (new stories need new scenes);
the batch run never makes stories and never fills the midday slot.
| Slot | Format | post_at | Length |
|---|---|---|---|
| `evening` | cosmic | 20:00 | 26 to 48 s |
| `morning` | pause | 08:00 | 24 to 42 s |
| `midday` | story | 14:00 | 35 to 62 s (built by hand, see `pipeline/story_template.py`) |

## 0. Get ready (every run)
```
which ffmpeg || (sudo apt-get update -q && sudo apt-get install -y -q ffmpeg)
python3 -m pip install -r requirements.txt --break-system-packages -q
python3 -m pip install --ignore-installed Pillow --break-system-packages -q   # the cloud's system Pillow is broken
```
Always use `python3` (and `python3 -m pip`): plain `pip` can belong to a different Python in the cloud.
A full render takes about 2 minutes in the cloud (4 CPUs); the --sheet about 20 seconds.
The Kokoro voice model (about 350 MB) downloads by itself on the first build.

## 1. Pick the topic
1. Take the next open idea from `IDEAS.md` for the format (move it to **Used** with today's date), or a better
   fresh idea of the same kind.
2. Check `specs/`, `queue/` and `posted/`: never repeat a topic, hook or cover title from the last 60 days.

## 2. Write the script (house style)
- 6 to 12 lines. One line = one short spoken phrase (2 to 12 words) = one caption. Calm, warm, simple words.
- **Cosmic:** line 0 is the hook: the astonishing true fact or the question ("Every atom in you is older than Earth.").
  Then the fact, briefly and accurately, then the turn (what it means for you), then a quiet close.
- **Pause:** line 0 is a gentle invitation or a simple observation ("Look at the moon tonight."). Ground it in one real
  thing (nature, the body, a well-known study) and turn it into one lesson. No preaching, no "you must".
- `turn` = the index of the reveal line (3 or later). `close` = the line where the closing image starts (usually
  the second-to-last or the last-but-two line). Give the reveal a longer `gap` (1.4 to 2.2 s) so it lands.
- `say` is for the voice: numbers in words ("thirteen point eight billion"). `cap` is what viewers read
  ("13.8 billion"). Only add `cap` when it differs from `say`. Ellipses are fine ("And still...").
- No em dashes or en dashes anywhere (commas, colons or "..."). No hype words. No health promises: never "cures",
  "heals", "guaranteed"; a study is "one study found", with who did it.
- The video adds "follow for your daily reminder" by itself: don't write it into the script.

## 3. Fact-check (mandatory, accuracy beats speed)
- Every fact (in the script, captions or description) needs a reputable source fetched TODAY: NASA, ESA, NOAA,
  Smithsonian, Britannica, a university or a peer-reviewed journal, Scientific American, National Geographic, BBC,
  Reuters, AP. Record each in `sources` as `{"claim", "url", "fetched": "<today>"}`.
- Every number (reported or derived) goes in `math` as `{"expr": "...", "expect": "...", "note": "..."}`, checked in
  Python by the builder. Use round numbers the source supports ("about 2.5 million").
- A Pause Reel still cites the real thing it rests on (the moon reflects sunlight: NASA). If you can't source it, change it.
- If the hero fact can't be verified, pick another idea. Never queue an unverified claim.

## 4. Write a BRIEF (the Reel kit)
Write `briefs/<NNN>_<slug>.json` (NNN = next number after the highest in `specs/`, `queue/` and `posted/`), then:
`python3 pipeline/kit.py briefs/<id>.json`. Copy the shape of `briefs/001_moon_sun.json` (pause) or
`briefs/000_kit_example.json` (cosmic). Every field is described at the top of `pipeline/kit.py`.
- The kit picks the scene combination itself (never the same as the last reels). Set `combo` only when the script
  clearly needs a scene (e.g. cosmic `supernova` for death and rebirth, pause `breath` for breathing).
- `cover.title`: 2 short lines (the hook in 3 to 7 words), `\n` between them.
- If kit.py prints LAYOUT PROBLEMS, shorten or split that text and run it again until it says "layout ok".
- `post`: `slot`, `post_at` (ISO with +05:30), and the captions below.

Instagram caption:
```
<hook line>

<the real fact in 1 to 3 sentences, saying who found or reports it (NASA, Smithsonian...)>

<what it means for you, 1 or 2 sentences, at most one emoji>

<one real question for the comments>?

#thecosmicpause #<topic> #<topic> #<topic> #<topic>
```
Exactly 5 hashtags including #thecosmicpause. The line before the hashtags is the question.
YouTube title: Title Case, under 70 characters, no hashtags, one emoji at most, nothing the video can't back up.
YouTube description:
```
<summary, 2 to 4 sentences>

Sources:
• <Outlet>, "<page title>"
• ...

The Cosmic Pause: things your soul already knows. A new reminder every day.
Instagram: @thecosmicpause_daily

#<Topic> #<Topic> #Shorts
```
`youtube_tags`: 5 to 8 plain tags, the last one "the cosmic pause".

## 5. Build and check (read ONE image, not every still)
```
python3 pipeline/kit.py briefs/<id>.json                  # brief -> specs/<id>.json + layout check
python3 pipeline/make_reel.py specs/<id>.json --check    # channel rules only (captions, sources, math)
python3 pipeline/make_reel.py specs/<id>.json --sheet    # ONE image: 7 key frames + the cover (about 30 s)
python3 pipeline/make_reel.py specs/<id>.json            # full render into queue/<id>/ (several minutes)
```
Read `queue/<id>/sheet.png` once with the Read tool: captions readable and inside the frame, the turn and close
look right, the cover title is clear. If something is wrong, fix the BRIEF and run kit.py and --sheet again.
If LENGTH or PACING CHECK FAILED: change the script (add or remove a line, move `turn`/`close`), not the code.
Never write or edit `specs/` by hand and never open single stills: the brief, kit.py and the one sheet are enough.
After changing anything in `pipeline/`, run `python3 tools/test_kit.py` (one sheet per scene combination, all 17 scene kinds).

## 6. Queue it
```
python3 poster/media_branch.py add <id> queue/<id>/video.mp4 queue/<id>/cover.png
python3 poster/media_branch.py check <id>          # must print "on media branch"
git add briefs specs queue IDEAS.md && git commit -m "queue <id>" && git pull --rebase && git push
```

## 7. Tell the owner
As each Reel is ready (soonest first), send its video and cover with SendUserFile (status proactive).
At the end, ONE short SendUserMessage listing both: title, post time (IST), the key fact and its source, then:
"Reply skip 001 (or skip both) to cancel, or tell me what to change. No reply = it posts."
- "skip": create `queue/<id>/SKIP`, commit and push. Nothing gets posted.
- A change: edit the brief, run kit.py and rebuild, re-run step 6 with the same id, push. Say what changed.

---

## A. Batch run (13:30 IST on Tuesday, Wednesday and Friday): fill the queue ahead
The posting slots are EVERY day, weekends included: 08:00 IST (pause) and 20:00 IST (cosmic). The task only runs on
Tue, Wed and Fri (the other days the account's scheduled-run limit is used by other tasks), so each run fills ahead:
| Run day | Fill every empty slot up to and including |
|---|---|
| Tuesday | Thursday 08:00 |
| Wednesday | Saturday 20:00 |
| Friday | next Tuesday 08:00 |
(Any other day, e.g. a manual run: fill the empty slots in the next 36 hours.)
1. List the slots from now (never a time that has passed) up to that limit.
2. A slot is taken if any `queue/*/post.json` has that exact `post_at`. Make a Reel for each EMPTY slot, soonest
   first, steps 1 to 6 for each, every one on a different theme. Push after EACH Reel, so a failure later never
   loses the earlier ones. Step 7 (tell the owner) once at the end, listing all of them.
3. If every slot is taken, make nothing: send ONE short SendUserMessage ("Queue is full until <last post_at>,
   nothing to make today") and stop.
If a build, render or push fails twice, stop and tell the owner in one line what failed and which slots are empty.
