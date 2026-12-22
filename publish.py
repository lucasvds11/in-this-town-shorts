#!/usr/bin/env python3
"""Publish the next unpublished case, exactly once.

usage: WEBHOOK_URL=... python3 publish.py [--dry-run]
Order matters: the case is marked in published.json and pushed BEFORE the upload call, so a crash can
skip a case but can never upload it twice. The webhook address is never stored in this public repo.
"""
import datetime, glob, json, os, subprocess, sys, time
from zoneinfo import ZoneInfo

os.chdir(os.path.dirname(os.path.abspath(__file__)))
RAW = "https://raw.githubusercontent.com/lucasvds11/in-this-town-shorts/main/"
DRY = "--dry-run" in sys.argv
BERLIN = ZoneInfo("Europe/Berlin")
START = datetime.date(2026, 12, 23)  # first day of the series
MAX_PER_DAY = 3


def git(*a):
    return subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout.strip()


def curl(*a):
    return subprocess.run(["curl", "-sS", *a], capture_output=True, text=True)


git("pull", "--ff-only", "origin", "main")
pub = json.load(open("published.json"))
now = datetime.datetime.now(datetime.timezone.utc)
today = now.astimezone(BERLIN).date()
if today < START and not DRY:
    sys.exit(f"STOP: the series starts on {START}")
if sum(datetime.datetime.fromisoformat(v).astimezone(BERLIN).date() == today for v in pub.values()) >= MAX_PER_DAY and not DRY:
    sys.exit("STOP: 3 cases were already published today")
if pub:
    last = max(datetime.datetime.fromisoformat(v) for v in pub.values())
    if (now - last).total_seconds() < 3600 and not DRY:
        sys.exit(f"STOP: a case was already published at {last.isoformat()}, less than 60 minutes ago")
queue = []
for f in sorted(glob.glob("cases/*.json")):
    key = os.path.basename(f)[:-5]
    if key not in pub and os.path.exists(f"videos/crime-{key}.mp4"):
        queue.append(key)
if not queue:
    sys.exit("QUEUE EMPTY")
key = queue[0]
case = json.load(open(f"cases/{key}.json"))
url = f"{RAW}videos/crime-{key}.mp4"
for _ in range(6):
    code = curl("-o", os.devnull, "-I", "-w", "%{http_code}", url).stdout
    if code == "200":
        break
    time.sleep(10)
else:
    sys.exit(f"STOP: {url} answers {code}")
body = {"video_url": url, "title": case["title"] + " #shorts", "description": case["description"], "privacy": "public",
        "tags": "shorts,riddle,detective,mystery,who is lying,brain teaser,weird town crimes"}
print("next:", key, "| left in queue after this:", len(queue) - 1)
if DRY:
    print(json.dumps(body, indent=1))
    sys.exit()
hook = os.environ["WEBHOOK_URL"]
pub[key] = now.isoformat(timespec="seconds")
json.dump(pub, open("published.json", "w"), indent=1)
git("add", "published.json")
git("commit", "-m", f"Publish case {key}")
git("push", "origin", "HEAD:main")
r = curl("-m", "90", "-X", "POST", hook, "-H", "Content-Type: application/json", "-d", json.dumps(body))
print("webhook:", r.stdout.strip() or r.stderr.strip())
