"""tools/renderer_sync.py: which job files the sync writes into a renderer checkout, and that it is idempotent
(no network: the site's /ids answers are made up here)."""

from __future__ import annotations

import io
import json
import os
import shutil
import tempfile
import unittest
import urllib.error
import uuid
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from tools import renderer_sync as rs
from tools.curriculum import library

SLUG = "linux-for-beginners"
SHARED = "core-security.01"  # also in devsecops-secure-the-pipeline and the GH-500 course


def fake_renderer(root: Path, *, real: Path | None = None) -> Path:
    """A renderer checkout: jobs/ and state/, plus the real validator's code when `real` is given."""
    (root / "jobs").mkdir(parents=True)
    (root / "state").mkdir()
    (root / "jobs" / "order.txt").write_text("# order\nazure-foundation\n", encoding="utf-8")
    (root / "state" / "published.json").write_text("{}\n", encoding="utf-8")
    if real is not None:
        shutil.copytree(real / "src", root / "src")
        for f in ("pronounce.json", "package.json"):
            if (real / f).exists():
                shutil.copy(real / f, root / f)
    else:
        (root / "src").mkdir()
        (root / "src" / "cli.js").write_text("", encoding="utf-8")
    return root


def ids_for(keys, **flags) -> dict:
    none = {"video": False, "pipeline": False, "hi": False, "claimed": False}
    return {
        "slug": SLUG, "status": "COMING_SOON",
        "lessons": {k: str(uuid.uuid5(uuid.NAMESPACE_URL, k)) for k in keys},
        "videos": {k: {**none, **flags.get(k, {})} for k in keys},
    }


class RendererSyncTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.root = fake_renderer(self.tmp / "r")
        self.keys = [k for k in rs.course_lessons(library.load_course(SLUG)) if k]

    def sync(self, ids, **kw):
        r = rs.Renderer.load(self.root)
        return r, rs.sync_course(r, SLUG, rs.check_ids(SLUG, ids) if ids is not None else None, **kw)

    def read(self, rel):
        return json.loads((self.root / rel).read_text(encoding="utf-8"))

    def test_a_new_course_gets_every_job_and_a_second_run_changes_nothing(self):
        ids = ids_for(self.keys, **{self.keys[1]: {"claimed": True}})
        _, res = self.sync(ids)
        self.assertEqual((res.english, res.hindi), (38, 38))
        first = f"jobs/{SLUG}/001-{ids['lessons'][self.keys[0]]}.json"
        self.assertIn(first, res.written)
        self.assertIn(f"jobs/{SLUG}/038-{ids['lessons'][self.keys[-1]]}.hi.json", res.written)
        job = self.read(first)
        self.assertEqual(list(job)[0], "lesson_id")
        self.assertEqual(job["lesson_id"], ids["lessons"][self.keys[0]])
        # No video names a course (owner, 22 Dec 2026): library and course-only lessons alike.
        self.assertEqual((job["course_slug"], job["course_title"]), (SLUG, ""))
        own = self.read(f"jobs/{SLUG}/002-{ids['lessons'][self.keys[1]]}.json")
        self.assertTrue(self.keys[1].startswith(f"{SLUG}."))
        self.assertEqual(own["course_title"], "")
        self.assertEqual(job["course_url"], f"https://webmagicinformatica.com/courses/{SLUG}")
        self.assertEqual(job["lesson_title"], library.lesson_meta(self.keys[0])["title"])
        self.assertNotIn("hold", job)
        hi = self.read(first.replace(".json", ".hi.json"))
        self.assertEqual((list(hi)[0], hi["lesson_id"], hi["lang"]), ("lesson_id", job["lesson_id"], "hi"))
        self.assertEqual(self.root.joinpath("jobs/order.txt").read_text().splitlines()[-1], SLUG)
        self.assertIn("jobs/order.txt", res.written)
        self.assertEqual(len(res.unclaimed), 37)  # the claimed lesson isn't listed
        self.assertNotIn(self.keys[1], res.unclaimed)

        _, again = self.sync(ids)
        self.assertEqual((again.written, again.removed, again.english, again.hindi), ([], [], 0, 0))
        self.assertEqual(self.root.joinpath("jobs/order.txt").read_text().count(SLUG), 1)

    def test_lessons_that_have_their_videos_get_nothing(self):
        k0, k1, k2, k3 = self.keys[:4]
        flags = {
            k0: {"video": True, "pipeline": True, "hi": True},  # done
            k1: {"video": True, "pipeline": False},  # a video from elsewhere: Hindi can't go next to it
            k2: {"video": True, "pipeline": True},  # pipeline video, no Hindi, state doesn't know it
            k3: {"video": True, "pipeline": True},  # pipeline video in the state: Hindi only
        }
        ids = ids_for(self.keys, **flags)
        (self.root / "state" / "published.json").write_text(json.dumps({ids["lessons"][k3]: {"blob": True}}))
        _, res = self.sync(ids)
        names = "\n".join(res.written)
        for k in (k0, k1, k2):
            self.assertNotIn(ids["lessons"][k], names)
        self.assertEqual((res.english, res.hindi), (35, 35))
        self.assertIn(f"jobs/{SLUG}/004-{ids['lessons'][k3]}.json", res.written)  # the planner skips English
        self.assertIn(f"jobs/{SLUG}/004-{ids['lessons'][k3]}.hi.json", res.written)
        self.assertNotIn(k3, res.unclaimed)  # it has its video: no claim needed
        notes = "\n".join(res.notes)
        self.assertIn(f"`{k1}`: a Hindi track needs the pipeline's own English video", notes)
        self.assertIn(f"`{k2}`: its English video isn't in the renderer's state", notes)

    def test_a_lesson_queued_by_another_course_keeps_its_one_job(self):
        ids = ids_for(self.keys)
        shared = ids["lessons"][SHARED]
        other = self.root / "jobs" / "devsecops-secure-the-pipeline"
        other.mkdir()
        (other / f"002-{shared}.json").write_text('{"lesson_id": "%s"}\n' % shared)
        _, res = self.sync(ids)
        self.assertNotIn(shared, "\n".join(res.written))
        self.assertEqual(res.counts["queued elsewhere"], 1)
        self.assertIn("queued by `jobs/devsecops-secure-the-pipeline`", "\n".join(res.notes))

        # once it has its English video, the Hindi script goes next to that job
        ids["videos"][SHARED] = {"video": True, "pipeline": True, "hi": False, "claimed": False}
        _, res = self.sync(ids)
        self.assertEqual(res.written, [f"jobs/devsecops-secure-the-pipeline/002-{shared}.hi.json"])
        self.assertEqual(self.read(res.written[0])["lesson_id"], shared)
        self.assertEqual(self.read(f"jobs/devsecops-secure-the-pipeline/002-{shared}.json"), {"lesson_id": shared})

    def test_holds_are_kept_and_new_files_can_be_held(self):
        ids = ids_for(self.keys)
        _, res = self.sync(ids, hold=True)
        first = f"jobs/{SLUG}/001-{ids['lessons'][self.keys[0]]}.json"
        self.assertIs(self.read(first)["hold"], True)
        self.assertIs(self.read(first.replace(".json", ".hi.json"))["hold"], True)
        # the owner takes one hold out: a later sync (without --hold) leaves it out, and keeps the others
        job = self.read(first)
        job["hold"] = False
        (self.root / first).write_text(rs.dump(job), encoding="utf-8")
        _, res = self.sync(ids)
        self.assertEqual(res.written, [])
        self.assertIs(self.read(first)["hold"], False)
        second = f"jobs/{SLUG}/002-{ids['lessons'][self.keys[1]]}.json"
        self.assertIs(self.read(second)["hold"], True)

    def test_hindi_jobs_are_written_held_while_hindi_is_paused(self):
        ids = ids_for(self.keys)
        first = f"jobs/{SLUG}/001-{ids['lessons'][self.keys[0]]}.json"
        hi = first.replace(".json", ".hi.json")
        self.assertTrue(rs.LANGS_PAUSED)  # owner, 31 Dec 2026
        self.sync(ids)  # no --hold: the English job is released, the Hindi one held
        self.assertNotIn("hold", self.read(first))
        self.assertIs(self.read(hi)["hold"], True)
        # a Hindi job released by hand is held again by the next sync while Hindi is paused
        job = self.read(hi)
        del job["hold"]
        (self.root / hi).write_text(rs.dump(job), encoding="utf-8")
        _, res = self.sync(ids)
        self.assertIn(hi, res.written)
        self.assertIs(self.read(hi)["hold"], True)
        # turning Hindi back on is the one switch: holds are then kept as they are, new files follow --hold
        with mock.patch.object(rs, "LANGS_PAUSED", False):
            job["hold"] = False
            (self.root / hi).write_text(rs.dump(job), encoding="utf-8")
            _, res = self.sync(ids)
            self.assertIs(self.read(hi)["hold"], False)

    def test_a_released_job_stays_released_on_a_held_run(self):
        ids = ids_for(self.keys)
        self.sync(ids, hold=True)
        first = f"jobs/{SLUG}/001-{ids['lessons'][self.keys[0]]}.json"
        job = self.read(first)
        del job["hold"]  # released by deleting the key
        (self.root / first).write_text(rs.dump(job), encoding="utf-8")
        _, res = self.sync(ids, hold=True)
        self.assertEqual(res.written, [])
        self.assertNotIn("hold", self.read(first))

    def test_a_sample_job_with_the_same_id_is_reported_not_duplicated(self):
        ids = ids_for(self.keys)
        lid = ids["lessons"][self.keys[0]]
        sample = self.root / "jobs" / "_samples"
        sample.mkdir()
        (sample / f"001-{lid}.json").write_text('{"lesson_id": "%s"}\n' % lid)
        _, res = self.sync(ids)
        self.assertEqual(res.english, 37)
        self.assertNotIn(lid, "\n".join(res.written))
        self.assertIn("a sample job in `jobs/_samples`", "\n".join(res.notes))

    # -- labs (wm-lms LV-04) --------------------------------------------------------------------
    def lab_setup(self):
        """A temporary walkthrough script for the course's first lab; removed after the test."""
        from tools.curriculum import core
        key = rs.course_labs(library.load_course(SLUG))[0]
        meta = core.read_json(core.lab_dir(key) / "meta.json")
        p = core.lab_dir(key) / "video.json"
        self.assertFalse(p.exists(), "the test lab already has a script: pick another")
        sample = json.loads(Path(os.environ.get("RENDERER_DIR", "../wm-course-renderer"), "jobs", "_example",
                                 "lab-01-5d1c2b7a-3e4f-4a6b-9c8d-0e1f2a3b4c5d.json").read_text()) \
            if os.environ.get("RENDERER_DIR") else {"script": {"lines": [{"id": "a", "scene": "s", "text": "Hi."}]},
                                                    "scene_plan": {"scenes": [{"id": "s", "template": "bullets"}]}}
        body = {"kind": "lab", "lab_title": core.lab_video_title(meta["title"]), "script": sample["script"], "scene_plan": sample["scene_plan"]}
        p.write_text(json.dumps(body))
        self.addCleanup(p.unlink)
        site_key = f"{SLUG}.lab-{core.short_lab_key(SLUG, key)}"
        return key, site_key, str(uuid.uuid5(uuid.NAMESPACE_URL, site_key))

    def test_a_lab_with_a_script_and_no_video_gets_its_lab_job(self):
        key, site_key, lid = self.lab_setup()
        ids = {**ids_for(self.keys), "labs": {site_key: lid}, "lab_videos": {site_key: {"video": False}}}
        r, res = self.sync(ids)
        self.assertEqual(res.labs, 1)
        job = self.read(f"jobs/{SLUG}/lab-01-{lid}.json")
        self.assertEqual((job["kind"], job["lab_id"], job["course_slug"]), ("lab", lid, SLUG))
        self.assertNotIn("course_title", job)
        self.assertNotIn("youtube", job)
        self.assertFalse(job["lab_title"].startswith("Lab: "))
        self.assertIn(f"jobs/{SLUG}/lab-01-{lid}.json", res.written)
        self.assertTrue(rs.safe_path(f"jobs/{SLUG}/lab-01-{lid}.json"))
        # a second run changes nothing
        _, again = self.sync(ids)
        self.assertEqual((again.labs, [w for w in again.written if "/lab-" in w]), (0, []))

    def test_a_lab_that_has_its_video_or_no_flags_gets_nothing(self):
        key, site_key, lid = self.lab_setup()
        _, res = self.sync({**ids_for(self.keys), "labs": {site_key: lid}, "lab_videos": {site_key: {"video": True}}})
        self.assertEqual(res.labs, 0)
        self.assertEqual(res.lab_counts["lab has video"], 1)
        _, res = self.sync({**ids_for(self.keys), "labs": {site_key: lid}})  # an older site: no lab_videos
        self.assertEqual(res.labs, 0)
        self.assertTrue(any("lab_videos" in n or "which labs have a video" in n for n in res.notes))
        self.assertFalse(list((self.root / "jobs" / SLUG).glob("lab-*")))

    def test_a_lab_hindi_script_added_after_its_video_gets_only_the_hindi_job(self):
        from tools.curriculum import core
        key, site_key, lid = self.lab_setup()
        hi = core.lab_dir(key) / "video.hi.json"
        hi.write_text(json.dumps({"lang": "hi", "voice": "hm_psi", "script": {"lines": [{"id": "a", "text": "Namaste."}]}}))
        self.addCleanup(hi.unlink)
        en = f"jobs/{SLUG}/lab-01-{lid}.json"
        flags = {"video": True, "pipeline": True, "hi": False}
        # the English job is in the renderer already: the Hindi file goes next to it, English is left alone
        _, first = self.sync({**ids_for(self.keys), "labs": {site_key: lid}, "lab_videos": {site_key: {"video": False}}})
        (self.root / f"{en.removesuffix('.json')}.hi.json").unlink()
        before = (self.root / en).read_text()
        _, res = self.sync({**ids_for(self.keys), "labs": {site_key: lid}, "lab_videos": {site_key: flags}})
        self.assertEqual(res.labs, 0)
        self.assertEqual(self.read(f"jobs/{SLUG}/lab-01-{lid}.hi.json")["lab_id"], lid)
        self.assertEqual((self.root / en).read_text(), before)
        # a Hindi track that is attached, or an English video from elsewhere: nothing
        for f in ({**flags, "hi": True}, {**flags, "pipeline": False}):
            (self.root / f"{en.removesuffix('.json')}.hi.json").unlink(missing_ok=True)
            _, res = self.sync({**ids_for(self.keys), "labs": {site_key: lid}, "lab_videos": {site_key: f}})
            self.assertEqual(res.lab_counts["lab has video"], 1)
            self.assertFalse((self.root / f"{en.removesuffix('.json')}.hi.json").exists())
        # no English job and no published state: nothing (the English job would render it again)
        (self.root / en).unlink()
        _, res = self.sync({**ids_for(self.keys), "labs": {site_key: lid}, "lab_videos": {site_key: flags}})
        self.assertFalse(list((self.root / "jobs" / SLUG).glob("lab-*")))
        # published in the renderer's state: the English job comes back with its Hindi file (the planner skips English)
        (self.root / "state" / "published.json").write_text(json.dumps({lid: {"blob": True}}))
        _, res = self.sync({**ids_for(self.keys), "labs": {site_key: lid}, "lab_videos": {site_key: flags}})
        self.assertTrue((self.root / en).is_file())
        self.assertTrue((self.root / f"{en.removesuffix('.json')}.hi.json").is_file())

    def test_a_lab_sample_with_a_real_lab_id_blocks_only_that_lab(self):
        key, site_key, lid = self.lab_setup()
        sample = self.root / "jobs" / "_samples"
        sample.mkdir()
        (sample / f"lab-01-{lid}.json").write_text('{"kind": "lab", "lab_id": "%s"}\n' % lid)
        _, res = self.sync({**ids_for(self.keys), "labs": {site_key: lid}, "lab_videos": {site_key: {"video": False}}})
        self.assertEqual((res.labs, res.english), (0, 38))
        self.assertIn("a sample job in `jobs/_samples` has this lab id", "\n".join(res.notes))

    def test_publish_copies_only_job_files(self):
        ids = ids_for(self.keys)
        _, res = self.sync(ids)
        dest = fake_renderer(self.tmp / "fresh")
        manifest = {"written": res.written, "removed": []}
        paths = rs.apply_manifest(manifest, self.root, dest)
        self.assertEqual(len(paths), 77)  # 38 + 38 + order.txt
        self.assertEqual((dest / res.written[0]).read_text(), (self.root / res.written[0]).read_text())
        for bad in ("README.md", ".github/workflows/daily.yml", "jobs/../src/cli.js", "jobs/x/001-abc.json",
                    f"jobs/{SLUG}/../../src/x.json", "state/published.json"):
            with self.assertRaises(rs.SyncError):
                rs.apply_manifest({"written": [bad], "removed": []}, self.root, dest)
            with self.assertRaises(rs.SyncError):
                rs.apply_manifest({"written": [], "removed": [bad]}, self.root, dest)
        # a removed (renamed) file is deleted, a symlinked source refused
        old = dest / res.written[0]
        rs.apply_manifest({"written": [], "removed": [res.written[0]]}, self.root, dest)
        self.assertFalse(old.exists())
        # export copies the files out of the checkout; a planted symlink stops it and the publish
        out = self.tmp / "out"
        rs.export_files({"written": res.written}, self.root, out)
        self.assertEqual((out / res.written[2]).read_text(), (self.root / res.written[2]).read_text())
        link = self.root / res.written[1]
        link.unlink()
        link.symlink_to(self.root / "state" / "published.json")
        with self.assertRaises(rs.SyncError):
            rs.apply_manifest({"written": [res.written[1]], "removed": []}, self.root, dest)
        with self.assertRaises(rs.SyncError):
            rs.export_files({"written": [res.written[1]]}, self.root, self.tmp / "out2")
        # a symlinked folder in the fresh checkout (a planted branch) isn't written through
        course_dir = dest / "jobs" / SLUG
        shutil.rmtree(course_dir)
        course_dir.symlink_to(self.tmp)
        with self.assertRaises(rs.SyncError):
            rs.apply_manifest({"written": [res.written[2]], "removed": []}, out, dest)

    def test_a_changed_script_updates_its_job_and_a_reorder_renames_it(self):
        ids = ids_for(self.keys)
        self.sync(ids)
        lid = ids["lessons"][self.keys[0]]
        # an older job under another number, held, with stale text
        cur = self.root / "jobs" / SLUG / f"001-{lid}.json"
        job = json.loads(cur.read_text())
        job["hold"], job["lesson_title"] = True, "Old title"
        old = cur.with_name(f"009-{lid}.json")
        old.write_text(rs.dump(job))
        cur.unlink()
        cur.with_name(f"001-{lid}.hi.json").rename(old.with_name(f"009-{lid}.hi.json"))
        _, res = self.sync(ids)
        self.assertEqual(sorted(res.removed), [f"jobs/{SLUG}/009-{lid}.hi.json", f"jobs/{SLUG}/009-{lid}.json"])
        self.assertFalse(old.exists())
        new = self.read(f"jobs/{SLUG}/001-{lid}.json")
        self.assertEqual(new["lesson_title"], library.lesson_meta(self.keys[0])["title"])
        self.assertIs(new["hold"], True)
        self.assertEqual(res.english, 1)

    def test_courses_the_pipeline_skips(self):
        _, res = self.sync(None)
        self.assertEqual((res.skipped, res.written), ("not on the site yet", []))
        ids = ids_for(self.keys)
        ids["status"] = "ARCHIVED"
        _, res = self.sync(ids)
        self.assertIn("archived", res.skipped)
        self.assertFalse((self.root / "jobs" / SLUG).exists())
        ids = ids_for(self.keys[:-1])  # the last lesson isn't on the site yet
        _, res = self.sync(ids)
        self.assertEqual((res.english, res.counts["not on site"]), (37, 1))
        self.assertEqual(res.notes, [f"1 lesson(s) have no keyed lesson under this course on the site, so no job: "
                                     f"`{self.keys[-1]}` (not imported yet, or an older course copy without a key)"])
        _, res = self.sync(ids_for(self.keys[:30]))
        self.assertIn("`" + self.keys[30] + "`", res.notes[0])
        self.assertIn("and 3 more", res.notes[0])

    def test_the_sites_answer_is_checked(self):
        ok = ids_for(self.keys)
        for bad in (
            {**ok, "lessons": {self.keys[0]: "../../etc/passwd"}},
            {**ok, "slug": "other"},
            {k: v for k, v in ok.items() if k != "videos"},
            [],
        ):
            with self.assertRaises(rs.SyncError):
                rs.check_ids(SLUG, bad)
        upper = {**ok, "lessons": {self.keys[0]: ok["lessons"][self.keys[0]].upper()}}
        self.assertEqual(rs.check_ids(SLUG, upper)["lessons"][self.keys[0]], ok["lessons"][self.keys[0]])

    def test_fetch_sends_the_token_and_a_browser_like_agent(self):
        seen = {}

        class Answer(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        def urlopen(req, timeout):
            seen.update(url=req.full_url, headers=dict(req.header_items()))
            return Answer(b'{"slug": "x"}')

        with mock.patch.object(rs.urllib.request, "urlopen", urlopen):
            self.assertEqual(rs.fetch_ids(SLUG, "secret"), {"slug": "x"})
        self.assertTrue(seen["url"].endswith(f"/api/content-library/courses/{SLUG}/ids"))
        self.assertEqual(seen["headers"]["X-content-token"], "secret")
        self.assertTrue(seen["headers"]["User-agent"].startswith("Mozilla/5.0"))

        def refuse(code):
            def f(req, timeout):
                raise urllib.error.HTTPError(req.full_url, code, "x", {}, io.BytesIO(b""))
            return f

        with mock.patch.object(rs.urllib.request, "urlopen", refuse(404)):
            self.assertIsNone(rs.fetch_ids(SLUG, "secret"))
        for code in (401, 500):
            with mock.patch.object(rs.urllib.request, "urlopen", refuse(code)), self.assertRaises(rs.SyncError) as e:
                rs.fetch_ids(SLUG, "secret")
            self.assertNotIn("secret", str(e.exception))

    def test_without_the_token_nothing_is_written(self):
        out_file = self.tmp / "out"
        with mock.patch.dict(os.environ, {"LMS_CONTENT_TOKEN": "", "GITHUB_OUTPUT": str(out_file), "GITHUB_STEP_SUMMARY": ""}), \
                mock.patch.object(rs, "fetch_ids", side_effect=AssertionError("must not call the site")):
            with redirect_stdout(io.StringIO()):
                code = rs.main(["--renderer", str(self.root), "--courses", SLUG])
        self.assertEqual(code, 0)
        self.assertEqual(out_file.read_text(), "changed=false\n")
        self.assertFalse((self.root / "jobs" / SLUG).exists())

    def test_main_reports_a_change_and_never_prints_the_token(self):
        ids_file = self.tmp / "ids.json"
        ids_file.write_text(json.dumps({SLUG: ids_for(self.keys)}))
        out_file, summary = self.tmp / "out", self.tmp / "summary.md"
        with mock.patch.dict(os.environ, {"LMS_CONTENT_TOKEN": "wmc_secret", "GITHUB_OUTPUT": str(out_file), "GITHUB_STEP_SUMMARY": ""}), \
                mock.patch.object(rs, "validate", return_value=[]):
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = rs.main(["--renderer", str(self.root), "--courses", SLUG, "--ids-file", str(ids_file),
                                "--summary-file", str(summary), "--pr-body", str(self.tmp / "pr.md"),
                                "--manifest", str(self.tmp / "manifest.json")])
        self.assertEqual(code, 0)
        self.assertEqual(out_file.read_text(), "changed=true\n")
        text = summary.read_text()
        self.assertIn(f"| `{SLUG}` | 38 | 38 | 38 | 0 | 0 |", text)
        self.assertIn("claim_video_lessons", text)
        self.assertNotIn("wmc_secret", text + buf.getvalue())
        public = (self.tmp / "pr.md").read_text()
        self.assertIn(f"| `{SLUG}` | 38 | 38 |", public)
        self.assertNotIn("claim", public.lower())  # private details stay in the private run
        self.assertNotIn("wm-lms", public)
        self.assertEqual(len(json.loads((self.tmp / "manifest.json").read_text())["written"]), 77)
        for f in (self.root / "jobs").rglob("*.json"):
            self.assertNotIn("wmc_secret", f.read_text())

        # a validate-jobs problem: reported, nothing proposed, the run fails
        with mock.patch.dict(os.environ, {"GITHUB_OUTPUT": str(out_file), "GITHUB_STEP_SUMMARY": ""}), \
                mock.patch.object(rs, "validate", return_value=["fail: jobs/x.json"]), \
                mock.patch.object(rs, "english_job", side_effect=lambda *a, **k: {"lesson_id": k["lesson_id"], "changed": 1}):
            out_file.write_text("")
            with redirect_stdout(io.StringIO()):
                code = rs.main(["--renderer", str(self.root), "--courses", SLUG, "--ids-file", str(ids_file)])
        self.assertEqual(code, 1)
        self.assertEqual(out_file.read_text(), "changed=false\n")

    def test_fetch_ids_writes_the_answers_and_the_sync_reads_them_without_the_token(self):
        out = self.tmp / "ids.json"
        answer = ids_for(self.keys)
        with mock.patch.dict(os.environ, {"LMS_CONTENT_TOKEN": "wmc_secret", "GITHUB_STEP_SUMMARY": "", "GITHUB_OUTPUT": ""}), \
                mock.patch.object(rs, "fetch_ids", side_effect=lambda slug, token: answer if slug == SLUG else None) as f:
            with redirect_stdout(io.StringIO()):
                self.assertEqual(rs.main(["--courses", SLUG, "--fetch-ids", str(out)]), 0)
        f.assert_called_once_with(SLUG, "wmc_secret")
        self.assertEqual(json.loads(out.read_text()), {SLUG: answer})
        self.assertNotIn("wmc_secret", out.read_text())
        with mock.patch.dict(os.environ, {"LMS_CONTENT_TOKEN": "", "GITHUB_STEP_SUMMARY": "", "GITHUB_OUTPUT": ""}), \
                mock.patch.object(rs, "validate", return_value=[]):
            with redirect_stdout(io.StringIO()):
                self.assertEqual(rs.main(["--renderer", str(self.root), "--courses", SLUG, "--ids-file", str(out)]), 0)
        self.assertEqual(len(list((self.root / "jobs" / SLUG).glob("*.json"))), 76)
        # no ids file (the fetch step was skipped for want of the token): nothing to do
        with mock.patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": "", "GITHUB_OUTPUT": ""}):
            with redirect_stdout(io.StringIO()):
                self.assertEqual(rs.main(["--renderer", str(self.root), "--all", "--ids-file", str(self.tmp / "none.json")]), 0)

    def test_the_pack_holds_only_what_the_sync_reads(self):
        import tarfile

        out = self.tmp / "lib.tar.gz"
        n = rs.pack_library([SLUG], out)
        with tarfile.open(out) as tar:
            names = tar.getnames()
        self.assertEqual(len(names), n)
        self.assertIn("tools/renderer_sync.py", names)
        self.assertIn(f"courses/{SLUG}.yaml", names)
        self.assertIn(f"lessons/{self.keys[0]}/video.json", names)
        self.assertIn(f"lessons/{self.keys[0]}/video.hi.json", names)
        self.assertIn(f"lessons/{self.keys[0]}/meta.json", names)
        self.assertFalse([x for x in names if x.endswith(("lesson.md", "guide.md", "guide.html", "quiz.json")) or x.startswith(("state/", "generator/"))])
        # labs (LV-04): only their meta.json and walkthrough scripts, never the guides
        self.assertFalse([x for x in names if x.startswith("labs/") and not x.endswith(("/meta.json", "/video.json", "/video.hi.json"))])
        self.assertFalse([x for x in names if x.startswith("lessons/azure-foundation.")])  # other courses' lessons
        # and the sync runs from it
        lib = self.tmp / "lib"
        with tarfile.open(out) as tar:
            tar.extractall(lib, filter="data")
        ids_file = self.tmp / "ids.json"
        ids_file.write_text(json.dumps({SLUG: ids_for(self.keys)}))
        import subprocess, sys
        p = subprocess.run([sys.executable, "-m", "tools.renderer_sync", "--renderer", str(self.root), "--courses", SLUG,
                            "--ids-file", str(ids_file)], cwd=lib, capture_output=True, text=True,
                           env={"PATH": os.environ["PATH"]})
        self.assertIn(f"| `{SLUG}` | 38 | 38 |", p.stdout, p.stderr[-2000:])

    def test_the_renderer_code_gets_only_path(self):
        seen = {}

        def run(cmd, **kw):
            seen.update(kw["env"])
            return mock.Mock(returncode=0, stdout="")

        with mock.patch.dict(os.environ, {"LMS_CONTENT_TOKEN": "wmc_secret", "GITHUB_ENV": "/x", "GITHUB_OUTPUT": "/y"}), \
                mock.patch.object(rs.subprocess, "run", run):
            self.assertEqual(rs.validate(rs.Renderer.load(self.root), ["jobs/x/001-a.json"]), [])
        self.assertEqual(list(seen), ["PATH"])

    def test_unknown_courses_are_refused(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(rs.main(["--renderer", str(self.root), "--courses", "no-such-course"]), 2)


@unittest.skipUnless(os.environ.get("RENDERER_DIR"), "needs a renderer checkout in RENDERER_DIR (CI has one)")
class RendererValidateTest(unittest.TestCase):
    """The files the sync writes pass the real renderer's `validate-jobs --strict`."""

    def test_written_jobs_pass_validate_jobs(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        root = fake_renderer(tmp / "r", real=Path(os.environ["RENDERER_DIR"]).resolve())
        keys = [k for k in rs.course_lessons(library.load_course(SLUG)) if k]
        r = rs.Renderer.load(root)
        res = rs.sync_course(r, SLUG, rs.check_ids(SLUG, ids_for(keys)), hold=True)
        self.assertEqual(rs.validate(r, res.written), [])
        # a duplicate lesson id across folders is caught
        first = next(root.joinpath("jobs", SLUG).glob("001-*[0-9a-f].json"))
        dup = root / "jobs" / "zz-other"
        dup.mkdir()
        job = json.loads(first.read_text())
        job["course_slug"] = "zz-other"
        (dup / first.name).write_text(rs.dump(job))
        self.assertTrue(any("also used by" in p or p.startswith("fail:") for p in rs.validate(r, [])))


if __name__ == "__main__":
    unittest.main()
