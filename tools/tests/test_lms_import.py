"""tools/lms_import.py: which courses go through the site's API, and how each answer is reported (no network)."""

from __future__ import annotations

import io
import os
import unittest
from contextlib import redirect_stdout
from unittest import mock

from tools import lms_import


class LmsImportTest(unittest.TestCase):
    def test_outline_and_azure_courses_go_through_the_api(self):
        slugs = lms_import.api_courses()
        self.assertIn("git-for-beginners", slugs)
        self.assertIn("azure-foundation", slugs)
        self.assertEqual(sorted(lms_import.build("azure-foundation")), ["labs.json", "page.json", "quizzes.json"])
        self.assertEqual(lms_import.build("git-for-beginners")["slug"], "git-for-beginners")

    def test_answers_are_reported_and_only_real_problems_fail(self):
        answers = {
            "git-for-beginners": (200, {"created": False, "stats": {"lessons updated": 60}}),
            "github-copilot-gh-300-exam-prep": (409, {"detail": {"message": "is PUBLISHED: ... (nothing changed)"}}),
        }
        with mock.patch.object(lms_import, "post", side_effect=lambda slug, b, **k: answers[slug]):
            lines, failed = lms_import.run(sorted(answers), apply=True, token="t")
        text = "\n".join(lines)
        self.assertFalse(failed)  # a refused (published) course is skipped, not a failure
        self.assertIn("| `git-for-beginners` | updated | lessons updated: 60 |", text)
        self.assertIn("| `github-copilot-gh-300-exam-prep` | skipped |", text)

        for status, data, expect in [
            (422, {"detail": {"message": "The bundle has problems", "problems": ["version must be 1"]}}, "bundle problems"),
            (401, {"detail": "Bad content token"}, "refused"),
            (524, {"detail": "timeout"}, "unknown (524)"),
            (500, {"detail": {"message": "The import failed (X)", "log": ["a"]}}, "failed (500)"),
        ]:
            with mock.patch.object(lms_import, "post", return_value=(status, data)):
                lines, failed = lms_import.run(["git-for-beginners"], apply=True, token="t")
            self.assertTrue(failed, status)
            self.assertIn(expect, "\n".join(lines))

    def test_without_the_secret_nothing_is_sent_and_the_job_passes(self):
        with mock.patch.dict(os.environ, {"LMS_CONTENT_TOKEN": "", "GITHUB_STEP_SUMMARY": ""}), \
                mock.patch.object(lms_import, "post", side_effect=AssertionError("must not call the site")):
            out = io.StringIO()
            with redirect_stdout(out):
                code = lms_import.main(["--courses", "git-for-beginners", "--apply"])
        self.assertEqual(code, 0)
        self.assertIn("LMS_CONTENT_TOKEN", out.getvalue())

    def test_unknown_course_is_refused(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(lms_import.main(["--courses", "no-such-course"]), 2)


if __name__ == "__main__":
    unittest.main()


class ReviewFixesTest(unittest.TestCase):
    def test_cell_escapes_table_breakers(self):
        self.assertEqual(lms_import._cell("a |b\n<x>"), "a \\|b &lt;x>")
        self.assertTrue(lms_import._cell("x" * 900).endswith("..."))

    def test_unknown_base_loads_everything(self):
        self.assertEqual(lms_import.changed_courses("0" * 40, "HEAD"), lms_import.api_courses())

    def test_no_answer_is_unknown_on_apply_and_keeps_going(self):
        slugs = lms_import.api_courses()[:2]
        with mock.patch.object(lms_import, "post", return_value=(0, {"detail": "no answer"})):
            lines, failed = lms_import.run(slugs, apply=True, token="t")
        self.assertTrue(failed)
        self.assertEqual(sum("unknown (no answer)" in l for l in lines), len(slugs))
