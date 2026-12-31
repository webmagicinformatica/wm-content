#!/usr/bin/env python3
"""Checks the whole library and prints a summary. CI runs it on every pull request and push to main.

    python3 tools/validate.py [--renderer PATH] [--fix]

Errors (exit code 1):
- a course file that does not load, or whose slug is not its file name; an unknown `importer`;
- a lesson or lab key a course names that has no folder (lessons/<key>/meta.json, labs/<key>/meta.json);
- keys that are not unique: a lesson twice in one course, a lab in two places, a key that is both a lesson and a lab,
  a meta.json whose `key` is not its folder name;
- a lesson with a video script but no lesson.md (unless its meta.json says why under `missing`), a Hindi script
  without the English one; a lesson that isn't written yet (neither file) is only counted, so a course can be
  planned (and shown as Coming soon) before its lessons are written;
- a written lesson whose title in a course (its meta.json title, or the course entry's `title`) isn't the
  `lesson_title` of its video.json, or a course entry that retitles a written lesson;
- a course slug that is a lesson module id (`core-git`, `gh-actions`), since its own lesson keys would collide;
- a quiz file that is missing or not 10 questions of 4 different options;
- a generated course that the generator's outline checks reject, or whose bundle the LMS importer would refuse;
- `used_by` in a lesson's meta.json that does not match the course files (`--fix` rewrites it: it is derived);
- a video.json or video.hi.json that fails the renderer's `node src/cli.js validate-jobs --strict`. This needs node
  and a wm-course-renderer checkout (--renderer PATH, RENDERER_DIR, .renderer/ or ../wm-course-renderer). Without
  one the check is skipped with a note, unless --renderer was given.

Warnings (printed, exit code 0): lessons and labs no course uses, unexpected files, lms-ids entries for courses that
no longer list the lesson, a course entry that sets `minutes` on a shared lesson (P10-12: one LMS lesson has one
length, its meta.json's; the override is ignored).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from tools.curriculum import core, library  # noqa: E402
from tools.curriculum.core import OutlineError, placeholder_id, read_json, validate_outline  # noqa: E402

LESSON_FILES = {"lesson.md", "video.json", "video.hi.json", "quiz.json", "meta.json"}
LAB_FILES = {"guide.md", "guide.html", "meta.json", "cards.json", "video.json", "video.hi.json"}
RESULT = re.compile(r"^(ok|fail): (\S+?\.json)")


def quiz_errors(q) -> list[str]:
    """The structure the LMS needs (the generator's own style checks are stricter; see `check <slug>`)."""
    if not isinstance(q, dict) or not isinstance(q.get("questions"), list):
        return ["not a quiz file (no questions list)"]
    errs = []
    qs = q["questions"]
    if len(qs) != 10:
        errs.append(f"{len(qs)} questions, expected 10")
    for i, x in enumerate(qs, start=1):
        opts = x.get("options") or []
        if len(opts) != 4 or len({str(o).strip() for o in opts}) != 4:
            errs.append(f"question {i}: needs 4 different options")
        ci = x.get("correct_index")
        if isinstance(ci, bool) or not isinstance(ci, int) or not 0 <= ci < 4:
            errs.append(f"question {i}: correct_index must be 0 to 3")
        if not str(x.get("question", "")).strip() or not str(x.get("explanation", "")).strip():
            errs.append(f"question {i}: question and explanation are required")
    return errs


class Validator:
    def __init__(self, renderer_required: bool):
        self.lab_keys: list[str] = []
        self.not_written: list[str] = []
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.notes: list[str] = []
        self.renderer_required = renderer_required
        self.rows: list[tuple] = []

    def err(self, msg: str) -> None:
        self.errors.append(msg)

    def load_json(self, path: Path, where: str):
        """read_json, or None with an error when the file isn't valid JSON."""
        try:
            return read_json(path)
        except (ValueError, OSError) as e:
            self.err(f"{where}: not valid JSON ({str(e)[:120]})")
            return None

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    # -- lessons and labs ---------------------------------------------------------------------
    def lessons(self) -> dict[str, dict]:
        metas = {}
        for d in sorted(p for p in core.LESSONS.iterdir() if p.is_dir()) if core.LESSONS.is_dir() else []:
            key = d.name
            where = f"lessons/{key}"
            if not core.KEY.match(key) or ".." in key:
                self.err(f"{where}: a key is lowercase letters, digits, dots and hyphens")
            mp = d / "meta.json"
            if not mp.exists():
                self.err(f"{where}: meta.json is missing")
                continue
            meta = self.load_json(mp, f"{where}/meta.json")
            if not isinstance(meta, dict):
                if meta is not None:
                    self.err(f"{where}/meta.json: must be a JSON object")
                continue
            metas[key] = meta
            if meta.get("key") != key:
                self.err(f"{where}/meta.json: key is {meta.get('key')!r}, not the folder name")
            if not str(meta.get("title", "")).strip():
                self.err(f"{where}/meta.json: title is missing")
            missing = meta.get("missing") or {}
            has_text, has_video = (d / "lesson.md").exists(), (d / "video.json").exists()
            if not has_text and not has_video and "lesson.md" not in missing:
                self.not_written.append(key)  # planned, not written yet: fine for a Coming-soon course
            elif not has_text and "lesson.md" not in missing:
                self.err(f"{where}: video.json without lesson.md (write the reading text, or say why in meta.json `missing`)")
            if (d / "video.hi.json").exists() and not (d / "video.json").exists():
                self.err(f"{where}: video.hi.json without video.json")
            for f in ("video.json", "video.hi.json", "quiz.json"):
                if (d / f).exists():
                    data = self.load_json(d / f, f"{where}/{f}")
                    if not isinstance(data, dict):
                        if data is not None:
                            self.err(f"{where}/{f}: must be a JSON object")
                        continue
                    if f.startswith("video") and "lesson_id" in data:
                        self.err(f"{where}/{f}: the library keeps no lesson_id (it is deployment data: state/lms-ids.json)")
                    if f == "quiz.json":
                        for e in quiz_errors(data):
                            self.err(f"{where}/quiz.json: {e}")
            extra = sorted({p.name for p in d.iterdir()} - LESSON_FILES)
            if extra:
                self.warn(f"{where}: unexpected files: {', '.join(extra)}")
        return metas

    def labs(self) -> dict[str, dict]:
        metas = {}
        for d in sorted(p for p in core.LABS.iterdir() if p.is_dir()) if core.LABS.is_dir() else []:
            key = d.name
            where = f"labs/{key}"
            if not core.KEY.match(key) or ".." in key:
                self.err(f"{where}: a key is lowercase letters, digits, dots and hyphens")
            if not (d / "meta.json").exists():
                self.err(f"{where}: meta.json is missing")
                continue
            meta = self.load_json(d / "meta.json", f"{where}/meta.json")
            if not isinstance(meta, dict):
                if meta is not None:
                    self.err(f"{where}/meta.json: must be a JSON object")
                continue
            metas[key] = meta
            if meta.get("key") != key:
                self.err(f"{where}/meta.json: key is {meta.get('key')!r}, not the folder name")
            if not str(meta.get("title", "")).strip():
                self.err(f"{where}/meta.json: title is missing")
            if meta.get("guide", "guide.md") not in ("guide.md", "guide.html"):
                self.err(f"{where}/meta.json: guide must be guide.md or guide.html")
            if (d / "cards.json").exists():
                self.load_json(d / "cards.json", f"{where}/cards.json")
            # the lab's walkthrough script (wm-lms LV-04): the sync adds lab_id and the course fields
            if (d / "video.hi.json").exists() and not (d / "video.json").exists():
                self.err(f"{where}: video.hi.json without video.json")
            if (d / "video.json").exists():
                v = self.load_json(d / "video.json", f"{where}/video.json")
                if isinstance(v, dict):
                    if v.get("kind") != "lab":
                        self.err(f"{where}/video.json: kind must be \"lab\"")
                    for k in ("lab_id", "lesson_id", "course_slug", "course_url", "youtube"):
                        if k in v:
                            self.err(f"{where}/video.json: no {k} here (the sync fills in deployment fields; labs have no YouTube block)")
                    if str(v.get("course_title") or "").strip():
                        self.err(f"{where}/video.json: no course_title (no video names a course, owner 22 Dec)")
                    want = core.lab_video_title(meta.get("title", ""))
                    if str(v.get("lab_title") or "").strip() != want:
                        self.err(f"{where}/video.json: lab_title must be {want!r} (meta.json's title without \"Lab: \")")
            extra = sorted({p.name for p in d.iterdir()} - LAB_FILES)
            if extra:
                self.warn(f"{where}: unexpected files: {', '.join(extra)}")
        return metas

    # -- courses ------------------------------------------------------------------------------
    def courses(self, lessons: dict, labs: dict) -> dict:
        lab_owner: dict[str, str] = {}
        stats = {"courses": 0, "quizzes": 0}
        prefixes = library.module_prefixes()
        for p in sorted(core.COURSES.glob("*.yaml")):
            slug = p.stem
            where = f"courses/{p.name}"
            try:
                course = library.read_yaml(p)
            except Exception as e:  # noqa: BLE001 (any YAML error)
                self.err(f"{where}: does not load ({e.__class__.__name__}: {str(e)[:200]})")
                continue
            if not isinstance(course, dict) or course.get("slug") != slug:
                self.err(f"{where}: slug must be {slug!r}")
                continue
            if not core.SLUG.match(slug):
                self.err(f"{where}: a slug is lowercase letters, digits and hyphens")
            if slug in prefixes:
                self.err(f"{where}: the slug {slug!r} is a lesson module id; its own lesson keys ({slug}.NN) would collide with the module's")
            importer = course.get("importer")
            if importer not in library.IMPORTERS:
                self.err(f"{where}: importer must be one of {', '.join(library.IMPORTERS)}")
            stats["courses"] += 1
            sections = course.get("sections")
            if not isinstance(sections, list) or not sections:
                self.err(f"{where}: sections must be a non-empty list")
                continue
            seen_lessons: set[str] = set()
            n_lessons = n_labs = n_quizzes = 0
            shape_ok = True
            for si, s in enumerate(sections, start=1):
                sw = f"{where} section {si}"
                if not isinstance(s, dict) or not str(s.get("title", "")).strip():
                    self.err(f"{sw}: title is missing")
                    continue
                bad = [k for k in ("lessons", "labs") if not isinstance(s.get(k) or [], list)]
                if bad or not isinstance(s.get("quiz") or {}, dict):
                    self.err(f"{sw}: lessons and labs must be lists and quiz a mapping")
                    shape_ok = False
                    continue
                for e in s.get("lessons") or []:
                    try:
                        key = library.entry_key(e)
                    except OutlineError as x:
                        self.err(f"{sw}: {x}")
                        continue
                    n_lessons += 1
                    if key is None:
                        if not (isinstance(e, dict) and e.get("kind") == "recorded" and e.get("reuse_from")):
                            self.err(f"{sw}: a lesson entry without a key must be a recorded lesson with reuse_from")
                        continue
                    if key not in lessons:
                        self.err(f"{sw}: lesson {key!r} has no folder lessons/{key}/")
                    else:
                        self.lesson_title(sw, key, e, lessons[key])
                        if isinstance(e, dict) and "minutes" in e and library.is_shared(lessons[key]):
                            self.warn(f"{sw}: lesson {key!r} is shared (one LMS lesson for every course), so its length is "
                                      f"its meta.json's ({lessons[key].get('minutes')} min); this course's minutes: "
                                      f"{e['minutes']} are ignored (remove them)")
                    if key in seen_lessons:
                        self.err(f"{sw}: lesson {key!r} is listed twice in the course")
                    seen_lessons.add(key)
                n_sec = len(s.get("lessons") or [])
                for e in s.get("labs") or []:
                    key = e.get("key") if isinstance(e, dict) else None
                    if not isinstance(key, (str, type(None))):
                        key = None
                    if not key:
                        self.err(f"{sw}: a lab entry needs a key")
                        continue
                    n_labs += 1
                    if key not in labs:
                        self.err(f"{sw}: lab {key!r} has no folder labs/{key}/")
                    elif labs[key].get("course") not in (None, slug):
                        self.err(f"{sw}: lab {key!r} belongs to {labs[key]['course']} (labs/{key}/meta.json)")
                    if key in lab_owner:
                        self.err(f"{sw}: lab {key!r} is also listed in {lab_owner[key]}")
                    lab_owner[key] = f"{slug} section {si}"
                    a = e.get("after_lesson")
                    if a is not None and (isinstance(a, bool) or not isinstance(a, int) or not 1 <= a <= n_sec):
                        self.err(f"{sw}: lab {key!r}: after_lesson must be 1 to {n_sec}")
                quiz = s.get("quiz") or {}
                if quiz.get("file"):
                    try:
                        qp = core.quiz_path(slug, si, s)
                    except (OutlineError, TypeError) as x:
                        self.err(f"{sw}: {x}")
                        shape_ok = False
                        continue
                    if qp.exists():
                        n_quizzes += 1
                        data = self.load_json(qp, f"courses/{slug}/{quiz['file']}")
                        for x in quiz_errors(data) if data is not None else []:
                            self.err(f"courses/{slug}/{quiz['file']}: {x}")
                    elif importer != "outline-bundle":
                        self.err(f"{sw}: quiz file {quiz['file']} is missing")
            stats["quizzes"] += n_quizzes
            if not shape_ok or any(e.startswith(where) and "has no folder" in e for e in self.errors):
                pass  # the outline and bundle checks would only repeat these errors
            elif importer == "outline-bundle":
                self.generated_course(slug)
            elif importer == "azure-foundation":
                self.azure_course(slug)
            self.rows.append((slug, importer, len(sections), n_lessons, n_labs, n_quizzes))
        for key, meta in labs.items():
            if key not in lab_owner:
                self.warn(f"labs/{key}: no course lists it")
        return stats

    def lesson_title(self, where: str, key: str, entry, meta: dict) -> None:
        """A written lesson keeps its title everywhere: the title the course shows is the one its video says."""
        override = entry.get("title") if isinstance(entry, dict) else None
        d = core.lesson_dir(key)
        written = (d / "lesson.md").exists() or (d / "video.json").exists()
        if override is not None and written and override != meta.get("title"):
            self.err(f"{where}: lesson {key!r} is written as {meta.get('title')!r}; a course entry can't retitle it")
            return
        title = override if override is not None else meta.get("title")
        if (d / "video.json").exists():
            try:
                video_title = read_json(d / "video.json").get("lesson_title")
            except (ValueError, AttributeError):
                return  # reported with the lesson
            if video_title != title:
                self.err(f"{where}: lesson {key!r} is titled {title!r} but its video.json says {video_title!r}")

    def generated_course(self, slug: str) -> None:
        from tools.curriculum.bundle import build_bundle, check_bundle  # noqa: PLC0415

        try:
            outline = library.outline_from_library(slug)
        except (OutlineError, KeyError) as e:
            self.err(f"courses/{slug}.yaml: cannot be read as a course outline ({e})")
            return
        for e in validate_outline(outline):
            self.err(f"courses/{slug}.yaml: {e}")
        try:
            for e in check_bundle(build_bundle(slug), slug):
                self.err(f"courses/{slug}.yaml: the importer would refuse its bundle: {e}")
        except (OutlineError, KeyError, SystemExit) as e:
            self.err(f"courses/{slug}.yaml: build-bundle failed ({e})")

    def azure_course(self, slug: str) -> None:
        from tools.curriculum.bundle import build_azure  # noqa: PLC0415

        try:
            files = build_azure(slug)
        except (OutlineError, KeyError, OSError) as e:
            self.err(f"courses/{slug}.yaml: build-azure failed ({e})")
            return
        for section, items in files["labs.json"].items():
            for lab in items:
                if not lab["html"].strip() or not 5 <= lab["minutes"] <= 180:
                    self.err(f"courses/{slug}.yaml: lab {lab['key']!r} needs a guide and 5 to 180 minutes")

    # -- derived and deployment data ----------------------------------------------------------
    def used_by(self, fix: bool) -> None:
        stale = library.refresh_used_by(write=fix)
        if stale and fix:
            self.notes.append(f"rewrote used_by in {len(stale)} lesson meta.json file(s)")
        elif stale:
            self.err(f"used_by is out of date in {len(stale)} lesson(s) (e.g. {', '.join(stale[:3])}); it is derived "
                     "from the course files: run python3 tools/validate.py --fix")

    def lms_ids(self, lessons: dict) -> None:
        p = core.STATE / "lms-ids.json"
        if not p.exists():
            return
        data = read_json(p).get("lessons", {})
        for key, per_course in data.items():
            if key not in lessons:
                self.err(f"state/lms-ids.json: {key!r} is not a lesson")
                continue
            for slug in per_course:
                if slug not in (lessons[key].get("used_by") or []):
                    self.warn(f"state/lms-ids.json: {key} has an LMS id in {slug}, which no longer lists it")

    # -- renderer -----------------------------------------------------------------------------
    def videos(self, lessons: dict) -> str:
        try:
            renderer = core.renderer_dir()
        except OutlineError as e:
            msg = f"video scripts not checked: {e}"
            (self.err if self.renderer_required else self.notes.append)(msg)
            return "not checked"
        if shutil.which("node") is None:
            msg = "video scripts not checked: node is not installed"
            (self.err if self.renderer_required else self.notes.append)(msg)
            return "not checked"
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "_check"  # a "_" folder: the renderer skips its folder-name rule
            folder.mkdir()
            names: dict[str, str] = {}
            files = []
            for i, key in enumerate(sorted(k for k in lessons if (core.lesson_dir(k) / "video.json").exists()), start=1):
                lid = placeholder_id(key)
                base = f"{i:04d}-{lid}"
                for src, name in (("video.json", f"{base}.json"), ("video.hi.json", f"{base}.hi.json")):
                    sp = core.lesson_dir(key) / src
                    if sp.exists():
                        (folder / name).write_text(json.dumps({"lesson_id": lid, **read_json(sp)}, ensure_ascii=False), encoding="utf-8")
                        names[name] = f"lessons/{key}/{src}"
                        files.append(str(folder / name))
            # lab walkthroughs (wm-lms LV-04): labs/<key>/video.json, checked as lab jobs (kind "lab", lab-<nn>-<id>)
            for i, key in enumerate(sorted(k for k in self.lab_keys if (core.lab_dir(k) / "video.json").exists()), start=1):
                lid = placeholder_id(key)
                base = f"lab-{i:02d}-{lid}"
                for src, name in (("video.json", f"{base}.json"), ("video.hi.json", f"{base}.hi.json")):
                    sp = core.lab_dir(key) / src
                    if sp.exists():
                        data = read_json(sp)
                        if not isinstance(data, dict):
                            self.err(f"labs/{key}/{src}: must be a JSON object")
                            continue
                        body = {"kind": "lab", "lab_id": lid, "course_slug": "check", "course_url": core.course_url("check"),
                                "brand": core.BRAND, **data} if src == "video.json" else {"lab_id": lid, **data}
                        (folder / name).write_text(json.dumps(body, ensure_ascii=False), encoding="utf-8")
                        names[name] = f"labs/{key}/{src}"
                        files.append(str(folder / name))
            if not files:
                return "no video scripts"
            env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}  # another repository's code
            res = subprocess.run(["node", "src/cli.js", "validate-jobs", "--strict", *files], cwd=renderer, capture_output=True, text=True, timeout=600, env=env)
        current = None
        failed = 0
        for line in res.stdout.splitlines():
            m = RESULT.match(line)
            if m:
                current = names.get(Path(m.group(2)).name, m.group(2))
                if m.group(1) == "fail":
                    failed += 1
                    self.err(f"{current}: fails the renderer's validate-jobs --strict")
            elif line.strip().startswith(("error:", "warning:")) and current:
                self.err(f"{current}: {line.strip()}")
        if res.returncode != 0 and not failed:
            self.err(f"validate-jobs failed: {(res.stderr or res.stdout).strip()[:300]}")
        return f"{len(files)} checked with validate-jobs --strict, {failed} failed"

    # -- all ----------------------------------------------------------------------------------
    def run(self, fix: bool) -> int:
        lessons = self.lessons()
        labs = self.labs()
        self.lab_keys = sorted(labs)
        for k in sorted(set(lessons) & set(labs)):
            self.err(f"{k!r} is both a lesson and a lab key")
        lower = {}
        for k in [*lessons, *labs]:
            if k.lower() in lower and lower[k.lower()] != k:
                self.err(f"keys {k!r} and {lower[k.lower()]!r} differ only in case")
            lower[k.lower()] = k
        stats = self.courses(lessons, labs)
        self.used_by(fix)
        lessons = {k: read_json(core.lesson_dir(k) / "meta.json") for k in lessons}  # after a --fix
        self.lms_ids(lessons)
        for key, meta in lessons.items():
            if not meta.get("used_by"):
                self.warn(f"lessons/{key}: no course uses it")
        videos = self.videos(lessons)

        n = len(lessons)
        multi = sum(1 for m in lessons.values() if len(m.get("used_by") or []) > 1)
        shared = sum(1 for m in lessons.values() if m.get("shared"))
        with_text = sum(1 for k in lessons if (core.lesson_dir(k) / "lesson.md").exists())
        with_video = sum(1 for k in lessons if (core.lesson_dir(k) / "video.json").exists())
        with_hi = sum(1 for k in lessons if (core.lesson_dir(k) / "video.hi.json").exists())
        with_guide = sum(1 for k, m in labs.items() if (core.lab_dir(k) / m.get("guide", "guide.md")).exists())
        print("Library")
        print(f"  lessons:  {n} ({multi} shared by two or more courses; {shared} are library or domain lessons meant for sharing)")
        print(f"            {with_text} with reading text (lesson.md), {with_video} with a video script, {with_hi} with a Hindi script, "
              f"{len(self.not_written)} not written yet")
        print(f"  labs:     {len(labs)} ({with_guide} with a guide)")
        print(f"  courses:  {stats['courses']}, with {stats['quizzes']} section quizzes")
        print(f"  video scripts: {videos}")
        if self.rows:
            w = max(len(r[0]) for r in self.rows)
            print(f"\n  {'course':<{w}}  importer          sections  lessons  labs  quizzes")
            for slug, imp, s, l, lb, q in self.rows:
                print(f"  {slug:<{w}}  {str(imp):<16}  {s:>8}  {l:>7}  {lb:>4}  {q:>7}")
        for x in self.notes:
            print(f"note: {x}")
        for x in self.warnings:
            print(f"warning: {x}")
        for x in self.errors:
            print(f"error: {x}")
        print(f"\n{len(self.errors)} error(s), {len(self.warnings)} warning(s)")
        return 1 if self.errors else 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--renderer", default="", help="a wm-course-renderer checkout (then the video check is required)")
    p.add_argument("--fix", action="store_true", help="rewrite derived data (used_by) instead of reporting it")
    a = p.parse_args(argv)
    if a.renderer:
        core.RENDERER = Path(a.renderer).expanduser()
    return Validator(renderer_required=bool(a.renderer)).run(a.fix)


if __name__ == "__main__":
    sys.exit(main())
