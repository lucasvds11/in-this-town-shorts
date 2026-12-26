#!/usr/bin/env python3
"""Publish the next unpublished case, exactly once.

usage: WEBHOOK_URL=... python3 publish.py [--dry-run]
       python3 publish.py --requeue NNN-slug    put the newest logged case back (only if it never appeared on the channel)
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
MAX_PER_DAY = 5
MAX_PER_24H = 5     # Zapier free plan: 5 YouTube uploads in any 24 hours, more are rejected and lost
MIN_GAP_MIN = 90    # two uploads close together compete with each other
MAX_WAIT_S = 480    # a slot that is only minutes too early waits instead of being skipped


def git(*a):
    return subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout.strip()


def curl(*a):
    return subprocess.run(["curl", "-sS", *a], capture_output=True, text=True)


git("pull", "--ff-only", "origin", "main")
pub = json.load(open("published.json"))
now = datetime.datetime.now(datetime.timezone.utc)
today = now.astimezone(BERLIN).date()
when = {k: datetime.datetime.fromisoformat(v) for k, v in pub.items()}
if "--requeue" in sys.argv:
    key = sys.argv[sys.argv.index("--requeue") + 1]
    if key not in when or when[key] != max(when.values()):
        sys.exit("STOP: only the newest logged case can be put back")
    if (now - when[key]).total_seconds() < 3600:
        sys.exit("STOP: younger than 60 minutes, the upload may still be running")
    del pub[key]
    json.dump(pub, open("published.json", "w"), indent=1)
    git("add", "published.json")
    git("commit", "-m", f"Requeue case {key} (never appeared on the channel)")
    git("push", "origin", "HEAD:main")
    sys.exit(f"REQUEUED {key}")
if today < START and not DRY:
    sys.exit(f"STOP: the series starts on {START}")
if sum(v.astimezone(BERLIN).date() == today for v in when.values()) >= MAX_PER_DAY and not DRY:
    sys.exit(f"STOP: {MAX_PER_DAY} cases were already published today")
if when and not DRY:
    last = max(when.values())
    if (now - last).total_seconds() < MIN_GAP_MIN * 60:
        sys.exit(f"STOP: a case was already published at {last.isoformat()}, less than {MIN_GAP_MIN} minutes ago")
    recent = sorted(v for v in when.values() if (now - v).total_seconds() < 86400 + 60)
    if len(recent) >= MAX_PER_24H:
        wait = (recent[-MAX_PER_24H] - now).total_seconds() + 86400 + 60
        if wait > MAX_WAIT_S:
            sys.exit(f"STOP: {MAX_PER_24H} uploads in the last 24 hours, next one possible in {wait / 60:.0f} minutes")
        print(f"waiting {wait:.0f} s for the 24 hour upload limit", flush=True)
        time.sleep(max(wait, 0))
        now = datetime.datetime.now(datetime.timezone.utc)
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
