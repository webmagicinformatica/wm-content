#!/usr/bin/env python3
"""One-shot migration: rebuild the content library from wm-lms and wm-course-renderer checkouts (P10-10).

    python3 tools/migrate_from_wm_lms.py --lms ../wm-lms --renderer ../wm-course-renderer --out DIR
    python3 tools/migrate_from_wm_lms.py --lms ../wm-lms --renderer ../wm-course-renderer --force   # this repo

It is deterministic and idempotent: it deletes and rewrites the folders it owns (lessons/, labs/, courses/,
state/ and generator/inputs/) from the sources, so running it twice on the same sources gives the same files.
Run it again if content changes in wm-lms before the cut-over (P10-11); after that, the library is the master copy
and this script is no longer used. It never writes to the source checkouts.

Because it replaces those folders, it refuses to write into this repository itself without --force, and refuses
(even then) a library holding a course wm-lms doesn't have, which would be lost; --force overrides that too only
when given twice (--force --force).

What it reads:
- wm-lms `curriculum/`: the 7 generated courses (`<slug>/outline.json`, quizzes/, labs/, reports, ids.json),
  the shared lessons (`lessons/<key>/{notes.md,job.json,meta.json}`) and the generator inputs (`_inputs/`).
- wm-lms `backend/app/scripts/data/azure_foundation/`: Azure Foundation's page, labs, quizzes and icons, and
  `curriculum/_inputs/courses/azure-foundation.json` for its sections and lesson order.
- wm-course-renderer `jobs/azure-foundation/`: the Azure lessons' video scripts (English and Hindi). The other
  `jobs/<slug>/` folders are copies of the generated lessons' scripts with LMS lesson ids: they are checked against
  the library and give the key -> lesson id map (state/lms-ids.json).

Before it finishes it rebuilds every generated course from the new layout and checks it equals the old outline.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from tools.curriculum import core, library  # noqa: E402
from tools.curriculum.core import iter_lessons, read_json, validate_outline, write_json  # noqa: E402

OWNED = ("lessons", "labs", "courses", "state", "generator/inputs")
AZURE = "azure-foundation"
JOB_FILE = re.compile(r"^(\d{1,4})-([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\.json$", re.I)
HI_FILE = re.compile(r"^(\d{1,4})-([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\.hi\.json$", re.I)
COURSE_FILES = {"outline.json", "ids.json", "REPORT.md", "usage.json", "failures.json", "batch.json", "quizzes", "labs"}
REPORT_FILES = ("REPORT.md", "usage.json", "failures.json", "batch.json")
LESSON_FILES = {"notes.md", "job.json", "meta.json"}
SPOKEN_WORDS_PER_SECOND = 2.45  # the renderer's own estimate (validate-jobs prints words / 2.45 as seconds)

IDS_ABOUT = (
    "Deployment data, not content: the LMS lesson id of each lesson key, per course that links it. Until P10-12 "
    "merges shared lessons into one LMS lesson, a key used by several courses has one id per course. Written by "
    "tools/migrate_from_wm_lms.py from wm-lms curriculum/<slug>/ids.json and the renderer's job file names."
)


class Migration:
    def __init__(self, lms: Path, renderer: Path, out: Path):
        self.lms, self.renderer, self.out = lms, renderer, out
        self.warnings: list[str] = []
        self.ids: dict[str, dict[str, str]] = {}
        self.counts = {"lessons": 0, "lessons_hi": 0, "labs": 0, "quizzes": 0, "courses": 0}

    # -- helpers ------------------------------------------------------------------------------
    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def copy(self, src: Path, dst: Path) -> None:
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(src.read_bytes())

    def add_id(self, key: str, slug: str, lesson_id: str) -> None:
        lesson_id = lesson_id.lower()
        old = self.ids.setdefault(key, {}).get(slug)
        if old and old != lesson_id:
            self.warn(f"{key} in {slug}: two LMS ids ({old}, {lesson_id}); kept the first")
            return
        self.ids[key][slug] = lesson_id

    def point_tools_here(self) -> None:
        core.LESSONS = self.out / "lessons"
        core.LABS = self.out / "labs"
        core.COURSES = self.out / "courses"
        core.INPUTS = self.out / "generator" / "inputs"
        core.STATE = self.out / "state"

    # -- steps --------------------------------------------------------------------------------
    def clean(self) -> None:
        for rel in OWNED:
            shutil.rmtree(self.out / rel, ignore_errors=True)

    def inputs(self) -> None:
        src = self.lms / "curriculum" / "_inputs"
        for p in sorted(src.rglob("*")):
            if p.is_file():
                self.copy(p, self.out / "generator" / "inputs" / p.relative_to(src))

    def generated_courses(self) -> dict[str, dict]:
        cur = self.lms / "curriculum"
        outlines = {}
        for d in sorted(cur.iterdir()):
            if d.is_dir() and (d / "outline.json").exists():
                o = read_json(d / "outline.json")
                errs = validate_outline(o)
                if errs or o["slug"] != d.name:
                    raise SystemExit(f"{d.name}/outline.json is not valid: {errs[:3]}")
                outlines[d.name] = o
        return outlines

    def lessons(self, outlines: dict[str, dict]) -> dict[str, dict]:
        """lessons/<key>/: lesson.md, video.json (no lesson id) and the new meta.json."""
        uses: dict[str, dict[str, dict]] = {}
        refs: dict[str, bool] = {}
        for slug, o in outlines.items():
            for r in iter_lessons(o):
                if r.key:
                    uses.setdefault(r.key, {})[slug] = r.lesson
                    refs[r.key] = r.shared
        src = self.lms / "curriculum" / "lessons"
        metas = {}
        for d in sorted(p for p in src.iterdir() if p.is_dir()):
            key = d.name
            extra = sorted({p.name for p in d.iterdir()} - LESSON_FILES)
            if extra:
                self.warn(f"lessons/{key}: not migrated: {', '.join(extra)}")
            old = read_json(d / "meta.json") if (d / "meta.json").exists() else {}
            used = sorted(uses.get(key, {}))
            if not used:
                self.warn(f"lessons/{key}: no course uses it (kept, used_by is empty)")
            first = old.get("first_course")
            canon_slug = first if first in uses.get(key, {}) else (used[0] if used else None)
            canon = uses[key][canon_slug] if canon_slug else {"title": old.get("title", key)}
            shared = bool(old.get("shared"))
            if key in refs and refs[key] != shared:
                self.warn(f"lessons/{key}: meta.json shared={shared} but the outlines say {refs[key]}; used the outlines")
                shared = refs[key]
            meta = {
                "key": key,
                "title": canon["title"],
                "minutes": canon.get("minutes"),
                "shared": shared,
                "brief": {k: canon[k] for k in library.BRIEF if k in canon},
                "used_by": used,
                **{k: v for k, v in old.items() if k not in ("key", "title", "shared", "minutes", "brief", "used_by")},
            }
            out = self.out / "lessons" / key
            if (d / "notes.md").exists():
                self.copy(d / "notes.md", out / "lesson.md")
            if (d / "job.json").exists():
                job = read_json(d / "job.json")
                write_json(out / "video.json", {k: v for k, v in job.items() if k != "lesson_id"})
            write_json(out / "meta.json", meta)
            metas[key] = meta
            self.counts["lessons"] += 1
        for key in sorted(set(uses) - set(metas)):
            raise SystemExit(f"{key}: an outline uses it but wm-lms has no curriculum/lessons/{key}/")
        return metas

    def course(self, slug: str, outline: dict, metas: dict[str, dict]) -> None:
        src = self.lms / "curriculum" / slug
        extra = sorted({p.name for p in src.iterdir()} - COURSE_FILES)
        if extra:
            self.warn(f"curriculum/{slug}: not migrated: {', '.join(extra)}")
        course = library.course_from_outline(outline, metas)
        library.write_yaml(self.out / "courses" / f"{slug}.yaml", course, library.course_header(outline["title"]))
        # labs: labs/<slug>.<NN-K>/{guide.md, meta.json}
        known = set()
        for si, (s, sec) in enumerate(zip(outline["sections"], course["sections"]), start=1):
            for ki, (lab, placed) in enumerate(zip(s.get("labs") or [], sec["labs"]), start=1):
                key = placed["key"]
                guide = src / "labs" / f"{si:02d}-{ki}.md"
                known.add(guide.name)
                d = self.out / "labs" / key
                if guide.exists():
                    self.copy(guide, d / "guide.md")
                write_json(d / "meta.json", library.lab_meta_from_outline(slug, key, lab))
                self.counts["labs"] += 1
        for p in sorted((src / "labs").glob("*")) if (src / "labs").is_dir() else []:
            if p.name not in known:
                self.warn(f"curriculum/{slug}/labs/{p.name}: no lab in the outline at that place (not migrated)")
        # quizzes and reports
        for p in sorted((src / "quizzes").glob("*.json")) if (src / "quizzes").is_dir() else []:
            self.copy(p, self.out / "courses" / slug / "quizzes" / p.name)
            self.counts["quizzes"] += 1
        for name in REPORT_FILES:
            if (src / name).exists():
                self.copy(src / name, self.out / "courses" / slug / "reports" / name)
        if (src / "ids.json").exists():
            for key, lesson_id in read_json(src / "ids.json").items():
                self.add_id(key, slug, lesson_id)
        self.counts["courses"] += 1

    def check_round_trip(self, outlines: dict[str, dict]) -> None:
        """Each generated course, rebuilt from the library, must equal its wm-lms outline.json."""

        def norm(o: dict) -> dict:
            o = json.loads(json.dumps(o))
            for s in o["sections"]:
                for l in s["lessons"]:
                    l.pop("key", None)
                for lab in s.get("labs") or []:
                    lab.pop("key", None)
                (s.get("quiz") or {}).pop("file", None)
            return o

        for slug, o in outlines.items():
            back = library.outline_from_library(slug)
            if norm(back) != norm(o):
                raise SystemExit(f"{slug}: the course rebuilt from the library differs from wm-lms outline.json")
            if [r.key for r in iter_lessons(back)] != [r.key for r in iter_lessons(o)]:
                raise SystemExit(f"{slug}: lesson keys changed in the round trip")

    def renderer_copies(self, outlines: dict[str, dict]) -> dict:
        """jobs/<slug>/ for the generated courses: the same scripts as the library, with LMS ids. Checked, and
        their ids added to state/lms-ids.json; a Hindi script, if any, becomes the lesson's video.hi.json."""
        stats = {"files": 0, "same": 0, "different": 0, "unknown_id": 0, "hindi": 0}
        jobs = self.renderer / "jobs"
        for d in sorted(p for p in jobs.iterdir() if p.is_dir() and not p.name.startswith("_")):
            slug = d.name
            if slug == AZURE:
                continue
            if slug not in outlines:
                self.warn(f"renderer jobs/{slug}: no course data in wm-lms, not migrated")
                continue
            by_id = {i: k for k, v in self.ids.items() for s, i in v.items() if s == slug}
            for f in sorted(d.iterdir()):
                m, h = JOB_FILE.match(f.name), HI_FILE.match(f.name)
                if not (m or h):
                    continue
                lesson_id = (m or h).group(2).lower()
                key = by_id.get(lesson_id)
                if key is None:
                    stats["unknown_id"] += 1
                    self.warn(f"renderer jobs/{slug}/{f.name}: lesson id not in ids.json (not migrated)")
                    continue
                if h:
                    hi = {k: v for k, v in read_json(f).items() if k != "lesson_id"}
                    dst = self.out / "lessons" / key / "video.hi.json"
                    if dst.exists() and read_json(dst) != hi:
                        self.warn(f"lessons/{key}: two different Hindi scripts in the renderer; kept the first")
                    elif not dst.exists():
                        write_json(dst, hi)
                        stats["hindi"] += 1
                    continue
                stats["files"] += 1
                job = read_json(f)
                lib = read_json(self.out / "lessons" / key / "video.json")
                if job.get("script") == lib.get("script") and job.get("scene_plan") == lib.get("scene_plan"):
                    stats["same"] += 1
                else:
                    stats["different"] += 1
                    self.warn(f"renderer jobs/{slug}/{f.name}: script differs from lessons/{key}/video.json (library kept)")
        return stats

    def azure(self) -> dict:
        data = self.lms / "backend" / "app" / "scripts" / "data" / "azure_foundation"
        dump = read_json(self.lms / "curriculum" / "_inputs" / "courses" / f"{AZURE}.json")
        page, labs, quizzes = (read_json(data / n) for n in ("page.json", "labs.json", "quizzes.json"))
        jobs_dir = self.renderer / "jobs" / AZURE
        jobs: dict[str, tuple[int, str, dict, Path]] = {}
        for f in sorted(jobs_dir.glob("*.json")):
            m = JOB_FILE.match(f.name)
            if m:
                job = read_json(f)
                jobs[job["lesson_title"]] = (int(m.group(1)), m.group(2).lower(), job, f)
        titles = [s["title"] for s in dump["sections"]]
        if list(labs) != titles or list(quizzes) != titles:
            self.warn("azure: labs.json or quizzes.json sections are not in the course's section order")
        sections = []
        n = 0
        used_jobs = set()
        for si, s in enumerate(dump["sections"], start=1):
            keys = []
            for title in s["lessons"]:
                n += 1
                key = f"{AZURE}.{n:02d}"
                keys.append(key)
                d = self.out / "lessons" / key
                meta = {"key": key, "title": title, "minutes": None, "minutes_estimated": True, "shared": False, "brief": {}, "used_by": [AZURE]}
                if title in jobs:
                    nnn, lesson_id, job, f = jobs[title]
                    used_jobs.add(title)
                    if nnn != n:
                        self.warn(f"azure: {title!r} is lesson {n} in the course but job {nnn:03d} in the renderer")
                    write_json(d / "video.json", {k: v for k, v in job.items() if k != "lesson_id"})
                    hi = f.with_name(f.name[:-5] + ".hi.json")
                    if hi.exists():
                        write_json(d / "video.hi.json", {k: v for k, v in read_json(hi).items() if k != "lesson_id"})
                        self.counts["lessons_hi"] += 1
                    words = sum(len(str(l.get("text", "")).split()) for l in job["script"]["lines"])
                    meta["minutes"] = max(1, round(words / SPOKEN_WORDS_PER_SECOND / 60))
                    self.add_id(key, AZURE, lesson_id)
                else:
                    self.warn(f"azure: no renderer script for {title!r}")
                meta["source"] = "the Azure Foundation video pipeline: the script is from wm-course-renderer jobs/azure-foundation"
                meta["missing"] = {"lesson.md": "The reading text of this lesson is only in the LMS database (not in any file)."}
                write_json(d / "meta.json", meta)
                self.counts["lessons"] += 1
            sec_labs = []
            for lab in labs.get(s["title"], []):
                key = f"{AZURE}.{lab['key']}"
                d = self.out / "labs" / key
                d.mkdir(parents=True, exist_ok=True)
                (d / "guide.html").write_text(lab["html"], encoding="utf-8")
                write_json(d / "meta.json", {"key": key, "course": AZURE, "title": lab["title"], "minutes": lab["minutes"], "guide": "guide.html"})
                sec_labs.append({"key": key, "after_lesson": lab.get("after_lesson")})
                self.counts["labs"] += 1
            sec = {"title": s["title"], "lessons": keys, "labs": sec_labs}
            if s["title"] in quizzes:
                qfile = f"quizzes/{si:02d}.json"
                write_json(self.out / "courses" / AZURE / qfile, {
                    "section": s["title"],
                    "title": f"{s['title']}: Section Quiz",
                    "questions": [{"question": q["prompt"], "options": q["options"], "correct_index": q["correct"], "explanation": q["explanation"]} for q in quizzes[s["title"]]],
                })
                sec["quiz"] = {"file": qfile}
                self.counts["quizzes"] += 1
            sections.append(sec)
        for title in sorted(set(jobs) - used_jobs):
            self.warn(f"azure: renderer job {title!r} is not a lesson of the course (not migrated)")
        for p in sorted((data / "icons").glob("*")):
            self.copy(p, self.out / "courses" / AZURE / "icons" / p.name)
        course = {"slug": AZURE, "title": dump["title"], "importer": "azure-foundation", "page": page, "sections": sections}
        header = library.course_header(dump["title"]) + (
            "# Loaded by wm-lms `update_azure_foundation` (build it with: python3 -m tools.curriculum build-azure). Its\n"
            "# lessons' reading text and order on the site come from the LMS; this file and the lessons hold the rest.\n"
        )
        library.write_yaml(self.out / "courses" / f"{AZURE}.yaml", course, header)
        self.counts["courses"] += 1
        return {"lessons": n, "scripts": len(used_jobs)}

    def state(self) -> None:
        write_json(self.out / "state" / "lms-ids.json", {"about": IDS_ABOUT, "lessons": {k: dict(sorted(v.items())) for k, v in sorted(self.ids.items())}})

    # -- all ----------------------------------------------------------------------------------
    def sources_slugs(self) -> set[str]:
        cur = self.lms / "curriculum"
        return {d.name for d in cur.iterdir() if (d / "outline.json").exists()} | {AZURE}

    def run(self) -> int:
        self.point_tools_here()
        self.clean()
        self.inputs()
        outlines = self.generated_courses()
        metas = self.lessons(outlines)
        for slug, o in outlines.items():
            self.course(slug, o, metas)
        self.check_round_trip(outlines)
        rc = self.renderer_copies(outlines)
        az = self.azure()
        self.state()
        stale = library.refresh_used_by(write=False)
        if stale:
            raise SystemExit(f"used_by is out of date for {len(stale)} lessons, e.g. {stale[:3]}")
        c = self.counts
        print(f"courses: {c['courses']} ({len(outlines)} generated, {AZURE})")
        print(f"lessons: {c['lessons']} ({c['lessons_hi']} with a Hindi script); labs: {c['labs']}; quizzes: {c['quizzes']}")
        print(f"generated courses rebuilt from the library equal their wm-lms outlines: {', '.join(outlines)}")
        print(f"renderer copies of generated lessons: {rc['files']} job files, {rc['same']} same script as the library, "
              f"{rc['different']} different, {rc['unknown_id']} unknown ids, {rc['hindi']} Hindi scripts")
        print(f"azure-foundation: {az['lessons']} lessons, {az['scripts']} with a renderer script")
        print(f"state/lms-ids.json: {len(self.ids)} keys, {sum(len(v) for v in self.ids.values())} lesson ids")
        for w in self.warnings:
            print(f"warning: {w}")
        return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--lms", required=True, help="a wm-lms checkout")
    p.add_argument("--renderer", required=True, help="a wm-course-renderer checkout")
    p.add_argument("--out", default=str(REPO), help="the library to (re)write (default: this repository, which needs --force)")
    p.add_argument("--force", action="count", default=0, help="allow rewriting this repository (twice: even if it has courses wm-lms lacks)")
    a = p.parse_args(argv)
    lms, renderer, out = (Path(x).expanduser().resolve() for x in (a.lms, a.renderer, a.out))
    if not (lms / "curriculum" / "lessons").is_dir():
        p.error(f"{lms} is not a wm-lms checkout with curriculum/")
    if not (renderer / "jobs").is_dir() or not (renderer / "src" / "cli.js").is_file():
        p.error(f"{renderer} is not a wm-course-renderer checkout")
    if out in (lms, renderer) or lms in out.parents or renderer in out.parents:
        p.error("--out must not be inside a source checkout")
    if out == REPO and not a.force:
        p.error("this rewrites lessons/, labs/, courses/, state/ and generator/inputs/ in this repository: "
                "pass --force (only before the cut-over, P10-11), or --out DIR to write elsewhere")
    out.mkdir(parents=True, exist_ok=True)
    m = Migration(lms, renderer, out)
    extra = sorted({x.stem for x in (out / "courses").glob("*.yaml")} - m.sources_slugs())
    if extra and a.force < 2:
        p.error(f"{out} has courses wm-lms doesn't have ({', '.join(extra)}); they would be deleted. "
                "Move them away, or pass --force twice to delete them")
    return m.run()


if __name__ == "__main__":
    sys.exit(main())
