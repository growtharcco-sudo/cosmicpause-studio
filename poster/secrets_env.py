"""Read a secret from the environment and clean what pasting tends to add: the label ("IG_TOKEN = ..."),
quotes, spaces and line breaks. Never prints the value."""
import os, re


def env(name):
    v = os.environ.get(name, "")
    v = v.strip()
    if "=" in v[:40] and v.split("=", 1)[0].strip().upper() == name: v = v.split("=", 1)[1]
    elif ":" in v[:40] and v.split(":", 1)[0].strip().upper() == name: v = v.split(":", 1)[1]
    v = v.strip().strip('"').strip("'").strip()
    return re.sub(r"\s+", "", v)          # tokens, ids and secrets never contain whitespace
