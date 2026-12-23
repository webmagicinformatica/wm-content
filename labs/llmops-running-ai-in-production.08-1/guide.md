# Lab: Track cost per request, add a per-user budget and a cheaper route

**Goal:** know what each answer costs and stop one user from spending without limit. You add a prices file, return `cost_usd` with every answer and in a counter metric, refuse requests with HTTP 429 when a user's daily token budget is used up, and add a router that sends short FAQ-style questions to the cheaper 0.5B model. Then you run the eval suite with routing off and on and compare cost per request with pass rate.

**Where and cost:** your `llmops-lab` GitHub Codespace, with Ollama running in it. About 15 minutes, including two eval runs of about a minute and a half each. The local models cost nothing per token: the prices in this lab are **illustrative**, so you can practise the arithmetic. Free within your Codespaces allowance.

**Before you start:** continue in your `llmops-lab` Codespace from the SLO lab. Make sure Ollama and Jaeger are running (`docker start ollama jaeger`); Prometheus can stay stopped. Stop the app if it is running.

## 1. Add prices and cost per request

1. Create `config/prices.yaml`. The numbers are made up for the lab; for a real provider, copy the current prices from its pricing page:

```bash
cat > config/prices.yaml <<'EOF'
# ILLUSTRATIVE prices in US dollars per million tokens, for the lab only. They are NOT real prices:
# the local models cost you nothing per token. Put your provider's current prices here, from its pricing page,
# or your own cost per token for self-hosted models.
qwen2.5:1.5b:
  input: 0.10
  output: 0.40
qwen2.5:0.5b:
  input: 0.03
  output: 0.12
EOF
```

   Cost per request = input tokens × input price + output tokens × output price, divided by one million.

2. Create `helpdesk/cost.py`, which computes the cost and keeps each user's token use for the day:

```bash
cat > helpdesk/cost.py <<'EOF'
"""Cost per request from config/prices.yaml, and a per-user daily token budget (in memory, one process only)."""
import datetime
import os

import yaml

from helpdesk import config

PRICES = yaml.safe_load((config.ROOT / "config" / "prices.yaml").read_text())
DAILY_TOKEN_BUDGET = int(os.getenv("DAILY_TOKEN_BUDGET", "20000"))
_used = {}  # (user, date) -> tokens


def cost_usd(model, input_tokens, output_tokens):
    price = PRICES.get(model, {"input": 0, "output": 0})
    return (input_tokens * price["input"] + output_tokens * price["output"]) / 1_000_000


def _key(user):
    return (user, datetime.date.today().isoformat())


def over_budget(user):
    return _used.get(_key(user), 0) >= DAILY_TOKEN_BUDGET


def spend(user, tokens):
    _used[_key(user)] = _used.get(_key(user), 0) + tokens


def reset():
    _used.clear()
EOF
```

   The budget lives in memory, so it resets when the app restarts and works for one process only. In production you would keep it in a shared store such as Redis, or enforce it in your AI gateway.

3. Create the router, `helpdesk/router.py`:

```bash
cat > helpdesk/router.py <<'EOF'
"""Route short FAQ-style questions to the small model; everything else to the primary model.
ROUTING=on turns it on (default off)."""
import os

ROUTING = os.getenv("ROUTING", "off") == "on"
SMALL_MODEL = os.getenv("ROUTER_SMALL_MODEL", "qwen2.5:0.5b")
MAX_WORDS = 8


def choose_model(question, default_model):
    if ROUTING and len(question.split()) <= MAX_WORDS:
        return SMALL_MODEL
    return default_model
EOF
```

4. Replace `helpdesk/metrics.py` to add a cost counter by model and a counter for budget rejections:

```bash
cat > helpdesk/metrics.py <<'EOF'
"""Prometheus metrics for the helpdesk, served at /metrics. Labels stay low-cardinality: never a user id or a question."""
from prometheus_client import Counter, Histogram

REQUEST_SECONDS = Histogram(
    "helpdesk_request_seconds", "Time to answer a request, in seconds", ["endpoint"],
    buckets=(0.1, 0.5, 1, 2, 3, 5, 8, 13, 20, 30, 60),
)
REQUESTS = Counter("helpdesk_requests", "Requests by endpoint and outcome (ok, cached, error)", ["endpoint", "status"])
TOKENS = Counter("helpdesk_tokens", "Model tokens by model and direction (input, output)", ["model", "direction"])
FALLBACKS = Counter("helpdesk_fallbacks", "Times the primary model failed and the fallback model was tried")
COST_USD = Counter("helpdesk_cost_usd", "Model cost in US dollars (illustrative prices) by model", ["model"])
BUDGET_REJECTIONS = Counter("helpdesk_budget_rejections", "Requests refused because the user used up the daily token budget")
EOF
```

5. Replace `helpdesk/llm.py`; `_post` now adds `cost_usd` to each result and to the cost counter:

```bash
cat > helpdesk/llm.py <<'EOF'
"""Call any OpenAI-compatible chat completions endpoint with a timeout, retries with backoff and jitter,
and a fallback model."""
import logging
import random
import time

import httpx

from helpdesk import config, cost, metrics
from helpdesk.telemetry import tracer

MAX_RETRIES = 2          # retries after the first attempt, for each model
BACKOFF_BASE_S = 0.5     # waits about 0.5 s, then 1 s, each plus random jitter
RETRYABLE_STATUS = {429, 500, 502, 503, 504}
log = logging.getLogger("uvicorn.error")


class LLMError(Exception):
    """Neither the primary nor the fallback model gave an answer."""


def _post(messages, model, options):
    # One span per model call, named and tagged with the OpenTelemetry GenAI conventions (Development status).
    with tracer.start_as_current_span(f"chat {model}") as span:
        span.set_attribute("gen_ai.operation.name", "chat")
        span.set_attribute("gen_ai.provider.name", "ollama")
        span.set_attribute("gen_ai.request.model", model)
        span.set_attribute("gen_ai.request.temperature", options.get("temperature", 0))
        span.set_attribute("gen_ai.request.max_tokens", options.get("max_tokens", 0))
        started = time.perf_counter()
        r = httpx.post(
            f"{config.BASE_URL}/chat/completions",
            headers={"Authorization": f"Bearer {config.API_KEY}"},
            json={"model": model, "messages": messages, **options},
            timeout=config.TIMEOUT_S,
        )
        r.raise_for_status()
        data = r.json()
        usage = data.get("usage", {})
        result = {
            "text": data["choices"][0]["message"]["content"],
            "model": data.get("model", model),
            "input_tokens": usage.get("prompt_tokens", 0),
            "output_tokens": usage.get("completion_tokens", 0),
            "latency_ms": round((time.perf_counter() - started) * 1000),
        }
        span.set_attribute("gen_ai.response.model", result["model"])
        span.set_attribute("gen_ai.usage.input_tokens", result["input_tokens"])
        span.set_attribute("gen_ai.usage.output_tokens", result["output_tokens"])
        metrics.TOKENS.labels(result["model"], "input").inc(result["input_tokens"])
        metrics.TOKENS.labels(result["model"], "output").inc(result["output_tokens"])
        result["cost_usd"] = cost.cost_usd(result["model"], result["input_tokens"], result["output_tokens"])
        metrics.COST_USD.labels(result["model"]).inc(result["cost_usd"])
        return result


def _is_retryable(err):
    if isinstance(err, httpx.TransportError):  # timeouts and connection errors
        return True
    return isinstance(err, httpx.HTTPStatusError) and err.response.status_code in RETRYABLE_STATUS


def _with_retries(messages, model, options):
    for attempt in range(MAX_RETRIES + 1):
        try:
            return _post(messages, model, options)
        except httpx.HTTPError as err:
            if attempt == MAX_RETRIES or not _is_retryable(err):
                raise
            delay = BACKOFF_BASE_S * (2 ** attempt) + random.uniform(0, BACKOFF_BASE_S)
            log.warning(f"llm: {model} attempt {attempt + 1} failed ({err!r}); retrying in {delay:.2f}s")
            time.sleep(delay)


def chat(messages, model=None, fallback_model=None, temperature=0.2, max_tokens=300, **extra):
    """Try the primary model, then the fallback model, and add answered_by: primary or fallback.
    Extra keyword arguments (for example response_format) go into the request body as they are."""
    primary = model or config.MODEL
    fallback = fallback_model or config.FALLBACK_MODEL
    options = {"temperature": temperature, "max_tokens": max_tokens, **extra}
    started = time.perf_counter()
    try:
        result = _with_retries(messages, primary, options)
        result["answered_by"] = "primary"
    except httpx.HTTPError as err:
        if not fallback or fallback == primary:
            raise LLMError(f"{primary} failed: {err!r}") from err
        log.warning(f"llm: {primary} failed ({err!r}); falling back to {fallback}")
        metrics.FALLBACKS.inc()
        try:
            result = _with_retries(messages, fallback, options)
        except httpx.HTTPError as err2:
            raise LLMError(f"{primary} and {fallback} failed: {err2!r}") from err2
        result["answered_by"] = "fallback"
    result["latency_ms"] = round((time.perf_counter() - started) * 1000)
    return result
EOF
```

6. Replace `helpdesk/app.py`. `answer()` checks the user's budget first (HTTP 429 with a clear message), asks the router which model to use (the chosen model is part of the cache key), returns `cost_usd`, and adds the tokens to the user's daily use. `/ask` counts a 429 as `rejected`, not `error`, so budget refusals don't trigger the error alert:

```bash
cat > helpdesk/app.py <<'EOF'
import logging
import time
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Response
from opentelemetry import trace
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel, ValidationError

from helpdesk import cache, config, cost, llm, metrics, retrieve, router, telemetry
from helpdesk.telemetry import tracer

app = FastAPI(title="Nimbus Notes helpdesk")
telemetry.setup(app)
PROMPTS = Path(__file__).parent / "prompts"
log = logging.getLogger("uvicorn.error")
UNAVAILABLE = "The assistant is unavailable right now. Please try again shortly."


class Question(BaseModel):
    question: str
    user: str = "anonymous"


class Triage(BaseModel):
    category: Literal["billing", "account", "sync", "sharing", "other"]
    urgent: bool


def build_messages(question, docs):
    """The prompt file is the system message. If it has a line with only ---, the part after it is the
    user message (with {context} and {question}); otherwise the question alone is the user message."""
    template = (PROMPTS / f"{config.PROMPT_VERSION}.txt").read_text()
    system, _, user = template.partition("\n---\n")
    context = "\n\n".join(f"[{d['id']}]\n{d['text']}" for d in docs) or "(no articles found)"
    return [
        {"role": "system", "content": system.format(context=context)},
        {"role": "user", "content": user.format(context=context, question=question) if user else question},
    ]


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.get("/metrics")
def prometheus_metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/ask")
def ask(q: Question):
    status = "error"
    with metrics.REQUEST_SECONDS.labels("ask").time():
        try:
            body = answer(q)
            status = "cached" if body["cached"] else "ok"
            return body
        except HTTPException as err:
            status = "rejected" if err.status_code == 429 else "error"
            raise
        finally:
            metrics.REQUESTS.labels("ask", status).inc()


def answer(q):
    started = time.perf_counter()
    request_span = trace.get_current_span()
    request_span.set_attribute("helpdesk.prompt_version", config.PROMPT_VERSION)
    if cost.over_budget(q.user):
        metrics.BUDGET_REJECTIONS.inc()
        raise HTTPException(status_code=429, detail=f"Daily token budget of {cost.DAILY_TOKEN_BUDGET} tokens used up "
                            "for this user. Try again tomorrow or contact support@nimbusnotes.example.")
    settings = {**config.ANSWER, "model": router.choose_model(q.question, config.MODEL)}
    key = cache.make_key(settings["model"], config.PROMPT_VERSION, q.question)
    hit = cache.get(key)
    request_span.set_attribute("helpdesk.cache_hit", hit is not None)
    if hit:
        return {**hit, "cached": True, "latency_ms": round((time.perf_counter() - started) * 1000)}
    with tracer.start_as_current_span("retrieve") as span:
        docs = retrieve.search(q.question)
        span.set_attribute("helpdesk.sources", [d["id"] for d in docs])
    with tracer.start_as_current_span("build_prompt") as span:
        span.set_attribute("helpdesk.prompt_version", config.PROMPT_VERSION)
        messages = build_messages(q.question, docs)
    try:
        result = llm.chat(messages, **settings)
    except llm.LLMError as err:
        log.error(f"ask: {err}")
        raise HTTPException(status_code=503, detail=UNAVAILABLE)
    body = {
        "answer": result["text"],
        "sources": [d["id"] for d in docs],
        "model": result["model"],
        "answered_by": result["answered_by"],
        "prompt_version": config.PROMPT_VERSION,
        "input_tokens": result["input_tokens"],
        "output_tokens": result["output_tokens"],
        "cost_usd": round(result["cost_usd"], 8),
        "latency_ms": result["latency_ms"],
        "cached": False,
    }
    cost.spend(q.user, result["input_tokens"] + result["output_tokens"])
    if result["answered_by"] == "primary":  # a fallback answer must not be cached under the primary's key
        cache.put(key, body)
    return body


@app.post("/triage")
def triage(q: Question):
    settings = config.settings(config.TRIAGE_VERSION)
    messages = [
        {"role": "system", "content": (PROMPTS / f"{config.TRIAGE_VERSION}.txt").read_text()},
        {"role": "user", "content": q.question},
    ]
    for attempt in (1, 2):
        try:
            result = llm.chat(messages, response_format={"type": "json_object"}, **settings)
        except llm.LLMError as err:
            log.error(f"triage: {err}")
            raise HTTPException(status_code=503, detail=UNAVAILABLE)
        try:
            parsed = Triage.model_validate_json(result["text"])
        except ValidationError as err:
            log.warning(f"triage: attempt {attempt} returned invalid JSON: {result['text']!r}")
            messages += [
                {"role": "assistant", "content": result["text"]},
                {"role": "user", "content": f"That was not valid ({err.errors()[0]['msg']}). Reply with the JSON object only."},
            ]
            continue
        return {**parsed.model_dump(), "model": result["model"], "prompt_version": config.TRIAGE_VERSION,
                "attempts": attempt}
    raise HTTPException(status_code=502, detail="The model did not return valid triage JSON.")
EOF
```

7. Replace `tests/test_app.py`. The fake model now returns `cost_usd`, and three tests are new: the cost formula, the budget (with a budget of 100 tokens, the second question from the same user gets 429 while another user still gets an answer) and the router:

```bash
cat > tests/test_app.py <<'EOF'
import pytest
from fastapi.testclient import TestClient

from helpdesk import app as app_module
from helpdesk import cache, cost, retrieve, router

calls = []


def fake_chat(messages, model=None, **kwargs):
    calls.append(model)
    return {"text": "Open Settings > Data > Export.", "model": model or "fake", "answered_by": "primary",
            "input_tokens": 120, "output_tokens": 9, "latency_ms": 5, "cost_usd": 0.0000156}


@pytest.fixture(autouse=True)
def clean_state(monkeypatch):
    cache.clear()
    cost.reset()
    calls.clear()
    monkeypatch.setattr(app_module.llm, "chat", fake_chat)


def test_retrieval_finds_the_export_article():
    assert retrieve.search("How do I export my notes?")[0]["id"] == "export"


def test_ask_returns_answer_and_sources():
    client = TestClient(app_module.app)
    r = client.post("/ask", json={"question": "How do I export my notes?"})
    assert r.status_code == 200
    body = r.json()
    assert body["sources"][0] == "export"
    assert body["prompt_version"] == "answer_v1"
    assert body["answered_by"] == "primary"
    assert body["cost_usd"] > 0


def test_repeated_question_is_served_from_the_cache():
    client = TestClient(app_module.app)
    first = client.post("/ask", json={"question": "How do I export my notes?"}).json()
    second = client.post("/ask", json={"question": "  how do I EXPORT my notes "}).json()
    assert first["cached"] is False
    assert second["cached"] is True
    assert second["answer"] == first["answer"]
    assert len(calls) == 1


def test_triage_retries_once_on_invalid_json(monkeypatch):
    replies = iter(['{"category": "refunds"}', '{"category": "billing", "urgent": false}'])

    def fake_json_chat(messages, **kwargs):
        return {"text": next(replies), "model": "fake", "answered_by": "primary",
                "input_tokens": 50, "output_tokens": 10, "latency_ms": 5, "cost_usd": 0.0}

    monkeypatch.setattr(app_module.llm, "chat", fake_json_chat)
    r = TestClient(app_module.app).post("/triage", json={"question": "I was charged twice"})
    assert r.status_code == 200
    assert r.json()["category"] == "billing"
    assert r.json()["attempts"] == 2


def test_metrics_count_requests_and_tokens():
    client = TestClient(app_module.app)
    client.post("/ask", json={"question": "How do I export my notes?"})
    text = client.get("/metrics").text
    assert 'helpdesk_requests_total{endpoint="ask",status="ok"}' in text
    assert "helpdesk_request_seconds_bucket" in text


def test_cost_uses_the_prices_file():
    price = cost.PRICES["qwen2.5:1.5b"]
    assert cost.cost_usd("qwen2.5:1.5b", 1_000_000, 0) == pytest.approx(price["input"])


def test_user_over_budget_gets_429(monkeypatch):
    monkeypatch.setattr(cost, "DAILY_TOKEN_BUDGET", 100)
    client = TestClient(app_module.app)
    first = client.post("/ask", json={"question": "How do I export my notes?", "user": "ana"})
    second = client.post("/ask", json={"question": "Can I work offline?", "user": "ana"})
    other = client.post("/ask", json={"question": "Can I work offline?", "user": "ben"})
    assert first.status_code == 200
    assert second.status_code == 429
    assert "budget" in second.json()["detail"]
    assert other.status_code == 200


def test_router_sends_short_questions_to_the_small_model(monkeypatch):
    monkeypatch.setattr(router, "ROUTING", True)
    assert router.choose_model("export pdf?", "qwen2.5:1.5b") == "qwen2.5:0.5b"
    assert router.choose_model("My notes from yesterday are missing on my laptop but not on my phone",
                               "qwen2.5:1.5b") == "qwen2.5:1.5b"
EOF
python -m pytest -q
```

   The last line reads `8 passed`.

8. Let promptfoo show cost too. In `evals/promptfooconfig.yaml`, add `cost: json.cost_usd` to `transformResponse`:

   ```bash
   sed -i 's/({ output: json.answer, metadata:/({ output: json.answer, cost: json.cost_usd, metadata:/' evals/promptfooconfig.yaml
   grep -n "cost:" evals/promptfooconfig.yaml
   ```

   `grep` prints the changed `transformResponse` line.

## 2. Test the budget

9. Start the app with a tiny budget of 300 tokens per user:

   ```bash
   DAILY_TOKEN_BUDGET=300 uvicorn helpdesk.app:app --port 8000
   ```

10. In a second terminal, ask as user `ana` until the budget runs out, then as `ben`:

    ```bash
    ASK_USER=ana scripts/ask.sh "How do I export my notes?" | grep -E "cost_usd|input_tokens"
    ASK_USER=ana scripts/ask.sh "Can I share a notebook?" | grep -E "cost_usd|detail"
    curl -s -o /dev/null -w "%{http_code}\n" localhost:8000/ask -H 'Content-Type: application/json' \
      -d '{"question": "How do I reset my password?", "user": "ana"}'
    ASK_USER=ben scripts/ask.sh "Can I work offline?" | grep cost_usd
    ```

    The first answer shows about 200 input tokens and a `cost_usd` such as `3.72e-05` (0.0000372 illustrative dollars). The budget is checked before each request, so the second question is usually still answered and takes `ana` past 300 tokens; the third request is refused, and the `curl` line prints `429`. To read the message, repeat the second command: it now shows `"detail": "Daily token budget of 300 tokens used up for this user. Try again tomorrow or contact support@nimbusnotes.example."`. `ben` still gets an answer.

## 3. Compare routing off and on

11. Restart the app (**Ctrl+C**) with prompt v2 and routing off:

    ```bash
    PROMPT_VERSION=answer_v2 ROUTING=off uvicorn helpdesk.app:app --port 8000
    ```

12. Create a small report script that reads the app's `/metrics`, then run the suite and the report in the second terminal:

```bash
cat > scripts/cost_report.py <<'EOF'
"""Print requests, tokens and cost from the running app's /metrics (since the app started).
Usage: python scripts/cost_report.py"""
import httpx
from prometheus_client.parser import text_string_to_metric_families

totals = {"requests": 0.0, "cost": 0.0}
by_model = {}
for family in text_string_to_metric_families(httpx.get("http://localhost:8000/metrics").text):
    for s in family.samples:
        if s.name == "helpdesk_requests_total" and s.labels.get("status") in ("ok", "cached"):
            totals["requests"] += s.value
        elif s.name == "helpdesk_cost_usd_total":
            totals["cost"] += s.value
            by_model.setdefault(s.labels["model"], {})["cost"] = s.value
        elif s.name == "helpdesk_tokens_total":
            by_model.setdefault(s.labels["model"], {})[s.labels["direction"]] = s.value

n = totals["requests"] or 1
print(f"answered requests: {totals['requests']:.0f}")
print(f"total cost: ${totals['cost']:.6f}  cost per request: ${totals['cost'] / n:.8f}")
for model, v in sorted(by_model.items()):
    print(f"  {model}: input={v.get('input', 0):.0f} output={v.get('output', 0):.0f} tokens, cost=${v.get('cost', 0):.6f}")
EOF
npx promptfoo@latest eval -c evals/promptfooconfig.yaml --no-cache -j 1
python scripts/cost_report.py
```

   `-j 1` runs one case at a time. With two models and the judge sharing one CPU, four parallel requests queue in Ollama past the app's 30-second timeout, and the retries then add even more load: a small retry storm. Note the pass rate and the report, for example `answered requests: 12` and `cost per request: $0.00003701`, all on `qwen2.5:1.5b`.

13. Restart the app with routing on. Restarting also resets the metrics and the cache, so the second report counts only the second run:

    ```bash
    PROMPT_VERSION=answer_v2 ROUTING=on uvicorn helpdesk.app:app --port 8000
    ```

14. Run the suite and the report again:

    ```bash
    npx promptfoo@latest eval -c evals/promptfooconfig.yaml --no-cache -j 1
    python scripts/cost_report.py
    ```

    The report now lists both models. In our run, 8 of the 12 questions went to `qwen2.5:0.5b`, cost per request fell from about $0.000037 to $0.000020 (illustrative), and the pass rate fell from 8/12 to 7/12. Your numbers will differ a little. The point is that a cost saving must be checked against quality on the same eval suite before you ship it.

## 4. Record and commit

15. Create `docs/cost.md` with your numbers and your decision:

    ```bash
    cat > docs/cost.md <<'EOF'
    # Cost

    Prices: config/prices.yaml, ILLUSTRATIVE (not real prices). Suite: evals/cases.yaml (12 cases), prompt answer_v2,
    run with `-j 1`. Cost per request from scripts/cost_report.py (the app's /metrics since start).

    | Routing | Cost per request (USD) | Pass rate | Requests on 0.5B |
    |---|---|---|---|
    | off (all qwen2.5:1.5b) | 0.0000370 | 8/12 (67%) | 0 of 12 |
    | on (8 words or fewer to qwen2.5:0.5b) | 0.0000198 | 7/12 (58%) | 8 of 12 |

    Routing cut the cost per request by about 46% and lost one case; the must-refuse cases still passed.
    Decision: keep routing off until the small model passes the same cases, or route only questions the eval shows
    it handles.

    Budget: DAILY_TOKEN_BUDGET tokens per user per day (default 20000); a user over budget gets HTTP 429.
    EOF
    ```

    Edit it to match your runs.

16. Stop the app with **Ctrl+C**, then commit and push:

    ```bash
    git add .
    git commit -m "Track cost per request, add per-user budget and routing"
    git push
    ```

## Check your work

- Every `/ask` answer includes `cost_usd`, and `/metrics` has `helpdesk_cost_usd_total` by model.
- With a small `DAILY_TOKEN_BUDGET`, a user over budget gets HTTP 429 with a clear message, while other users still get answers.
- `docs/cost.md` shows cost per request and eval pass rate with routing off and on.

## Clean up

Nothing to clean up: the budget counters live in the app's memory. `ROUTING` is off by default, so the app behaves as before when you start it without the variable. Stop the Codespace when you take a break (it keeps your files and the downloaded models); keep everything for the next lab.
