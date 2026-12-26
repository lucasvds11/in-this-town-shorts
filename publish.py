#!/usr/bin/env python3
"""Publish the next unpublished case, exactly once.

usage: WEBHOOK_URL=... python3 publish.py [--dry-run]
       python3 publish.py --requeue NNN-slug            put the newest logged case back (only if it never appeared on the channel)
       python3 publish.py --requeue NNN-slug --failed   same, right away: YouTube refused the upload (429), the attempt counts
       python3 publish.py --requeue NNN-slug --blocked  same, right away: Zapier blocked it ("throttled without retry"), does not count
Order matters: the case is marked in published.json and pushed BEFORE the upload call, so a crash can
skip a case but can never upload it twice. The webhook address is never stored in this public repo.
attempts.json lists every upload call that got through Zapier, also those that YouTube refused: they count for the 24 hour limit.
"""
import datetime, glob, json, math, os, subprocess, sys, time
from zoneinfo import ZoneInfo

os.chdir(os.path.dirname(os.path.abspath(__file__)))
RAW = "https://raw.githubusercontent.com/lucasvds11/in-this-town-shorts/main/"
DRY = "--dry-run" in sys.argv
BERLIN = ZoneInfo("Europe/Berlin")
START = datetime.date(2026, 12, 23)  # first day of the series
MAX_PER_DAY = 5
MAX_PER_24H = 5     # Zapier free plan: 5 YouTube upload attempts in 24 hours, also those YouTube refuses, more are blocked
MARGIN_S = 20       # safety margin for the 24 hour limit, small so that the slots do not drift from day to day
MIN_GAP_MIN = 90    # two uploads close together compete with each other
MAX_WAIT_S = 480    # a slot that is only minutes too early waits instead of being skipped


# Hours, Berlin. YouTube refuses uploads through Zapier in the evening (429 on 24, 25 and 26 December 2026), the daily
# upload allowance of the Zapier app starts again at midnight Pacific time, 9:00 in Berlin. So no slot after 17:38.
SLOTS = {5: [9, 11, 13, 15, 17], 4: [11, 13, 15, 17], 3: [13, 15, 17], 2: [15, 17], 1: [17], 0: []}


def day_quota(today, when, b):
    """How many cases may go out today, so that the monthly upload tasks are used up exactly at the reset."""
    if today <= datetime.date.fromisoformat(b["full_speed_until"]):
        return MAX_PER_DAY
    def nth(y, m):
        return datetime.date(y + (m - 1) // 12, (m - 1) % 12 + 1, b["reset_day"])
    this = nth(today.year, today.month)
    start, end = (this, nth(today.year, today.month + 1)) if today >= this else (nth(today.year, today.month - 1), this)
    used, since = 0, None
    at = datetime.datetime.fromisoformat(b["used_at"])
    if at.astimezone(BERLIN).date() >= start:
        used, since = b["used"], at
    for v in when.values():
        d = v.astimezone(BERLIN).date()
        if start <= d < today and (since is None or v > since):
            used += 1
    if since and since.astimezone(BERLIN).date() == today:  # today's earlier uploads are already inside "used"
        used -= sum(v.astimezone(BERLIN).date() == today and v <= since for v in when.values())
    left = b["limit"] - b["reserve"] - used
    return max(0, min(MAX_PER_DAY, math.ceil(left / (end - today).days)))


def slot_open(now, done, quota):
    """The best hours come first. A slot outside the plan is used only to catch up after a failed upload."""
    if done >= quota:
        return False
    t = now.astimezone(BERLIN)
    hour = max([h for h in SLOTS[5] if (h, 30) <= (t.hour, t.minute)], default=0)
    return hour in SLOTS[quota] or done + sum(h > hour for h in SLOTS[quota]) < quota


def git(*a):
    return subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout.strip()


def curl(*a):
    return subprocess.run(["curl", "-sS", *a], capture_output=True, text=True)


git("pull", "--ff-only", "origin", "main")
pub = json.load(open("published.json"))
now = datetime.datetime.now(datetime.timezone.utc)
today = now.astimezone(BERLIN).date()
when = {k: datetime.datetime.fromisoformat(v) for k, v in pub.items()}
attempts = json.load(open("attempts.json"))
if "--requeue" in sys.argv:
    key = sys.argv[sys.argv.index("--requeue") + 1]
    if key not in when or when[key] != max(when.values()):
        sys.exit("STOP: only the newest logged case can be put back")
    if (now - when[key]).total_seconds() < 3600 and "--failed" not in sys.argv and "--blocked" not in sys.argv:
        sys.exit("STOP: younger than 60 minutes, the upload may still be running")
    if "--blocked" in sys.argv and pub[key] in attempts:
        attempts.remove(pub[key])
        json.dump(attempts, open("attempts.json", "w"), indent=1)
    del pub[key]
    json.dump(pub, open("published.json", "w"), indent=1)
    git("add", "published.json", "attempts.json")
    git("commit", "-m", f"Requeue case {key} (never appeared on the channel)")
    git("push", "origin", "HEAD:main")
    sys.exit(f"REQUEUED {key}")
if today < START and not DRY:
    sys.exit(f"STOP: the series starts on {START}")
quota = day_quota(today, when, json.load(open("budget.json")))
done = sum(v.astimezone(BERLIN).date() == today for v in when.values())
print(f"plan for {today}: {quota} cases, {done} already published")
if not slot_open(now, done, quota) and not DRY:
    sys.exit("STOP: this slot stays free today, so that the monthly upload tasks last until the reset")
if when and not DRY:
    last = max(when.values())
    if (now - last).total_seconds() < MIN_GAP_MIN * 60:
        sys.exit(f"STOP: a case was already published at {last.isoformat()}, less than {MIN_GAP_MIN} minutes ago")
    tried = sorted(datetime.datetime.fromisoformat(a) for a in attempts)
    recent = [v for v in tried if (now - v).total_seconds() < 86400 + MARGIN_S]
    if len(recent) >= MAX_PER_24H:
        wait = (recent[-MAX_PER_24H] - now).total_seconds() + 86400 + MARGIN_S
        if wait > MAX_WAIT_S:
            sys.exit(f"STOP: {MAX_PER_24H} upload attempts in the last 24 hours, next one possible in {wait / 60:.0f} minutes")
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
json.dump((attempts + [pub[key]])[-30:], open("attempts.json", "w"), indent=1)
git("add", "published.json", "attempts.json")
git("commit", "-m", f"Publish case {key}")
git("push", "origin", "HEAD:main")
r = curl("-m", "90", "-X", "POST", hook, "-H", "Content-Type: application/json", "-d", json.dumps(body))
print("webhook:", r.stdout.strip() or r.stderr.strip())
