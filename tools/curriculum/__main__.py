"""Curriculum generator: python3 -m tools.curriculum <command> ...   (run from the wm-content repository root)

  from-sample <slug> [--force]            approved sample Markdown (generator/inputs/SAMPLE-<slug>.md)
                                           -> courses/<slug>.yaml (no API)
  outline <slug> [--force] [--dry-run]     detailed outline -> courses/<slug>.yaml, lesson and lab meta files
  content <slug> [--only k1,k2] [--force] [--batch] [--concurrency 4] [--dry-run]
                                           lessons/<key>/{lesson.md,video.json}, section quizzes, lab guides
  mock <slug> [--dry-run] [--no-link-check] a certification's mock-test pack -> mock-tests/<cert-slug>.json, from the
                                           pack spec generator/inputs/mock-tests/<slug>.json and the exam guide
  check <slug>                             re-check what is on disk (validate-jobs --strict, quiz and lab checks)
  report <slug>                            courses/<slug>/reports/REPORT.md (counts, failures, tokens and cost)
  build-bundle <slug> [--out PATH] [--built YYYY-MM-DD]
                                           the LMS importer's bundle (default build/bundles/<slug>.json)
  build-azure [--out DIR]                  page.json, labs.json, quizzes.json for wm-lms update_azure_foundation
                                           (default build/azure_foundation/)

Every command takes --renderer PATH: a wm-course-renderer checkout (script guide and validate-jobs). Default:
RENDERER_DIR, then .renderer/, then ../wm-course-renderer.

The API key is read only from the ANTHROPIC_API_KEY environment variable. Without it, outline and content
stop with a message; --dry-run writes the prompts to courses/<slug>/_dry-run/ and prints a cost estimate.
--only takes lesson keys (gh-actions.07), quiz:NN or lab:NN-K.
"""

from __future__ import annotations

import argparse
import sys

from .core import OutlineError


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python3 -m tools.curriculum", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--renderer", default="", help="path to a wm-course-renderer checkout")
    sub = p.add_subparsers(dest="cmd", required=True)
    _add = sub.add_parser
    sub.add_parser = lambda name, **kw: _add(name, parents=[common], **kw)  # every command takes --renderer

    a = sub.add_parser("from-sample")
    a.add_argument("slug")
    a.add_argument("--force", action="store_true")

    a = sub.add_parser("outline")
    a.add_argument("slug")
    a.add_argument("--force", action="store_true")
    a.add_argument("--dry-run", action="store_true")

    a = sub.add_parser("content")
    a.add_argument("slug")
    a.add_argument("--only", default="")
    a.add_argument("--force", action="store_true")
    a.add_argument("--batch", action="store_true")
    a.add_argument("--concurrency", type=int, default=4)
    a.add_argument("--dry-run", action="store_true")

    a = sub.add_parser("mock")
    a.add_argument("slug")
    a.add_argument("--dry-run", action="store_true")
    a.add_argument("--no-link-check", action="store_true")

    for name in ("check", "report"):
        a = sub.add_parser(name)
        a.add_argument("slug")

    a = sub.add_parser("build-bundle")
    a.add_argument("slug")
    a.add_argument("--out", default="")
    a.add_argument("--built", default="", help="the bundle's build date (default today)")

    a = sub.add_parser("build-azure")
    a.add_argument("--out", default="")

    args = p.parse_args(argv)
    if args.renderer:
        from pathlib import Path

        from . import core

        core.RENDERER = Path(args.renderer).expanduser()
    try:
        if args.cmd == "from-sample":
            from .stages import from_sample

            from_sample(args.slug, force=args.force)
        elif args.cmd == "outline":
            from .stages import outline_stage

            outline_stage(args.slug, force=args.force, dry_run=args.dry_run)
        elif args.cmd == "content":
            from .stages import content_stage

            only = {x.strip() for x in args.only.replace(" ", ",").split(",") if x.strip()} or None
            res = content_stage(args.slug, only=only, force=args.force, batch=args.batch, concurrency=args.concurrency, dry_run=args.dry_run)
            if res["failures"]:
                print(f"{len(res['failures'])} item(s) failed; see courses/{args.slug}/reports/failures.json")
                return 3
        elif args.cmd == "mock":
            from .llm import GenerationError
            from .mock import mock_stage

            try:
                mock_stage(args.slug, dry_run=args.dry_run, check_urls=not args.no_link_check)
            except GenerationError as e:
                print(f"error: {e}", file=sys.stderr)
                return 3
        elif args.cmd == "check":
            from .stages import check_stage

            return 1 if check_stage(args.slug) else 0
        elif args.cmd == "report":
            from .stages import report_stage

            report_stage(args.slug)
        elif args.cmd == "build-bundle":
            from .bundle import write_bundle

            write_bundle(args.slug, args.out or None, args.built or None)
        elif args.cmd == "build-azure":
            from .bundle import write_azure

            write_azure(args.out or None)
    except OutlineError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
