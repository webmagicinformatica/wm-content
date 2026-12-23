# Lab: Expose token, latency and fallback metrics and graph them in Prometheus

**Goal:** turn the helpdesk's behaviour into numbers you can graph and alert on. You add a `/metrics` endpoint with a latency histogram, request counters by outcome, token counters by model and direction, and a fallback counter; run Prometheus in Docker to scrape it every 5 seconds; and, during a small load test, query p95 latency and tokens per minute by model.

**Where and cost:** your `llmops-lab` GitHub Codespace, with Ollama, Jaeger and Prometheus running in Docker. About 15 minutes. Free within your Codespaces allowance.

**Before you start:** continue in your `llmops-lab` Codespace from the tracing lab. If it was stopped, run `docker start ollama jaeger`. Stop the app if it is running.

## 1. Add the metrics

1. Add the Prometheus client library and install it:

   ```bash
   echo "prometheus-client==0.27.0" >> requirements.txt
   pip install -r requirements.txt
   ```

2. Create `helpdesk/metrics.py`:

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
EOF
```

   - `helpdesk_request_seconds` is a **histogram**: it counts requests into latency buckets (up to 0.1 s, 0.5 s, 1 s ... 60 s), so Prometheus can estimate percentiles across all requests.
   - `helpdesk_requests`, `helpdesk_tokens` and `helpdesk_fallbacks` are **counters**: they only go up, and Prometheus turns them into rates. The client adds `_total` to counter names.
   - The labels are model, direction, endpoint and status. A label such as a user id would create one time series per user and overload Prometheus; per-user numbers belong in logs or a billing store.

3. Replace `helpdesk/llm.py`. `_post` now adds every call's input and output tokens to `helpdesk_tokens` by the model that answered, and `chat()` increments `helpdesk_fallbacks` each time the primary model fails and the fallback is tried:

```bash
cat > helpdesk/llm.py <<'EOF'
"""Call any OpenAI-compatible chat completions endpoint with a timeout, retries with backoff and jitter,
and a fallback model."""
import logging
import random
import time

import httpx

from helpdesk import config, metrics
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

4. Replace `helpdesk/app.py`. It adds `GET /metrics`, and `/ask` now times every request and counts it as `ok`, `cached` or `error` (the answering logic moved, unchanged, into `answer()`):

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

from helpdesk import cache, config, llm, metrics, retrieve, telemetry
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
        finally:
            metrics.REQUESTS.labels("ask", status).inc()


def answer(q):
    started = time.perf_counter()
    request_span = trace.get_current_span()
    request_span.set_attribute("helpdesk.prompt_version", config.PROMPT_VERSION)
    key = cache.make_key(config.MODEL, config.PROMPT_VERSION, q.question)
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
        result = llm.chat(messages, **config.ANSWER)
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
        "latency_ms": result["latency_ms"],
        "cached": False,
    }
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

5. Add a test for the metrics and run the tests:

   ```bash
   cat >> tests/test_app.py <<'EOF'


   def test_metrics_count_requests_and_tokens():
       client = TestClient(app_module.app)
       client.post("/ask", json={"question": "How do I export my notes?"})
       text = client.get("/metrics").text
       assert 'helpdesk_requests_total{endpoint="ask",status="ok"}' in text
       assert "helpdesk_request_seconds_bucket" in text
   EOF
   python -m pytest -q
   ```

   The last line reads `5 passed`.

6. Start the app and look at the raw metrics:

   ```bash
   uvicorn helpdesk.app:app --port 8000
   ```

   In a second terminal:

   ```bash
   scripts/ask.sh "How do I export my notes?" > /dev/null
   curl -s localhost:8000/metrics | grep ^helpdesk_
   ```

   You see lines such as `helpdesk_requests_total{endpoint="ask",status="ok"} 1.0` and `helpdesk_tokens_total{direction="input",model="qwen2.5:1.5b"} 199.0`, plus the histogram's `_bucket`, `_count` and `_sum` lines.

## 2. Start Prometheus

7. Create the Prometheus configuration in a `prometheus` folder:

```bash
mkdir -p prometheus
cat > prometheus/prometheus.yml <<'EOF'
# Prometheus scrapes the helpdesk's /metrics every 5 seconds.
global:
  scrape_interval: 5s
  evaluation_interval: 5s

scrape_configs:
  - job_name: helpdesk
    static_configs:
      - targets: ["localhost:8000"]
EOF
```

8. Start Prometheus with the folder mounted as its configuration directory:

   ```bash
   docker run -d --name prometheus --network host \
     -v "$PWD/prometheus:/etc/prometheus" \
     prom/prometheus:v3.17.0 \
     --config.file=/etc/prometheus/prometheus.yml --web.enable-lifecycle
   ```

   `--network host` puts the container on the Codespace's own network, so `localhost:8000` inside the container is your app and Prometheus's UI is on `localhost:9090`. `--web.enable-lifecycle` lets you reload the configuration later without a restart.

9. Open the UI: in the **Ports** tab, select **Forward a Port**, type `9090`, then select the globe icon on that row. In Prometheus, open **Status > Target health** (called **Targets** in some versions). The `helpdesk` job shows `http://localhost:8000/metrics` as **UP** within a few seconds.

## 3. Load test and query

10. In the second terminal, run a small load test. It takes about 40 seconds:

    ```bash
    python scripts/load.py --n 12 --c 2
    ```

11. While it runs, or within a minute after it finishes, open the **Query** page in Prometheus. Paste each query, select **Execute**, and switch between the **Table** and **Graph** tabs.

    p95 latency over the last minute, across all `/ask` requests:

    ```text
    histogram_quantile(0.95, sum by (le) (rate(helpdesk_request_seconds_bucket[1m])))
    ```

    The result is in seconds, for example `12.08`. It is an estimate: Prometheus assumes requests are spread evenly inside a bucket, so with buckets at 8 and 13 seconds it can only say "between 8 and 13". Choose bucket edges near your SLO for accurate numbers there.

    Tokens per minute by model:

    ```text
    sum by (model) (rate(helpdesk_tokens_total[1m])) * 60
    ```

    It shows one series, `qwen2.5:1.5b`, at a few thousand tokens per minute during the test. Split it by direction to see that input tokens (the prompt with the articles) are about three or four times the output tokens:

    ```text
    sum by (model, direction) (increase(helpdesk_tokens_total[5m]))
    ```

    Fallbacks per minute, which stays at 0 while the primary model is healthy:

    ```text
    rate(helpdesk_fallbacks_total[1m]) * 60
    ```

12. Stop the app with **Ctrl+C**, then commit and push:

    ```bash
    git add .
    git commit -m "Add Prometheus metrics for latency, tokens and fallbacks"
    git push
    ```

## Check your work

- `curl -s localhost:8000/metrics` shows `helpdesk_request_seconds`, `helpdesk_requests_total`, `helpdesk_tokens_total` (by model and direction) and `helpdesk_fallbacks_total`.
- Prometheus shows the `helpdesk` target as UP, and during the load test you queried p95 latency with `histogram_quantile` and tokens per minute by model.

## Clean up

Stop Prometheus when you finish with `docker stop prometheus` (the next lab starts it again with `docker start prometheus`); keep the app changes and the `prometheus` folder. Stop the Codespace when you take a break (it keeps your files and the downloaded models); keep everything for the next lab.
