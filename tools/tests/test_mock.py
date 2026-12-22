"""Mock-test stage: checks, option shuffling, assembly and link checks (no API)."""

import unittest

from tools.curriculum.mock import assemble, check_links, domain_prompt, domain_problems, repair, shuffle_options

SPEC = {
    "certification_slug": "demo-cert", "exam_code": "Demo", "duration_minutes": 60,
    "exams": ["Practice Exam 1", "Practice Exam 2"],
    "allowed_reference_hosts": ["cloud.google.com"],
    "guide_reference": {"title": "Guide", "url": "https://cloud.google.com/learn/certification/x"},
    "domains": [{"name": "D1", "weight": 60, "section": "Section 1", "per_exam": 2},
                {"name": "D2", "weight": 40, "section": "Section 2", "per_exam": 1}],
}


def single(i, exam=1, right=0):
    opts = [f"option {i}-{j} text" for j in range(4)]
    return {"exam": exam, "objective": "1.1", "type": "single", "prompt": f"Scenario {exam}-{i}. What should you do?",
            "options": opts, "correct": [right], "explanation": "Because.",
            "references": [{"title": "Doc", "url": "https://cloud.google.com/run/docs"}]}


def multiple(i, exam=1):
    q = single(i, exam)
    q.update(type="multiple", prompt=f"Scenario {exam}-{i}. Which two? (Choose two.)", options=[f"choice {i}-{j}" for j in range(5)], correct=[1, 3])
    return q


class MockTests(unittest.TestCase):
    def test_good_domain_has_no_problems(self):
        self.assertEqual(domain_problems([single(1), multiple(2)], SPEC, SPEC["domains"][0], 1), [])

    def test_problems_are_reported(self):
        bad = single(1)
        bad["options"] = bad["options"][:3]
        m = multiple(2)
        m["prompt"] = "Which two?"
        m["references"] = [{"title": "x", "url": "http://example.com/a"}]
        errs = " | ".join(domain_problems([bad, m, single(3, exam=2)], SPEC, SPEC["domains"][0], 1))
        for part in ("expected exactly 2", "`exam` set to 1", "4 options and 1 correct", "(Choose two.)", "allowed host"):
            self.assertIn(part, errs)

    def test_repeats_of_earlier_exams_are_caught(self):
        earlier = [single(1, exam=1)]
        again = single(1, exam=1)
        again["exam"] = 2
        self.assertTrue(any("repeats" in e for e in domain_problems([again, single(2, exam=2)], SPEC, SPEC["domains"][0], 2, earlier)))

    def test_repair_fixes_mislabelled_types(self):
        mis = single(1)
        mis["type"] = "multiple"
        mis["prompt"] += " (Choose two.)"
        two = multiple(2)
        two["type"] = "single"
        two["prompt"] = "Which two?"
        fixed = repair([mis, two])
        self.assertEqual(fixed[0]["type"], "single")
        self.assertNotIn("Choose two", fixed[0]["prompt"])
        self.assertEqual(fixed[1]["type"], "multiple")
        self.assertTrue(fixed[1]["prompt"].endswith("(Choose two.)"))
        self.assertEqual(domain_problems(fixed, SPEC, SPEC["domains"][0], 1), [])

    def test_shuffle_keeps_the_right_answers(self):
        qs = [single(i, right=0) for i in range(8)] + [multiple(9)]
        out = shuffle_options(qs, "seed")
        for before, after in zip(qs, out):
            self.assertEqual({before["options"][c] for c in before["correct"]}, {after["options"][c] for c in after["correct"]})
        self.assertEqual(sorted(q["correct"][0] for q in out[:8]), [0, 0, 1, 1, 2, 2, 3, 3])
        self.assertEqual(out, shuffle_options(qs, "seed"))

    def test_assemble_matches_the_lms_format(self):
        by = {"D1": [single(1, 1), multiple(2, 1), single(3, 2), single(4, 2)], "D2": [single(5, 1), single(6, 2)]}
        pack = assemble(SPEC, by)
        self.assertEqual([e["title"] for e in pack["exams"]], SPEC["exams"])
        self.assertEqual([len(e["questions"]) for e in pack["exams"]], [3, 3])
        self.assertNotIn("pass_percent", pack)
        q = next(q for q in pack["exams"][0]["questions"] if q["type"] == "multiple")
        self.assertEqual(q["choose"], 2)
        self.assertEqual({q["domain"] for e in pack["exams"] for q in e["questions"]}, {"D1", "D2"})
        self.assertNotIn("exam", q)

    def test_dead_links_are_dropped_and_replaced_by_the_guide(self):
        pack = {"exams": [{"questions": [{"references": [{"title": "a", "url": "https://cloud.google.com/dead"}]},
                                          {"references": [{"title": "b", "url": "https://cloud.google.com/ok"}, {"title": "a", "url": "https://cloud.google.com/dead"}]}]}]}
        dropped = check_links(pack, SPEC["guide_reference"], log=lambda *_: None, fetch=lambda u: u.endswith("/ok"))
        self.assertEqual(dropped, ["https://cloud.google.com/dead"])
        qs = pack["exams"][0]["questions"]
        self.assertEqual(qs[0]["references"], [SPEC["guide_reference"]])
        self.assertEqual([r["url"] for r in qs[1]["references"]], ["https://cloud.google.com/ok"])



class MockSpecOptions(unittest.TestCase):
    def test_reference_sources_reach_the_prompt(self):
        spec = {**SPEC, "reference_sources": "AWS documentation"}
        self.assertIn("Reference sources for this exam: AWS documentation.", domain_prompt(spec, spec["domains"][0], 1, [], []))
        self.assertNotIn("Reference sources", domain_prompt(SPEC, SPEC["domains"][0], 1, [], []))

    def test_link_courses_pass_through(self):
        by_domain = {"D1": [single(1), single(2), single(3, exam=2), single(4, exam=2)], "D2": [single(5), single(6, exam=2)]}
        self.assertNotIn("link_courses", assemble(SPEC, by_domain))
        self.assertEqual(assemble({**SPEC, "link_courses": ["demo-course"]}, by_domain)["link_courses"], ["demo-course"])


if __name__ == "__main__":
    unittest.main()
