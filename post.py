#!/usr/bin/env python3
"""Upload finished videos and let YouTube publish them at a planned time. Works through upload.py in GitHub Actions.

usage: python3 post.py --add videos/hNNN-slug.mp4    puts a finished video into the branch media, where it waits for its upload
       python3 post.py                      uploads every waiting 3D history video that is not on YouTube yet, one per free slot
       python3 post.py --dry-run            only shows the plan
       python3 post.py --key KEY --at 2027-01-01T18:00+01:00     one video at one time
Slots: 4 a day (SLOTS, Berlin time). A slot is taken when a video in uploads.json has it as public_at.
No duplicates: upload.py skips everything that is in uploads.json or already on the channel.
"""
import argparse, datetime, glob, json, os, subprocess, sys, time
from zoneinfo import ZoneInfo

os.chdir(os.path.dirname(os.path.abspath(__file__)))
BERLIN, UTC = ZoneInfo("Europe/Berlin"), datetime.timezone.utc
SLOTS = ["14:00", "17:00", "20:00", "23:00"]
START = datetime.date(2027, 1, 2)   # first day of the 3D history series
WAIT_S = 540


def git(*a):
    return subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout.strip()


def load(name):
    return json.load(open(name)) if os.path.exists(name) else {}


def push():
    for _ in range(6):
        try:
            return git("push", "origin", "HEAD:main")
        except subprocess.CalledProcessError:
            time.sleep(4)
            git("pull", "--rebase", "origin", "main")
    sys.exit("STOP: could not push, nothing was uploaded")


def media():
    """{key: blob id} of the videos that wait in the branch media, and its newest commit ('' when there is none yet)."""
    if not git("ls-remote", "origin", "refs/heads/media"):
        return {}, ""
    git("fetch", "--depth", "1", "origin", "+refs/heads/media:refs/remotes/origin/media")
    rows = [l.split() for l in git("ls-tree", "origin/media").splitlines()]
    return {r[3][:-4]: r[2] for r in rows if r[3].endswith(".mp4")}, git("rev-parse", "origin/media")


def add(path):
    """The branch media always has exactly one commit with only the waiting videos, old ones disappear with the next push."""
    key = os.path.basename(path)[:-4]
    if not os.path.exists(f"history/{key}.json"):
        sys.exit(f"STOP: history/{key}.json is missing")
    for _ in range(5):
        git("pull", "--rebase", "origin", "main")
        files, old = media()
        uploads = load("uploads.json")
        files = {k: b for k, b in files.items() if k not in uploads}
        files[key] = git("hash-object", "-w", path)
        tree = subprocess.run(["git", "mktree"], input="".join(f"100644 blob {b}\t{k}.mp4\n" for k, b in sorted(files.items())), check=True, capture_output=True, text=True).stdout.strip()
        commit = git("commit-tree", tree, "-m", "Videos waiting for their upload")
        try:
            git("push", f"--force-with-lease=refs/heads/media:{old}", "origin", f"{commit}:refs/heads/media")
            print("waiting for upload:", ", ".join(sorted(files)))
            return
        except subprocess.CalledProcessError as e:
            print("push refused, trying again:", e.stderr.strip()[-200:])
            time.sleep(5)
    sys.exit("STOP: could not push the video")


def free_slots(uploads):
    """Endless list of free slot times from now on."""
    taken = {datetime.datetime.fromisoformat(u["public_at"]) for u in uploads.values() if u.get("public_at")}
    day = max(START, datetime.datetime.now(BERLIN).date() - datetime.timedelta(days=1))
    while True:
        for s in SLOTS:
            h, m = map(int, s.split(":"))
            t = datetime.datetime(day.year, day.month, day.day, h, m, tzinfo=BERLIN).astimezone(UTC)
            if t > datetime.datetime.now(UTC) + datetime.timedelta(minutes=12) and t not in taken:
                yield t
        day += datetime.timedelta(days=1)


def send(key, when):
    """Returns the line to report. One attempt, the answer of YouTube comes back through upload_result.json."""
    at = datetime.datetime.now(UTC).isoformat(timespec="seconds")
    req = {"mode": "upload", "key": key, "at": at, "publish_at": when.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")}
    git("pull", "--rebase", "origin", "main")
    json.dump(req, open("upload_request.json", "w"))
    git("add", "upload_request.json")
    git("commit", "-m", f"Upload {key}")
    push()
    end = time.time() + WAIT_S
    while time.time() < end:
        time.sleep(8)
        try:
            git("pull", "--rebase", "origin", "main")
        except subprocess.CalledProcessError:
            continue
        r = load("upload_result.json")
        if r.get("request", {}).get("at") == at:
            ok = r["status"] in ("uploaded", "skipped")
            local = when.astimezone(BERLIN).strftime("%d.%m. %H:%M")
            text = f"{'PLANNED' if ok else 'FAILED'}: {key} for {local} Berlin time | {r['detail']}"
            if ok:
                text += f" | https://www.youtube.com/shorts/{r['video_id']}"
            if r.get("login_expires_in_days") is not None:
                text += f" | WARNING: the YouTube login expires in {r['login_expires_in_days']} days"
            return ok, text
    return False, f"UNCLEAR: no answer from GitHub for {key} yet, run post.py again later, it cannot upload twice"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--add"), p.add_argument("--key"), p.add_argument("--at"), p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    if a.add:
        sys.exit(add(a.add))
    git("pull", "--rebase", "origin", "main")
    uploads = load("uploads.json")
    if a.key:
        plan = [(a.key, datetime.datetime.fromisoformat(a.at))]
    else:
        waiting = media()[0]
        ready = [k for k in (os.path.basename(f)[:-5] for f in sorted(glob.glob("history/h*.json"))) if k not in uploads and k in waiting]
        plan = list(zip(ready, free_slots(uploads)))
        ahead = sum(1 for k, u in uploads.items() if k[0] == "h" and u.get("public_at", "") > datetime.datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"))
        print(f"already planned on YouTube: {ahead} | new to upload: {len(ready)}")
        if datetime.datetime.now(BERLIN).date() < START and not a.dry_run:
            sys.exit("STOP: on 1 January 2027 the uploads belong to the last crime cases, the next run after midnight uploads these videos")
    for key, when in plan:
        if a.dry_run:
            print("would plan", key, "for", when.astimezone(BERLIN).strftime("%d.%m. %H:%M"))
            continue
        ok, text = send(key, when)
        print(text, flush=True)
        if not ok:
            sys.exit(1)
