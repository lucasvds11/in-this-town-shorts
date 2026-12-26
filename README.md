# in-this-town-shorts

Hosting and tools for the Weird Town Tales YouTube Shorts.

Current series: WEIRD TOWN CRIMES. Cases live in `cases/`, finished videos in `videos/crime-*.mp4`, the upload log in `published.json`.
`publish.py` picks the next case, the GitHub workflow `upload.yml` uploads it with `upload.py` and answers in `upload_result.json`. All video ids are in `uploads.json`.
How to write and render a case: see `CASES.md`. The older "In this town" stories (`stories/`, `render.py`) are finished.
