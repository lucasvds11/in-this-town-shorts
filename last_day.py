#!/usr/bin/env python3
"""Only for 2027-01-01: posts the remaining crime cases, one per run, as soon as YouTube accepts another upload.
Runs in GitHub Actions (.github/workflows/last-day.yml) every 30 minutes and does nothing on any other day."""
import datetime, glob, json, os
from zoneinfo import ZoneInfo
import upload

BERLIN = ZoneInfo("Europe/Berlin")
now = datetime.datetime.now(datetime.timezone.utc)
if now.astimezone(BERLIN).date() != datetime.date(2027, 1, 1):
    raise SystemExit("not 1 January 2027, nothing to do")
done = json.load(open("uploads.json"))
times = [datetime.datetime.fromisoformat(u.get("public_at") or u["at"]) for u in done.values()]
if any(abs((now - t).total_seconds()) < 40 * 60 for t in times):
    raise SystemExit("another video goes public within 40 minutes, waiting")
left = [k for k in (os.path.basename(f)[:-5] for f in sorted(glob.glob("cases/*.json"))) if k >= "043" and k not in done]
if not left:
    raise SystemExit("all crime cases are on YouTube")
request = {"mode": "upload", "key": left[0], "at": now.isoformat(timespec="seconds")}
try:
    result = upload.run(request)
except upload.Stop as e:
    raise SystemExit(f"{left[0]} not uploaded, next try in 30 minutes: {e}")
json.dump({"request": request, **result, "at": upload.now()}, open("upload_result.json", "w"), indent=1)
print(json.dumps(result), "| left:", len(left) - 1)
