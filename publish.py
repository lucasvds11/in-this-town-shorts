#!/usr/bin/env python3
"""Publish the next unpublished case with the own uploader (upload.py in GitHub Actions) and wait for the real result.

usage: python3 publish.py [--dry-run]
The case is logged in published.json and pushed together with upload_request.json, that push starts the upload.
GitHub answers with upload_result.json. If the upload failed, the case goes back into the queue and the next run tries it
again. No duplicates: upload.py skips every case that is in uploads.json or already on the channel.
"""
import datetime, glob, json, os, subprocess, sys, time
from zoneinfo import ZoneInfo

os.chdir(os.path.dirname(os.path.abspath(__file__)))
DRY = "--dry-run" in sys.argv
BERLIN = ZoneInfo("Europe/Berlin")
MAX_PER_DAY = 7
MIN_GAP_MIN = 90    # two uploads close together compete with each other
WAIT_S = 480        # how long to wait for the answer from GitHub
FIRST = "007"       # first case that went out with the own uploader, the older ones are not in uploads.json


def git(*a):
    return subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout.strip()


def load(name):
    return json.load(open(name)) if os.path.exists(name) else {}


def save(pub, message, *files):
    json.dump(pub, open("published.json", "w"), indent=1)
    git("add", "published.json", *files)
    git("commit", "-m", message)
    for i in range(5):
        try:
            return git("push", "origin", "HEAD:main")
        except subprocess.CalledProcessError:
            time.sleep(3)
            git("pull", "--rebase", "origin", "main")
    sys.exit("STOP: could not push, nothing was uploaded")


def now():
    return datetime.datetime.now(datetime.timezone.utc)


git("pull", "--ff-only", "origin", "main")
pub, uploads = load("published.json"), load("uploads.json")
age = lambda k: (now() - datetime.datetime.fromisoformat(pub[k])).total_seconds()
lost = [k for k in pub if k[:3] >= FIRST and k not in uploads and age(k) > 1800]
if lost:
    print("BACK IN THE QUEUE, was never confirmed:", ", ".join(lost))
    for k in lost:
        del pub[k]
    if not DRY:
        save(pub, "Requeue " + ", ".join(lost))
days = [datetime.datetime.fromisoformat(v).astimezone(BERLIN).date() for v in pub.values()]
done = days.count(now().astimezone(BERLIN).date())
queue = [k for k in (os.path.basename(f)[:-5] for f in sorted(glob.glob("cases/*.json")))
         if k not in pub and os.path.exists(f"videos/crime-{k}.mp4")]
print(f"today: {done} of {MAX_PER_DAY} published | next: {queue[0] if queue else 'none'} | in the queue: {len(queue)}")
if DRY:
    sys.exit()
if done >= MAX_PER_DAY:
    sys.exit("STOP: today's cases are all out")
if pub and min(age(k) for k in pub) < MIN_GAP_MIN * 60:
    sys.exit(f"STOP: the last case went out less than {MIN_GAP_MIN} minutes ago")
if not queue:
    sys.exit("QUEUE EMPTY")
key, at = queue[0], now().isoformat(timespec="seconds")
pub[key] = at
json.dump({"mode": "upload", "key": key, "at": at}, open("upload_request.json", "w"))
save(pub, f"Publish case {key}", "upload_request.json")
result, end = {}, time.time() + WAIT_S
while time.time() < end:
    time.sleep(8)
    git("pull", "--ff-only", "origin", "main")
    result = load("upload_result.json")
    if result.get("request", {}).get("at") == at:
        break
else:
    sys.exit(f"UNCLEAR: no answer from GitHub for {key} yet, the next run checks it")
if result.get("login_expires_in_days") is not None:
    print("WARNING: the YouTube login expires in", result["login_expires_in_days"], "days")
if result["status"] in ("uploaded", "skipped"):
    sys.exit(f"ON YOUTUBE: {key} https://www.youtube.com/shorts/{result['video_id']} ({result['detail']})")
if "unclear" in result["detail"]:
    sys.exit(f"UNCLEAR: {key}, {result['detail']}, the next run checks it")
pub = load("published.json")
del pub[key]
save(pub, f"Requeue case {key} (upload failed)")
sys.exit(f"FAILED: {key} is back in the queue, {result['detail']}")
