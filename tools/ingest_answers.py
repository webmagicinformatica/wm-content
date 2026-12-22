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


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("slug")
    ap.add_argument("items", nargs="*", help="lesson:<key>, quiz:NN or lab:NN-K (default: every item with an answer)")
    ap.add_argument("--check-only", action="store_true", help="report problems, write nothing")
    ap.add_argument("--force", action="store_true", help="also re-save items that are already written")
    args = ap.parse_args(argv)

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
