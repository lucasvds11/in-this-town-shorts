#!/usr/bin/env python3
"""Upload one case to YouTube. Runs in GitHub Actions (.github/workflows/upload.yml), standard library only.

Reads upload_request.json:
  {"mode": "check", "at": "..."}                            only tests the login and the channel, uploads nothing
  {"mode": "upload", "key": "NNN-slug", "at": "..."}        uploads videos/crime-NNN-slug.mp4 (old crime series, cases/NNN-slug.json)
  {"mode": "upload", "key": "hNNN-slug", "at": "..."}       uploads videos/hNNN-slug.mp4 (3D history series, history/hNNN-slug.json)
  With "publish_at": "2027-01-02T12:00:00Z" the video is uploaded now and YouTube makes it public at that time.
Writes upload_result.json (outcome of the newest request) and uploads.json (every uploaded case with its video id).
One attempt per request. A case that is in uploads.json or already on the channel is never uploaded again.
Login: the repository secrets YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN. They are never printed or stored.
"""
import datetime, json, os, re, time, urllib.error, urllib.parse, urllib.request

os.chdir(os.path.dirname(os.path.abspath(__file__)))
CHANNEL = "UCuJW4Y2mciA9VjXlu3hYFJg"  # General Disbelief (before: Weird Town Tales), uploads to any other channel are refused
TOKEN_URL = os.environ.get("TOKEN_URL", "https://oauth2.googleapis.com/token")
API = os.environ.get("API_BASE", "https://www.googleapis.com")
TAGS = ["shorts", "riddle", "detective", "mystery", "who is lying", "brain teaser", "weird town crimes"]


LOGIN = {"expires_in_days": None}  # None: no end date, as it should be


class Stop(Exception):
    pass


def call(url, data=None, headers=None, method=None, timeout=60):
    """Returns (status, headers, body). HTTP errors are returned, not raised."""
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()


def reason(status, body):
    """Short error text without project numbers."""
    try:
        e = json.loads(body)["error"]
        if isinstance(e, str):
            text = f'{e}: {json.loads(body).get("error_description", "")}'
        else:
            text = f'{(e.get("errors") or [{}])[0].get("reason", "")}: {e.get("message", "")}'
    except Exception:
        text = "no details"
    return f"HTTP {status} " + re.sub(r"\d{6,}", "...", re.sub(r"<[^>]+>", "", text))[:200]


def shape(values):
    """Says only whether each value looks like the right kind, never any part of it. This repo and its logs are public."""
    kinds = {"client id": lambda v: v.endswith(".apps.googleusercontent.com"), "client secret": lambda v: v.startswith("GOCSPX-"),
             "refresh token": lambda v: v.startswith("1//"), "access token": lambda v: v.startswith("ya29."),
             "authorization code": lambda v: v.startswith("4/")}
    looks = [next((k for k, test in kinds.items() if test(v)), "something else") + (" with spaces inside" if re.search(r"\s", v) else "")
             for v in values]
    return "YT_CLIENT_ID looks like a {}, YT_CLIENT_SECRET like a {}, YT_REFRESH_TOKEN like a {}".format(*looks)


def login():
    names = ["YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"]
    values = [os.environ.get(n, "").strip().strip("\"'").strip() for n in names]
    missing = [n for n, v in zip(names, values) if not v]
    if missing:
        raise Stop("secrets missing: " + ", ".join(missing))
    form = urllib.parse.urlencode({"client_id": values[0], "client_secret": values[1], "refresh_token": values[2],
                                   "grant_type": "refresh_token"}).encode()
    status, _, body = call(TOKEN_URL, form)
    if status != 200:
        # a made-up sign-in code tells whether the client itself is fine: then Google only complains about the code
        probe = urllib.parse.urlencode({"client_id": values[0], "client_secret": values[1], "code": "4/0Atest", "grant_type":
                                        "authorization_code", "redirect_uri": "https://developers.google.com/oauthplayground"})
        s2, _, b2 = call(TOKEN_URL, probe.encode())
        raise Stop("login refused: " + reason(status, body) + " | client test: " + reason(s2, b2) + " | " + shape(values))
    answer = json.loads(body)
    if "refresh_token_expires_in" in answer:  # only there while the Google app is in Testing, such a login dies after 7 days
        LOGIN["expires_in_days"] = round(answer["refresh_token_expires_in"] / 86400, 1)
    return {"Authorization": "Bearer " + answer["access_token"]}


def get(auth, path, **query):
    status, _, body = call(f"{API}/youtube/v3/{path}?{urllib.parse.urlencode(query)}", headers=auth)
    if status != 200:
        raise Stop(f"{path} refused: " + reason(status, body))
    return json.loads(body).get("items", [])


def recent_titles(auth):
    items = get(auth, "playlistItems", part="snippet", playlistId="UU" + CHANNEL[2:], maxResults=50)
    return {i["snippet"]["title"]: i["snippet"]["resourceId"]["videoId"] for i in items}


def stats(auth):
    """Views and likes of the newest 50 videos into stats.json, so that the next stories can learn from them."""
    ids = [i["snippet"]["resourceId"]["videoId"] for i in get(auth, "playlistItems", part="snippet", playlistId="UU" + CHANNEL[2:], maxResults=50)]
    rows = [{"title": v["snippet"]["title"], "public": v["status"].get("publishAt") or v["snippet"]["publishedAt"], "views": int(v["statistics"].get("viewCount", 0)),
             "likes": int(v["statistics"].get("likeCount", 0)), "comments": int(v["statistics"].get("commentCount", 0)), "id": v["id"]}
            for v in get(auth, "videos", part="snippet,statistics,status", id=",".join(ids))]
    json.dump({"at": now(), "videos": rows}, open("stats.json", "w"), indent=1)


def upload(auth, meta, path):
    size = os.path.getsize(path)
    start = {**auth, "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "video/mp4",
             "X-Upload-Content-Length": str(size)}
    status, headers, body = call(f"{API}/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                                 json.dumps(meta).encode(), start, "POST")
    if status != 200 or not headers.get("Location"):
        raise Stop("upload refused: " + reason(status, body))
    session, data, sent = headers["Location"], open(path, "rb").read(), 0
    for wait in (0, 5, 15, 45, 90):  # continues the same upload session after a network error, cannot create a second video
        time.sleep(wait if API.startswith("https") else 0)
        try:
            if wait:
                status, headers, body = call(session, b"", {**auth, "Content-Range": f"bytes */{size}"}, "PUT")
                if status == 308:
                    sent = int((headers.get("Range") or "bytes=0--1").rsplit("-", 1)[1]) + 1 if headers.get("Range") else 0
            if not wait or status == 308:
                status, headers, body = call(session, data[sent:], {**auth, "Content-Type": "video/mp4",
                                             "Content-Range": f"bytes {sent}-{size - 1}/{size}"}, "PUT", 300)
        except (urllib.error.URLError, OSError):
            continue
        if status in (200, 201):
            return json.loads(body)
        if status < 500 and status != 308:
            raise Stop("upload refused: " + reason(status, body))
    raise Stop("upload unclear: no final answer from YouTube, check the channel before trying again")


def run(req):
    mode, key = req.get("mode"), req.get("key", "")
    done = json.load(open("uploads.json")) if os.path.exists("uploads.json") else {}
    if mode == "upload":
        if not re.fullmatch(r"h?\d{3}-[a-z0-9-]+", key):
            raise Stop("bad case key")
        if key in done:
            return {"status": "skipped", "detail": "already uploaded", "video_id": done[key]["video_id"]}
    elif mode != "check":
        raise Stop("unknown mode")
    auth = login()
    ids = [c["id"] for c in get(auth, "channels", part="id", mine="true")]
    if CHANNEL not in ids:
        raise Stop("logged in to the wrong channel, please choose the brand channel when allowing access")
    try:
        stats(auth)
    except Exception as e:  # never stops an upload
        print("no stats:", type(e).__name__)
    if mode == "check":
        return {"status": "ok", "detail": "login works, the channel is right"}
    history, publish_at = key.startswith("h"), req.get("publish_at")
    case = json.load(open(f"history/{key}.json" if history else f"cases/{key}.json"))
    path = f"videos/{key}.mp4" if history else f"videos/crime-{key}.mp4"
    if history and not os.path.exists(path):  # the 3D videos wait in the branch media, so that the history of main stays small
        status, _, body = call(f"https://raw.githubusercontent.com/{os.environ.get('GITHUB_REPOSITORY', '')}/media/{key}.mp4", timeout=180)
        if status != 200 or len(body) < 500000:
            raise Stop(f"video not found in the branch media (HTTP {status}), nothing was uploaded")
        os.makedirs("videos", exist_ok=True)
        open(path, "wb").write(body)
    if publish_at and datetime.datetime.fromisoformat(publish_at) < datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=3):
        raise Stop("publish_at is in the past, nothing was uploaded")
    title = case["title"] + " #shorts"
    online = recent_titles(auth)
    if title in online:
        vid, status = online[title], "skipped"
    else:
        meta = {"snippet": {"title": title[:100], "description": case["description"], "tags": case.get("tags", TAGS),
                            "categoryId": "27" if history else "22", "defaultLanguage": "en", "defaultAudioLanguage": "en"},
                "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}}
        if publish_at:
            meta["status"].update(privacyStatus="private", publishAt=publish_at)
        answer = upload(auth, meta, path)
        vid, status = answer["id"], "uploaded"
        privacy = answer.get("status", {}).get("privacyStatus")
        planned = answer.get("status", {}).get("publishAt")
        if planned:
            privacy += f", goes public at {planned}"
    done[key] = {"video_id": vid, "at": now(), **({"public_at": publish_at} if publish_at else {})}
    json.dump(done, open("uploads.json", "w"), indent=1)
    if status == "skipped":
        return {"status": status, "detail": "already on the channel", "video_id": vid}
    return {"status": status, "detail": f"privacy: {privacy}", "video_id": vid, "url": f"https://www.youtube.com/shorts/{vid}"}


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


if __name__ == "__main__":
    request = json.load(open("upload_request.json"))
    try:
        result = run(request)
    except Stop as e:
        result = {"status": "failed", "detail": str(e)}
    except Exception as e:  # the type only, so that no address or token can end up in the public log
        result = {"status": "failed", "detail": f"unclear error: {type(e).__name__}"}
    result = {"request": request, **result, "login_expires_in_days": LOGIN["expires_in_days"], "at": now()}
    json.dump(result, open("upload_result.json", "w"), indent=1)
    print(json.dumps(result, indent=1))
