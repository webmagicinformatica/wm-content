"""Tests for the library layout: course files <-> outlines, the validator, the bundles and the migration.

    python3 -m unittest discover -s tools/tests -t .      (from the wm-content root)

Two tests compare with wm-lms and run only where its checkout is given (they prove the move, P10-10):
    WM_LMS_DIR=../wm-lms RENDERER_DIR=../wm-course-renderer python3 -m unittest tools.tests.test_library
"""

from __future__ import annotations

import copy
import filecmp
import io
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools import check_bundles, migrate_from_wm_lms, validate  # noqa: E402
from tools.curriculum import bundle, core, library  # noqa: E402

PILOT = "devops-continuous-integration-and-deployment"
LMS = Path(os.environ.get("WM_LMS_DIR", "")).expanduser() if os.environ.get("WM_LMS_DIR") else None
HAS_LMS = LMS is not None and (LMS / "curriculum" / "lessons").is_dir()
# The pilot course as the stages see it, read once from the real library (some tests then use a temp library).
PILOT_OUTLINE = library.outline_from_library(PILOT)


def _renderer() -> Path | None:
    try:
        return core.renderer_dir()
    except core.OutlineError:
        return None


def run_validator(**kw) -> tuple[int, str]:
    out = io.StringIO()
    with redirect_stdout(out):
        rc = validate.Validator(renderer_required=False).run(**{"fix": False, **kw})
    return rc, out.getvalue()


class YamlTests(unittest.TestCase):
    def test_round_trip_of_awkward_strings(self):
        data = {"a": "yes", "b": "2026-12-14", "c": "a: b", "d": "line one\nline two\n", "e": "`code` and # hash", "f": None, "g": ["- x", "010"]}
        self.assertEqual(yaml.safe_load(library.yaml_text(data)), data)

    def test_course_entry_is_the_bare_key_unless_the_course_differs(self):
        meta = {"key": "core-git.01", "title": "T", "minutes": 6, "shared": True, "brief": {"after": "A", "covers": ["x"], "analogy": "z"}, "first_course": "c1"}
        same = library.default_lesson("core-git.01", meta, "c2")
        self.assertEqual(same["kind"], "reuse")
        self.assertEqual(library.course_entry(same, "core-git.01", meta, "c2"), "core-git.01")
        other = {**same, "exam": ["D2"]}
        other.pop("analogy")
        entry = library.course_entry(other, "core-git.01", meta, "c2")
        self.assertEqual(entry, {"key": "core-git.01", "exam": ["D2"], "analogy": None})
        with mock.patch.object(library, "lesson_meta", return_value=meta):
            self.assertEqual(library.lesson_from_entry(entry, "c2"), other)  # null removes the field

    def test_a_shared_lesson_has_one_length(self):
        """P10-12: one LMS lesson for every course, so its minutes are its meta.json's; a course can't override them."""
        meta = {"key": "core-git.01", "title": "T", "minutes": 6, "shared": True, "brief": {}, "first_course": "c1"}
        longer = {**library.default_lesson("core-git.01", meta, "c2"), "minutes": 8}
        self.assertEqual(library.course_entry(longer, "core-git.01", meta, "c2"), "core-git.01")
        self.assertEqual(library.course_entry({k: v for k, v in longer.items() if k != "minutes"}, "core-git.01", meta, "c2"), "core-git.01")
        with mock.patch.object(library, "lesson_meta", return_value=meta):
            self.assertEqual(library.lesson_from_entry({"key": "core-git.01", "minutes": 8}, "c2")["minutes"], 6)
        # a course's own lesson (used by one course) keeps its course's value
        own = {**meta, "shared": False, "used_by": ["c1"]}
        with mock.patch.object(library, "lesson_meta", return_value=own):
            self.assertEqual(library.lesson_from_entry({"key": "c1.01", "minutes": 8}, "c1")["minutes"], 8)
        # not marked shared, but listed by two courses: shared all the same
        self.assertTrue(library.is_shared({**own, "used_by": ["c1", "c2"]}))


class RealLibraryTests(unittest.TestCase):
    def test_every_course_file_is_stable_when_saved_again(self):
        for slug in library.course_slugs():
            course = library.load_course(slug)
            if course.get("importer") != "outline-bundle":
                continue
            outline = library.outline_from_library(slug)
            metas = {}
            for s in course["sections"]:
                for e in s["lessons"]:
                    k = library.entry_key(e)
                    if k:
                        metas[k] = library.lesson_meta(k)
            self.assertEqual(library.course_from_outline(outline, metas), course, slug)

    def test_the_library_validates(self):
        rc, out = run_validator()
        self.assertEqual(rc, 0, out[-3000:])
        self.assertIn("0 error(s)", out)

    def test_every_generated_course_builds_a_bundle_the_importer_accepts(self):
        for slug in library.course_slugs():
            if library.load_course(slug).get("importer") == "outline-bundle":
                b = bundle.build_bundle(slug)
                self.assertEqual(bundle.check_bundle(b, slug), [], slug)
                self.assertEqual(b["counts"]["lessons"], sum(len(s["lessons"]) for s in b["sections"]))

    def test_azure_files(self):
        files = bundle.build_azure()
        self.assertEqual(len(files["quizzes.json"]), 15)
        self.assertEqual(sum(len(v) for v in files["labs.json"].values()), 42)
        self.assertTrue(all(len(q) == 10 for q in files["quizzes.json"].values()))
        first = files["labs.json"]["Start here"][0]
        self.assertEqual((first["key"], first["after_lesson"]), ("setup", 3))
        meta = library.lesson_meta("azure-foundation.01")
        self.assertIn("lesson.md", meta["missing"])

    def test_no_lms_ids_or_secrets_in_content(self):
        for p in core.LESSONS.glob("*/video*.json"):
            self.assertNotIn('"lesson_id"', p.read_text(encoding="utf-8"), p)
        for folder in ("lessons", "labs", "courses"):
            for p in (ROOT / folder).rglob("*"):
                if p.is_file() and p.suffix in (".json", ".md", ".yaml", ".html"):
                    text = p.read_text(encoding="utf-8")
                    for bad in ("internal.cloudapp.net", "sk-ant-", "ANTHROPIC_API_KEY="):
                        self.assertNotIn(bad, text, p)


class ValidatorTests(unittest.TestCase):
    """A temp library holding the pilot course's plan and lesson text, then broken on purpose."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.patches = [mock.patch.object(core, name, self.tmp / folder) for name, folder in
                        (("LESSONS", "lessons"), ("LABS", "labs"), ("COURSES", "courses"), ("STATE", "state"), ("BUILD", "build"))]
        self.patches.append(mock.patch.object(core, "RENDERER", self.tmp / "no-renderer"))
        for p in self.patches:
            p.start()
        library.save_outline(copy.deepcopy(PILOT_OUTLINE), log=lambda *_: None)
        for d in core.LESSONS.iterdir():
            (d / "lesson.md").write_text(f"# {core.read_json(d / 'meta.json')['title']}\n\nWhat it is and why it matters.\n")

    def tearDown(self):
        for p in self.patches:
            p.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_a_good_library_passes_and_the_video_check_is_skipped_without_a_renderer(self):
        rc, out = run_validator()
        self.assertEqual(rc, 0, out)
        self.assertIn("video scripts not checked", out)
        self.assertIn("lessons:  61", out)

    def test_problems_are_reported(self):
        course = library.load_course(PILOT)
        course["sections"][0]["lessons"].append("no-such.01")
        course["sections"][1]["lessons"].append(course["sections"][1]["lessons"][0])
        course["sections"][2]["labs"].append(dict(course["sections"][0]["labs"][0]))
        library.write_yaml(core.course_file(PILOT), course)
        (core.lesson_dir("gh-actions.01") / "lesson.md").unlink()
        core.write_json(core.lesson_dir("gh-actions.02") / "video.json", {"lesson_id": "x"})
        meta = core.read_json(core.lesson_dir("gh-actions.03") / "meta.json")
        core.write_json(core.lesson_dir("gh-actions.03") / "meta.json", {**meta, "key": "gh-actions.99"})
        rc, out = run_validator()
        self.assertEqual(rc, 1)
        for want in ("'no-such.01' has no folder", "is listed twice in the course", "is also listed in",
                     "keeps no lesson_id", "not the folder name", "1 not written yet"):
            self.assertIn(want, out)

    def test_a_minutes_override_on_a_shared_lesson_is_a_warning_and_ignored(self):
        course = library.load_course(PILOT)
        key = next(library.entry_key(e) for s in course["sections"] for e in s["lessons"]
                   if library.is_shared(library.lesson_meta(library.entry_key(e))))
        minutes = library.lesson_meta(key)["minutes"]
        for s in course["sections"]:
            s["lessons"] = [{"key": key, "minutes": minutes + 3} if library.entry_key(e) == key else e for e in s["lessons"]]
        library.write_yaml(core.course_file(PILOT), course)
        rc, out = run_validator()
        self.assertEqual(rc, 0, out)
        self.assertIn(f"lesson {key!r} is shared (one LMS lesson for every course)", out)
        b = bundle.build_bundle(PILOT, built="2026-12-19")
        self.assertEqual({l["minutes"] for s in b["sections"] for l in s["lessons"] if l["key"] == key}, {minutes})

    def test_fix_rewrites_used_by(self):
        meta = core.read_json(core.lesson_dir("gh-actions.01") / "meta.json")
        core.write_json(core.lesson_dir("gh-actions.01") / "meta.json", {**meta, "used_by": ["someone-else"]})
        self.assertEqual(run_validator()[0], 1)
        rc, out = run_validator(fix=True)
        self.assertEqual(rc, 0, out)
        self.assertEqual(core.read_json(core.lesson_dir("gh-actions.01") / "meta.json")["used_by"], [PILOT])

    @unittest.skipUnless(_renderer() is not None and shutil.which("node"), "node and a renderer checkout are needed")
    def test_video_scripts_go_through_validate_jobs(self):
        real = _renderer()
        good = core.read_json(ROOT / "lessons" / "gh-actions.01" / "video.json")
        core.write_json(core.lesson_dir("gh-actions.01") / "video.json", good)
        core.write_json(core.lesson_dir("gh-actions.02") / "video.json", {**good, "voice": "someone-else"})
        with mock.patch.object(core, "RENDERER", real):
            rc, out = run_validator()
        self.assertEqual(rc, 1)
        self.assertIn("2 checked with validate-jobs --strict, 1 failed", out)
        self.assertIn("lessons/gh-actions.02/video.json: error: voice must be", out)
        self.assertNotIn("lessons/gh-actions.01/video.json", out)


@unittest.skipUnless(HAS_LMS, "set WM_LMS_DIR to a wm-lms checkout to compare with it")
class AgainstWmLmsTests(unittest.TestCase):
    def test_azure_files_equal_wm_lms(self):
        # The outline courses differ on purpose since P10-05 (CommonMark rendering); Azure Foundation does not.
        with redirect_stdout(io.StringIO()):
            results = check_bundles.check(LMS)
        self.assertEqual(len(results), 10)
        self.assertEqual({k: v for k, v in results.items() if v and k.startswith("azure_foundation/")}, {})

    def test_the_importer_checks_are_a_verbatim_copy(self):
        """bundle.py's copy of the importer's checks must not drift from wm-lms (they decide what it accepts)."""
        import ast  # noqa: PLC0415
        import inspect  # noqa: PLC0415

        wanted = {
            "backend/app/scripts/import_course_outline.py": ("_is_str_list", "_shape_problems", "check_bundle"),
            "backend/app/services/content_keys.py": ("clean_key", "lab_key"),
        }
        for rel, names in wanted.items():
            src = (LMS / rel).read_text(encoding="utf-8")
            tree = ast.parse(src)
            theirs = {n.name: ast.get_source_segment(src, n) for n in tree.body if isinstance(n, ast.FunctionDef)}
            for name in names:
                self.assertTrue(name in theirs, f"{rel} has no {name}")
                self.assertEqual(inspect.getsource(getattr(bundle, name)).rstrip(), theirs[name].rstrip(), f"{name} differs from {rel}")
            consts = {t.id: ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                      for t in n.targets if isinstance(t, ast.Name) and t.id in ("PAGE_KEYS", "KEY_MAX")}
            for k, v in consts.items():
                self.assertEqual(getattr(bundle, k), v, f"{k} differs from {rel}")

    @unittest.skipUnless(_renderer() is not None, "a renderer checkout is needed (RENDERER_DIR)")
    def test_migration_reproduces_this_library_and_is_idempotent(self):
        tmp = Path(tempfile.mkdtemp())
        saved = {n: getattr(core, n) for n in ("LESSONS", "LABS", "COURSES", "INPUTS", "STATE")}
        try:
            for run in (1, 2):
                with redirect_stdout(io.StringIO()):
                    rc = migrate_from_wm_lms.main(["--lms", str(LMS), "--renderer", str(_renderer()), "--out", str(tmp)])
                self.assertEqual(rc, 0)
            for folder in migrate_from_wm_lms.OWNED:
                cmp = filecmp.dircmp(tmp / folder, ROOT / folder)
                self.assertEqual(_tree_diff(cmp), [], folder)
        finally:
            for n, v in saved.items():
                setattr(core, n, v)
            shutil.rmtree(tmp, ignore_errors=True)


def _tree_diff(cmp: filecmp.dircmp) -> list[str]:
    out = [f"only in {cmp.left}: {x}" for x in cmp.left_only] + [f"only in {cmp.right}: {x}" for x in cmp.right_only]
    _, mismatch, errors = filecmp.cmpfiles(cmp.left, cmp.right, cmp.common_files, shallow=False)
    out += [f"differs: {cmp.right}/{x}" for x in mismatch + errors]
    for sub in cmp.subdirs.values():
        out += _tree_diff(sub)
    return out


if __name__ == "__main__":
    unittest.main()
