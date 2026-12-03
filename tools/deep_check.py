"""End-to-end test of both upload paths. Publishes NOTHING publicly.
Hosting:   the test video on the media branch answers on GitHub Pages.
Instagram: creates a Reel container from the hosted test video and waits until Instagram has processed it
           (proves token, permissions, hosting and video format). It is never published and expires in 24 h.
YouTube:   uploads the test video as UNLISTED, checks it stays unlisted (not locked to private), then deletes it."""
import os, sys, time, requests
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "poster"))
import instagram, youtube
from secrets_env import env

PAGES = os.environ["PAGES_BASE"].rstrip("/"); url = f"{PAGES}/_test/video.mp4"; ok = True
r = requests.head(url, timeout=30); print("Hosting:", "OK" if r.ok else "FAILED", r.status_code, url); ok &= r.ok
tok, uid = env("IG_TOKEN"), env("IG_USER_ID"); B = instagram._base(tok)
c = requests.post(f"{B}/{uid}/media", data={"media_type": "REELS", "video_url": url, "caption": "test, never published",
                  "share_to_feed": "false", "is_ai_generated": "true", "access_token": tok}, timeout=60)
if not c.ok and "is_ai_generated" in c.text:
    print("Instagram: the AI-label field was refused by this API version, retrying without it (the poster does the same)")
    c = requests.post(f"{B}/{uid}/media", data={"media_type": "REELS", "video_url": url, "caption": "test, never published",
                      "share_to_feed": "false", "access_token": tok}, timeout=60)
if not c.ok: print("Instagram: FAILED to create container", c.status_code, c.text[:400]); ok = False
else:
    cid = c.json()["id"]; st = {}
    for _ in range(40):
        st = requests.get(f"{B}/{cid}", params={"fields": "status_code,status", "access_token": tok}, timeout=30).json()
        if st.get("status_code") in ("FINISHED", "ERROR", "EXPIRED"): break
        time.sleep(10)
    print("Instagram: processed the test video ->", st.get("status_code"), "(not published)" if st.get("status_code") == "FINISHED" else st)
    ok &= st.get("status_code") == "FINISHED"
if os.environ.get("SKIP_YT") == "1":
    print("YouTube: skipped this run"); print("ALL OK" if ok else "SOMETHING FAILED"); sys.exit(0 if ok else 1)
local = "/tmp/t.mp4"; open(local, "wb").write(requests.get(url, timeout=120).content)
vid = None
try:
    res = youtube.upload_short(local, "Pipeline test (deleted automatically)", "Automated test upload. Unlisted, deleted after the check.", privacy="unlisted")
    vid = res["yt_video_id"]; print("YouTube: upload OK, requested unlisted, API says:", res["yt_privacy"])
    verdict = None
    for _ in range(10):      # unaudited projects get locked to private a little after upload; unlisted answers oEmbed
        time.sleep(30)
        verdict = requests.get("https://www.youtube.com/oembed", params={"url": f"https://www.youtube.com/watch?v={vid}", "format": "json"}, timeout=30).status_code
        if verdict in (401, 403): break
    if verdict == 200: print("YouTube visibility: STAYED UNLISTED -> public uploads will work")
    else: print(f"YouTube visibility: LOCKED TO PRIVATE (oEmbed {verdict}) -> this Google Cloud project needs the API audit"); ok = False
except Exception as e:
    print("YouTube: FAILED", str(e)[:400]); ok = False
finally:
    if vid:
        try: youtube.delete(vid); print("YouTube: test video deleted")
        except Exception as e: print("YouTube: could not delete the test video, delete it in YouTube Studio:", str(e)[:200])
print("ALL OK" if ok else "SOMETHING FAILED"); sys.exit(0 if ok else 1)
