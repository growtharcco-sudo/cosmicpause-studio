"""Check that the Instagram and YouTube keys work. Reads account names and IDs only (never prints a secret). Posts nothing."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "poster"))
import requests
from secrets_env import env

ok = True


def shape(name, v):
    """Describe a secret's shape without revealing it."""
    raw = os.environ.get(name, ""); notes = []
    if raw != raw.strip(): notes.append("had spaces or a line break at the start/end (cleaned automatically)")
    if "=" in raw[:40]: notes.append("the label was pasted too (cleaned automatically)")
    if name == "IG_TOKEN" and not v.startswith("EAA"): notes.append("should start with EAA (a Meta system-user token)")
    if name == "IG_USER_ID" and v and not v.isdigit(): notes.append("should be digits only")
    if name == "YT_CLIENT_ID" and not v.endswith(".apps.googleusercontent.com"): notes.append("should end with .apps.googleusercontent.com")
    if name == "YT_CLIENT_SECRET" and not v.startswith("GOCSPX-"): notes.append("usually starts with GOCSPX-")
    if name == "YT_REFRESH_TOKEN" and not v.startswith("1//"): notes.append("usually starts with 1//")
    print(f"  {name}: {len(v)} characters" + (" -> " + "; ".join(notes) if notes else " -> looks right"))


print("Instagram secrets (shape only, never the value):")
tok, uid = env("IG_TOKEN"), env("IG_USER_ID")
for n in ("IG_TOKEN", "IG_USER_ID"): shape(n, env(n))
if tok and not uid:
    r = requests.get("https://graph.facebook.com/v26.0/me/accounts",
                     params={"fields": "name,instagram_business_account{id,username}", "access_token": tok}, timeout=30)
    print("Instagram accounts this token can post to (put the id in IG_USER_ID):")
    for pg in (r.json().get("data", []) if r.ok else []):
        ig = pg.get("instagram_business_account")
        print("  Page", pg.get("name"), "->", f"@{ig['username']}  IG_USER_ID = {ig['id']}" if ig else "no Instagram account linked")
    if not r.ok: print("  FAILED", r.status_code, r.text[:300])
    ok = False
elif not tok:
    print("Instagram: IG_TOKEN is missing"); ok = False
else:
    import instagram
    base = instagram._base(tok)
    r = requests.get(f"{base}/{uid}", params={"fields": "username,name", "access_token": tok}, timeout=30)
    if r.ok:
        j = r.json(); print(f"Instagram: OK, connected to @{j.get('username')} ({j.get('name')}), IG_USER_ID {uid}")
        if j.get("username") != "thecosmicpause_daily": print("  WARNING: this is not @thecosmicpause_daily"); ok = False
        q = requests.get(f"{base}/{uid}/content_publishing_limit", params={"fields": "quota_usage,config", "access_token": tok}, timeout=30)
        print("  publishing quota:", q.json().get("data", q.json()) if q.ok else f"could not read ({q.status_code})")
    else:
        print("Instagram: FAILED", r.status_code, r.text[:300]); ok = False

if env("YT_REFRESH_TOKEN"):
    print("YouTube secrets (shape only, never the value):")
    for n in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"): shape(n, env(n))
    try:
        import youtube
        title, cid = youtube.channel()
        print(f"YouTube: OK, connected to channel '{title}' (id {cid})")
        if not title or "cosmic pause" not in title.lower(): print("  WARNING: this is not The Cosmic Pause channel: make the token again and pick The Cosmic Pause at sign-in"); ok = False
    except Exception as e:
        print("YouTube: FAILED", str(e)[:400]); ok = False
else:
    print("YouTube: not set up yet"); ok = False
print("ALL OK" if ok else "NOT READY YET")
sys.exit(0 if ok else 1)
