# Lab: Add timeouts, retries, a fallback model and a response cache

**Goal:** make the helpdesk's model calls survive failures the way an AI gateway would: a timeout on every call, up to two retries with exponential backoff and jitter for errors that are safe to retry, a fallback to a second model, an `answered_by` field that shows which model answered, and an in-memory response cache with a time-to-live.

**Where and cost:** your `llmops-lab` GitHub Codespace, with Ollama running in it. About 20 minutes. Free within your Codespaces allowance.

**Before you start:** continue in your `llmops-lab` Codespace from the benchmark lab. If it was stopped, open it and run `docker start ollama`. Stop the app if it is still running.

## 1. Replace the model client

1. Replace `helpdesk/llm.py` with the resilient version. Paste this into the terminal:

```bash
cat > helpdesk/llm.py <<'EOF'
"""Call any OpenAI-compatible chat completions endpoint with a timeout, retries with backoff and jitter,
and a fallback model."""
import logging
import random
import time

import httpx

from helpdesk import config

MAX_RETRIES = 2          # retries after the first attempt, for each model
BACKOFF_BASE_S = 0.5     # waits about 0.5 s, then 1 s, each plus random jitter
RETRYABLE_STATUS = {429, 500, 502, 503, 504}
log = logging.getLogger("uvicorn.error")


class LLMError(Exception):
    """Neither the primary nor the fallback model gave an answer."""


def _post(messages, model, options):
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
    return {
        "text": data["choices"][0]["message"]["content"],
        "model": data.get("model", model),
        "input_tokens": usage.get("prompt_tokens", 0),
        "output_tokens": usage.get("completion_tokens", 0),
        "latency_ms": round((time.perf_counter() - started) * 1000),
    }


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

   What changed:
   - **Timeout:** every call still uses `LLM_TIMEOUT_S` (30 seconds by default), so a stuck model can't hold a request forever.
   - **Retries:** `_with_retries` tries again only for errors that are safe to retry: timeouts and connection errors, HTTP 429 (rate limited) and 5xx (server errors). A 400 or 404 means the request itself is wrong, so it fails at once. The waits grow (0.5 s, then 1 s) and add random *jitter*, so many clients don't retry at the same moment.
   - **Fallback:** if the primary model still fails, `chat()` tries `LLM_FALLBACK_MODEL` and sets `answered_by` to `fallback`. If both fail, it raises `LLMError`.
   - `chat()` also accepts a `fallback_model` and extra request options (such as `response_format`), which the next lab uses.

## 2. Add a response cache

2. Create `helpdesk/cache.py`:

```bash
cat > helpdesk/cache.py <<'EOF'
"""A small in-memory response cache with a time-to-live. One process only: use Redis or similar when you run several."""
import os
import re
import time

TTL_S = float(os.getenv("CACHE_TTL_S", "300"))  # 0 turns the cache off
_store = {}


def normalise(question):
    return re.sub(r"\s+", " ", question.strip().lower()).rstrip("?.! ")


def make_key(model, prompt_version, question):
    return (model, prompt_version, normalise(question))


def get(key):
    hit = _store.get(key)
    if hit and time.monotonic() - hit[0] < TTL_S:
        return hit[1]
    _store.pop(key, None)
    return None


def put(key, value):
    if TTL_S > 0:
        _store[key] = (time.monotonic(), value)


def clear():
    _store.clear()
EOF
```

   The key is the model, the prompt version and the *normalised* question (lower case, extra spaces and the final question mark removed). Changing the model or the prompt must never return an answer made by the old one, so both are part of the key. `CACHE_TTL_S` sets how long an answer stays valid.

3. Replace `helpdesk/app.py`, so `/ask` uses the cache, returns `answered_by` and `cached`, and answers HTTP 503 with a clear message when no model can answer:

```bash
cat > helpdesk/app.py <<'EOF'
import logging
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from helpdesk import cache, config, llm, retrieve

app = FastAPI(title="Nimbus Notes helpdesk")
PROMPTS = Path(__file__).parent / "prompts"
log = logging.getLogger("uvicorn.error")


class Question(BaseModel):
    question: str
    user: str = "anonymous"


def build_messages(question, docs):
    template = (PROMPTS / f"{config.PROMPT_VERSION}.txt").read_text()
    context = "\n\n".join(f"[{d['id']}]\n{d['text']}" for d in docs) or "(no articles found)"
    return [
        {"role": "system", "content": template.format(context=context)},
        {"role": "user", "content": question},
    ]


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.post("/ask")
def ask(q: Question):
    started = time.perf_counter()
    key = cache.make_key(config.MODEL, config.PROMPT_VERSION, q.question)
    hit = cache.get(key)
    if hit:
        return {**hit, "cached": True, "latency_ms": round((time.perf_counter() - started) * 1000)}
    docs = retrieve.search(q.question)
    try:
        result = llm.chat(build_messages(q.question, docs))
    except llm.LLMError as err:
        log.error(f"ask: {err}")
        raise HTTPException(status_code=503, detail="The assistant is unavailable right now. Please try again shortly.")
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
EOF
```

   Only answers from the primary model are cached. The cache key names the primary model, so storing a fallback answer under it would keep serving the fallback's answer after the primary recovers.

4. The cache would make `scripts/load.py` measure cache hits instead of the model. Replace it with a version that tags each question so it is unique:

```bash
cat > scripts/load.py <<'EOF'
"""Send N questions with C in parallel to the helpdesk and print latency percentiles.
Each question gets a unique tag, so the response cache does not hide the model's real latency.
Usage: python scripts/load.py --n 20 --c 4"""
import argparse
import concurrent.futures as cf
import statistics
import time

import httpx

QUESTIONS = ["How do I export my notes?", "Can I share a notebook?", "Why is my note not syncing?",
             "How much does Pro cost?", "How do I reset my password?", "Can I work offline?"]
RUN = int(time.time())


def one(i):
    question = f"{QUESTIONS[i % len(QUESTIONS)]} (load test {RUN}-{i})"
    started = time.perf_counter()
    try:
        r = httpx.post("http://localhost:8000/ask", json={"question": question, "user": f"load-{i % 3}"}, timeout=120)
        ok = r.status_code == 200
    except httpx.HTTPError:
        ok = False
    return ok, (time.perf_counter() - started) * 1000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--c", type=int, default=4)
    a = ap.parse_args()
    started = time.perf_counter()
    with cf.ThreadPoolExecutor(a.c) as pool:
        results = list(pool.map(one, range(a.n)))
    took = time.perf_counter() - started
    lat = sorted(ms for ok, ms in results if ok)
    errors = sum(1 for ok, _ in results if not ok)
    if lat:
        p95 = lat[max(0, int(len(lat) * 0.95) - 1)]
        print(f"requests={a.n} concurrency={a.c} errors={errors} p50={statistics.median(lat):.0f}ms p95={p95:.0f}ms throughput={a.n / took:.2f} req/s")
    else:
        print(f"requests={a.n} errors={errors}: no successful request")


if __name__ == "__main__":
    main()
EOF
```

## 3. Test the fallback

5. Start the app with a primary model that doesn't exist:

   ```bash
   LLM_MODEL=qwen2.5:7b-not-here uvicorn helpdesk.app:app --port 8000
   ```

6. In a second terminal, ask a question:

   ```bash
   scripts/ask.sh "How do I reset my password?"
   ```

   The answer shows `"model": "qwen2.5:0.5b"` and `"answered_by": "fallback"`. In the app's terminal you see a warning like `llm: qwen2.5:7b-not-here failed (HTTPStatusError("Client error '404 Not Found' ...")); falling back to qwen2.5:0.5b`. A 404 is not retried, so the fallback starts at once.

7. Restore the normal setting: stop the app with **Ctrl+C** and start it again without the variable:

   ```bash
   uvicorn helpdesk.app:app --port 8000
   ```

## 4. See the cache work

8. In the second terminal, ask the same question twice, the second time with different capitals and spacing:

   ```bash
   scripts/ask.sh "Can I work offline?"
   scripts/ask.sh "  can I work OFFLINE "
   ```

   The first answer shows `"answered_by": "primary"`, `"cached": false` and a `latency_ms` of a few thousand. The second shows `"cached": true` and a `latency_ms` of 0 or 1: it was served from memory without calling the model.

## 5. Test, commit and push

9. Replace `tests/test_app.py`. It now resets the cache before each test, checks `answered_by`, and adds one test for the cache:

```bash
cat > tests/test_app.py <<'EOF'
import pytest
from fastapi.testclient import TestClient

from helpdesk import app as app_module
from helpdesk import cache, retrieve

calls = []


def fake_chat(messages, model=None, **kwargs):
    calls.append(messages)
    return {"text": "Open Settings > Data > Export.", "model": "fake", "answered_by": "primary",
            "input_tokens": 120, "output_tokens": 9, "latency_ms": 5}


@pytest.fixture(autouse=True)
def clean_state(monkeypatch):
    cache.clear()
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


def test_repeated_question_is_served_from_the_cache():
    client = TestClient(app_module.app)
    first = client.post("/ask", json={"question": "How do I export my notes?"}).json()
    second = client.post("/ask", json={"question": "  how do I EXPORT my notes "}).json()
    assert first["cached"] is False
    assert second["cached"] is True
    assert second["answer"] == first["answer"]
    assert len(calls) == 1
EOF
```

10. Run the tests:

    ```bash
    python -m pytest -q
    ```

    The last line reads `3 passed`. A `DeprecationWarning` from a library may also appear; you can ignore it.

11. Stop the app with **Ctrl+C**, then commit and push:

    ```bash
    git add .
    git commit -m "Add retries, fallback model and response cache"
    git push
    ```

## Check your work

- With `LLM_MODEL` set to a model that doesn't exist, `/ask` still answers, with `"answered_by": "fallback"` and `"model": "qwen2.5:0.5b"`.
- Asking the same question twice returns `"cached": true` the second time, in a few milliseconds.
- `python -m pytest -q` shows `3 passed`, including `test_repeated_question_is_served_from_the_cache`.

## Clean up

Nothing to clean up: the cache lives in the app's memory and empties when the app stops. Stop the Codespace when you take a break (it keeps your files and the downloaded models); keep everything for the next lab.
