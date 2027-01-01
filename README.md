# in-this-town-shorts

Tools and videos for the YouTube channel General Disbelief (until 1 January 2027: Weird Town Tales).

Current series, since 2 January 2027: true stories from history as real 3D animation, 4 a day.
- `STUDIO.md` how to make a story, read this first
- `studio.py` the 3D building kit for Blender, `sound.py` music and effects, `make3d.py` voice, rendering, captions, final cut
- `history/` one .json (texts, sources) and one .py (scenes) per story. Finished videos wait in the branch `media` until they are uploaded, never commit them to main
- `post.py --add videos/hNNN-slug.mp4` puts a finished video into the branch `media`, `post.py` uploads the waiting videos and plans them for the next free slot (14:00, 17:00, 20:00, 23:00 Berlin time). GitHub Actions runs `upload.py`, answers in `upload_result.json`, logs in `uploads.json`, views in `stats.json`
- `brand/` profile picture, banner and the script that renders them

Finished series: Weird Town Crimes (`cases/`, `CASES.md`, `render_case.py`, `publish.py`) and In this town (`stories/`, `render.py`). Do not use them anymore.
