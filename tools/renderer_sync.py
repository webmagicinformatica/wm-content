"""Sync video scripts to the public renderer (wm-lms P10-13, BLUEPRINT 10e).

For each course, asks the site for the course's lesson ids and what each lesson already has
(`GET /api/content-library/courses/<slug>/ids`, header `X-Content-Token`), then writes the renderer's job files for
the lessons that still need a video, into a wm-course-renderer checkout:

    jobs/<slug>/<nnn>-<lesson_id>.json      the English job: lessons/<key>/video.json for this course and lesson id
    jobs/<slug>/<nnn>-<lesson_id>.hi.json   the Hindi script: lessons/<key>/video.hi.json with the lesson id
    jobs/<slug>/lab-<nn>-<lab_id>.json      a lab walkthrough (wm-lms LV-04): labs/<key>/video.json with the lab id

A lab gets its job when the library has its script and the site says the lab has no video (`lab_videos` in /ids);
`<nn>` is the lab's place among the course's labs. A lab used by two courses keeps its one job where it already is.

`<nnn>` is the lesson's place in the course (001 is the first lesson of the first section). This is the layout the
renderer's `validate-jobs` and daily planner already read, so the renderer doesn't change. The rules:

- A lesson with no English video gets its English job, and its Hindi script when the library has one.
- A lesson whose English video is the pipeline's own upload, with no Hindi track yet, gets its Hindi script (next to
  the English job; a lesson's English job is written too when the renderer's state already records that video, so
  the planner skips English and makes only the Hindi one). The site takes a Hindi track only next to the pipeline's
  own English video, so a lesson whose video came from elsewhere is reported, not written.
- A lesson that has what its scripts would make gets nothing; its job files, if any, are left as they are.
- A lesson id has one English job in the whole `jobs/` tree (`validate-jobs` refuses two). A lesson shared with a
  course whose folder already holds its job keeps that job; its Hindi script goes next to it.
- A job's `hold` is kept as it is; `--hold` puts `"hold": true` in new files (the renderer's switch for samples that
  wait for the owner's OK). While `LANGS_PAUSED` (Hindi paused, owner 31 Dec 2026) every Hindi job is written held.
- The course slug is added to `jobs/order.txt` when its folder gets its first job.

Files are rewritten only when their bytes change, so unchanged scripts change nothing (and the workflow opens no
pull request). Uploads still need a live claim on the site until P10-20: new English jobs whose lessons have none
are listed, with the admin script to run.

    LMS_CONTENT_TOKEN=... python3 -m tools.renderer_sync --renderer ../wm-course-renderer --courses linux-for-beginners
    LMS_CONTENT_TOKEN=... python3 -m tools.renderer_sync --all --fetch-ids ids.json      # only read the ids
    python3 -m tools.renderer_sync --renderer DIR --all --ids-file ids.json             # no token needed
    python3 -m tools.renderer_sync --renderer FRESH --apply manifest.json OUT           # publish: job files only

The workflow keeps the token away from the renderer's code: `--fetch-ids` runs before any renderer code is on the
runner, the sync (which runs the renderer's `validate-jobs` with nothing but PATH) reads the saved ids, and the
publish job copies only job files and `jobs/order.txt` (`--apply`) into a fresh checkout. No secrets are written or
printed: job files hold lesson content and lesson ids (public in the renderer anyway); the pull request text
(`--pr-body`) leaves out the private notes (claims).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

from tools.curriculum import core, library
from tools.curriculum.core import OutlineError
from tools.curriculum.jobfile import retarget

API = os.environ.get("LMS_API_URL", "https://api.webmagicinformatica.com")
# The site's Cloudflare rejects Python's default user agent.
USER_AGENT = "Mozilla/5.0 (compatible; wm-content-renderer-sync/1.0; +https://github.com/webmagicinformatica/wm-content)"
TIMEOUT = 60
UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
JOB = re.compile(r"^(\d{1,4})-([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\.json$", re.I)
LAB_JOB = re.compile(r"^lab-(\d{1,4})-([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\.json$", re.I)
LANG_JOB = re.compile(r"^(\d{1,4})-([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\.([a-z]{2})\.json$", re.I)
# Courses the video pipeline works on (wm-lms WORK_STATUSES): an archived course gets no jobs.
WORK_STATUSES = {"COMING_SOON", "DRAFT", "PUBLISHED"}
LANGS = ("hi",)
# Hindi is paused (owner, 31 Dec 2026): every second-language job is written with "hold": true, new or not, so the
# renderer makes no Hindi video. Turning Hindi back on is this one switch (and removing the holds in the renderer).
LANGS_PAUSED = True


class SyncError(RuntimeError):
    pass


# ---------------------------------------------------------------------------------------------
# The site
# ---------------------------------------------------------------------------------------------


def fetch_ids(slug: str, token: str) -> dict | None:
    """The course's ids and video flags from the site; None when the site doesn't have the course."""
    req = urllib.request.Request(
        f"{API}/api/content-library/courses/{slug}/ids",
        headers={"X-Content-Token": token, "User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        if e.code == 401:
            raise SyncError("the site refused the token (401): make a new one in Admin → Settings → Integrations → "
                            "Content import and update LMS_CONTENT_TOKEN") from None
        raise SyncError(f"{slug}: the site answered {e.code}") from None
    except (urllib.error.URLError, OSError) as e:
        raise SyncError(f"{slug}: no answer from the site ({type(e).__name__})") from None
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise SyncError(f"{slug}: the site's answer isn't JSON") from None


def check_ids(slug: str, data) -> dict:
    """The /ids answer, checked: lesson ids must be UUIDs (they become file names) and flags booleans."""
    if not isinstance(data, dict) or data.get("slug") != slug or not isinstance(data.get("lessons"), dict):
        raise SyncError(f"{slug}: unexpected /ids answer")
    if "videos" not in data:
        raise SyncError(f"{slug}: the site's /ids has no video flags yet (wm-lms P10-13 isn't deployed)")
    lessons, videos = {}, {}
    for key, lid in data["lessons"].items():
        lid = str(lid).lower()
        if not UUID.match(lid):
            raise SyncError(f"{slug}: lesson {key!r} has no valid id")
        lessons[key] = lid
        flags = (data.get("videos") or {}).get(key) or {}
        videos[key] = {k: bool(flags.get(k)) for k in ("video", "pipeline", "hi", "claimed")}
    # labs (LV-04): site keys are "<slug>.lab-<short key>"; `lab_videos` (whether each has a video) is newer than
    # the lab ids, so without it no lab job is written
    labs, lab_videos = {}, None
    for key, lid in (data.get("labs") or {}).items():
        lid = str(lid).lower()
        if not UUID.match(lid):
            raise SyncError(f"{slug}: lab {key!r} has no valid id")
        labs[key] = lid
    if isinstance(data.get("lab_videos"), dict):
        lab_videos = {k: {f: bool((v or {}).get(f)) for f in ("video", "pipeline", "hi")}
                      for k, v in data["lab_videos"].items()}
    return {"slug": slug, "status": str(data.get("status") or ""), "lessons": lessons, "videos": videos,
            "labs": labs, "lab_videos": lab_videos}


# ---------------------------------------------------------------------------------------------
# The renderer checkout
# ---------------------------------------------------------------------------------------------


def dump(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


@dataclass
class Renderer:
    root: Path
    english: dict[str, Path] = field(default_factory=dict)  # lesson id -> its English job file
    samples: dict[str, Path] = field(default_factory=dict)  # the same, in "_" folders (never published)
    labs: dict[str, Path] = field(default_factory=dict)  # lab id -> its lab job file (LV-04)
    lab_samples: dict[str, Path] = field(default_factory=dict)  # the same, in "_" folders
    state: dict = field(default_factory=dict)  # state/published.json

    @classmethod
    def load(cls, root: Path) -> "Renderer":
        root = Path(root).resolve()
        if not (root / "src" / "cli.js").is_file() or not (root / "jobs").is_dir():
            raise SyncError(f"{root} is not a wm-course-renderer checkout")
        r = cls(root)
        for folder in sorted((root / "jobs").iterdir()):
            if not folder.is_dir() or folder.name.startswith("."):
                continue
            for f in sorted(folder.iterdir()):
                lm = LAB_JOB.match(f.name)
                if lm and f.is_file():
                    (r.lab_samples if folder.name.startswith("_") else r.labs).setdefault(lm[2].lower(), f)
                    continue
                m = JOB.match(f.name)
                if m and f.is_file():
                    # folders starting with "_" hold samples the daily run never publishes
                    (r.samples if folder.name.startswith("_") else r.english).setdefault(m[2].lower(), f)
        state = root / "state" / "published.json"
        if state.is_file():
            r.state = json.loads(state.read_text(encoding="utf-8"))
        return r

    def rel(self, p: Path) -> str:
        return p.relative_to(self.root).as_posix()

    def in_blob(self, lesson_id: str) -> bool:
        e = self.state.get(lesson_id)
        return isinstance(e, dict) and bool(e.get("blob")) and not e.get("skipped")

    def order(self) -> list[str]:
        f = self.root / "jobs" / "order.txt"
        if not f.is_file():
            return []
        return [l.split("#", 1)[0].strip() for l in f.read_text(encoding="utf-8").splitlines() if l.split("#", 1)[0].strip()]

    def add_to_order(self, slug: str) -> bool:
        if slug in self.order():
            return False
        f = self.root / "jobs" / "order.txt"
        text = f.read_text(encoding="utf-8") if f.is_file() else ""
        if text and not text.endswith("\n"):
            text += "\n"
        f.write_text(text + slug + "\n", encoding="utf-8")
        return True


# ---------------------------------------------------------------------------------------------
# One course
# ---------------------------------------------------------------------------------------------


@dataclass
class Result:
    slug: str
    written: list[str] = field(default_factory=list)  # repo-relative files created or changed
    removed: list[str] = field(default_factory=list)  # old names of renamed jobs
    english: int = 0  # English jobs this run created or changed
    hindi: int = 0
    labs: int = 0  # lab jobs this run created or changed (LV-04)
    unclaimed: list[str] = field(default_factory=list)  # keys of English jobs written whose lessons have no live claim
    notes: list[str] = field(default_factory=list)
    skipped: str = ""  # why the whole course was skipped
    counts: dict[str, int] = field(default_factory=dict)
    lab_counts: dict[str, int] = field(default_factory=dict)


def course_lessons(course: dict) -> list[str]:
    """The course's lesson keys in order (a lesson recorded in a published course has no key and no script)."""
    keys = []
    for s in course.get("sections") or []:
        for e in s.get("lessons") or []:
            keys.append(library.entry_key(e))
    return keys


def course_labs(course: dict) -> list[str]:
    """The course's lab keys in order (sections, then each section's labs)."""
    keys = []
    for s in course.get("sections") or []:
        for e in s.get("labs") or []:
            k = library.entry_key(e)
            if k:
                keys.append(k)
    return keys


def lab_job(key: str, video: dict, *, course: dict, lab_id: str, hold: bool | None) -> dict:
    """A lab's job: its script with the lab id and the course fields. Never a course title (owner, 22 Dec)."""
    meta = core.read_json(core.lab_dir(key) / "meta.json")
    body = {k: v for k, v in video.items() if k not in ("kind", "lab_id", "lab_title", "course_slug", "course_url",
                                                         "course_title", "youtube", "hold", "brand")}
    out = {"kind": "lab", "lab_id": lab_id, "course_slug": course["slug"], "course_url": core.course_url(course["slug"]),
           "lab_title": core.lab_video_title(meta.get("title", "")), "brand": core.BRAND, **body}
    out.setdefault("voice", core.VOICE)
    if hold is not None:
        out["hold"] = hold
    return out


def _script(key: str, name: str) -> dict | None:
    p = core.lesson_dir(key) / name
    return core.read_json(p) if p.is_file() else None


def english_job(key: str, video: dict, *, course: dict, lesson_id: str, hold: bool | None) -> dict:
    meta = library.lesson_meta(key)
    job = retarget(video, meta, slug=course["slug"], course_title=course["title"], lesson_id=lesson_id,
                   lesson_title=meta["title"])
    job.pop("hold", None)
    # No video names a course (owner, 22 Dec 2026, wm-lms P10-41): one lesson's video plays in every course that
    # lists it, and the lesson page shows the course. The renderer ignores the field too.
    job["course_title"] = ""
    out = {"lesson_id": lesson_id, **{k: v for k, v in job.items() if k != "lesson_id"}}
    if hold is not None:
        out["hold"] = hold
    return out


def lang_job(script: dict, *, lesson_id: str, hold: bool | None) -> dict:
    out = {"lesson_id": lesson_id, **{k: v for k, v in script.items() if k not in ("lesson_id", "hold")}}
    if hold is not None:
        out["hold"] = hold
    return out


def _hold_of(path: Path) -> bool | None:
    try:
        v = json.loads(path.read_text(encoding="utf-8")).get("hold")
    except (OSError, json.JSONDecodeError, AttributeError):
        return None
    return v if isinstance(v, bool) else None


def _hold_for(path: Path, hold: bool) -> bool | None:
    """An existing file keeps its hold as it is (none stays none: that is how a job is released); only a new file
    gets `--hold`."""
    if path.is_file():
        return _hold_of(path)
    return True if hold else None


def _lang_hold(path: Path, hold: bool) -> bool | None:
    """A second-language job's hold: always held while LANGS_PAUSED, otherwise as `_hold_for`."""
    return True if LANGS_PAUSED else _hold_for(path, hold)


def _write(r: Renderer, res: Result, path: Path, data: dict) -> bool:
    text = dump(data)
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    if r.rel(path) not in res.written:
        res.written.append(r.rel(path))
    return True


def sync_course(r: Renderer, slug: str, ids: dict | None, *, hold: bool = False) -> Result:
    res = Result(slug)
    course = library.load_course(slug)
    if ids is None:
        res.skipped = "not on the site yet"
        return res
    if ids["status"] not in WORK_STATUSES:
        res.skipped = f"{ids['status'].lower() or 'unknown status'}: the video pipeline doesn't work on it"
        return res
    folder = r.root / "jobs" / slug
    counts = {"lessons": 0, "has video": 0, "no script": 0, "not on site": 0, "queued elsewhere": 0}
    position = 0
    missing: list[str] = []
    for key in course_lessons(course):
        position += 1
        counts["lessons"] += 1
        if key is None:
            counts["no script"] += 1
            continue
        lid = ids["lessons"].get(key)
        if lid is None:
            counts["not on site"] += 1
            missing.append(key)
            continue
        video = _script(key, "video.json")
        if video is None:
            counts["no script"] += 1
            continue
        flags = ids["videos"].get(key, {})
        langs = [c for c in LANGS if _script(key, f"video.{c}.json") is not None]
        stem = f"{position:03d}-{lid}"
        if lid in r.samples and lid not in r.english:
            res.notes.append(f"`{key}`: a sample job in `{r.rel(r.samples[lid].parent)}` has this lesson id "
                             "(validate-jobs allows one job per id); remove the sample to queue the lesson")
            continue
        existing = r.english.get(lid)
        mine = existing is not None and existing.parent == folder

        if flags.get("video"):
            want_langs = [c for c in langs if c == "hi" and not flags.get("hi")]
            if not want_langs:
                counts["has video"] += 1
                continue
            if not flags.get("pipeline"):
                counts["has video"] += 1
                res.notes.append(f"`{key}`: a Hindi track needs the pipeline's own English video; this lesson's video "
                                 "came from elsewhere, so no Hindi job is written")
                continue
            if existing is None:
                if not r.in_blob(lid):
                    counts["has video"] += 1
                    res.notes.append(f"`{key}`: its English video isn't in the renderer's state, so no Hindi job is "
                                     "written (the English job would render it again)")
                    continue
                write_english = True  # the planner skips English (state has it) and makes the Hindi video
            else:
                write_english = False  # Hindi goes next to the English job that is already there
        else:
            want_langs = langs
            if existing is not None and not mine:
                counts["queued elsewhere"] += 1
                res.notes.append(f"`{key}`: queued by `{r.rel(existing.parent)}` (one job per lesson)")
                continue
            write_english = True

        # where the lesson's files go: next to its English job when another course's folder holds it
        if existing is not None and (not mine or not write_english):
            base = existing.parent / existing.name.removesuffix(".json")
        else:
            base = folder / stem
            if mine and existing.name != f"{stem}.json":  # the course was reordered: rename its files
                old = existing.parent / existing.name.removesuffix(".json")
                for suffix in [".json", *(f".{c}.json" for c in LANGS)]:
                    f = Path(f"{old}{suffix}")
                    if f.is_file():  # moved, so its hold stays; the write below updates it
                        f.rename(Path(f"{base}{suffix}"))
                        res.removed.append(r.rel(f))
                        res.written.append(r.rel(Path(f"{base}{suffix}")))
        en_path = Path(f"{base}.json")
        if write_english:
            data = english_job(key, video, course=course, lesson_id=lid, hold=_hold_for(en_path, hold))
            if _write(r, res, en_path, data):
                res.english += 1
                if not flags.get("video") and not flags.get("claimed"):
                    res.unclaimed.append(key)
            r.english[lid] = en_path
        for c in want_langs:
            p = Path(f"{base}.{c}.json")
            data = lang_job(_script(key, f"video.{c}.json"), lesson_id=lid, hold=_lang_hold(p, hold))
            if _write(r, res, p, data):
                res.hindi += 1
    sync_labs(r, res, course, ids, folder, hold=hold)
    res.counts = counts
    if missing:
        shown = ", ".join(f"`{k}`" for k in missing[:5]) + (f" and {len(missing) - 5} more" if len(missing) > 5 else "")
        res.notes.insert(0, f"{len(missing)} lesson(s) have no keyed lesson under this course on the site, so no job: "
                            f"{shown} (not imported yet, or an older course copy without a key)")
    if any(Path(r.root / f).parent == folder for f in res.written) and r.add_to_order(slug):
        res.written.append("jobs/order.txt")
    return res


def sync_labs(r: Renderer, res: Result, course: dict, ids: dict, folder: Path, *, hold: bool) -> None:
    """Lab walkthrough jobs (LV-04) for the course's labs that have a script and no video on the site."""
    slug = course["slug"]
    keys = course_labs(course)
    scripted = [k for k in keys if (core.lab_dir(k) / "video.json").is_file()]
    res.lab_counts = {"labs": len(keys), "scripted": len(scripted), "lab has video": 0}
    if not scripted:
        return
    if ids.get("lab_videos") is None:
        res.notes.append(f"{len(scripted)} lab script(s) not queued: the site's /ids doesn't say which labs have a "
                         "video yet (wm-lms LV-04 isn't deployed)")
        return
    for n, key in enumerate(keys, start=1):
        if key not in scripted:
            continue
        site_key = key if key.startswith(f"{slug}.lab-") else f"{slug}.lab-{core.short_lab_key(slug, key)}"
        lid = ids["labs"].get(site_key) or ids["labs"].get(key)
        if lid is None:
            res.notes.append(f"`{key}`: the lab isn't on the site under this course, so no job")
            continue
        if lid in r.lab_samples and lid not in r.labs:
            res.notes.append(f"`{key}`: a sample job in `{r.rel(r.lab_samples[lid].parent)}` has this lab id "
                             "(validate-jobs allows one job per id); remove the sample to queue the lab")
            continue
        flags = ids["lab_videos"].get(site_key) or ids["lab_videos"].get(key) or {}
        langs = [c for c in LANGS if _lab_script(key, f"video.{c}.json") is not None]
        existing = r.labs.get(lid)
        write_english = True
        if flags.get("video"):
            # like a lesson: only a missing Hindi track, next to the pipeline's own English video
            langs = [c for c in langs if c == "hi" and not flags.get("hi")]
            if not langs:
                res.lab_counts["lab has video"] += 1
                continue
            if not flags.get("pipeline"):
                res.lab_counts["lab has video"] += 1
                res.notes.append(f"`{key}`: a Hindi track needs the pipeline's own English video; this lab's video "
                                 "came from elsewhere, so no Hindi job is written")
                continue
            if existing is None and not r.in_blob(lid):
                res.lab_counts["lab has video"] += 1
                res.notes.append(f"`{key}`: its English video isn't in the renderer's state, so no Hindi job is "
                                 "written (the English job would render it again)")
                continue
            write_english = existing is None  # the planner skips English (state has it) and makes the Hindi one
        if existing is not None and existing.parent != folder:
            if write_english:
                res.notes.append(f"`{key}`: queued by `{r.rel(existing.parent)}` (one job per lab)")
                continue
            path = existing  # Hindi goes next to the English job that is already there
        else:
            path = folder / f"lab-{n:02d}-{lid}.json"
        if existing is not None and existing != path:  # the course's labs were reordered: rename the file
            for suffix in (".json", *(f".{c}.json" for c in LANGS)):
                old = Path(str(existing).removesuffix(".json") + suffix)
                if old.is_file():
                    old.rename(Path(str(path).removesuffix(".json") + suffix))
                    res.removed.append(r.rel(old))
                    res.written.append(r.rel(Path(str(path).removesuffix(".json") + suffix)))
        if write_english:
            data = lab_job(key, _lab_script(key, "video.json"), course=course, lab_id=lid,
                           hold=_hold_for(path, hold))
            if _write(r, res, path, data):
                res.labs += 1
        r.labs[lid] = path
        for c in langs:
            tr = _lab_script(key, f"video.{c}.json")
            if tr is not None:
                p = Path(str(path).removesuffix(".json") + f".{c}.json")
                out = {"lab_id": lid, **{k: v for k, v in tr.items() if k not in ("lab_id", "lesson_id", "hold")}}
                h = _lang_hold(p, hold)
                if h is not None:
                    out["hold"] = h
                _write(r, res, p, out)


def _lab_script(key: str, name: str) -> dict | None:
    p = core.lab_dir(key) / name
    return core.read_json(p) if p.is_file() else None


# ---------------------------------------------------------------------------------------------
# validate-jobs, summary
# ---------------------------------------------------------------------------------------------


def validate(r: Renderer, files: list[str]) -> list[str]:
    """`validate-jobs` on the whole tree (errors and duplicate lesson ids), then `--strict` on the files written.
    Returns the problem lines (file paths and field names only; the validator never prints lesson text)."""
    # The renderer's code gets nothing from this environment but PATH (no token, no GITHUB_ENV or GITHUB_OUTPUT).
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin")}
    runs = [["node", "src/cli.js", "validate-jobs"]]
    jobs = [f for f in files if f.endswith(".json")]
    if jobs:
        runs.append(["node", "src/cli.js", "validate-jobs", "--strict", *jobs])
    problems: list[str] = []
    for cmd in runs:
        try:
            p = subprocess.run(cmd, cwd=r.root, capture_output=True, text=True, timeout=600, env=env)
        except FileNotFoundError:
            return ["node is not installed: cannot run validate-jobs"]
        if p.returncode != 0:
            lines = [l for l in p.stdout.splitlines() if l.startswith("fail:") or l.strip().startswith(("error:", "warning:"))]
            problems += lines or [f"validate-jobs failed ({p.returncode})"]
    return problems


def summary(results: list[Result], problems: list[str], *, hold: bool, public: bool = False) -> str:
    """The run's Markdown summary. `public` is the renderer pull request's text: the renderer is public, so it leaves
    out what concerns the private repositories (the claims note)."""
    lines = ["## Sync to renderer", ""]
    lines += ["| Course | English jobs | Hindi jobs | Lessons | Has its videos | No script | Notes |", "|---|---:|---:|---:|---:|---:|---|"]
    for res in results:
        c = res.counts
        if res.skipped:
            lines.append(f"| `{res.slug}` | | | | | | skipped: {res.skipped} |")
            continue
        extra = [f"{v} {k}" for k, v in c.items() if k in ("not on site", "queued elsewhere") and v]
        if res.removed:
            extra.append(f"{len(res.removed)} files renamed (new order)")
        lines.append(f"| `{res.slug}` | {res.english} | {res.hindi} | {c.get('lessons', 0)} | {c.get('has video', 0)} | "
                     f"{c.get('no script', 0)} | {', '.join(extra)} |")
    lab_rows = [res for res in results if not res.skipped and (res.labs or res.lab_counts.get("scripted"))]
    if lab_rows:
        lines += ["", "| Course | Lab jobs | Labs | With a script | Has its video |", "|---|---:|---:|---:|---:|"]
        lines += [f"| `{res.slug}` | {res.labs} | {res.lab_counts.get('labs', 0)} | {res.lab_counts.get('scripted', 0)} | "
                  f"{res.lab_counts.get('lab has video', 0)} |" for res in lab_rows]
    notes = [f"- `{res.slug}`: {n}" for res in results for n in res.notes]
    if notes:
        lines += ["", "**Notes:**", "", *notes]
    unclaimed = [res for res in results if res.unclaimed]
    if unclaimed and not public:
        lines += ["", "**Claims:** the site takes an upload only for a lesson with a live claim (7 days) until P10-20. "
                  "After merging, run wm-lms Actions → *Run a course setup script* → `claim_video_lessons` with "
                  + ", ".join(f"`{res.slug}`" for res in unclaimed) + f" ({sum(len(res.unclaimed) for res in unclaimed)} lessons)."]
    if hold:
        lines += ["", "New job files carry `\"hold\": true`: the daily run skips them until the hold is taken out."]
    if problems:
        lines += ["", "**validate-jobs found problems** (nothing is proposed):", "", *[f"    {p}" for p in problems[:60]]]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------------------------
# Publishing: copy the files a sync wrote into a fresh renderer checkout (the workflow's publish job)
# ---------------------------------------------------------------------------------------------

JOB_PATH = re.compile(r"^jobs/[a-z0-9][a-z0-9-]{0,99}/(lab-)?\d{1,4}-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}(\.[a-z]{2})?\.json$")


def safe_path(rel: str) -> bool:
    """Only job files and jobs/order.txt may be published, never anything else in the renderer."""
    return rel == "jobs/order.txt" or bool(JOB_PATH.match(rel))


def _inside(root: Path, rel: str) -> Path:
    """root/rel, refusing a path that is a symlink or goes through one (a renderer branch could plant one)."""
    p = root
    for part in Path(rel).parts:
        p = p / part
        if p.is_symlink():
            raise SyncError(f"{rel}: a symlink in the way")
    return p


def export_files(manifest: dict, renderer: Path, out: Path) -> None:
    """Copies the written files out of the checkout the renderer's code ran in (the sync job's hand-over)."""
    for rel in manifest.get("written") or []:
        if not safe_path(rel):
            raise SyncError("refusing to export a path that isn't a job file")
        src = _inside(renderer, rel)
        if not src.is_file():
            raise SyncError(f"{rel}: missing")
        dest = out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")


def apply_manifest(manifest: dict, src: Path, dest: Path) -> list[str]:
    """Copies the manifest's written files from `src` (the sync's output) into the renderer checkout `dest` and
    deletes its removed ones. Returns the paths to stage. Refuses any path that isn't a job file or order.txt."""
    written, removed = list(manifest.get("written") or []), list(manifest.get("removed") or [])
    bad = [p for p in written + removed if not isinstance(p, str) or not safe_path(p)]
    if bad:
        raise SyncError(f"refusing to publish {len(bad)} path(s) that aren't job files")
    for rel in removed:
        target = _inside(dest, rel)
        if rel not in written and target.is_file():
            target.unlink()
    for rel in written:
        f = _inside(src, rel)
        if not f.is_file():
            raise SyncError(f"{rel}: missing from the sync's output")
        text = f.read_text(encoding="utf-8")
        if rel.endswith(".json"):
            json.loads(text)  # a job file must be JSON
        target = _inside(dest, rel)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    return sorted(set(written + removed))


def pack_library(slugs: list[str], out: Path) -> int:
    """A tar.gz of only what the sync reads (the workflow's hand-over to the job that runs renderer code): the
    tools, the course files, and for the chosen courses' lessons their meta.json and video scripts. The rest of
    the library (reading text, quizzes, labs, reports) stays out. Returns the number of files."""
    import tarfile

    files: set[Path] = set()
    for p in (core.ROOT / "tools").rglob("*"):
        if p.is_file() and "__pycache__" not in p.parts and (p.suffix == ".py" or p.name == "requirements.txt"):
            files.add(p)
    files.update(core.COURSES.glob("*.yaml"))
    for slug in slugs:
        for key in course_lessons(library.load_course(slug)):
            if key is None:
                continue
            for name in ("meta.json", "video.json", *(f"video.{c}.json" for c in LANGS)):
                p = core.lesson_dir(key) / name
                if p.is_file():
                    files.add(p)
        for key in course_labs(library.load_course(slug)):  # LV-04: lab meta and scripts, never the guides
            for name in ("meta.json", "video.json", *(f"video.{c}.json" for c in LANGS)):
                p = core.lab_dir(key) / name
                if p.is_file():
                    files.add(p)
    with tarfile.open(out, "w:gz") as tar:
        for p in sorted(files):
            tar.add(p, arcname=p.relative_to(core.ROOT).as_posix(), recursive=False)
    return len(files)


# ---------------------------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------------------------


def _slugs(args) -> list[str] | None:
    from tools.lms_import import api_courses

    loadable = api_courses()
    if args.all:
        return loadable
    bad = [s for s in args.courses if s not in loadable or not core.SLUG.match(s)]
    if bad:
        print(f"not a course this library loads into the site: {', '.join(bad)}")
        return None
    return args.courses


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.renderer_sync", description=__doc__.split("\n\n")[0])
    which = ap.add_mutually_exclusive_group()
    which.add_argument("--courses", nargs="+", metavar="SLUG")
    which.add_argument("--all", action="store_true", help="every course the site loads from this library")
    ap.add_argument("--fetch-ids", metavar="OUT", help="only read the /ids answers into this file (needs the token)")
    ap.add_argument("--pack", metavar="OUT", help="with --fetch-ids: also pack what the sync reads into OUT (tar.gz)")
    ap.add_argument("--renderer", help="a wm-course-renderer checkout to write the job files into")
    ap.add_argument("--hold", action="store_true", help='new job files get "hold": true (existing files keep theirs)')
    ap.add_argument("--ids-file", help="read the /ids answers from this file (from --fetch-ids) instead of the site")
    ap.add_argument("--summary-file", help="write the run's Markdown summary here")
    ap.add_argument("--pr-body", help="write the renderer pull request's text here (public: no private details)")
    ap.add_argument("--manifest", help="write the files written and removed here (JSON), for --apply")
    ap.add_argument("--export", metavar="DIR", help="with --manifest: copy the written files out to DIR")
    ap.add_argument("--apply", nargs=2, metavar=("MANIFEST", "SRC"),
                    help="copy a sync's files from SRC into --renderer (refuses anything but job files)")
    args = ap.parse_args(argv)

    if args.apply:
        if not args.renderer:
            ap.error("--apply needs --renderer")
        try:
            paths = apply_manifest(json.loads(Path(args.apply[0]).read_text(encoding="utf-8")), Path(args.apply[1]),
                                   Path(args.renderer))
        except (SyncError, OSError, json.JSONDecodeError, UnicodeDecodeError) as e:
            print(f"publish refused: {e}")
            return 1
        print("\n".join(paths))
        return 0
    if not (args.all or args.courses):
        ap.error("say which courses: --courses SLUG ... or --all")
    slugs = _slugs(args)
    if slugs is None:
        return 2

    token = os.environ.get("LMS_CONTENT_TOKEN", "").strip()
    if args.fetch_ids:
        if not token:
            text = ("## Sync to renderer skipped\n\n`LMS_CONTENT_TOKEN` isn't set, so the lesson ids can't be read "
                    "from the site; nothing was written.\n")
            print(text)
            _out(text, args.summary_file, changed=False)
            return 0
        try:
            answers = {slug: fetch_ids(slug, token) for slug in slugs}
        except SyncError as e:
            print(f"sync failed: {e}")
            _out(f"## Sync to renderer failed\n\n{e}\n", args.summary_file, changed=False)
            return 1
        Path(args.fetch_ids).write_text(json.dumps(answers), encoding="utf-8")
        print(f"ids of {len(answers)} course(s) read")
        if args.pack:
            print(f"{pack_library(slugs, Path(args.pack))} library files packed")
        return 0

    if not args.renderer:
        ap.error("--renderer is needed")
    saved = None
    if args.ids_file:
        path = Path(args.ids_file)
        if not path.is_file():  # --fetch-ids skipped it (no token)
            print("no ids file: nothing to sync")
            _out("", None, changed=False)
            return 0
        saved = json.loads(path.read_text(encoding="utf-8"))
    elif not token:
        text = ("## Sync to renderer skipped\n\n`LMS_CONTENT_TOKEN` isn't set, so the lesson ids can't be read from "
                "the site; nothing was written.\n")
        print(text)
        _out(text, args.summary_file, changed=False)
        return 0

    try:
        r = Renderer.load(Path(args.renderer))
        results = []
        for slug in slugs:
            raw = saved.get(slug) if saved is not None else fetch_ids(slug, token)
            ids = check_ids(slug, raw) if raw is not None else None
            results.append(sync_course(r, slug, ids, hold=args.hold))
    except (SyncError, OutlineError) as e:
        print(f"sync failed: {e}")
        _out(f"## Sync to renderer failed\n\n{e}\n", args.summary_file, changed=False)
        return 1
    written = [f for res in results for f in res.written]
    removed = [f for res in results for f in res.removed]
    problems = validate(r, written) if written or removed else []
    text = summary(results, problems, hold=args.hold)
    print(text)
    changed = bool(written or removed) and not problems
    if args.pr_body:
        Path(args.pr_body).write_text(summary(results, [], hold=args.hold, public=True), encoding="utf-8")
    if args.manifest:
        manifest = {"written": written, "removed": removed}
        Path(args.manifest).write_text(json.dumps(manifest, indent=1), encoding="utf-8")
        if args.export and changed:
            try:
                export_files(manifest, r.root, Path(args.export))
            except (SyncError, OSError) as e:
                print(f"export refused: {e}")
                _out("", None, changed=False)
                return 1
    _out(text, args.summary_file, changed=changed)
    return 1 if problems else 0


def _out(text: str, summary_file: str | None, *, changed: bool) -> None:
    if summary_file and text:
        Path(summary_file).write_text(text, encoding="utf-8")
    if text and os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"changed={'true' if changed else 'false'}\n")


if __name__ == "__main__":
    sys.exit(main())
