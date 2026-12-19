#!/usr/bin/env python3
"""Proof for the move from wm-lms (P10-10): what this library builds equals what wm-lms holds today.

    python3 tools/check_bundles.py --lms ../wm-lms

- Every course in wm-lms `backend/app/scripts/data/outlines/<slug>.json`: `build-bundle <slug>` from the library
  must equal it as JSON. The only field left out is `built` (the day a bundle was built).
- Azure Foundation: `build-azure` must equal `backend/app/scripts/data/azure_foundation/{page,labs,quizzes}.json`
  as JSON (and the script says whether the bytes are the same too).

Prints one line per file and the first differences; exit code 1 when anything differs. Run it while wm-lms still
holds the files (until P10-11 removes them); tools/tests/test_library.py runs it when WM_LMS_DIR is set.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from tools.curriculum import bundle  # noqa: E402
from tools.curriculum.core import read_json  # noqa: E402

IGNORED = ("built",)


def differences(a, b, path: str = "", out: list | None = None, limit: int = 10) -> list[str]:
    """Where two JSON values differ (at most `limit` paths)."""
    out = [] if out is None else out
    if len(out) >= limit:
        return out
    if type(a) is not type(b):
        out.append(f"{path or '/'}: {type(a).__name__} vs {type(b).__name__}")
    elif isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{path}/{k}: only in {'the library' if k in a else 'wm-lms'}")
            else:
                differences(a[k], b[k], f"{path}/{k}", out, limit)
    elif isinstance(a, list):
        if len(a) != len(b):
            out.append(f"{path}: {len(a)} items vs {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            differences(x, y, f"{path}[{i}]", out, limit)
    elif a != b:
        out.append(f"{path}: {str(a)[:60]!r} vs {str(b)[:60]!r}")
    return out[:limit]


def check(lms: Path, log=print) -> dict[str, list[str]]:
    """{name: differences} for every bundle and Azure file wm-lms has (empty list = equal)."""
    results: dict[str, list[str]] = {}
    outlines = lms / "backend" / "app" / "scripts" / "data" / "outlines"
    for p in sorted(outlines.glob("*.json")):
        slug = p.stem
        want = read_json(p)
        try:
            got = json.loads(json.dumps(bundle.build_bundle(slug, built=want.get("built"))))
        except Exception as e:  # a course missing from the library, or broken
            results[f"outlines/{slug}.json"] = [f"build-bundle failed: {e}"]
            continue
        for k in IGNORED:
            got.pop(k, None), want.pop(k, None)
        results[f"outlines/{slug}.json"] = differences(got, want)
    az = lms / "backend" / "app" / "scripts" / "data" / "azure_foundation"
    if az.is_dir():
        files = bundle.build_azure()
        for name, data in files.items():
            raw = (az / name).read_text(encoding="utf-8")
            diffs = differences(json.loads(json.dumps(data)), json.loads(raw))
            results[f"azure_foundation/{name}"] = diffs
            if not diffs and bundle.azure_file_text(name, data) != raw:
                log(f"note: azure_foundation/{name} is equal as JSON but formatted differently")
    for name, diffs in results.items():
        log(f"{'same' if not diffs else 'DIFFERENT'}: {name}")
        for d in diffs:
            log(f"    {d}")
    return results


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--lms", required=True, help="a wm-lms checkout")
    a = p.parse_args(argv)
    results = check(Path(a.lms).expanduser().resolve())
    bad = [k for k, v in results.items() if v]
    print(f"{len(results)} file(s) compared, {len(bad)} different")
    return 1 if bad or not results else 0


if __name__ == "__main__":
    sys.exit(main())
