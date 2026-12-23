"""Save hand-written answers to the generator's prompts, through the generator's own checks and save code.

The owner chose (22 Dec 2026) to have some courses written in Claude sessions instead of by the paid API. The
content stage's dry run writes one prompt per item to `courses/<slug>/_dry-run/` (lesson_<key>.txt, quiz_NN.txt,
lab_NN-K.txt). A writer answers a prompt exactly as the API would, in the same format:

- a lesson or a quiz: the JSON object of the item's schema (tools/curriculum/schemas.py), saved as
  `courses/<slug>/_answers/lesson_<key>.json` or `quiz_NN.json`;
- a lab: the Markdown guide, saved as `courses/<slug>/_answers/lab_NN-K.md`.

This tool runs the same checks an API answer gets (renderer `validate-jobs --strict`, style, quiz and lab checks)
and, when an answer passes, writes lesson.md, video.json, meta.json, quiz and lab files exactly as the content
stage does. A failing answer is reported and nothing is written for it. Nothing here calls the API.

    python3 tools/ingest_answers.py <slug> [item ...]     # items like lesson:core-obs.01 quiz:01 lab:03-1; default all
    python3 tools/ingest_answers.py <slug> --check-only    # report problems, write nothing
    python3 tools/ingest_answers.py <slug> --mock          # mock-test parts (below), then the pack when all exist

Mock tests: the `mock` stage's dry run writes `mock_Domain_N_examE.txt`. Answer each with the MOCK_SCHEMA JSON
(`{"questions": [...]}`) in `courses/<slug>/_answers/mock_Domain_N_examE.json`. Each part gets the stage's own checks
(exam 2 is checked against exam 1 of the same domain for repeats) and is saved under `mock-tests/parts/<cert>/`, where
the stage itself would read it without an API call. When every part exists, the pack is assembled exactly as the
stage does (questions mixed, options shuffled, dead reference links dropped) into `mock-tests/<cert>.json`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import course_dir, lesson_dir, load_outline, read_json, write_json  # noqa: E402
from tools.curriculum.stages import ContentRun, plan_content  # noqa: E402
from tools.curriculum import mock as mockmod  # noqa: E402


class _NoClient:
    """ContentRun needs a client only to retry live; hand-written answers are never retried through the API."""
    dry_run = True

    def run(self, call):  # pragma: no cover - never called with retry_live=False
        raise RuntimeError("the API is not used for hand-written answers")


def answer_path(slug: str, kind: str, spec: dict) -> Path:
    base = course_dir(slug) / "_answers"
    if kind == "lesson":
        return base / f"lesson_{spec['ref'].key}.json"
    if kind == "quiz":
        return base / f"quiz_{spec['section']:02d}.json"
    return base / f"lab_{spec['section']:02d}-{spec['lab']}.md"


def ingest_mock(slug: str, *, force: bool = False, check_urls: bool = True, domain: int | None = None) -> int:
    spec = mockmod.load_spec(slug)
    cert = spec["certification_slug"]
    k = len(spec["exams"])
    bad = 0
    by_domain: dict[str, list[dict]] = {}
    for di, d in enumerate(spec["domains"], start=1):
        if domain and di != domain:
            continue
        done: list[dict] = []
        for e in range(1, k + 1):
            part = mockmod.part_path(cert, d, e)
            ans = course_dir(slug) / "_answers" / f"mock_{d['section'].replace(' ', '_')}_exam{e}.json"
            if part.exists() and not force:
                done += read_json(part)
                continue
            if not ans.exists():
                print(f"no answer yet: {ans.name}")
                bad += 1
                break
            try:
                qs = mockmod.repair(json.loads(ans.read_text(encoding="utf-8"))["questions"])
                problems = mockmod.domain_problems(qs, spec, d, e, done)
            except (ValueError, KeyError, TypeError) as err:
                qs, problems = [], [f"cannot read the answer: {err}"]
            if problems:
                bad += 1
                print(f"PROBLEMS {ans.name}:")
                for x in problems:
                    print(f"  - {x}")
                break
            part.parent.mkdir(parents=True, exist_ok=True)
            write_json(part, qs)
            print(f"saved: {part.relative_to(ROOT)} ({len(qs)} questions)")
            done += qs
        else:
            by_domain[d["name"]] = done
    if domain:
        print(f"domain {domain}: {'ok' if not bad else 'not done'}")
        return 1 if bad else 0
    if bad or len(by_domain) != len(spec["domains"]):
        print(f"{slug}: mock parts incomplete ({bad} problem(s) or missing)")
        return 1
    pack = mockmod.assemble(spec, by_domain)
    dropped = mockmod.check_links(pack, spec["guide_reference"], log=print) if check_urls else []
    out = mockmod.OUT_DIR / f"{cert}.json"
    write_json(out, pack)
    n = sum(len(x["questions"]) for x in pack["exams"])
    report = [f"# Mock tests: {cert}", "", f"- Written in a Claude session (no API) from `{mockmod.spec_path(slug).relative_to(ROOT)}` and the exam guide; saved by `tools/ingest_answers.py --mock` with the mock stage's checks.",
              f"- {len(pack['exams'])} exams, {n} questions.",
              f"- Reference links dropped as unreachable ({len(dropped)}):"] + [f"  - {u}" for u in dropped]
    (mockmod.OUT_DIR / "reports" / f"{cert}.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}: {n} questions")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("slug")
    ap.add_argument("items", nargs="*", help="lesson:<key>, quiz:NN or lab:NN-K (default: every item with an answer)")
    ap.add_argument("--check-only", action="store_true", help="report problems, write nothing")
    ap.add_argument("--force", action="store_true", help="also re-save items that are already written")
    ap.add_argument("--mock", action="store_true", help="save mock-test parts and assemble the pack")
    ap.add_argument("--domain", type=int, help="with --mock: only this domain's parts (1-based); no pack")
    ap.add_argument("--no-url-check", action="store_true", help="with --mock: don't drop unreachable reference links")
    args = ap.parse_args(argv)
    if args.mock:
        return ingest_mock(args.slug, force=args.force, check_urls=not args.no_url_check, domain=args.domain)

    outline = load_outline(args.slug)
    only = set(args.items) or None
    items = plan_content(outline, only=only, force=args.force)
    run = ContentRun(outline, _NoClient(), log=print)
    ok = bad = missing = 0
    for kind, spec in items:
        p = answer_path(args.slug, kind, spec)
        if not p.exists():
            missing += 1
            continue
        text = p.read_text(encoding="utf-8")
        try:
            problems, art = run.check(kind, spec, text)
        except (json.JSONDecodeError, KeyError, ValueError, TypeError) as e:
            problems, art = [f"cannot read the answer: {e}"], None
        if problems:
            bad += 1
            print(f"PROBLEMS {spec['item']} ({p.name}):")
            for x in problems:
                print(f"  - {x}")
            continue
        ok += 1
        if args.check_only:
            print(f"ok (not saved): {spec['item']}")
            continue
        run.save(kind, spec, art)
        if kind == "lesson":
            meta_p = lesson_dir(spec["ref"].key) / "meta.json"
            meta = read_json(meta_p)
            meta.pop("model", None)  # written in a session, not by an API model
            meta["written_in"] = "claude-session"
            write_json(meta_p, meta)
        print(f"saved: {spec['item']}")
    print(f"{args.slug}: {ok} ok, {bad} with problems, {missing} without an answer yet")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
