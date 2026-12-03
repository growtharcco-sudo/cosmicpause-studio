"""One-time: make the YouTube refresh token for THE COSMIC PAUSE channel and put it straight into GitHub Secrets.

  python3 tools/get_youtube_token.py ~/Downloads/client_secret_XXXX.json

A browser opens: sign in with the Google account that owns the channel, and when it asks which channel,
pick **The Cosmic Pause**. The three values go into the repo's GitHub Secrets with the gh command
(YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN). Nothing is printed, nothing is saved to a file.
"""
import json, subprocess, sys
from google_auth_oauthlib.flow import InstalledAppFlow

REPO = "growtharcco-sudo/cosmicpause-studio"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl"]
flow = InstalledAppFlow.from_client_secrets_file(sys.argv[1], SCOPES)
creds = flow.run_local_server(port=0, prompt="consent select_account", access_type="offline")
cfg = json.load(open(sys.argv[1])); cfg = cfg.get("installed") or cfg.get("web")
from googleapiclient.discovery import build
ch = build("youtube", "v3", credentials=creds, cache_discovery=False).channels().list(part="snippet", mine=True).execute()
title = ((ch.get("items") or [{}])[0].get("snippet") or {}).get("title")
print("Signed in to channel:", title)
if not title or "cosmic pause" not in title.lower():
    sys.exit("That is not The Cosmic Pause. Run this again and pick The Cosmic Pause channel at sign-in. Nothing was saved.")
for name, val in (("YT_CLIENT_ID", cfg["client_id"]), ("YT_CLIENT_SECRET", cfg["client_secret"]), ("YT_REFRESH_TOKEN", creds.refresh_token)):
    subprocess.run(["gh", "secret", "set", name, "--repo", REPO], input=val, text=True, check=True, capture_output=True)
    print("saved", name, "to GitHub Secrets")
print("Done. Now run Actions > Check keys.")
