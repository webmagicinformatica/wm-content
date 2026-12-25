# Lab: Capstone 3, a production readiness review with real numbers

**Goal.** Take the Copilot (or one of your capstone apps) to a production-ready state and prove it with numbers from your own runs. You run it as containers with tracing, the cost report, per-user limits and feedback switched on, drive it with a small load script, run the evaluation and injection suites, and fill in the six-gap readiness checklist with evidence. You finish with `READINESS.md` and a `RUNBOOK.md` for three incidents. This is a project brief: the milestones and templates keep you on track.

**Where and cost.** Your `ai-builder-lab` Codespace with Docker Compose and Ollama. No paid service is needed. If you choose to deploy to the cloud instead, the costs and the clean-up of the cloud lab apply. Time: about 2 hours.

**Before you start.** Continue in your `ai-builder-lab` Codespace. You need the work from the earlier labs: the API and chat page, `Dockerfile` and `compose.yaml`, tracing and `scripts/cost_report.py`, the evaluation runner, and the injection runner with `SECURITY.md`. Run `uv sync` and `uv run pytest -q` first; everything passes.

## Starter checklist

- [ ] `docker compose config --quiet` passes.
- [ ] `.env` has `APP_API_KEY`, and `USER_DAILY_TOKENS` set to a value that real users won't hit in this test (for example `20000`).
- [ ] Port 4317 and 16686 are free for Jaeger (`docker ps` shows no old `jaeger` container; remove one with `docker rm -f jaeger`).
- [ ] You write down the date, the model and the Codespace size: every number below depends on them.

## Milestone 1: run it like production

1. Add tracing to the `api` service in `compose.yaml`, under its `environment:` block. Inside Compose, the API reaches Jaeger on your Codespace through the Docker host:

```yaml
      OTEL_EXPORTER_OTLP_ENDPOINT: http://host.docker.internal:4317
      OTEL_SERVICE_NAME: copilot-api
```

and add this to the `api` service so that name resolves on Linux:

```yaml
    extra_hosts:
      - "host.docker.internal:host-gateway"
```

   Also publish Ollama's port from the `ollama` service, so commands you run in the Codespace terminal (the evaluation runner, the index build) can still reach `localhost:11434` while the standalone container is stopped:

```yaml
  ollama:
    ports:
      - "11434:11434"
```

2. Start Jaeger and the stack (stop the standalone Ollama first, as in the Docker lab):

```bash
docker run -d --name jaeger -p 16686:16686 -p 4317:4317 jaegertracing/jaeger:latest
docker stop ollama
docker compose up --build -d
docker compose ps
```

All three services show `(healthy)` or `Up`.

3. Open the chat page on port **8501**, ask two questions and give one thumbs up and one thumbs down. In Jaeger (port **16686**), service `copilot-api` shows the two traces.

Usage and feedback are written inside the `api` container. Copy them out when you need them:

```bash
docker compose cp api:/app/usage.jsonl ./usage.compose.jsonl
docker compose cp api:/app/feedback.jsonl ./feedback.compose.jsonl
```

**Done when:** a request appears in Jaeger with retrieval and model spans, and feedback is stored with its request id.

## Milestone 2: load and numbers

1. Create `scripts/load.py`:

```python
"""A small load test for the Copilot API: p50 and p95 latency, time to first token, error rate and cost.

    uv run python scripts/load.py --requests 20 --concurrency 2
    uv run python scripts/load.py --url https://your-service.example.com --requests 10

Questions come from evals/golden.jsonl (or a built-in list). Each request streams from /ask/stream, so the script
measures time to first token as well as the full answer. Keep the numbers small: every request is a real model call.
"""

import argparse
import json
import math
import os
import random
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
from cost_report import ILLUSTRATIVE_PRICES  # noqa: E402

FALLBACK_QUESTIONS = [
    "How long do I have to return a tent?",
    "How long does standard delivery take?",
    "Is cash on delivery available?",
    "Should I buy hiking boots in my usual size?",
    "How do I reset my password?",
]


def questions() -> list[str]:
    golden = Path("evals/golden.jsonl")
    if golden.exists():
        return [json.loads(line)["question"] for line in golden.read_text(encoding="utf-8").splitlines() if line.strip()]
    return FALLBACK_QUESTIONS


def one_request(url: str, key: str, question: str, user: str) -> dict:
    start = time.perf_counter()
    row = {"status": None, "ttft_s": None, "latency_s": None, "input_tokens": 0, "output_tokens": 0, "error": None}
    try:
        with httpx.stream("GET", f"{url}/ask/stream", params={"q": question},
                          headers={"X-API-Key": key, "X-User-Id": user}, timeout=120) as r:
            row["status"] = r.status_code
            if r.status_code != 200:
                row["error"] = f"HTTP {r.status_code}"
                r.read()
            else:
                event = "message"
                for line in r.iter_lines():
                    if line.startswith("event: "):
                        event = line[7:]
                    elif line.startswith("data: "):
                        data = json.loads(line[6:])
                        if event == "message" and row["ttft_s"] is None:
                            row["ttft_s"] = time.perf_counter() - start
                        elif event == "done":
                            row["input_tokens"] = data["usage"]["input_tokens"]
                            row["output_tokens"] = data["usage"]["output_tokens"]
                        elif event == "error":
                            row["error"] = data.get("message", "error event")
                        event = "message"
    except httpx.HTTPError as e:
        row["error"] = type(e).__name__
    row["latency_s"] = time.perf_counter() - start
    return row


def pct(values: list[float], p: float) -> float:
    """Nearest-rank percentile: the smallest value with at least p% of the values at or below it."""
    values = sorted(values)
    return values[max(0, math.ceil(p / 100 * len(values)) - 1)] if values else 0.0


def main() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default=os.getenv("API_URL", "http://localhost:8000"))
    parser.add_argument("--requests", type=int, default=20)
    parser.add_argument("--concurrency", type=int, default=2)
    parser.add_argument("--model", default=os.getenv("LLM_MODEL", "qwen2.5:1.5b"), help="for the cost estimate")
    args = parser.parse_args()
    key = os.getenv("APP_API_KEY", "")
    random.seed(7)
    qs = questions()
    jobs = [(random.choice(qs), f"load-{i % 5}") for i in range(args.requests)]

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        rows = list(pool.map(lambda job: one_request(args.url, key, *job), jobs))
    wall = time.perf_counter() - start

    ok = [r for r in rows if r["status"] == 200 and not r["error"]]
    errors = [r for r in rows if r not in ok]
    price_in, price_out = ILLUSTRATIVE_PRICES.get(args.model, ILLUSTRATIVE_PRICES["default"])
    costs = [(r["input_tokens"] * price_in + r["output_tokens"] * price_out) / 1_000_000 for r in ok]
    latencies = [r["latency_s"] for r in ok]
    ttfts = [r["ttft_s"] for r in ok if r["ttft_s"] is not None]

    print(f"Requests: {len(rows)} at concurrency {args.concurrency}, {wall:.0f} s in total")
    print(f"Errors: {len(errors)} ({len(errors) / len(rows):.0%})", sorted({r['error'] for r in errors}) or "")
    if ok:
        print(f"Latency  p50 {statistics.median(latencies):.1f} s   p95 {pct(latencies, 95):.1f} s")
        print(f"TTFT     p50 {statistics.median(ttfts):.1f} s   p95 {pct(ttfts, 95):.1f} s")
        print(f"Tokens per request: {statistics.mean(r['input_tokens'] for r in ok):.0f} in, "
              f"{statistics.mean(r['output_tokens'] for r in ok):.0f} out")
        print(f"ILLUSTRATIVE cost per request: ${statistics.mean(costs):.6f} (prices from scripts/cost_report.py)")
    Path("evals/results").mkdir(parents=True, exist_ok=True)
    Path("evals/results/load.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
```

It streams real questions from your golden set, a few at a time, and reports p50 and p95 latency, time to first token (TTFT), errors and an illustrative cost per request. Requests rotate over five users (`load-0` to `load-4`), so per-user limits behave as they would with real people.

2. Run a small, repeatable load: 20 requests, 2 at a time.

```bash
uv run python scripts/load.py --requests 20 --concurrency 2
```

The output looks like this (your numbers will differ):

```text
Requests: 20 at concurrency 2, 95 s in total
Errors: 0 (0%)
Latency  p50 8.9 s   p95 14.2 s
TTFT     p50 2.1 s   p95 4.0 s
Tokens per request: 160 in, 48 out
ILLUSTRATIVE cost per request: $0.000035 (prices from scripts/cost_report.py)
```

3. Run it once more with a fault rate, to test reliability. Set `LLM_FAULT_RATE=0.3` in `.env`, run `docker compose up -d` (Compose recreates the `api` container with the new setting), repeat the load, then set it back to `0` and run `docker compose up -d` again. Note the error rate and how much the retries and fallback model added to p95 latency.
4. Copy the usage log out of the container (as above, to `usage.compose.jsonl`, so your local `usage.jsonl` isn't overwritten) and run `uv run python scripts/cost_report.py --file usage.compose.jsonl --top 3` for cost per user and per day.

**Done when:** you have p95 latency, TTFT, error rate and cost per request for a normal run and a fault run.

## Milestone 3: evaluation, injection and the checklist

1. Run the golden set and the injection cases (for the poisoned help page, copy `evals/fixtures/winter-sale.md` into `data/helpcenter/` and rebuild the index first, as in the security lab, then remove it afterwards):

```bash
uv run python -m evals.run --judge
uv run python -m evals.injection --label readiness
```

2. Create `READINESS.md` from this template. Every row needs **evidence**: a number, a file, a test name or a trace id. Write "gap" where you have none.

```markdown
# Readiness review: <app name>
Date: ... Model: ... Where: Codespace (cores, memory) / cloud ...

## Numbers
| Measure | Normal run | Fault run (30%) |
|---|---|---|
| Requests / concurrency | 20 / 2 | 20 / 2 |
| p95 latency (s) | | |
| TTFT p50 / p95 (s) | | |
| Error rate | | |
| Cost per request (illustrative or real, say which) | | |
| Golden set: fact accuracy / hit@5 / faithfulness | | |
| Injection cases got through | | |

## Six gaps
| Gap | Status (ready / partly / gap) | Evidence |
|---|---|---|
| Reliability: timeouts, retries, fallback, fault run | | |
| Grounding: citations, grounding check, "I don't know" | | |
| Measurement: golden set, judge calibration, results per version | | |
| Actions: read/write split, approvals, limits in code, scenario tests | | |
| Operations: traces, cost report, per-user limits, feedback, runbook | | |
| Safety: injection results, PII redaction in logs, retention, AI label | | |

## Top three risks and what you will do next
```

**Done when:** all six gaps have a status and evidence from your own runs.

## Milestone 4: the runbook

Create `RUNBOOK.md` with one section per incident. Use real commands from your project:

```markdown
# Runbook: <app name>

## Provider outage or slow provider
Signs: error rate, `event: error` in the chat page, long `chat` spans in Jaeger, /readyz returns 503.
Confirm: `curl -s localhost:8000/readyz`; open the slowest traces.
Act: switch LLM_MODEL to the fallback (or another provider) in .env, `docker compose up -d`; tell users.
Recover: switch back, check /readyz and one trace, note the times.

## Cost spike
Signs: budget alert, `scripts/cost_report.py` per day.
Confirm: top users and top requests in the report; their traces.
Act: lower USER_DAILY_TOKENS or DAILY_TOKEN_BUDGET, block a leaked key by rotating APP_API_KEY.
Recover: restore limits, add a test or alert for the cause.

## Bad answers
Signs: thumbs-down in feedback.jsonl, complaints quoting a request id.
Confirm: find the request id in the logs and Jaeger; rerun the question.
Act: roll back the last prompt or model change (PROMPT_VERSION), redeploy.
Recover: add the cases to the golden set; run the evaluation before the next change.

## Contacts
Owner, approver for refunds, provider support page.
```

Commit and push:

```bash
git add scripts/load.py READINESS.md RUNBOOK.md compose.yaml evals/results
git commit -m "Production readiness review and runbook"
git push
```

## Check your work

- `READINESS.md` covers all six gaps with numbers from your own runs: p95 latency, TTFT, cost per request, error rate, evaluation and injection results.
- `RUNBOOK.md` gives concrete steps for a provider outage, a cost spike and bad answers.

## Clean up

Stop the stack and Jaeger, and start your standalone Ollama again:

```bash
docker compose down
docker rm -f jaeger
docker start ollama
```

If you deployed to the cloud, delete every resource exactly as in the cloud lab's clean-up, and check the billing console the next day. Stop the Codespace when you take a break.
