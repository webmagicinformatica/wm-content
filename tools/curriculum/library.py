"""The library layout <-> the generator's in-memory course outline.

On disk (README.md "Layout"):

- `courses/<slug>.yaml`: course-page copy and the ordered sections. A section lists lesson keys, lab keys (with
  `after_lesson`) and its quiz (`file` under courses/<slug>/, and the 10 `focus` items the quiz checks).
- `lessons/<key>/meta.json`: the lesson's title, minutes and `brief` (what the video must teach: `after` = the goal,
  `covers`, `show`, `exam` tags, `analogy`), plus `used_by`, which is derived from the course files.
- `labs/<key>/meta.json`: the lab's plan (title, minutes, env, where, ui_share, steps, done_when, cleanup).

A course entry for a lesson is just its key when the course uses the lesson as the lesson's meta describes it.
When this course's plan differs (another length, other exam tags, a different emphasis), the entry carries only
those fields: `{key: core-git.01, minutes: 6}`. A field set to null removes it for this course. A lesson already
recorded in a published course (`kind: recorded`) has no key: its entry is written out in full.

`outline_from_library(slug)` rebuilds the outline dict the stages, prompts and bundle builder use, in the same
shape as wm-lms's old `curriculum/<slug>/outline.json` (lessons that are not shared carry an explicit `key`, labs
carry their `key`, quizzes their `file`). `save_outline(outline)` writes an outline back into the library.
"""

from __future__ import annotations

from pathlib import Path

import yaml

from . import core
from .core import OutlineError, iter_lessons, lab_dir, lab_key, lesson_dir, read_json, write_json

# Lesson fields that describe what to teach; the course's own view of them can differ per course.
BRIEF = ("after", "covers", "show", "exam", "analogy")
# Top-level course fields in the order the course file lists them (sections come after these, notes and source last).
COURSE_HEAD = ("slug", "title", "importer", "subtitle", "level", "project", "prerequisites", "exam", "page")
COURSE_TAIL = ("notes", "source")
LAB_PLACEMENT = ("key", "after_lesson")
# Which LMS script loads a course: the outline bundle importer (generated courses) or the Azure Foundation script.
IMPORTERS = ("outline-bundle", "azure-foundation")


# ---------------------------------------------------------------------------------------------
# YAML: block style, keys in the order given, multi-line strings as literal blocks
# ---------------------------------------------------------------------------------------------


class _Dumper(yaml.SafeDumper):
    pass


def _str(dumper, value: str):
    if "\n" in value and not value.endswith((" ", "\t")):
        return dumper.represent_scalar("tag:yaml.org,2002:str", value, style="|")
    return dumper.represent_scalar("tag:yaml.org,2002:str", value)


_Dumper.add_representer(str, _str)


def yaml_text(data, header: str = "") -> str:
    body = yaml.dump(data, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=110, default_flow_style=False)
    if yaml.safe_load(body) != data:  # never write a file that would read back differently
        raise OutlineError("YAML round trip changed the data")
    return header + body


def read_yaml(path: Path):
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def write_yaml(path: Path, data, header: str = "") -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml_text(data, header), encoding="utf-8")


def course_header(title: str) -> str:
    return (
        f"# {title}\n"
        "# The course page copy and its ordered sections. Lesson keys are folders in lessons/, lab keys folders in\n"
        "# labs/, quiz files live in this course's folder. A lesson entry is its key, plus only the fields where this\n"
        "# course differs from the lesson's meta.json. See README.md \"Layout\".\n"
    )


# ---------------------------------------------------------------------------------------------
# Reading
# ---------------------------------------------------------------------------------------------


def load_course(slug: str) -> dict:
    p = core.course_file(slug)
    if not p.exists():
        raise OutlineError(f"courses/{slug}.yaml does not exist; run the outline stage first")
    course = read_yaml(p)
    if not isinstance(course, dict) or course.get("slug") != slug:
        raise OutlineError(f"courses/{slug}.yaml: slug must be {slug!r}")
    return course


def course_slugs() -> list[str]:
    return sorted(p.stem for p in core.COURSES.glob("*.yaml"))


def lesson_meta(key: str) -> dict:
    p = lesson_dir(key) / "meta.json"
    if not p.exists():
        raise OutlineError(f"lessons/{key}/meta.json does not exist")
    return read_json(p)


def lab_meta(key: str) -> dict:
    p = lab_dir(key) / "meta.json"
    if not p.exists():
        raise OutlineError(f"labs/{key}/meta.json does not exist")
    return read_json(p)


def entry_key(entry) -> str | None:
    """The lesson key of a course entry (a bare key or a dict); None for an already-recorded lesson."""
    if isinstance(entry, str):
        return entry
    if isinstance(entry, dict):
        return entry.get("key")
    raise OutlineError(f"a lesson entry must be a key or a mapping, not {type(entry).__name__}")


_LIBRARY_IDS: dict[Path, frozenset] = {}


def library_ids() -> frozenset:
    """The lesson ids planned in generator/inputs/library.json (the cross-cutting `core-*` library)."""
    p = core.INPUTS / "library.json"
    if p not in _LIBRARY_IDS:
        data = read_json(p) if p.exists() else {}
        _LIBRARY_IDS[p] = frozenset(l["id"] for m in data.get("modules", []) for l in m.get("lessons", []))
    return _LIBRARY_IDS[p]


def default_lesson(key: str, meta: dict, slug: str) -> dict:
    """The outline lesson a bare key in course `slug` stands for. Its `kind`: "course" for a lesson that is not
    shared; for a shared one "new" in the course that first needed it (when it is not a planned library.json
    lesson), else "reuse"."""
    shared = bool(meta.get("shared"))
    if shared:
        kind = "new" if meta.get("first_course", slug) == slug and key not in library_ids() else "reuse"
    else:
        kind = "course"
    out = {"ref": key if shared else None, "kind": kind, "title": meta["title"], "minutes": meta.get("minutes")}
    if not shared:
        out["key"] = key
    out.update(meta.get("brief") or {})
    return out


def lesson_from_entry(entry, slug: str) -> dict:
    key = entry_key(entry)
    if key is None:  # recorded in a published course: written out in full in the course file
        return dict(entry)
    out = default_lesson(key, lesson_meta(key), slug)
    if isinstance(entry, dict):
        for k, v in entry.items():
            if k == "key":
                continue
            if v is None and k != "ref":
                out.pop(k, None)
            else:
                out[k] = v
    return out


def outline_from_course(course: dict) -> dict:
    slug = course["slug"]
    if course.get("importer", "outline-bundle") != "outline-bundle":
        raise OutlineError(f"{slug} is loaded by the {course['importer']} importer, not built by the generator (see build-azure)")
    outline = {k: v for k, v in course.items() if k not in ("importer", "sections") and k not in COURSE_TAIL}
    sections = []
    for s in course.get("sections") or []:
        sec = {k: v for k, v in s.items() if k not in ("lessons", "labs", "quiz")}
        sec["lessons"] = [lesson_from_entry(e, slug) for e in s.get("lessons") or []]
        sec["quiz"] = dict(s.get("quiz") or {})
        labs = []
        for e in s.get("labs") or []:
            meta = lab_meta(e["key"])
            lab = {k: v for k, v in meta.items() if k not in ("key", "course", "guide")}
            lab.update({k: e[k] for k in LAB_PLACEMENT if k in e})
            labs.append(lab)
        sec["labs"] = labs
        sections.append(sec)
    outline["sections"] = sections
    for k in COURSE_TAIL:
        if k in course:
            outline[k] = course[k]
    return outline


def outline_from_library(slug: str) -> dict:
    return outline_from_course(load_course(slug))


# ---------------------------------------------------------------------------------------------
# Writing
# ---------------------------------------------------------------------------------------------


def new_lesson_meta(key: str, lesson: dict, slug: str, shared: bool) -> dict:
    return {
        "key": key,
        "title": lesson["title"],
        "minutes": lesson.get("minutes"),
        "shared": shared,
        "brief": {k: lesson[k] for k in BRIEF if k in lesson},
        "used_by": [slug],
        "first_course": slug,
    }


def course_entry(lesson: dict, key: str | None, meta: dict | None, slug: str):
    """The course-file entry for one outline lesson: the bare key, or the key plus what differs from the meta."""
    if key is None:
        return dict(lesson)
    base = default_lesson(key, meta, slug)
    over = {}
    for k, v in lesson.items():
        if k in ("key", "ref"):
            continue
        if k not in base or base[k] != v:
            over[k] = v
    for k in base:
        if k not in lesson and k not in ("key", "ref"):
            over[k] = None
    if bool(lesson.get("ref")) and not lesson.get("key") and not meta.get("shared"):
        raise OutlineError(f"{key}: the outline uses it as a shared lesson (ref), but lessons/{key}/meta.json says it is not shared")
    return {"key": key, **over} if over else key


def course_from_outline(outline: dict, metas: dict[str, dict], *, importer: str = "outline-bundle") -> dict:
    """outline + the lesson metas it uses -> the course file's data. Labs get keys `<slug>.<NN-K>` unless they
    already carry one; quizzes get `file: quizzes/NN.json` unless they already name one."""
    slug = outline["slug"]
    course = {k: outline[k] for k in COURSE_HEAD if k in outline}
    course["importer"] = importer
    course = {k: course[k] for k in COURSE_HEAD if k in course}  # keep the documented order
    course.update({k: v for k, v in outline.items() if k not in course and k not in ("sections", *COURSE_TAIL)})
    refs = iter(iter_lessons(outline))
    sections = []
    for si, s in enumerate(outline["sections"], start=1):
        sec = {k: v for k, v in s.items() if k not in ("lessons", "labs", "quiz")}
        entries = []
        for lesson in s["lessons"]:
            r = next(refs)
            entries.append(course_entry(lesson, r.key, metas.get(r.key) if r.key else None, slug))
        sec["lessons"] = entries
        sec["labs"] = [
            {"key": lab.get("key") or lab_key(slug, si, ki), **({"after_lesson": lab["after_lesson"]} if "after_lesson" in lab else {})}
            for ki, lab in enumerate(s.get("labs") or [], start=1)
        ]
        quiz = dict(s.get("quiz") or {})
        sec["quiz"] = {"file": quiz.pop("file", f"quizzes/{si:02d}.json"), **quiz}
        sections.append(sec)
    course["sections"] = sections
    for k in COURSE_TAIL:
        if k in outline:
            course[k] = outline[k]
    return course


def lab_meta_from_outline(slug: str, key: str, lab: dict, guide: str = "guide.md") -> dict:
    return {"key": key, "course": slug, **{k: v for k, v in lab.items() if k not in LAB_PLACEMENT}, "guide": guide}


def save_outline(outline: dict, log=print) -> Path:
    """Writes an outline (from the outline stage or a converted sample) into the library: the course file, a
    meta.json for every lesson that has none yet (and refreshed ones for this course's own unwritten lessons),
    and the lab plans. Lessons other courses use, or that are already written, keep their meta: this course's
    differences go into its course file."""
    slug = outline["slug"]
    metas: dict[str, dict] = {}
    for r in iter_lessons(outline):
        if r.key is None:
            continue
        p = lesson_dir(r.key) / "meta.json"
        meta = read_json(p) if p.exists() else None
        written = (lesson_dir(r.key) / "lesson.md").exists() or (lesson_dir(r.key) / "video.json").exists()
        own = meta is not None and set(meta.get("used_by") or []) <= {slug} and not written
        if meta is None or own:
            meta = {**(meta or {}), **new_lesson_meta(r.key, r.lesson, slug, r.shared)}
            write_json(p, meta)
        metas[r.key] = meta
    course = course_from_outline(outline, metas)
    for si, (s, sec) in enumerate(zip(outline["sections"], course["sections"]), start=1):
        for lab, placed in zip(s.get("labs") or [], sec["labs"]):
            p = lab_dir(placed["key"]) / "meta.json"
            old = read_json(p) if p.exists() else {}
            write_json(p, lab_meta_from_outline(slug, placed["key"], lab, old.get("guide", "guide.md")))
    write_yaml(core.course_file(slug), course, course_header(outline.get("title", slug)))
    refresh_used_by()
    log(f"wrote courses/{slug}.yaml: {len(course['sections'])} sections, {len(metas)} lesson keys")
    return core.course_file(slug)


# ---------------------------------------------------------------------------------------------
# Derived data
# ---------------------------------------------------------------------------------------------


def usage_map() -> dict[str, list[str]]:
    """lesson key -> the courses (sorted) whose course file lists it."""
    used: dict[str, set[str]] = {}
    for slug in course_slugs():
        course = read_yaml(core.course_file(slug)) or {}
        for s in course.get("sections") or []:
            for e in s.get("lessons") or []:
                k = entry_key(e)
                if k:
                    used.setdefault(k, set()).add(slug)
    return {k: sorted(v) for k, v in used.items()}


def refresh_used_by(*, write: bool = True) -> list[str]:
    """Brings every lesson's `used_by` in line with the course files. Returns the keys that were out of date."""
    used = usage_map()
    stale = []
    for p in sorted(core.LESSONS.glob("*/meta.json")):
        meta = read_json(p)
        want = used.get(p.parent.name, [])
        if meta.get("used_by") != want:
            stale.append(p.parent.name)
            if write:
                meta["used_by"] = want
                write_json(p, meta)
    return stale
