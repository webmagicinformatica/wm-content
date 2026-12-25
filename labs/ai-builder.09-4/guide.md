# Lab: Trace every request and report cost per user

**Goal.** Make the Copilot API observable. You add OpenTelemetry tracing so every request becomes one trace in Jaeger, with spans for retrieval, reranking and the model call (model name, input and output tokens, time to first token), and the request id on the trace, in the log line and in each usage row. Then you add a per-user daily token limit that answers with a friendly `429`, and a cost report that shows tokens and an illustrative cost per day, per user and per request.

**Where and cost.** Your `ai-builder-lab` Codespace. Jaeger runs as one Docker container; Ollama stays local. No paid service. Time: about 40 minutes.

**Before you start.** Continue in your `ai-builder-lab` Codespace from the previous lab:

```bash
docker start ollama
cd /workspaces/ai-builder-lab
uv sync
uv run pytest -q
```

The API tests from the API lab pass. If you deployed to the cloud in the last lab, check that you deleted everything before you go on.

## 1. Start Jaeger

Jaeger stores traces and shows them as timelines. Version 2 is built on the OpenTelemetry Collector and receives OpenTelemetry data (OTLP) directly.

1. Start it in the background, with its in-memory store (traces disappear when the container stops, which is all a lab needs):

```bash
docker run -d --name jaeger -p 16686:16686 -p 4317:4317 -p 4318:4318 jaegertracing/jaeger:latest
```

Port `4317` receives traces over gRPC, `4318` over HTTP, and `16686` is the web page.

2. Check it started:

```bash
docker logs jaeger 2>&1 | tail -1
```

The last line includes `Everything is ready. Begin running and processing data.`

3. In the **Ports** tab, open port **16686** in the browser. The Jaeger page opens with an empty **Service** list. Leave it open.

## 2. Install OpenTelemetry

```bash
uv add opentelemetry-sdk opentelemetry-exporter-otlp-proto-grpc opentelemetry-instrumentation-fastapi
```

This adds three packages and their dependencies to `pyproject.toml` and `uv.lock`: the SDK that creates spans, the exporter that sends them to Jaeger, and the instrumentation that makes one span per HTTP request.

## 3. Write api/observability.py

All tracing code lives in one module. Two design choices matter:

- **Model-call spans come from usage records.** `copilot/llm.py` already calls `usage.record(...)` after every real model call, with the model, the tokens and `latency_ms`. The module wraps that function: each record also becomes a span that started `latency_ms` ago and ended now. The model code doesn't change, and every path (blocking, streamed, fallback) is covered.
- **GenAI attribute names in one place.** The OpenTelemetry semantic conventions for GenAI (`gen_ai.request.model`, `gen_ai.usage.input_tokens` and so on) are still in Development status, so names can change. Only `set_genai_attributes` knows them.

The request id travels in a `contextvars.ContextVar`. FastAPI runs your `def` routes and the streaming generator in worker threads and copies context variables into them, so the id set in the middleware is visible where the model is called.

1. Create `api/observability.py`:

```python
"""Tracing for the API with OpenTelemetry.

- one server span per HTTP request (FastAPI instrumentation), with the request id as an attribute;
- your own spans around retrieval and reranking (in api/main.py);
- one span per model call (chat or embeddings), with GenAI attributes (model, input and output tokens). They are
  made from the usage record that copilot.llm writes after every call, so llm.py doesn't need to change.

Settings (environment variables):
  OTEL_EXPORTER_OTLP_ENDPOINT   where to send spans, for example http://localhost:4317 (Jaeger)
  TRACING                       "otlp" (default when an endpoint is set), "console" or "off"
  OTEL_SERVICE_NAME             the service name shown in Jaeger (default copilot-api)

The GenAI attribute names follow the OpenTelemetry GenAI semantic conventions, which are still in
Development status: if a name changes, change it here only.
"""

import contextvars
import os
import time

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.trace import SpanKind, Status, StatusCode

from copilot import usage

request_id_var: contextvars.ContextVar[str | None] = contextvars.ContextVar("request_id", default=None)
tracer = trace.get_tracer("copilot")


def setup_tracing(app) -> str:
    """Configure the exporter and instrument the app. Returns the mode in use."""
    endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "")
    mode = os.getenv("TRACING", "otlp" if endpoint else "off").lower()
    if mode not in ("otlp", "console"):
        return "off"
    provider = TracerProvider(resource=Resource.create({"service.name": os.getenv("OTEL_SERVICE_NAME", "copilot-api")}))
    if mode == "otlp":
        from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
        exporter = OTLPSpanExporter(endpoint=endpoint or "http://localhost:4317", insecure=True)
    else:
        exporter = ConsoleSpanExporter()
    provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)

    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
    FastAPIInstrumentor.instrument_app(app, excluded_urls="healthz,readyz", exclude_spans=["receive", "send"])
    _hook_usage_records()
    return mode


def set_genai_attributes(span, model: str, input_tokens: int, output_tokens: int, operation: str = "chat") -> None:
    """The only place that knows the GenAI attribute names."""
    span.set_attribute("gen_ai.operation.name", operation)
    span.set_attribute("gen_ai.request.model", model)
    span.set_attribute("gen_ai.usage.input_tokens", int(input_tokens or 0))
    span.set_attribute("gen_ai.usage.output_tokens", int(output_tokens or 0))


def _hook_usage_records() -> None:
    """Wrap usage.record: add the current request id to every usage line, and turn each real model call
    into a span that starts latency_ms before the record and ends now."""
    original = usage.record
    if getattr(original, "_traced", False):
        return

    def record(model, input_tokens, output_tokens, latency_ms, user="local", **extra):
        request_id = request_id_var.get()
        if request_id and "request_id" not in extra:
            extra["request_id"] = request_id
        if latency_ms and not extra.get("cached"):
            end = time.time_ns()
            operation = "embeddings" if extra.get("kind") == "embedding" else "chat"
            span = tracer.start_span(f"{operation} {model}", kind=SpanKind.CLIENT,
                                     start_time=end - int(latency_ms * 1_000_000))
            set_genai_attributes(span, model, input_tokens, output_tokens, operation)
            if extra.get("ttft_ms"):
                span.set_attribute("copilot.ttft_ms", extra["ttft_ms"])
            if extra.get("error"):
                span.set_status(Status(StatusCode.ERROR, str(extra["error"])[:200]))
            span.end(end_time=end)
        return original(model, input_tokens, output_tokens, latency_ms, user=user, **extra)

    record._traced = True
    usage.record = record
```

Notes:

- With no `OTEL_EXPORTER_OTLP_ENDPOINT`, tracing is **off**, so your tests and the Docker image behave as before unless you ask for tracing.
- `TRACING=console` prints spans as JSON in the terminal; useful when no Jaeger is running.
- `excluded_urls` keeps the health checks out of Jaeger (a load balancer calls them every few seconds), and `exclude_spans` drops the tiny per-chunk "send" spans that a stream would otherwise create.
- Embedding calls (`kind: embedding` in the usage row) become `embeddings <model>` spans, with `gen_ai.operation.name` set to `embeddings`; everything else is a `chat <model>` span.
- Cached answers have no latency and no tokens, so they produce no model span: the trace shows instantly that the cache answered.

## 4. Trace the API and limit each user

Make these changes in `api/main.py`.

1. Add the imports below the existing ones:

```python
import os

from opentelemetry import trace

from api.observability import request_id_var, setup_tracing, tracer
```

2. Below `MAX_QUESTION_CHARS = 2000`, add the per-user limit:

```python
USER_DAILY_TOKENS = int(os.getenv("USER_DAILY_TOKENS", "5000"))
```

`DAILY_TOKEN_BUDGET` from the first lab protects your whole bill; this one stops a single user, or one runaway script with a stolen key, from spending all of it.

3. Directly below `app = FastAPI(...)`, switch tracing on:

```python
TRACING_MODE = setup_tracing(app)
```

4. In `request_id_middleware`, after `request.state.request_id = request_id`, add:

```python
    request_id_var.set(request_id)  # copied into worker threads, so model-call spans and usage rows get it
    trace.get_current_span().set_attribute("copilot.request_id", request_id)
```

The current span here is the HTTP request's span, so you can find any trace in Jaeger by the id a user reports.

5. Below `current_user`, add the limit as a dependency:

```python
def check_user_limit(user: str = Depends(current_user)) -> str:
    """Stop one user from spending the whole day's budget: 429 once they pass USER_DAILY_TOKENS today."""
    used = usage.tokens_today(user)
    if used >= USER_DAILY_TOKENS:
        raise HTTPException(
            status_code=429,
            detail="You've reached today's question limit. Please try again tomorrow, or contact support@example.com.",
        )
    return user
```

6. In both `ask` and `ask_stream`, change `user: str = Depends(current_user)` to:

```python
user: str = Depends(check_user_limit)
```

Feedback keeps `current_user`: a user over the limit can still rate the answers they got.

7. In `ask`, wrap the call to `answer` in a span:

```python
    try:
        with tracer.start_as_current_span("rag.answer") as span:
            result = answer(body.question, user=user)
            span.set_attribute("copilot.dont_know", bool(result.dont_know))
            span.set_attribute("copilot.citations", len(result.citations))
    except usage.BudgetExceeded as e:
```

8. In `_stream_events`, replace the line `chunks = rerank(question, hybrid_search(question, k=8), keep=4)` with two spans:

```python
        with tracer.start_as_current_span("rag.retrieve") as span:
            found = hybrid_search(question, k=8)
            span.set_attribute("copilot.retrieve.k", 8)
            span.set_attribute("copilot.retrieve.found", len(found))
        with tracer.start_as_current_span("rag.rerank") as span:
            chunks = rerank(question, found, keep=4)
            span.set_attribute("copilot.rerank.kept", len(chunks))
```

Spans record counts and ids, never the question or the passages: traces are often kept longer and seen by more people than the data itself.

9. In `ui/app.py`, show the limit message instead of a generic error. In `stream_answer`, below the `422` block, add:

```python
            if r.status_code == 429:
                r.read()
                result["error"] = r.json().get("detail", "You've reached today's question limit.")
                return
```

## 5. Test the limit and the spans

1. In `tests/test_api.py`, keep test runs from writing to your real usage file. In the `client` fixture, below the `FEEDBACK_FILE` line, add:

```python
    monkeypatch.setattr(main.usage, "USAGE_FILE", tmp_path / "usage.jsonl")
```

2. Create `tests/test_limits_tracing.py`:

```python
"""The per-user daily limit and the model-call spans. Uses the fakes from test_api.py."""

from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

import api.main as main
from api import observability
from tests.test_api import auth, client  # noqa: F401  (the client fixture)


def test_user_over_daily_limit_gets_friendly_429(client, monkeypatch):  # noqa: F811  (client is the fixture)
    monkeypatch.setattr(main, "USER_DAILY_TOKENS", 100)
    monkeypatch.setattr(main.usage, "tokens_today", lambda user=None: 150 if user == "asha" else 0)
    r = client.post("/ask", json={"question": "Can I return boots?"}, headers=auth(**{"X-User-Id": "asha"}))
    assert r.status_code == 429 and "today's question limit" in r.json()["detail"]
    r = client.post("/ask", json={"question": "Can I return boots?"}, headers=auth(**{"X-User-Id": "ravi"}))
    assert r.status_code == 200


def test_usage_record_becomes_a_genai_span(tmp_path, monkeypatch):
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    monkeypatch.setattr(observability, "tracer", provider.get_tracer("test"))
    monkeypatch.setattr(main.usage, "USAGE_FILE", tmp_path / "usage.jsonl")
    observability._hook_usage_records()
    observability.request_id_var.set("req-12345678")
    main.usage.record("qwen2.5:1.5b", 120, 30, 850.0, user="asha")
    span = exporter.get_finished_spans()[-1]
    assert span.name == "chat qwen2.5:1.5b"
    assert span.attributes["gen_ai.usage.input_tokens"] == 120
    assert (span.end_time - span.start_time) / 1e6 >= 849
    assert '"request_id": "req-12345678"' in (tmp_path / "usage.jsonl").read_text()


def test_embedding_record_becomes_an_embeddings_span(tmp_path, monkeypatch):
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    monkeypatch.setattr(observability, "tracer", provider.get_tracer("test"))
    monkeypatch.setattr(main.usage, "USAGE_FILE", tmp_path / "usage.jsonl")
    observability._hook_usage_records()
    main.usage.record("nomic-embed-text", 12, 0, 40.0, kind="embedding")
    span = exporter.get_finished_spans()[-1]
    assert span.name == "embeddings nomic-embed-text"
    assert span.attributes["gen_ai.operation.name"] == "embeddings"
```

The second test sends spans to an in-memory exporter instead of Jaeger, records one fake model call, and checks the span's name, its token attribute, that it lasts as long as the call, and that the usage row carries the request id.

3. Run all tests:

```bash
uv run pytest -q
```

All tests pass: your earlier tests plus the three new ones.

## 6. Watch real traces in Jaeger

1. Start the API with tracing pointed at Jaeger, and a small per-user limit so you can see it work:

```bash
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317 USER_DAILY_TOKENS=1500 uv run uvicorn api.main:app --port 8000
```

2. In a second terminal, ask two different questions as the user `kiran`, then a third:

```bash
cd /workspaces/ai-builder-lab
export KEY=$(grep ^APP_API_KEY .env | cut -d= -f2)
for q in "Can+I+return+damaged+boots" "How+long+does+delivery+take" "Do+you+deliver+on+Sunday"; do
  curl -s -o /dev/null -w "%{http_code}\n" "localhost:8000/ask/stream?q=$q" -H "X-API-Key: $KEY" -H "X-User-Id: kiran"
done
```

The limit is checked before each request, against the tokens Kiran's answers have already used today. Each streamed answer sends the question and four passages, several hundred tokens, so the first two or three print `200` and the next prints `429`. If all three print `200`, run the loop again. To see the message:

```bash
curl -s "localhost:8000/ask/stream?q=Hello+there" -H "X-API-Key: $KEY" -H "X-User-Id: kiran"
```

It prints `{"detail":"You've reached today's question limit. Please try again tomorrow, or contact support@example.com."}`. A different user, for example `-H "X-User-Id: ravi"`, still gets answers.

3. Ask three more questions as other users, so you have five answered questions in total:

```bash
for u in ravi meera ravi; do
  curl -s -o /dev/null -w "%{http_code}\n" "localhost:8000/ask/stream?q=What+is+the+return+window+for+tents" -H "X-API-Key: $KEY" -H "X-User-Id: $u"
done
```

Each prints `200`. Then ask one question through `/ask` as well:

```bash
curl -s -X POST localhost:8000/ask -H "X-API-Key: $KEY" -H "Content-Type: application/json" -d '{"question": "Do you ship to Pune?"}'
```

4. In the Jaeger page, reload, choose **Service** `copilot-api` and **Find Traces**. You see one trace per request, newest first, with its duration.
   - Open a `GET /ask/stream` trace that returned `200`. The timeline shows `rag.retrieve` with an `embeddings nomic-embed-text` span inside it (the question being embedded, quick), then `rag.rerank`, which takes **seconds**: inside it is one short `chat` span per candidate passage, because the reranker asks the model a yes-or-no question about each one. Last comes the answer's `chat qwen2.5:1.5b` span. Select it: its attributes include `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` and `copilot.ttft_ms`.
   - Use **Sort > Longest First** to find the slowest trace, and compare the widths of `rag.rerank` and the answer's `chat` span. On a CPU, reranking eight passages often takes as long as the answer itself: a clear target if you need faster answers (rerank fewer candidates, or use a smaller model for reranking). Note the answer span's duration and token counts.
   - Select the top span: `copilot.request_id` matches the `request_id` in the uvicorn log line for that request.
   - Open a `429` trace: it is a single short span with no model call. The limit cost nothing.
   - Open the `POST /ask` trace: `rag.answer` contains the model span. Ask the same question again: the second trace has no model span, because the answer cache replied.

5. Check that the usage file links back to traces:

```bash
tail -n 2 usage.jsonl
```

Each new row has a `request_id`, the same one you see in Jaeger and in the log.

## 7. Report the cost

1. Create `scripts/cost_report.py`:

```python
"""Cost report from usage.jsonl: tokens and an ILLUSTRATIVE cost per day, per user and per request.

    uv run python scripts/cost_report.py            # today and every day in the file
    uv run python scripts/cost_report.py --top 5    # the five most expensive requests

The prices below are made-up placeholders so the arithmetic is visible. Local Ollama models cost nothing per
token. Before you use this for a hosted model, copy the real per-million-token prices from your provider's
current pricing page.
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

# ILLUSTRATIVE prices in US dollars per million tokens: (input, output). Not real prices.
ILLUSTRATIVE_PRICES = {
    "qwen2.5:1.5b": (0.10, 0.40),
    "qwen2.5:0.5b": (0.05, 0.20),
    "default": (0.50, 2.00),
}
# ILLUSTRATIVE price per million input tokens for embedding calls (they have no output tokens). Not a real price.
ILLUSTRATIVE_EMBEDDING_PRICE = 0.02


def cost(row: dict) -> float:
    price_in, price_out = ILLUSTRATIVE_PRICES.get(row.get("model"), ILLUSTRATIVE_PRICES["default"])
    return (row.get("input_tokens", 0) * price_in + row.get("output_tokens", 0) * price_out) / 1_000_000


def load(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def table(title: str, groups: dict, key_name: str) -> None:
    print(f"\n{title}")
    print(f"{key_name:<34} {'calls':>6} {'in tok':>8} {'out tok':>8} {'cost $':>10}")
    for key, g in sorted(groups.items(), key=lambda kv: -kv[1]["cost"]):
        print(f"{str(key)[:34]:<34} {g['calls']:>6} {g['in']:>8} {g['out']:>8} {g['cost']:>10.6f}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--file", default="usage.jsonl")
    parser.add_argument("--top", type=int, default=5, help="how many of the most expensive requests to show")
    args = parser.parse_args()

    rows = [r for r in load(Path(args.file)) if not r.get("cached") and not r.get("error")]
    embedding_rows = [r for r in rows if r.get("kind") == "embedding"]
    rows = [r for r in rows if r.get("kind") != "embedding"]  # embeddings are priced per input token only, below
    if not rows:
        print("No chat calls in", args.file)
        return
    by_day, by_user, by_request = (defaultdict(lambda: {"calls": 0, "in": 0, "out": 0, "cost": 0.0}) for _ in range(3))
    for r in rows:
        for groups, key in ((by_day, r["ts"][:10]), (by_user, r.get("user", "?")),
                            (by_request, r.get("request_id", "(no request id)"))):
            g = groups[key]
            g["calls"] += 1
            g["in"] += r.get("input_tokens", 0)
            g["out"] += r.get("output_tokens", 0)
            g["cost"] += cost(r)

    print("ILLUSTRATIVE prices, not real ones. Check your provider's current pricing page.")
    table("Per day", by_day, "day (UTC)")
    table("Per user", by_user, "user")
    top = dict(sorted(((k, v) for k, v in by_request.items() if k != "(no request id)"),
                      key=lambda kv: -kv[1]["cost"])[: args.top])
    table(f"Top {args.top} requests", top, "request_id")
    calls = len(rows)
    total = sum(g["cost"] for g in by_day.values())
    print(f"\nAverage per chat call: ${total / calls:.6f} over {calls} calls")
    if embedding_rows:
        tokens = sum(r.get("input_tokens", 0) for r in embedding_rows)
        embed_cost = tokens * ILLUSTRATIVE_EMBEDDING_PRICE / 1_000_000
        print(f"Embeddings: {len(embedding_rows)} calls, {tokens} tokens, ${embed_cost:.6f} (not in the tables above)")


if __name__ == "__main__":
    main()
```

The script has its own price table, clearly marked as illustrative. Your local model costs nothing per token; the point is the arithmetic, which stays the same when you put real prices in from a provider's pricing page.

2. Run it:

```bash
uv run python scripts/cost_report.py --top 3
```

You see three tables: **Per day** (calls, input tokens, output tokens, cost), **Per user** (Kiran near the top) and **Top 3 requests** by cost, each identified by its `request_id`, followed by the average cost per chat call and a line for embedding calls, which are priced separately because they have no output tokens. Cached answers and failed attempts are left out, because they used no tokens. Reranking calls carry the request id but run as the user `local`, so a request's cost in the last table includes its reranking, while the per-user table shows them under `local`.

3. Note your cost per request: the average per chat call at the bottom, and the most expensive request at the top of the last table. Multiply the average per call by the questions you expect per day. That, with a real price table, is the monthly estimate you check against your budget alert.

## 8. Commit and push

1. Stop the API with **Ctrl+C**.
2. Commit:

```bash
git add api ui tests scripts/cost_report.py pyproject.toml uv.lock
git commit -m "Trace requests with OpenTelemetry, limit tokens per user, report cost"
git push
```

`git status --short` must not list `usage.jsonl`; it is in `.gitignore` because it holds user ids.

## Check your work

- Jaeger shows the `copilot-api` service, and a streamed request's trace contains `rag.retrieve` (with an embeddings span), `rag.rerank` (with one chat span per candidate) and the answer's `chat ...` span with model and token attributes.
- The request id is the same in the response header, the uvicorn log line, the trace's `copilot.request_id` and the usage row.
- A user over `USER_DAILY_TOKENS` gets a `429` with a friendly message; other users don't.
- `uv run pytest -q` passes, and `scripts/cost_report.py` prints per-day, per-user and per-request tables.

## Clean up

Remove Jaeger (its traces are only in memory):

```bash
docker rm -f jaeger
```

Keep Ollama and everything you built for the next lab. Stop the Codespace when you take a break; it keeps your files and the downloaded models.
