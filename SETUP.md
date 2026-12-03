# One-time setup

Everything is free. Keys go only into GitHub's encrypted Secrets, never into a file or a chat.
Claude guides each step one screen at a time.

## A. GitHub
1. Repo `growtharcco-sudo/cosmicpause-studio`, Public (Claude creates it and pushes the code).
2. github.com/settings/installations → Claude → Configure → add `cosmicpause-studio` (so the daily task can push).
3. After the first push: repo → Settings → Pages → Source *Deploy from a branch* → `media` / `(root)` → Save.
   The site is https://growtharcco-sudo.github.io/cosmicpause-studio/ (home, privacy and terms pages).

## B. Instagram key (never expires): your existing Meta system user
1. @thecosmicpause_daily must be a Professional account linked to a Facebook Page "The Cosmic Pause"
   (create the Page if needed, then in Instagram: Settings → Accounts Center → link the Page).
2. business.facebook.com → your existing Business portfolio → Accounts → Pages → Add the Page;
   Accounts → Instagram accounts → Add @thecosmicpause_daily.
3. Business settings → Users → System users → your existing system user → Assign assets:
   the Page and the Instagram account, **full control**.
4. Same screen → Generate new token → your existing Business app → expiration **Never** → tick
   `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement` → Generate.
   That token is `IG_TOKEN` (starts with EAA). Put it straight into GitHub Secrets (section D).
5. `IG_USER_ID`: leave it out at first and run **Actions → Check keys**: it prints the ID to use.

## C. YouTube key: its own Google Cloud project (cosmicpause-studio)
1. console.cloud.google.com → New project `cosmicpause-studio` → enable **YouTube Data API v3**.
2. Google Auth Platform: Branding (app name, support email), Audience **External** and **In production**
   (otherwise the token expires every 7 days), Data access: the youtube.upload, youtube and youtube.force-ssl scopes.
3. Clients → Create client → **Desktop app** → download the JSON (the client secret file).
4. On the Mac, in this folder:
   `python3 tools/get_youtube_token.py ~/Downloads/client_secret_XXXX.json`
   Sign in and choose **The Cosmic Pause** channel. The script checks the channel name and saves `YT_CLIENT_ID`,
   `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` straight into GitHub Secrets. Nothing is printed. Then delete the JSON file.
5. Quota: 10,000 units a day for this project alone; each upload with its thumbnail costs about 1,650, and the
   channel needs 2 a day. If YouTube ever locks new uploads as private, fill in the YouTube API Services Audit form.

## D. Secrets
Repo → Settings → Secrets and variables → Actions → New repository secret:
`IG_TOKEN`, `IG_USER_ID` (the YouTube three are set by the script in C).

## E. Test (posts nothing publicly)
1. Actions → **Check keys** → Run workflow: prints the Instagram username and ID and the YouTube channel name.
2. Actions → **Deep check** → Run workflow: Instagram processes a test Reel without publishing it; YouTube gets an
   UNLISTED test upload that is checked (it must stay unlisted) and then deleted.
3. Only after both pass: one real end-to-end post, then the daily task is switched on.

## F. Scheduled task (Claude)
ONE cloud task, "Cosmic Pause daily", about 14:00 IST, follows `ROUTINE.md` section A (makes both Reels).
"Skip all approvals" on, and no connectors it doesn't use.
