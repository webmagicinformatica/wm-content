# Lab: Trace every request with OpenTelemetry and view it in Jaeger

**Goal:** see inside each request. You add OpenTelemetry tracing to the helpdesk, with one span for retrieval, one for building the prompt and one for each model call, tagged with the OpenTelemetry GenAI attributes (operation, provider, request and response model, input and output tokens) and the prompt version. You send the traces to Jaeger and use them to find which step made the slowest request slow.

**Where and cost:** your `llmops-lab` GitHub Codespace, with Ollama and Jaeger running in Docker. About 20 minutes. Free within your Codespaces allowance.

**Before you start:** continue in your `llmops-lab` Codespace from the CI lab, on `main` with the merged pull request pulled (`git switch main && git pull`). If the Codespace was stopped, run `docker start ollama`.

## 1. Start Jaeger and install OpenTelemetry

1. Start Jaeger. It stores traces in memory, shows them in a web UI on port 16686, and receives OTLP (the OpenTelemetry protocol) over HTTP on port 4318:

   ```bash
   docker run -d --name jaeger -p 16686:16686 -p 4318:4318 jaegertracing/jaeger:2.23.0
   ```

   The image tag is pinned, like the models: an unpinned `latest` can change under you.

2. Add the OpenTelemetry SDK, the OTLP HTTP exporter and the FastAPI instrumentation to the requirements and install them:

   ```bash
   cat >> requirements.txt <<'EOF'
   opentelemetry-sdk==1.46.2
   opentelemetry-exporter-otlp-proto-http==1.46.2
   opentelemetry-instrumentation-fastapi==0.67b2
   EOF
   pip install -r requirements.txt
   ```

## 2. Add tracing to the app

3. Create `helpdesk/telemetry.py`. It sets up a tracer provider named `helpdesk`, exports spans in batches to `http://localhost:4318` (or whatever `OTEL_EXPORTER_OTLP_ENDPOINT` says), and creates a server span for every HTTP request except the health check and metrics:

```bash
cat > helpdesk/telemetry.py <<'EOF'
"""OpenTelemetry tracing for the helpdesk. Spans go over OTLP/HTTP to OTEL_EXPORTER_OTLP_ENDPOINT
(default http://localhost:4318), for example Jaeger or an OpenTelemetry Collector.
Set OTEL_SDK_DISABLED=true to turn tracing off (the tests and the CI workflow do)."""
import os

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

tracer = trace.get_tracer("helpdesk")


def setup(app):
    if os.getenv("OTEL_SDK_DISABLED", "false").lower() == "true":
        return
    provider = TracerProvider(resource=Resource.create({"service.name": "helpdesk"}))
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    trace.set_tracer_provider(provider)
    FastAPIInstrumentor.instrument_app(app, excluded_urls="healthz,metrics")
EOF
```

4. Replace `helpdesk/llm.py`. The only change is in `_post`: every model call, including each retry and the fallback, now runs inside a span named `chat <model>` with the GenAI attributes. The GenAI semantic conventions are still in Development status, so attribute names can change; check the OpenTelemetry documentation when you upgrade.

```bash
cat > helpdesk/llm.py <<'EOF'
"""Call any OpenAI-compatible chat completions endpoint with a timeout, retries with backoff and jitter,
and a fallback model."""
import logging
import random
import time

import httpx

from helpdesk import config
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
        try:
            result = _with_retries(messages, fallback, options)
        except httpx.HTTPError as err2:
            raise LLMError(f"{primary} and {fallback} failed: {err2!r}") from err2
        result["answered_by"] = "fallback"
    result["latency_ms"] = round((time.perf_counter() - started) * 1000)
    return result
EOF
```

5. Replace `helpdesk/app.py`. It calls `telemetry.setup(app)`, puts the prompt version and cache hit on the request span, and wraps retrieval and prompt building in the `retrieve` and `build_prompt` spans:

```bash
cat > helpdesk/app.py <<'EOF'
import logging
import time
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from opentelemetry import trace
from pydantic import BaseModel, ValidationError

from helpdesk import cache, config, llm, retrieve, telemetry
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


@app.post("/ask")
def ask(q: Question):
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

   The spans record token counts and model names, not the prompt or the answer. Capturing content is opt-in in the conventions, because prompts and answers can contain personal data.

6. Turn tracing off for the unit tests and for CI, where no Jaeger is running:

   ```bash
   cat > tests/conftest.py <<'EOF'
   import os

   os.environ["OTEL_SDK_DISABLED"] = "true"  # no tracing in unit tests
   EOF
   sed -i 's/^      PROMPT_VERSION: answer_v2$/      PROMPT_VERSION: answer_v2\n      OTEL_SDK_DISABLED: "true"           # no trace collector in CI/' .github/workflows/evals.yml
   grep -n OTEL .github/workflows/evals.yml
   python -m pytest -q
   ```

   `grep` shows the new `OTEL_SDK_DISABLED: "true"` line in the workflow's `env:` block, and the tests end with `4 passed`.

## 3. Ask questions and read the traces

7. Start the app:

   ```bash
   uvicorn helpdesk.app:app --port 8000
   ```

8. In a second terminal, ask five questions:

   ```bash
   for q in "How do I export my notes?" "Can I share a notebook?" "Why is my note not syncing?" \
            "How much does Pro cost?" "Can I work offline?"; do
     scripts/ask.sh "$q" | grep latency_ms
   done
   ```

   Five `latency_ms` lines appear, usually a few thousand milliseconds each.

9. Open Jaeger: in the terminal panel, open the **Ports** tab, find port **16686** (add it with **Forward a Port** if it isn't listed), and select the globe icon (**Open in Browser**).

10. On the **Search** page, set **Service** to `helpdesk` and **Operation** to `POST /ask`, then select **Find Traces**. Five traces appear, one per question, each with its duration.

11. Set the sort order to **Longest First** and open the top trace. The timeline shows the span tree: `POST /ask`, with `retrieve`, `build_prompt` and `chat qwen2.5:1.5b` inside it (plus small `http send` and `http receive` spans from the instrumentation). The `chat` span takes almost all the time; `retrieve` and `build_prompt` take under a millisecond. If the slowest trace is much slower than the rest, it is usually the first request after Ollama started: the model was loading into memory, a *cold start*.

12. Select the `chat qwen2.5:1.5b` span and expand its **Tags** (attributes). You see `gen_ai.operation.name` = `chat`, `gen_ai.provider.name` = `ollama`, `gen_ai.request.model` and `gen_ai.response.model` = `qwen2.5:1.5b`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, the temperature and max tokens. Select the `POST /ask` span to see `helpdesk.prompt_version` and `helpdesk.cache_hit`.

13. Optional: ask a question that triggers the fallback and look at its trace:

    ```bash
    # in the app terminal: Ctrl+C, then
    LLM_MODEL=qwen2.5:7b-not-here uvicorn helpdesk.app:app --port 8000
    ```

    Ask one question from the second terminal, then find the newest trace in Jaeger. It has a failed `chat qwen2.5:7b-not-here` span (marked with an error) followed by a `chat qwen2.5:0.5b` span. Restart the app without the variable afterwards.

## 4. Commit and push

14. Stop the app with **Ctrl+C**, then commit and push:

    ```bash
    git add .
    git commit -m "Trace requests with OpenTelemetry GenAI attributes"
    git push
    ```

## Check your work

- Jaeger shows one trace per question for the `helpdesk` service, each with `retrieve`, `build_prompt` and `chat qwen2.5:1.5b` spans.
- The `chat` span carries `gen_ai.request.model`, `gen_ai.response.model`, `gen_ai.usage.input_tokens` and `gen_ai.usage.output_tokens`.
- You found the slowest trace and identified the span that took the time (the model call).

## Clean up

Keep Jaeger running if you continue now; otherwise stop it with `docker stop jaeger` (traces are in memory and are lost, which is fine). While Jaeger is stopped, the app prints `Transient error ... /v1/traces` warnings because it can't export spans; start Jaeger again with `docker start jaeger`, or start the app with `OTEL_SDK_DISABLED=true uvicorn helpdesk.app:app --port 8000`. Stop the Codespace when you take a break (it keeps your files and the downloaded models); keep everything for the next lab.
