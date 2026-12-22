"""Mock-test question bank for a certification, written by the Claude API in wm-lms's format (wm-lms docs/mock-tests.md).

  python3 -m tools.curriculum mock <course-slug> [--batch] [--dry-run]

Reads the hand-written pack spec generator/inputs/mock-tests/<course-slug>.json (certification slug, exam code,
duration, certification facts, domains with weights and questions per exam) and the course's official exam guide
(generator/inputs/exam-guides/<course-slug>.md). One call per domain writes that domain's questions for every
practice exam, so the exams don't repeat each other. Answers are checked (counts, options, answer positions,
reference hosts), failing domains are retried once with the problems as feedback, reference links are checked, and
the pack is written to mock-tests/<certification-slug>.json. Copy it to wm-lms
backend/app/scripts/data/mock_tests/ and import it there (import_mock_tests).
"""

from __future__ import annotations

import json
import random
import re
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

from .core import INPUTS, MODEL, ROOT, UsageLog, load_outline, read_json, totals, write_json
from .llm import Call, Client, GenerationError, print_estimate
from .prompts import exam_guide, stable_json
from .schemas import BANNED_OPTIONS, LETTER_REF, I, S, obj

OUT_DIR = ROOT / "mock-tests"

MOCK_RULES = """You write certification practice exams for WebMagic Informatica (webmagicinformatica.com). Learners use them to check they are ready for the real exam, so the questions must be accurate, current and as close as possible to the real exam's style.

Accuracy matters most.
- Teach to the official exam guide that follows: use its product names exactly (including the renamed ones) and its objectives. Several products in it may be newer than what you know: write about them from the guide and general, well-established principles, and never invent console paths, flags, limits, quotas, prices or version numbers. A question must not depend on a detail you are not sure is current.
- Exactly one defensible answer for a single-answer question, and exactly the stated number for a multiple-answer question. A wrong option must be wrong for a reason the explanation can state, not merely less good in a way experts would argue about.
- References: 1 to 3 official documentation pages per question, from the sources the request names (the vendor's own documentation and the specification sites of open protocols). Use only URLs you are confident exist; prefer a section's overview page over a deep link you are unsure of. Never link to blogs, forums or third-party courses.

Style of the real exam.
- Scenario questions: 2 to 5 sentences about a company or team, its requirements and constraints (cost, latency, security, compliance, scale, operational effort), then a question such as "What should you do?", "Which approach should you recommend?" or "What is the most likely cause?". Some shorter questions are fine, but avoid pure definitions.
- Single-answer questions have exactly 4 options. Multiple-answer questions have exactly 5 options, 2 correct, `choose` is 2 and the prompt ends with "(Choose two.)". About 1 question in 6 is multiple-answer.
- Options are all plausible, parallel in grammar and similar in length and detail; the right one must not be the longest or most specific. No "all of the above", "none of the above" or combined options. Don't refer to options by letter: they are shuffled afterwards.
- `correct` holds 0-based option indexes.
- The explanation (Markdown, 3 to 6 sentences or a short list) says why the right answer is right, then why each tempting wrong option is wrong, naming them by content, not by letter.
- Markdown is allowed in prompts, options and explanations: `code`, **bold**, short fenced code blocks when a question is about code or configuration.
- Plain English for an international audience. No exclamation marks, no hype. Use example.com, `my-project`, `support-agent` and similar for names; never real account ids, keys or hostnames.
"""

MOCK_SCHEMA = obj({
    "questions": {"type": "array", "items": obj({
        "exam": I,
        "objective": S,
        "type": {"type": "string", "enum": ["single", "multiple"]},
        "prompt": S,
        "options": {"type": "array", "items": S},
        "correct": {"type": "array", "items": I},
        "explanation": S,
        "references": {"type": "array", "items": obj({"title": S, "url": S})},
    })},
})


def spec_path(slug: str) -> Path:
    return INPUTS / "mock-tests" / f"{slug}.json"


def load_spec(slug: str) -> dict:
    p = spec_path(slug)
    if not p.exists():
        raise SystemExit(f"no pack spec: {p.relative_to(ROOT)} (hand-write it from the official exam guide first)")
    spec = read_json(p)
    for key in ("certification_slug", "exam_code", "duration_minutes", "exams", "domains", "allowed_reference_hosts", "guide_reference"):
        if key not in spec:
            raise SystemExit(f"{p.name}: missing {key!r}")
    return spec


def system_blocks(slug: str) -> list[dict]:
    guide = exam_guide(slug)
    if not guide:
        raise SystemExit(f"no exam guide for {slug} in generator/inputs/exam-guides/")
    return [{"type": "text", "text": f"{MOCK_RULES}\n<exam_guide>\n{guide}\n</exam_guide>", "cache_control": {"type": "ephemeral"}}]


def lesson_titles(outline: dict, domain: dict) -> list[str]:
    """The course's lessons tagged with this domain (their exam tags start with the domain's section number), so the
    questions use the course's vocabulary. Missing tags give an empty list, which is fine."""
    num = re.sub(r"\D", "", domain.get("section", ""))
    out = []
    for section in outline.get("sections", []):
        for lesson in section.get("lessons", []):
            tags = [str(t) for t in lesson.get("exam") or []]
            if num and any(t.split(".")[0].lstrip("Dd") == num or t.startswith(f"D{num}") for t in tags):
                out.append(lesson.get("title", ""))
    return [t for t in out if t]


def domain_prompt(spec: dict, domain: dict, exam: int, titles: list[str], earlier: list[dict], feedback: list[str] | None = None) -> str:
    n = domain["per_exam"]
    lines = [
        f"Write the questions for the domain \"{domain['name']}\" ({domain['section']} of the exam guide, about {domain['weight']}% of the exam) "
        f"for practice exam {exam} of {len(spec['exams'])}: exactly {n} questions, each with `exam` set to {exam}.",
        f"Cover every objective and consideration of {domain['section']}, in proportion to how much it matters; set `objective` to the guide's objective number and a few words (for example \"3.2 RAG pipelines\").",
        "No two questions may test the same fact.",
        f"About {max(1, round(n / 6))} of the {n} questions are multiple-answer (Choose two.).",
        f"Only reference hosts: {', '.join(spec['allowed_reference_hosts'])}.",
    ]
    if spec.get("reference_sources"):
        lines.append(f"Reference sources for this exam: {spec['reference_sources']}.")
    if titles:
        lines.append("The course these exams accompany teaches this domain in these lessons (use their vocabulary; don't name them): " + "; ".join(titles))
    if earlier:
        lines.append("These questions are already in the other practice exams. Don't repeat their scenarios or the facts they test; take different angles:\n- "
                     + "\n- ".join(f"[{q.get('objective', '')}] {q['prompt'][:220]}" for q in earlier))
    if feedback:
        lines.append("A previous attempt had these problems; fix all of them:\n- " + "\n- ".join(feedback))
    return "\n".join(lines)


def _host_ok(url: str, hosts: list[str]) -> bool:
    try:
        u = urlparse(url)
    except ValueError:
        return False
    host = (u.hostname or "").lower()
    return u.scheme == "https" and any(host == h or host.endswith("." + h) for h in hosts)


def repair(questions: list[dict]) -> list[dict]:
    """Fixes a question whose shape is unambiguous but mislabelled: marked multiple-answer with 4 options and 1
    correct (a single-answer question), or marked single-answer with 5 options and 2 correct (Choose two)."""
    out = []
    for q in questions:
        q = dict(q)
        opts, correct = q.get("options") or [], q.get("correct") or []
        if q.get("type") == "multiple" and len(opts) == 4 and len(correct) == 1:
            q["type"] = "single"
            q["prompt"] = str(q.get("prompt", "")).replace("(Choose two.)", "").rstrip()
        elif q.get("type") == "single" and len(opts) == 5 and len(correct) == 2:
            q["type"] = "multiple"
            if not str(q.get("prompt", "")).rstrip().endswith("(Choose two.)"):
                q["prompt"] = str(q.get("prompt", "")).rstrip() + " (Choose two.)"
        out.append(q)
    return out


def part_path(cert: str, domain: dict, exam: int) -> Path:
    return OUT_DIR / "parts" / cert / f"{domain['section'].replace(' ', '-').lower()}-exam{exam}.json"


def domain_problems(questions: list[dict], spec: dict, domain: dict, exam: int, earlier: list[dict] = ()) -> list[str]:
    """What is wrong with one domain's questions for one exam (empty list: good)."""
    errs: list[str] = []
    n = domain["per_exam"]
    if len(questions) != n:
        errs.append(f"expected exactly {n} questions, got {len(questions)}")
    if any(q.get("exam") != exam for q in questions):
        errs.append(f"every question needs `exam` set to {exam}")
    seen: set[str] = {str(q.get("prompt", "")).strip().lower() for q in earlier}
    longest_right = 0
    singles = 0
    for i, q in enumerate(questions, start=1):
        at = f"question {i}"
        prompt = str(q.get("prompt", "")).strip()
        opts = [str(o).strip() for o in q.get("options") or []]
        correct = q.get("correct") or []
        if not prompt:
            errs.append(f"{at}: empty prompt")
        if prompt.lower() in seen:
            errs.append(f"{at}: repeats an earlier question")
        seen.add(prompt.lower())
        if q.get("type") == "multiple":
            if len(opts) != 5 or len(correct) != 2:
                errs.append(f"{at}: a multiple-answer question has 5 options and 2 correct")
            if not prompt.endswith("(Choose two.)"):
                errs.append(f"{at}: a multiple-answer prompt ends with \"(Choose two.)\"")
        else:
            singles += 1
            if len(opts) != 4 or len(correct) != 1:
                errs.append(f"{at}: a single-answer question has 4 options and 1 correct")
        if any(not isinstance(c, int) or not 0 <= c < len(opts) for c in correct) or len(set(correct)) != len(correct):
            errs.append(f"{at}: 'correct' must list different, valid 0-based indexes")
            continue
        if len({o.lower() for o in opts}) != len(opts) or any(not o for o in opts):
            errs.append(f"{at}: options must be different and non-empty")
        if any(BANNED_OPTIONS.search(o) for o in opts):
            errs.append(f"{at}: no 'all/none of the above' or combined options")
        expl = str(q.get("explanation", ""))
        if not expl.strip():
            errs.append(f"{at}: explanation is missing")
        if LETTER_REF.search(expl) or LETTER_REF.search(prompt):
            errs.append(f"{at}: don't refer to options by letter (they are shuffled)")
        refs = q.get("references") or []
        if not 1 <= len(refs) <= 3:
            errs.append(f"{at}: needs 1 to 3 references")
        for r in refs:
            if not _host_ok(str(r.get("url", "")), spec["allowed_reference_hosts"]):
                errs.append(f"{at}: reference {r.get('url')!r} is not an https URL on an allowed host")
        if q.get("type") != "multiple" and len(correct) == 1 and len(opts) == 4:
            lens = [len(o) for o in opts]
            ci = correct[0]
            if lens[ci] == max(lens) and lens.count(max(lens)) == 1 and lens[ci] > 1.25 * sorted(lens)[-2]:
                longest_right += 1
    if singles and longest_right > max(2, singles // 6):
        errs.append(f"the right answer is clearly the longest option in {longest_right} of {singles} single-answer questions; make the wrong options as specific as the right one")
    return errs


def shuffle_options(questions: list[dict], seed: str) -> list[dict]:
    """Right answers of single-answer questions spread evenly over the 4 positions; multiple-answer options shuffled.
    Deterministic per seed."""
    rnd = random.Random(seed)
    singles = [q for q in questions if q["type"] == "single"]
    targets = [i % 4 for i in range(len(singles))]
    rnd.shuffle(targets)
    t_iter = iter(targets)
    out = []
    for q in questions:
        opts = list(q["options"])
        if q["type"] == "single":
            right = opts.pop(q["correct"][0])
            rnd.shuffle(opts)
            t = next(t_iter)
            opts.insert(t, right)
            out.append({**q, "options": opts, "correct": [t]})
        else:
            order = list(range(len(opts)))
            rnd.shuffle(order)
            out.append({**q, "options": [opts[i] for i in order], "correct": sorted(order.index(c) for c in q["correct"])})
    return out


def check_links(pack: dict, guide_ref: dict, log=print, fetch=None) -> list[str]:
    """Drops references whose URL doesn't answer 2xx/3xx; a question left with none gets the certification page.
    Returns the dropped URLs."""
    fetch = fetch or _url_ok
    status: dict[str, bool] = {}
    dropped: list[str] = []
    for exam in pack["exams"]:
        for q in exam["questions"]:
            keep = []
            for r in q.get("references", []):
                url = r["url"]
                if url not in status:
                    status[url] = fetch(url)
                if status[url]:
                    keep.append(r)
                else:
                    dropped.append(url)
            q["references"] = keep or [dict(guide_ref)]
    log(f"links: {len(status)} checked, {sum(1 for v in status.values() if not v)} failed and were dropped")
    return sorted(set(dropped))


def _url_ok(url: str) -> bool:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (link check)"}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:  # noqa: S310 (https only, allowed hosts)
            return 200 <= r.status < 400
    except Exception:  # noqa: BLE001
        return False


def assemble(spec: dict, by_domain: dict[str, list[dict]]) -> dict:
    """The wm-lms pack: questions of each exam mixed across domains (deterministic), options shuffled."""
    exams = []
    for e_i, title in enumerate(spec["exams"], start=1):
        qs = []
        for d in spec["domains"]:
            for q in by_domain[d["name"]]:
                if q["exam"] == e_i:
                    item = {"type": q["type"], "domain": d["name"], "prompt": q["prompt"].strip(), "options": [o.strip() for o in q["options"]],
                            "correct": list(q["correct"]), "explanation": q["explanation"].strip(),
                            "references": [{"title": r["title"].strip(), "url": r["url"].strip()} for r in q.get("references", [])]}
                    if q["type"] == "multiple":
                        item["choose"] = len(q["correct"])
                    qs.append(item)
        random.Random(f"{spec['certification_slug']}:{title}:order").shuffle(qs)
        exams.append({"title": title, "questions": shuffle_options(qs, f"{spec['certification_slug']}:{title}")})
    pack = {
        "certification_slug": spec["certification_slug"],
        "exam_code": spec["exam_code"],
        "duration_minutes": spec["duration_minutes"],
    }
    if "pass_percent" in spec:
        pack["pass_percent"] = spec["pass_percent"]
    if spec.get("certification"):
        pack["certification"] = spec["certification"]
        if spec.get("certification_fill_empty"):
            pack["certification_fill_empty"] = True
    if spec.get("link_courses"):
        # wm-lms import_mock_tests links these courses to the certification (adds a missing link, never removes one)
        pack["link_courses"] = list(spec["link_courses"])
    pack["domains"] = [{"name": d["name"], "weight": d["weight"]} for d in spec["domains"]]
    pack["exams"] = exams
    return pack


def mock_stage(slug: str, *, dry_run: bool = False, check_urls: bool = True, concurrency: int = 5, log=print) -> Path | None:
    """One live call per domain and exam. A domain's exams are written in order, and each sees the earlier exams'
    questions so it doesn't repeat them; domains run in parallel."""
    from concurrent.futures import ThreadPoolExecutor  # noqa: PLC0415

    spec = load_spec(slug)
    outline = load_outline(slug)
    system = system_blocks(slug)
    client = Client(slug, dry_run=dry_run, log=log)
    cert = spec["certification_slug"]
    client.usage = UsageLog(slug)
    client.usage.path = OUT_DIR / "reports" / f"{cert}-usage.json"
    k = len(spec["exams"])

    def call(d: dict, exam: int, earlier: list[dict], feedback=None) -> Call:
        return Call(item=f"mock:{d['section']}:exam{exam}", kind="mock", system=system,
                    user=domain_prompt(spec, d, exam, lesson_titles(outline, d), earlier, feedback), schema=MOCK_SCHEMA)

    if dry_run:
        for d in spec["domains"]:
            for e in range(1, k + 1):
                if not part_path(cert, d, e).exists():
                    client._dry(call(d, e, []))
        print_estimate(client.stats)
        return None

    def attempt(d: dict, e: int, earlier: list[dict], feedback=None) -> tuple[list[dict], list[str]]:
        res = _safe(client.run, call(d, e, earlier, feedback))
        if isinstance(res, Exception):
            return [], [str(res)]
        try:
            qs = repair(json.loads(res.text)["questions"])
        except (ValueError, KeyError, TypeError) as err:
            return [], [f"answer is not the expected JSON: {err}"]
        return qs, domain_problems(qs, spec, d, e, earlier)

    def one_domain(d: dict) -> tuple[str, list[dict], list[str]]:
        done: list[dict] = []
        for e in range(1, k + 1):
            saved = part_path(cert, d, e)
            if saved.exists():  # written by an earlier run: never paid for twice
                qs = read_json(saved)
                log(f"mock:{d['section']}:exam{e}: {len(qs)} questions from {saved.relative_to(ROOT)}")
                done += qs
                continue
            qs, problems = attempt(d, e, done)
            for _ in range(2):  # up to two retries with the problems as feedback
                if not problems:
                    break
                log(f"mock:{d['section']}:exam{e}: {len(problems)} problem(s), retrying: {problems[:3]}")
                qs, problems = attempt(d, e, done, problems)
            if problems:
                return d["name"], done, [f"exam {e}: {p}" for p in problems]
            write_json(saved, qs)
            log(f"mock:{d['section']}:exam{e}: {len(qs)} questions ok")
            done += qs
        return d["name"], done, []

    with ThreadPoolExecutor(max_workers=max(1, concurrency)) as pool:
        results = list(pool.map(one_domain, spec["domains"]))
    by_domain = {name: qs for name, qs, problems in results if not problems}
    failures = {name: problems for name, qs, problems in results if problems}
    t = totals(client.usage.read())
    log(f"cost: {t.get('calls', 0)} calls, about ${t.get('usd', 0):.2f} ({MODEL})")
    if failures:
        write_json(OUT_DIR / "reports" / f"{cert}-failures.json", failures)
        raise GenerationError(f"{len(failures)} domain(s) failed: {', '.join(failures)} (see mock-tests/reports/{cert}-failures.json)")
    pack = assemble(spec, by_domain)
    dropped = check_links(pack, spec["guide_reference"], log=log) if check_urls else []
    out = OUT_DIR / f"{cert}.json"
    write_json(out, pack)
    n = sum(len(e["questions"]) for e in pack["exams"])
    report = [f"# Mock tests: {cert}", "", f"- Written by {MODEL} from `{spec_path(slug).relative_to(ROOT)}` and the exam guide.",
              f"- {len(pack['exams'])} exams, {n} questions; cost about ${t.get('usd', 0):.2f} over {t.get('calls', 0)} calls.",
              f"- Reference links dropped as unreachable ({len(dropped)}):"] + [f"  - {u}" for u in dropped]
    (OUT_DIR / "reports" / f"{cert}.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    log(f"wrote {out.relative_to(ROOT)}: {n} questions")
    return out


def _safe(fn, *args):
    try:
        return fn(*args)
    except Exception as e:  # noqa: BLE001 (reported per domain)
        return e


__all__ = ["mock_stage", "domain_problems", "assemble", "shuffle_options", "check_links", "stable_json"]
