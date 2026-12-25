"""Load courses from this library into the website (wm-lms P10-11).

Builds each course's importer bundle (`tools.curriculum build-bundle`) and posts it to the site's content library
API, `POST /api/content-library/courses/<slug>/import`, with the `LMS_CONTENT_TOKEN` secret in `X-Content-Token`.
The site lets this token create new courses (as Coming soon), update Coming-soon courses, and update Published ones
in place only (owner 19 Dec, "safe auto-update": nothing is removed from a live course); a draft or archived course
answers 409 and is reported as skipped, not as a failure.

Which courses: `--courses a b`, `--all`, or `--changed BASE HEAD` (the courses a git diff touches: a course file
or folder, a lesson any course lists, a lab). `importer: outline-bundle` courses send `build-bundle`; Azure
Foundation sends the three files of `build-azure` (labs missing from them stay on the site, icons and cover aren't
sent).

Dry run unless `--apply`. A dry run changes nothing on the site, and the lesson ids it prints were rolled back:
never store them. A real import that takes over 100 s comes back as 524 from Cloudflare while the import goes on
and commits; this tool reports that as "unknown" so a person checks the course before running it again.

    LMS_CONTENT_TOKEN=... python3 -m tools.lms_import --changed origin/main HEAD          # dry run
    LMS_CONTENT_TOKEN=... python3 -m tools.lms_import --courses git-for-beginners --apply

Replace (manual runs only; wm-lms CB1-07): `--replace` also removes what the course has on the site that the bundle
doesn't (old sections, lessons, quizzes, labs), after the site backs the course up. One course per run, never with
`--all` or `--changed`, and not for Azure Foundation. The site refuses it while learner records point at what would
go; `--clear-progress` (only with `--replace`) lets it back up and delete learner *lesson progress* on removed
lessons instead. That is learner data: run a dry run first and ask the owner. A refused replace counts as a failure.

    LMS_CONTENT_TOKEN=... python3 -m tools.lms_import --courses linux-for-beginners --replace           # dry run
    LMS_CONTENT_TOKEN=... python3 -m tools.lms_import --courses linux-for-beginners --replace --apply
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

from tools.curriculum import core, library
from tools.curriculum.bundle import AZURE, build_azure, build_bundle
from tools.curriculum.core import OutlineError

API = os.environ.get("LMS_API_URL", "https://api.webmagicinformatica.com")
# The site's Cloudflare rejects the default Python user agent.
USER_AGENT = "wm-content-import/1.0 (+https://github.com/webmagicinformatica/wm-content)"
TIMEOUT = 180


def api_courses() -> list[str]:
    """Courses this tool can load: the ones built with build-bundle, and Azure Foundation (build-azure)."""
    return [s for s in library.course_slugs()
            if library.load_course(s).get("importer") in ("outline-bundle", "azure-foundation")]


def build(slug: str) -> dict:
    return build_azure(slug) if library.load_course(slug).get("importer") == "azure-foundation" else build_bundle(slug)


def changed_courses(base: str, head: str) -> list[str]:
    out = subprocess.run(["git", "diff", "--name-only", f"{base}...{head}"], capture_output=True, text=True,
                         cwd=core.ROOT)
    if out.returncode != 0:  # an unknown base (a new branch, a force push): load every course
        print(f"can't diff {base}...{head}; loading every course instead")
        return api_courses()
    slugs: set[str] = set()
    known = set(library.course_slugs())
    for name in out.stdout.splitlines():
        parts = Path(name).parts
        if len(parts) < 2:
            continue
        top, item = parts[0], parts[1]
        if top == "courses":
            slug = item.removesuffix(".yaml")
            if slug in known:
                slugs.add(slug)
        elif top == "lessons":
            try:
                slugs.update(s for s in library.lesson_meta(item).get("used_by", []) if s in known)
            except (OutlineError, json.JSONDecodeError):
                pass  # a removed lesson: the course files that listed it changed too
        elif top == "labs":
            try:
                course = library.lab_meta(item).get("course")
            except (OutlineError, json.JSONDecodeError):
                course = item.split(".", 1)[0]
            if course in known:
                slugs.add(course)
    loadable = set(api_courses())
    return sorted(s for s in slugs if s in loadable)


def post(slug: str, bundle: dict, *, apply: bool, token: str, replace: bool = False,
         clear_progress: bool = False, rebuild_published: bool = False) -> tuple[int, dict]:
    payload = {"bundle": bundle, "dry_run": not apply}
    if replace:
        payload.update({"replace": True, "clear_progress": clear_progress})
        if rebuild_published:  # sent only when set, so older sites see the same body as before
            payload["rebuild_published"] = True
    body = json.dumps(payload).encode()
    req = urllib.request.Request(
        f"{API}/api/content-library/courses/{slug}/import",
        data=body,
        method="POST",
        headers={"Content-Type": "application/json", "X-Content-Token": token, "User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            status, raw = r.status, r.read()
    except urllib.error.HTTPError as e:
        status, raw = e.code, e.read()
    except (urllib.error.URLError, OSError) as e:  # no answer at all (timeouts included)
        return 0, {"detail": f"no answer from the site: {e}"}
    try:
        data = json.loads(raw or b"{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        data = None
    if not isinstance(data, dict):
        return (status if status != 200 else 0), {"detail": raw[:200].decode("utf-8", "replace")}
    return status, data


def _cell(text: str) -> str:
    """Server text, safe inside a Markdown table cell."""
    text = " ".join(str(text).split()).replace("|", "\\|").replace("<", "&lt;")
    return text if len(text) <= 400 else text[:397] + "..."


def _detail(data: dict) -> tuple[str, list[str], list[str]]:
    d = data.get("detail")
    if isinstance(d, dict):
        return str(d.get("message", "")), list(d.get("problems") or []), list(d.get("log") or [])
    return str(d or ""), [], []


REPLACE_LOG = ("warning:", "dry run:", "refused", "removed", "would remove", "backup", "backed up")


def _replace_log(log: list[str]) -> list[str]:
    """The importer's log lines about what a replace removes, backs up or refuses."""
    return [l for l in log if str(l).strip().lower().startswith(REPLACE_LOG) or "replace" in str(l).lower()]


def run(slugs: list[str], *, apply: bool, token: str, replace: bool = False,
        clear_progress: bool = False, rebuild_published: bool = False) -> tuple[list[str], bool]:
    """Returns the summary lines (Markdown) and whether anything failed."""
    mode = ("import" if apply else "dry run") + (" with replace" if replace else "") + \
        (" and clear progress" if clear_progress else "") + (" (rebuild published)" if rebuild_published else "")
    lines = [f"## Content library {mode}: {len(slugs)} course(s)", ""]
    failed = False
    if not slugs:
        lines.append("No course to load: this change touches no course that goes through the API.")
        return lines, False
    lines += ["| Course | Result | Details |", "|---|---|---|"]
    notes: list[str] = []
    for slug in slugs:
        try:
            bundle = build(slug)
        except OutlineError as e:
            failed = True
            lines.append(f"| `{slug}` | **can't build** | {_cell(e)} |")
            continue
        if replace:
            status, data = post(slug, bundle, apply=apply, token=token, replace=True, clear_progress=clear_progress,
                                rebuild_published=rebuild_published)
        else:
            status, data = post(slug, bundle, apply=apply, token=token)
        if status == 200:
            stats = data.get("stats") or {}
            shown = ", ".join(f"{k}: {v}" for k, v in sorted(stats.items()) if v) or "no changes"
            verb = "created" if data.get("created") else ("would update" if not apply else "updated")
            if data.get("created") and not apply:
                verb = "would create (Coming soon)"
            lines.append(f"| `{slug}` | {verb} | {shown} |")
            if replace:
                notes += [f"- `{slug}`: {_cell(l)}" for l in _replace_log(list(data.get("log") or []))]
        elif status == 409 and replace:
            # a refused replace must not look green: learner records, a published course, ...
            msg, _, log = _detail(data)
            failed = True
            lines.append(f"| `{slug}` | **replace refused** | {_cell(msg)} |")
            notes += [f"- `{slug}`: {_cell(l)}" for l in _replace_log(log)]
        elif status == 409:
            msg, _, _ = _detail(data)
            lines.append(f"| `{slug}` | skipped | {_cell(msg)} |")
            if os.environ.get("GITHUB_ACTIONS"):
                print(f"::warning title={slug} not loaded::{_cell(msg)}")
        elif status == 422:
            msg, problems, _ = _detail(data)
            failed = True
            lines.append(f"| `{slug}` | **bundle problems** | {_cell(msg + ' ' + '; '.join(problems[:10]))} |")
        elif status == 401:
            failed = True
            lines.append(f"| `{slug}` | **refused** | The token is wrong or revoked: make a new one in the site's "
                         "Admin → Settings → Integrations → Content import and update `LMS_CONTENT_TOKEN`. |")
        elif status in (0, 502, 503, 504, 520, 522, 524) and apply:
            failed = True
            lines.append(f"| `{slug}` | **unknown ({status or 'no answer'})** | The site didn't answer in time; the import may still "
                         "have finished. Check the course on the site before running it again. |")
        else:
            failed = True
            msg, _, log = _detail(data)
            lines.append(f"| `{slug}` | **failed ({status})** | {_cell(msg + ' ' + ' / '.join(log[-3:]))} |")
    if notes:
        lines += ["", "**Replace:**", "", *notes]
    return lines, failed


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.lms_import", description=__doc__.split("\n\n")[0])
    which = ap.add_mutually_exclusive_group(required=True)
    which.add_argument("--courses", nargs="+", metavar="SLUG")
    which.add_argument("--all", action="store_true")
    which.add_argument("--changed", nargs=2, metavar=("BASE", "HEAD"))
    ap.add_argument("--apply", action="store_true", help="really import (default: dry run)")
    ap.add_argument("--replace", action="store_true",
                    help="also remove what the bundle doesn't have (one course from --courses; manual runs only)")
    ap.add_argument("--clear-progress", action="store_true",
                    help="with --replace: back up and delete learner lesson progress on removed lessons")
    ap.add_argument("--rebuild-published", action="store_true",
                    help="with --replace: rebuild an old Published course in place; lessons and labs whose only video "
                         "is a YouTube link are deleted after the site's backup (wm-lms OC3)")
    args = ap.parse_args(argv)
    if args.clear_progress and not args.replace:
        print("--clear-progress only works with --replace")
        return 2
    if args.rebuild_published and not args.replace:
        print("--rebuild-published only works with --replace")
        return 2
    if args.replace:
        if not args.courses or len(args.courses) != 1:
            print("--replace needs exactly one course from --courses (never --all or --changed)")
            return 2
        if library.course_slugs() and args.courses[0] in library.course_slugs() and \
                library.load_course(args.courses[0]).get("importer") != "outline-bundle":
            print(f"--replace only works for outline-bundle courses, not {args.courses[0]}")
            return 2

    token = os.environ.get("LMS_CONTENT_TOKEN", "").strip()
    if args.all:
        slugs = api_courses()
    elif args.changed:
        slugs = changed_courses(*args.changed)
    else:
        loadable = set(api_courses())
        bad = [s for s in args.courses if s not in loadable]
        if bad:
            print(f"not loadable through the API (unknown, or not an outline-bundle course): {', '.join(bad)}")
            return 2
        slugs = args.courses

    if not token:
        lines = ["## Content library import skipped", "",
                 "`LMS_CONTENT_TOKEN` isn't set in this repository's Actions secrets yet (wm-lms Y-34), so nothing "
                 "was sent to the site.", "", "Courses this change would load: "
                 + (", ".join(f"`{s}`" for s in slugs) or "none")]
        failed = False
        if args.apply and os.environ.get("GITHUB_ACTIONS"):
            print("::warning title=Not imported::LMS_CONTENT_TOKEN isn't set, so nothing was loaded into the site.")
    else:
        lines, failed = run(slugs, apply=args.apply, token=token, replace=args.replace,
                            clear_progress=args.clear_progress, rebuild_published=args.rebuild_published)
    text = "\n".join(lines) + "\n"
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(text)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
