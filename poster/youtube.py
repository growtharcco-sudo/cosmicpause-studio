"""Upload a Short with the official YouTube Data API v3.

Needs: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (made with tools/get_youtube_token.py while choosing
The Cosmic Pause channel at sign-in; scopes youtube.upload + youtube.force-ssl).
Uploads go out PUBLIC directly, with the "altered or synthetic content" disclosure on.
"""
import os, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError
from secrets_env import env

SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl"]


def _client():
    creds = Credentials(None, refresh_token=env("YT_REFRESH_TOKEN"), client_id=env("YT_CLIENT_ID"),
                        client_secret=env("YT_CLIENT_SECRET"), token_uri="https://oauth2.googleapis.com/token", scopes=SCOPES)
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def channel():
    """(title, id) of the channel the token posts to."""
    r = _client().channels().list(part="snippet", mine=True).execute()
    it = (r.get("items") or [{}])[0]
    return it.get("snippet", {}).get("title"), it.get("id")


def upload_short(path, title, description, tags=None, privacy=None):
    privacy = privacy or os.environ.get("YT_PRIVACY", "public")
    body = {"snippet": {"title": title[:100], "description": description[:4900], "tags": tags or [],
                        "categoryId": "22", "defaultLanguage": "en", "defaultAudioLanguage": "en"},
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False,
                       "containsSyntheticMedia": True}}
    req = _client().videos().insert(part="snippet,status", body=body,
                                    media_body=MediaFileUpload(path, mimetype="video/mp4", resumable=True, chunksize=8 << 20))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    return {"yt_video_id": resp["id"], "yt_url": f"https://youtube.com/shorts/{resp['id']}",
            "yt_privacy": resp.get("status", {}).get("privacyStatus")}


def set_thumbnail(video_id, image_path, tries=8, wait=45):
    """Use the cover as the Short's thumbnail. YouTube applies it once the video has processed, so retry.
    A refusal (custom thumbnails not enabled for the channel yet) never blocks the post."""
    yt = _client()
    mime = "image/png" if image_path.endswith(".png") else "image/jpeg"
    for i in range(tries):
        try:
            yt.thumbnails().set(videoId=video_id, media_body=MediaFileUpload(image_path, mimetype=mime)).execute()
            return "set"
        except HttpError as e:
            code = e.resp.status
            if code == 403: return "not allowed yet (custom thumbnails not enabled for this channel)"
            if code in (400, 404, 409) and i < tries - 1: time.sleep(wait); continue
            return f"failed ({code})"
        except Exception as e:
            return f"failed ({type(e).__name__})"
    return "failed (video still processing)"


def delete(video_id):
    _client().videos().delete(id=video_id).execute()
