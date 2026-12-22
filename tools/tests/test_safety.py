"""Tests that written work is safe: re-planning a course, regenerating content, and what the validator accepts.

    python3 -m unittest discover -s tools/tests -t .      (from the wm-content root)

Most tests work on a temp copy of the real library (lessons/, labs/, courses/), so they change nothing here.
"""

from __future__ import annotations

import copy
import io
import re
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools import migrate_from_wm_lms, validate  # noqa: E402
from tools.curriculum import bundle, core, library, stages  # noqa: E402
from tools.curriculum.core import OutlineError, write_json  # noqa: E402

GIT = "git-for-beginners"
GH200 = "github-actions-gh-200-exam-prep"


def run_validator(**kw) -> tuple[int, str]:
    out = io.StringIO()
    with redirect_stdout(out):
        rc = validate.Validator(renderer_required=False).run(**{"fix": False, **kw})
    return rc, out.getvalue()


class LibraryCopy(unittest.TestCase):
    """A temp copy of the real library; the renderer check is off (a path that isn't a renderer)."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        for folder in ("lessons", "labs", "courses", "state"):
            shutil.copytree(ROOT / folder, self.tmp / folder)
        self.patches = [mock.patch.object(core, name, self.tmp / folder) for name, folder in
                        (("LESSONS", "lessons"), ("LABS", "labs"), ("COURSES", "courses"), ("STATE", "state"), ("BUILD", "build"))]
        self.patches.append(mock.patch.object(core, "RENDERER", self.tmp / "no-renderer"))
        for p in self.patches:
            p.start()
        self.log: list[str] = []

    def tearDown(self):
        for p in self.patches:
            p.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def stripped(self, slug: str) -> dict:
        """The course as a fresh outline answer would come back: course-only lessons and labs without keys."""
        o = library.outline_from_library(slug)
        for s in o["sections"]:
            for lesson in s["lessons"]:
                lesson.pop("key", None)
            for lab in s["labs"]:
                lab.pop("key", None)
        return o

    def save(self, outline: dict):
        return library.save_outline(outline, log=self.log.append)


# ---------------------------------------------------------------------------------------------
# HIGH 1: a re-plan never re-labels written lessons or labs
# ---------------------------------------------------------------------------------------------


class ReplanTests(LibraryCopy):
    def test_swapped_lessons_keep_their_keys_by_title(self):
        before = library.outline_from_library(GIT)
        welcome, terminal = before["sections"][0]["lessons"][0]["title"], before["sections"][0]["lessons"][4]["title"]
        o = self.stripped(GIT)
        s0 = o["sections"][0]["lessons"]
        s0[0], s0[4] = s0[4], s0[0]  # the reviewer's case: swap two course-only lessons
        self.save(o)
        after = {lesson["title"]: lesson.get("key") or lesson.get("ref") for s in library.outline_from_library(GIT)["sections"] for lesson in s["lessons"]}
        self.assertEqual(after[welcome], f"{GIT}.01")
        self.assertEqual(after[terminal], f"{GIT}.02")
        self.assertEqual(library.lesson_meta(f"{GIT}.01")["title"], welcome)
        self.assertEqual(library.load_course(GIT)["sections"][0]["lessons"][0], f"{GIT}.02")  # just reordered, no override
        rc, out = run_validator()
        self.assertEqual(rc, 0, out[-2000:])

    def test_a_new_lesson_gets_an_unused_key(self):
        o = self.stripped(GIT)
        new = copy.deepcopy(o["sections"][0]["lessons"][0])
        new["title"] = "A brand new lesson"
        o["sections"][0]["lessons"].insert(1, new)
        self.save(o)
        keys = [library.entry_key(e) for e in library.load_course(GIT)["sections"][0]["lessons"]]
        self.assertEqual(keys[0], f"{GIT}.01")
        n_own = len([k for k in (p.name for p in core.LESSONS.iterdir()) if k.startswith(GIT + ".")])
        self.assertEqual(keys[1], f"{GIT}.{n_own:02d}")  # the next free number, not a written lesson's key
        self.assertEqual(library.lesson_meta(keys[1])["title"], "A brand new lesson")

    def test_a_written_lesson_cannot_be_retitled(self):
        o = library.outline_from_library(GIT)
        o["sections"][0]["lessons"][0]["title"] = "Just enough terminal for Git"
        with self.assertRaises(OutlineError) as cm:
            self.save(o)
        self.assertIn("is written as", str(cm.exception))
        meta = library.lesson_meta(f"{GIT}.01")
        with self.assertRaises(OutlineError):
            library.course_entry({**library.default_lesson(f"{GIT}.01", meta, GIT), "title": "Other"}, f"{GIT}.01", meta, GIT)

    def test_a_lab_with_a_guide_is_not_replanned_and_dropped_labs_are_reported(self):
        o = library.outline_from_library(GIT)
        o["sections"][0]["labs"][0]["steps"] = ["Something else entirely."]
        with self.assertRaises(OutlineError) as cm:
            self.save(o)
        self.assertIn("has a written guide", str(cm.exception))
        o = library.outline_from_library(GIT)
        dropped = o["sections"][-1]["labs"].pop()["key"]
        self.save(o)
        self.assertTrue(any(dropped in line and "no longer in" in line for line in self.log), self.log)
        self.assertTrue((core.lab_dir(dropped) / "guide.md").exists())  # the folder stays

    def test_from_sample_force_leaves_the_split_labs_and_their_guides_alone(self):
        # The pilot's 37 short labs were split by hand after the sample (12 labs) was converted. A forced
        # re-conversion must not put the sample's plans on the written guides: the new labs get unused keys and
        # the old ones are reported as dropped, with their folders untouched.
        slug = "devops-continuous-integration-and-deployment"
        old = {e["key"]: (core.lab_dir(e["key"]) / "meta.json").read_text() + (core.lab_dir(e["key"]) / "guide.md").read_text()
               for s in library.load_course(slug)["sections"] for e in s["labs"]}
        stages.from_sample(slug, force=True, log=self.log.append)
        for key, text in old.items():
            self.assertEqual((core.lab_dir(key) / "meta.json").read_text() + (core.lab_dir(key) / "guide.md").read_text(), text, key)
        new = [e["key"] for s in library.load_course(slug)["sections"] for e in s["labs"]]
        self.assertFalse(set(new) & set(old))
        self.assertTrue(any("is no longer in" in line and "lab " in line for line in self.log))

    def test_a_new_shared_ref_that_already_holds_another_lesson_is_refused(self):
        o = library.outline_from_library(GH200)
        lesson = next(lesson for s in o["sections"] for lesson in s["lessons"] if lesson.get("ref") == "core-exam.01")
        lesson.update({"kind": "new", "title": "Something else"})
        errs = library.plan_problems(o)
        self.assertTrue(any("core-exam.01" in e for e in errs), errs)
        # also when the existing lesson isn't written yet but another course uses it
        meta = library.lesson_meta("core-exam.01")
        for f in ("lesson.md", "video.json"):
            (core.lesson_dir("core-exam.01") / f).unlink()
        self.assertTrue(len(meta["used_by"]) > 1)
        errs = library.plan_problems(o)
        self.assertTrue(any("already exists as" in e for e in errs), errs)

    def test_outline_stage_feeds_plan_problems_back_to_the_model(self):
        answers = []

        class Fake:
            def __init__(self, *a, **k):
                self.dry_run = False

            def run(self, call):
                answers.append(call.user)
                return type("R", (), {"text": "{}"})()

        o = library.outline_from_library(GIT)
        o["sections"][0]["lessons"][0]["title"] = "Welcome, under another name"
        with mock.patch.object(stages, "Client", Fake), mock.patch.object(stages, "outline_from_answer", return_value=o), \
                mock.patch.object(stages, "_plan_entry", return_value={"slug": GIT}), \
                mock.patch.object(stages.prompts, "outline_system", return_value=[]), \
                mock.patch.object(stages, "write_json"), self.assertRaises(OutlineError):
            stages.outline_stage(GIT, force=True, log=lambda *_: None)
        self.assertEqual(len(answers), 2)
        self.assertIn("is written as", answers[1])


# ---------------------------------------------------------------------------------------------
# MEDIUM 2: content never overwrites another course's lessons, or lessons kept from another source
# ---------------------------------------------------------------------------------------------


class OwnershipTests(LibraryCopy):
    def test_force_rewrites_only_lessons_the_course_owns(self):
        o = library.outline_from_library(GH200)
        planned = {s["item"] for k, s in stages.plan_content(o, force=True) if k == "lesson"}
        for item in planned:
            meta = library.lesson_meta(item.split(":", 1)[1])
            self.assertTrue(stages.owned_by(meta, GH200), item)
        shared = "lesson:core-exam.01"  # written by another course, used by several
        self.assertNotIn(shared, planned)
        self.assertIn(f"lesson:{GH200}.01", planned)
        named = stages.plan_content(o, only={"core-exam.01"}, force=True)
        self.assertEqual([s["item"] for _, s in named], [shared])

    def test_lessons_kept_from_another_source_are_never_generated(self):
        meta = library.lesson_meta("azure-foundation.01")
        outline = library.outline_from_library(GIT)
        outline["sections"][0]["lessons"].append({"ref": None, "key": "azure-foundation.01", "kind": "course", "title": meta["title"], "minutes": 5, "after": "x", "covers": []})
        log = []
        items = stages.plan_content(outline, only={"azure-foundation.01"}, force=True, log=log.append)
        self.assertEqual(items, [])
        self.assertTrue(any("never generated" in line for line in log))
        run = stages.ContentRun.__new__(stages.ContentRun)
        run.slug, run.written = GIT, []
        ref = core.LessonRef("azure-foundation.01", 1, 1, "s", {"title": meta["title"], "minutes": 5}, False)
        with self.assertRaises(stages.GenerationError):
            run.save("lesson", {"ref": ref}, {"notes": "# x", "job": {}, "youtube": {}})
        self.assertIn("missing", library.lesson_meta("azure-foundation.01"))

    def test_a_rewrite_keeps_first_course(self):
        run = stages.ContentRun.__new__(stages.ContentRun)
        run.slug, run.written = GH200, []
        meta = library.lesson_meta("core-exam.01")
        ref = core.LessonRef("core-exam.01", 1, 1, "s", {"title": meta["title"], "minutes": 5}, True)
        run.save("lesson", {"ref": ref}, {"notes": f"# {meta['title']}\n", "job": {"lesson_title": meta["title"]}, "youtube": {}})
        self.assertEqual(library.lesson_meta("core-exam.01")["first_course"], meta["first_course"])
        self.assertNotEqual(meta["first_course"], GH200)


# ---------------------------------------------------------------------------------------------
# MEDIUM 3, LOW 6, LOW 7 and the title rule: what the validator accepts and reports
# ---------------------------------------------------------------------------------------------


class ValidatorStateTests(LibraryCopy):
    def test_an_unwritten_course_is_counted_not_failed(self):
        import re

        before = re.search(r"(\d+) not written yet", run_validator()[1])  # other planned courses may be unwritten too
        base = int(before.group(1)) if before else 0
        o = library.outline_from_library(GIT)
        o["slug"] = "git-again"
        for s in o["sections"]:
            for lesson in s["lessons"]:
                if lesson.get("key"):
                    lesson["key"] = lesson["key"].replace(GIT, "git-again")
            for lab in s["labs"]:
                lab["key"] = lab["key"].replace(GIT, "git-again")
            s["quiz"].pop("file", None)
        self.save(o)
        rc, out = run_validator()
        self.assertEqual(rc, 0, out[-2000:])
        n = len([k for s in o["sections"] for lesson in s["lessons"] if (k := lesson.get("key"))])
        self.assertIn(f"{base + n} not written yet", out)

    def test_a_video_without_reading_text_is_an_error(self):
        (core.lesson_dir(f"{GIT}.01") / "lesson.md").unlink()
        rc, out = run_validator()
        self.assertEqual(rc, 1)
        self.assertIn(f"lessons/{GIT}.01: video.json without lesson.md", out)

    def test_titles_must_match_the_video(self):
        course = library.load_course(GIT)
        course["sections"][0]["lessons"][0] = {"key": f"{GIT}.01", "title": "Another title"}
        library.write_yaml(core.course_file(GIT), course)
        meta = library.lesson_meta(f"{GIT}.02")
        write_json(core.lesson_dir(f"{GIT}.02") / "meta.json", {**meta, "title": "Renamed in meta only"})
        rc, out = run_validator()
        self.assertEqual(rc, 1)
        self.assertIn(f"lesson '{GIT}.01' is written as", out)
        self.assertIn(f"lesson '{GIT}.02' is titled 'Renamed in meta only' but its video.json says", out)

    def test_bad_files_are_reported_not_crashed_on(self):
        (core.lab_dir(f"{GIT}.01-1") / "meta.json").write_text("{not json")
        (core.lab_dir(f"{GIT}.01-2") / "cards.json").write_text("[1,")
        course = library.load_course(GIT)
        course["sections"][1]["quiz"]["file"] = "../../secrets.json"
        course["sections"][2]["lessons"] = "git-for-beginners.05"
        library.write_yaml(core.course_file(GIT), course)
        rc, out = run_validator()
        self.assertEqual(rc, 1)
        for want in (f"labs/{GIT}.01-1/meta.json: not valid JSON", f"labs/{GIT}.01-2/cards.json: not valid JSON",
                     "bad quiz file", "lessons and labs must be lists"):
            self.assertIn(want, out)

    def test_a_course_slug_cannot_be_a_module_id(self):
        self.assertIn("core-git", library.module_prefixes())
        self.assertIn("gh-actions", library.module_prefixes())
        o = library.outline_from_library(GIT)
        o["slug"] = "gh-actions"
        self.assertTrue(any("lesson module id" in e for e in library.plan_problems(o)))
        shutil.copy(core.course_file(GIT), core.COURSES / "core-git.yaml")
        text = (core.COURSES / "core-git.yaml").read_text().replace(f"slug: {GIT}", "slug: core-git")
        (core.COURSES / "core-git.yaml").write_text(text)
        rc, out = run_validator()
        self.assertIn("the slug 'core-git' is a lesson module id", out)


# ---------------------------------------------------------------------------------------------
# MEDIUM 4: the importer's shape checks
# ---------------------------------------------------------------------------------------------


class ShapeTests(unittest.TestCase):
    def test_malformed_bundles_are_refused_clearly(self):
        b = bundle.build_bundle(GIT)
        self.assertEqual(bundle.check_bundle(b, GIT), [])
        bad = copy.deepcopy(b)
        bad["page"]["highlights"] = [1, 2]
        bad["sections"][0]["lessons"][0]["title"] = 5
        bad["sections"][1]["quiz"]["questions"][0]["options"] = "a, b"
        errs = "\n".join(bundle.check_bundle(bad, GIT))
        self.assertIn("page.highlights must be text or a list of text", errs)
        self.assertIn("section 1 lessons 1: title must be text", errs)
        self.assertIn("section 2 question 1: needs prompt", errs)
        self.assertEqual(bundle.check_bundle([], GIT), ["the bundle must be a JSON object"])


# ---------------------------------------------------------------------------------------------
# LOW 8: the migration doesn't silently replace this repository
# ---------------------------------------------------------------------------------------------


class MigrationGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.lms, self.renderer, self.out = self.tmp / "lms", self.tmp / "renderer", self.tmp / "out"
        (self.lms / "curriculum" / "lessons").mkdir(parents=True)
        (self.lms / "curriculum" / GIT).mkdir()
        (self.lms / "curriculum" / GIT / "outline.json").write_text("{}")
        (self.renderer / "jobs").mkdir(parents=True)
        (self.renderer / "src").mkdir()
        (self.renderer / "src" / "cli.js").write_text("")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def main(self, *args) -> str:
        err = io.StringIO()
        with redirect_stderr(err), self.assertRaises(SystemExit) as cm:
            migrate_from_wm_lms.main(["--lms", str(self.lms), "--renderer", str(self.renderer), *args])
        self.assertEqual(cm.exception.code, 2)
        return err.getvalue()

    def test_this_repository_needs_force(self):
        self.assertIn("pass --force", self.main())

    def test_a_course_wm_lms_lacks_is_not_deleted(self):
        (self.out / "courses").mkdir(parents=True)
        (self.out / "courses" / "my-new-course.yaml").write_text("slug: my-new-course\n")
        self.assertIn("my-new-course", self.main("--out", str(self.out)))
        self.assertIn("my-new-course", self.main("--out", str(self.out), "--force"))
        self.assertTrue((self.out / "courses" / "my-new-course.yaml").exists())


# ---------------------------------------------------------------------------------------------
# MEDIUM 5, LOW 9, LOW 10: the documented plan and CI match the facts
# ---------------------------------------------------------------------------------------------


class DocsAndCiTests(unittest.TestCase):
    def test_readme_renderer_sync_matches_the_renderer_layout(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("jobs/lessons/", text)
        self.assertIn("jobs/<slug>/<nnn>-<lesson_id>.json", text)
        self.assertIn("jobfile.retarget()", text)

    def test_no_course_overrides_the_length_of_a_shared_lesson(self):
        """P10-12: a shared lesson is one LMS lesson, so its minutes are its meta.json's (README "Layout")."""
        over = [(slug, e["key"]) for slug in library.course_slugs() for s in library.load_course(slug)["sections"]
                for e in s["lessons"] if isinstance(e, dict) and e.get("key") and "minutes" in e
                and library.is_shared(library.lesson_meta(e["key"]))]
        self.assertEqual(over, [])
        text = " ".join((ROOT / "README.md").read_text(encoding="utf-8").split())
        self.assertIn("a course can't change the length of a shared lesson", text)

    def test_ci_pins_the_renderer_to_a_commit(self):
        ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        block = ci[ci.index("repository: webmagicinformatica/wm-course-renderer"):]
        ref = re.search(r"ref:\s*(\S+)", block).group(1)
        self.assertRegex(ref, r"^[0-9a-f]{40}$")
        self.assertIn("To bump it", ci)


if __name__ == "__main__":
    unittest.main()
