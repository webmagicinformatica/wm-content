"""Read-only: which courses on the site have a video on every lesson (wm-lms owner request, 20 Dec).

Asks the content library API (`GET /api/content-library/courses`, then `/courses/<slug>/ids` for each) and prints
a Markdown table: status, lessons, lessons with an English video, with a Hindi track, labs, and "all videos" when
every lesson has its English video. Changes nothing.

    LMS_CONTENT_TOKEN=... python3 -m tools.lms_report
"""

from __future__ import annotations

import json
import os
import sys
import urllib.request

from tools.lms_import import API, USER_AGENT


def get(path: str, token: str):
    req = urllib.request.Request(f"{API}{path}", headers={"X-Content-Token": token, "User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def rows(token: str) -> list[dict]:
    out = []
    for c in get("/api/content-library/courses", token):
        ids = get(f"/api/content-library/courses/{c['slug']}/ids", token)
        videos = ids.get("videos") or {}
        out.append({
            "slug": c["slug"], "status": c["status"], "lessons": c["lessons"], "keyed": c["keyed_lessons"],
            "en": sum(1 for v in videos.values() if v.get("video")),
            "hi": sum(1 for v in videos.values() if v.get("hi")),
            "labs": c["labs"],
        })
    return out


def table(rs: list[dict]) -> list[str]:
    lines = ["| Course | Status | Lessons | Keyed | English video | Hindi | Labs | Every lesson has video |",
             "|---|---|---:|---:|---:|---:|---:|---|"]
    for r in rs:
        full = r["lessons"] > 0 and r["keyed"] == r["lessons"] and r["en"] == r["lessons"]
        lines.append(f"| `{r['slug']}` | {r['status']} | {r['lessons']} | {r['keyed']} | {r['en']} | {r['hi']} | "
                     f"{r['labs']} | {'**yes**' if full else 'no'} |")
    return lines


def main() -> int:
    token = os.environ.get("LMS_CONTENT_TOKEN", "").strip()
    if not token:
        print("LMS_CONTENT_TOKEN isn't set")
        return 2
    text = "\n".join(["## Videos per course (read-only)", "", *table(rows(token)), ""])
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
