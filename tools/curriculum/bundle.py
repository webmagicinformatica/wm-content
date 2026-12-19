"""`build-bundle <slug>`: one JSON file the LMS importer (wm-lms `import_course_outline`) reads, built from
`courses/<slug>.yaml` and the lessons, labs and quizzes it names. `build-azure`: the three files wm-lms's
`update_azure_foundation` reads (page.json, labs.json, quizzes.json), built from `courses/azure-foundation.yaml`.

A bundle works at any stage: before content exists, lessons carry an outline summary and labs their outline steps,
so the site can show the full course as "Coming soon"; quizzes are included once they are written (a quiz
with no questions is never sent). Re-build and re-import after the content stage: the import updates in place.

Lab keys in a bundle are the short form ("01-1", "setup"): the LMS stores them as `<slug>.lab-<short key>`.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
from pathlib import Path

from . import core
from .core import OutlineError, iter_lessons, lab_path, lesson_dir, load_outline, quiz_path, read_json, short_lab_key, write_json

BUNDLE_VERSION = 1
ENV_NAMES = {
    "github-ui": "your browser and a free GitHub account",
    "codespaces": "GitHub Codespaces (in your browser) and a free GitHub account",
    "portal": "the cloud portal in your browser, in your own free account",
    "console": "the cloud console in your browser, in your own free account",
    "cloudshell": "the cloud shell in your browser, in your own free account",
    "browser-sim": "the practice terminal on this page (nothing to install)",
    "local": "your own computer",
}


def md_to_html(md: str) -> str:
    try:
        from markdown_it import MarkdownIt  # noqa: PLC0415
    except ImportError as e:  # pragma: no cover - CI installs it from tools/curriculum/requirements.txt
        raise SystemExit("the Python package 'markdown-it-py' is missing: pip install -r tools/curriculum/requirements.txt") from e
    # The page shows the title already: drop the Markdown's own first-level heading.
    md = re.sub(r"\A\s*#\s+[^\n]*\n", "", md, count=1)
    # CommonMark (P10-05): code blocks under a numbered step stay code blocks, ```` fences can show ``` examples, and
    # html=False turns any raw HTML in generated text into visible text (escaped), in code or not.
    renderer = MarkdownIt("commonmark", {"html": False}).enable("table").enable("strikethrough")
    return renderer.render(md)


def _inline(text: str) -> str:
    """Plain outline text with `code` spans -> safe HTML."""
    out = []
    for i, part in enumerate(re.split(r"`([^`]*)`", text)):
        out.append(f"<code>{html.escape(part)}</code>" if i % 2 else html.escape(part))
    return "".join(out)


def lesson_summary_html(lesson: dict) -> str:
    parts = ["<p><em>The video and full notes for this lesson are on the way. Here is what it covers.</em></p>"]
    if lesson.get("after"):
        parts.append(f"<h2>What you will be able to do</h2><p>{_inline(lesson['after'])}</p>")
    if lesson.get("covers"):
        parts.append("<h2>What it covers</h2><ul>" + "".join(f"<li>{_inline(c)}</li>" for c in lesson["covers"]) + "</ul>")
    return "".join(parts)


def recorded_html(lesson: dict) -> str:
    rf = lesson["reuse_from"]
    return f"<p>This lesson is shared with the course <strong>{html.escape(rf['course'])}</strong>.</p>"


def lab_outline_html(lab: dict) -> str:
    where = ENV_NAMES.get(lab.get("env", ""), lab.get("where", ""))
    parts = [
        "<p><em>The full step-by-step guide for this lab is on the way. Here is the plan.</em></p>",
        f"<p><strong>Where:</strong> {html.escape(where)}. <strong>Time:</strong> about {lab['minutes']} minutes. "
        f"<strong>Mostly in the web UI:</strong> about {html.escape(lab.get('ui_share', ''))} of the steps.</p>",
        "<h2>Steps</h2><ol>" + "".join(f"<li>{_inline(s)}</li>" for s in lab["steps"]) + "</ol>",
        f"<h2>Check your work</h2><p>{_inline(lab.get('done_when', ''))}</p>",
        f"<h2>Clean up</h2><p>{_inline(lab.get('cleanup') or 'Nothing to clean up.')}</p>",
    ]
    return "".join(parts)


def lesson_minutes(key: str | None, outline_minutes):
    """A shared lesson is one LMS lesson for every course (P10-12), so it has one length: its meta.json's, whatever
    a course entry says. A course's own lesson (and a recorded one) keeps the outline's."""
    from .library import is_shared, lesson_meta  # noqa: PLC0415

    if key is None:
        return outline_minutes
    meta = lesson_meta(key)
    return meta["minutes"] if is_shared(meta) and isinstance(meta.get("minutes"), int) else outline_minutes


def build_bundle(slug: str, built: str | None = None) -> dict:
    outline = load_outline(slug)
    refs = iter_lessons(outline)
    by_section: dict[int, list] = {}
    counts = {"lessons": 0, "lessons_with_notes": 0, "quizzes": 0, "questions": 0, "labs": 0, "labs_full": 0}
    for r in refs:
        l = r.lesson
        entry = {"key": r.key, "ref": l.get("ref"), "title": l["title"], "minutes": lesson_minutes(r.key, l["minutes"])}
        if r.key is None:
            entry["reuse_from"] = l["reuse_from"]
            entry["html"] = recorded_html(l)
            entry["notes"] = False
        else:
            notes = lesson_dir(r.key) / "lesson.md"
            if notes.exists():
                entry["html"] = md_to_html(notes.read_text(encoding="utf-8"))
                entry["notes"] = True
                counts["lessons_with_notes"] += 1
            else:
                entry["html"] = lesson_summary_html(l)
                entry["notes"] = False
        by_section.setdefault(r.section_index, []).append(entry)
        counts["lessons"] += 1
    sections = []
    for si, s in enumerate(outline["sections"], start=1):
        quiz = None
        qp = quiz_path(slug, si, s)
        if qp.exists():
            q = read_json(qp)
            quiz = {
                "title": q.get("title") or f"{s['title']}: Section Quiz",
                "questions": [{"prompt": x["question"], "options": x["options"], "correct": x["correct_index"], "explanation": x["explanation"]} for x in q["questions"]],
            }
            counts["quizzes"] += 1
            counts["questions"] += len(quiz["questions"])
        labs = []
        for ki, lab in enumerate(s.get("labs", []), start=1):
            lp = lab_path(slug, si, ki, lab)
            full = lp.exists()
            labs.append({
                "key": short_lab_key(slug, lab.get("key") or core.lab_key(slug, si, ki)),
                "title": lab["title"],
                "minutes": lab["minutes"],
                "after_lesson": lab.get("after_lesson"),
                "html": md_to_html(lp.read_text(encoding="utf-8")) if full else lab_outline_html(lab),
                "full": full,
            })
            counts["labs"] += 1
            counts["labs_full"] += int(full)
        sections.append({"title": s["title"], "lessons": by_section.get(si, []), "quiz": quiz, "labs": labs})
    return {
        "version": BUNDLE_VERSION,
        "slug": slug,
        "title": outline["title"],
        "subtitle": outline.get("subtitle", ""),
        "page": outline.get("page") or {},
        "exam": outline.get("exam"),
        "sections": sections,
        "counts": counts,
        "built": built or dt.date.today().isoformat(),
    }


def write_bundle(slug: str, out: Path | None = None, built: str | None = None, log=print) -> Path:
    bundle = build_bundle(slug, built)
    errs = check_bundle(bundle, slug)
    if errs:
        raise OutlineError("the bundle would be refused by the importer:\n  " + "\n  ".join(errs[:20]))
    out = Path(out) if out else core.BUILD / "bundles" / f"{slug}.json"
    write_json(out, bundle)
    c = bundle["counts"]
    log(f"wrote {out}: {len(bundle['sections'])} sections, {c['lessons']} lessons ({c['lessons_with_notes']} with notes), "
        f"{c['quizzes']} quizzes ({c['questions']} questions), {c['labs']} labs ({c['labs_full']} full guides)")
    return out


# ---------------------------------------------------------------------------------------------
# The importer's own checks, copied verbatim from wm-lms so a bundle that fails here would be refused there:
# `PAGE_KEYS`, `_is_str_list`, `_shape_problems` and `check_bundle` from backend/app/scripts/import_course_outline.py,
# `clean_key` and `lab_key` from backend/app/services/content_keys.py. Keep them in step: with WM_LMS_DIR set,
# tools/tests/test_library.py compares the source of the copies and fails when they drift.
# ---------------------------------------------------------------------------------------------

KEY_MAX = 128
PAGE_KEYS = ("description", "highlights", "who_this_is_for", "prerequisites", "learning_outcomes", "seo_title", "seo_description")


def clean_key(value) -> str | None:
    """A bundle's key as stored: trimmed, None when empty or too long to store."""
    key = str(value or "").strip()
    return key if key and len(key) <= KEY_MAX else None


def lab_key(course_slug: str, value) -> str | None:
    """A lab's global key. Bundles name labs within their course ("01-1", "setup"), so those get the course
    in front ("<slug>.lab-01-1"); a key that already has a dot is a library key and is kept as it is."""
    key = clean_key(value)
    if key is None:
        return None
    return key if "." in key else clean_key(f"{course_slug}.lab-{key}")


def _is_str_list(v) -> bool:
    return isinstance(v, list) and all(isinstance(x, str) for x in v)


def _shape_problems(b) -> list[str]:
    """Types the rest of the importer relies on, so a malformed bundle is a clear 422, never a crash midway."""
    if not isinstance(b, dict):
        return ["the bundle must be a JSON object"]
    errs: list[str] = []
    if not isinstance(b.get("title"), str):
        errs.append("title must be text")
    page = b.get("page")
    if page is not None:
        if not isinstance(page, dict):
            errs.append("page must be an object")
        else:
            for k in PAGE_KEYS:
                v = page.get(k)
                if v is not None and not isinstance(v, str) and not _is_str_list(v):
                    errs.append(f"page.{k} must be text or a list of text")
            if page.get("tools") is not None and not isinstance(page["tools"], list):
                errs.append("page.tools must be a list")
    sections = b.get("sections")
    if not isinstance(sections, list):
        return errs
    for si, s in enumerate(sections, start=1):
        if not isinstance(s, dict):
            errs.append(f"section {si} must be an object")
            continue
        if not isinstance(s.get("title"), str):
            errs.append(f"section {si}: title must be text")
        for kind in ("lessons", "labs"):
            items = s.get(kind, [])
            if not isinstance(items, list):
                errs.append(f"section {si}: {kind} must be a list")
                continue
            for i, item in enumerate(items, start=1):
                if not isinstance(item, dict):
                    errs.append(f"section {si} {kind} {i} must be an object")
                    continue
                for field in ("title", "html"):
                    if not isinstance(item.get(field, ""), str):
                        errs.append(f"section {si} {kind} {i}: {field} must be text")
                if item.get("key") is not None and not isinstance(item["key"], str):
                    errs.append(f"section {si} {kind} {i}: key must be text")
                if item.get("reuse_from") is not None and not isinstance(item["reuse_from"], dict):
                    errs.append(f"section {si} {kind} {i}: reuse_from must be an object")
        q = s.get("quiz")
        if q is None:
            continue
        if not isinstance(q, dict) or not isinstance(q.get("questions", []), list):
            errs.append(f"section {si}: quiz must be an object with a list of questions")
            continue
        for qi, x in enumerate(q.get("questions", []), start=1):
            if not isinstance(x, dict) or not isinstance(x.get("prompt"), str) or not isinstance(x.get("explanation", ""), str) \
                    or not _is_str_list(x.get("options")) or not isinstance(x.get("correct"), int) or isinstance(x.get("correct"), bool):
                errs.append(f"section {si} question {qi}: needs prompt and explanation (text), options (list of text), correct (number)")
    return errs


def check_bundle(b: dict, slug: str) -> list[str]:
    shape = _shape_problems(b)
    if shape:
        return shape
    errs: list[str] = []
    if b.get("version") != 1:
        errs.append("version must be 1")
    if b.get("slug") != slug:
        errs.append(f"slug is {b.get('slug')!r}, expected {slug!r}")
    if not str(b.get("title", "")).strip() or len(b["title"]) > 255:
        errs.append("title missing or longer than 255 characters")
    sections = b.get("sections")
    if not isinstance(sections, list) or not sections:
        return errs + ["no sections"]
    seen_sections: set[str] = set()
    lab_titles: set[str] = set()
    lesson_keys: set[str] = set()
    lab_keys: set[str] = set()
    for si, s in enumerate(sections, start=1):
        t = str(s.get("title", "")).strip()
        if not t or len(t) > 255:
            errs.append(f"section {si}: title missing or too long")
        if t in seen_sections:
            errs.append(f"section {si}: duplicate title {t!r}")
        seen_sections.add(t)
        seen: set[str] = set()
        if not s.get("lessons"):
            errs.append(f"section {si}: no lessons")
        for li, l in enumerate(s.get("lessons", []), start=1):
            lt = str(l.get("title", "")).strip()
            if not lt or len(lt) > 255:
                errs.append(f"section {si} lesson {li}: title missing or too long")
            if lt in seen:
                errs.append(f"section {si} lesson {li}: duplicate title {lt!r}")
            seen.add(lt)
            if l.get("key") is not None:
                k = clean_key(l["key"])
                if k is None:
                    errs.append(f"section {si} lesson {li}: key is empty or longer than 128 characters")
                elif k in lesson_keys:
                    errs.append(f"section {si} lesson {li}: duplicate key {k!r}")
                lesson_keys.add(k)
            if not isinstance(l.get("minutes"), int) or not 1 <= l["minutes"] <= 60:
                errs.append(f"section {si} lesson {li}: minutes must be 1 to 60")
            if not str(l.get("html", "")).strip():
                errs.append(f"section {si} lesson {li}: html is empty")
            rf = l.get("reuse_from")
            if rf is not None and not (rf.get("course") and rf.get("title")):
                errs.append(f"section {si} lesson {li}: reuse_from needs course and title")
        q = s.get("quiz")
        if q is not None:
            qs = q.get("questions") or []
            if len(qs) != 10:
                errs.append(f"section {si}: the quiz must have 10 questions")
            for qi, x in enumerate(qs, start=1):
                opts = x.get("options") or []
                if len(opts) != 4 or len({o.strip() for o in opts}) != 4:
                    errs.append(f"section {si} quiz question {qi}: needs 4 different options")
                if not isinstance(x.get("correct"), int) or not 0 <= x["correct"] < 4:
                    errs.append(f"section {si} quiz question {qi}: correct must be 0 to 3")
                if not str(x.get("prompt", "")).strip() or not str(x.get("explanation", "")).strip():
                    errs.append(f"section {si} quiz question {qi}: prompt and explanation are required")
        for ki, lab in enumerate(s.get("labs", []), start=1):
            lt = str(lab.get("title", "")).strip()
            if not lt or len(lt) > 255 or not str(lab.get("html", "")).strip():
                errs.append(f"section {si} lab {ki}: title and html are required")
            if lt in lab_titles:
                errs.append(f"section {si} lab {ki}: lab titles must be unique in the course")
            lab_titles.add(lt)
            if lab.get("key") is not None:
                k = lab_key(slug, lab["key"])
                if k is None:
                    errs.append(f"section {si} lab {ki}: key is empty or too long")
                elif k in lab_keys:
                    errs.append(f"section {si} lab {ki}: duplicate key {k!r}")
                lab_keys.add(k)
            if not isinstance(lab.get("minutes"), int) or not 5 <= lab["minutes"] <= 180:
                errs.append(f"section {si} lab {ki}: minutes must be 5 to 180")
    return errs


# ---------------------------------------------------------------------------------------------
# Azure Foundation: page.json, labs.json, quizzes.json for wm-lms `update_azure_foundation`
# ---------------------------------------------------------------------------------------------

AZURE = "azure-foundation"


def build_azure(slug: str = AZURE) -> dict[str, dict]:
    """{"page.json": ..., "labs.json": ..., "quizzes.json": ...} from courses/azure-foundation.yaml.

    Section titles are the keys of labs.json and quizzes.json; labs keep their order and short keys, and their
    guide (labs/<key>/guide.html) goes in as it is. Quiz files use the generator's question format and are
    turned back into the script's (prompt, options, correct, explanation)."""
    from .library import lab_meta, load_course  # noqa: PLC0415

    course = load_course(slug)
    if course.get("importer") != "azure-foundation":
        raise OutlineError(f"{slug} is not an azure-foundation course file")
    labs: dict[str, list] = {}
    quizzes: dict[str, list] = {}
    for si, s in enumerate(course["sections"], start=1):
        title = s["title"]
        items = []
        for e in s.get("labs") or []:
            meta = lab_meta(e["key"])
            guide = core.lab_dir(e["key"]) / meta.get("guide", "guide.html")
            items.append({
                "key": short_lab_key(slug, e["key"]),
                "title": meta["title"],
                "minutes": meta["minutes"],
                "after_lesson": e.get("after_lesson"),
                "html": guide.read_text(encoding="utf-8"),
            })
        labs[title] = items
        qp = quiz_path(slug, si, s)
        if qp.exists():
            q = read_json(qp)
            quizzes[title] = [{"prompt": x["question"], "options": x["options"], "correct": x["correct_index"], "explanation": x["explanation"]} for x in q["questions"]]
    return {"page.json": course["page"], "labs.json": labs, "quizzes.json": quizzes}


def azure_file_text(name: str, data) -> str:
    """The same formatting as the files in wm-lms (page.json indented 2 with a final newline; the others 1)."""
    if name == "page.json":
        return json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    return json.dumps(data, ensure_ascii=False, indent=1)


def write_azure(out: Path | None = None, log=print) -> Path:
    out = Path(out) if out else core.BUILD / "azure_foundation"
    out.mkdir(parents=True, exist_ok=True)
    files = build_azure()
    for name, data in files.items():
        (out / name).write_text(azure_file_text(name, data), encoding="utf-8")
    log(f"wrote {out}: page.json, labs.json ({sum(len(v) for v in files['labs.json'].values())} labs), "
        f"quizzes.json ({len(files['quizzes.json'])} quizzes)")
    return out
