# Lab: Retries with backoff, a fallback model and a response cache

**Goal.** Make every model call survive the failures production brings. You wrap `chat()` in retries with exponential backoff and jitter (honouring `Retry-After`, with a cap and an overall deadline), add a fallback to a smaller model that records `answered_by`, add a small on-disk cache with a time-to-live, and prove all three with simulated failures.

**Where and cost.** Your `ai-builder-lab` Codespace, with Ollama running inside it. No API key or paid service. Time: about 30 minutes.

**Before you start.** Continue in your `ai-builder-lab` Codespace from the previous lab:

```bash
docker start ollama
cd /workspaces/ai-builder-lab
uv sync
```

## 1. Pull the fallback model

```bash
docker exec ollama ollama pull qwen2.5:0.5b
docker exec ollama ollama list
```

The list now shows `qwen2.5:1.5b` and `qwen2.5:0.5b`. The smaller model is faster and less capable: good enough to keep the Copilot answering while the main model is unavailable.

## 2. New settings for retries, the cache and fault injection

1. Replace `copilot/settings.py` with this complete version. The new fields are at the end:

```python
"""All configuration in one place, read from environment variables (and a local .env file)."""

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()  # reads .env if it exists; real environment variables win


def _env(name: str, default: str) -> str:
    return os.getenv(name, default)


@dataclass(frozen=True)
class Settings:
    LLM_BASE_URL: str = field(default_factory=lambda: _env("LLM_BASE_URL", "http://localhost:11434/v1"))
    LLM_API_KEY: str = field(default_factory=lambda: _env("LLM_API_KEY", "ollama"))
    LLM_MODEL: str = field(default_factory=lambda: _env("LLM_MODEL", "qwen2.5:1.5b"))
    LLM_FALLBACK_MODEL: str = field(default_factory=lambda: _env("LLM_FALLBACK_MODEL", "qwen2.5:0.5b"))
    EMBED_MODEL: str = field(default_factory=lambda: _env("EMBED_MODEL", "nomic-embed-text"))
    MAX_TOKENS: int = field(default_factory=lambda: int(_env("MAX_TOKENS", "512")))
    TIMEOUT_S: float = field(default_factory=lambda: float(_env("TIMEOUT_S", "60")))
    DAILY_TOKEN_BUDGET: int = field(default_factory=lambda: int(_env("DAILY_TOKEN_BUDGET", "200000")))
    PROMPT_VERSION: str = field(default_factory=lambda: _env("PROMPT_VERSION", "answer_v1"))
    APP_API_KEY: str = field(default_factory=lambda: _env("APP_API_KEY", ""))
    # reliability (added with retries, fallback and the cache)
    MAX_RETRIES: int = field(default_factory=lambda: int(_env("MAX_RETRIES", "3")))
    RETRY_BASE_S: float = field(default_factory=lambda: float(_env("RETRY_BASE_S", "1")))
    RETRY_MAX_WAIT_S: float = field(default_factory=lambda: float(_env("RETRY_MAX_WAIT_S", "20")))
    RETRY_DEADLINE_S: float = field(default_factory=lambda: float(_env("RETRY_DEADLINE_S", "90")))
    CACHE_TTL_S: int = field(default_factory=lambda: int(_env("CACHE_TTL_S", "3600")))
    LLM_FAULT_RATE: float = field(default_factory=lambda: float(_env("LLM_FAULT_RATE", "0")))

    def __getattr__(self, name: str):
        # settings.llm_model works as well as settings.LLM_MODEL
        if name.upper() != name:
            return getattr(self, name.upper())
        raise AttributeError(name)


def load_settings() -> Settings:
    return Settings()


settings = load_settings()
```

2. Replace `.env.example` with this version, so teammates see the new settings:

```text
# Copy to .env and change what you need. Never put a real key in this file: it is committed.
LLM_BASE_URL=http://localhost:11434/v1
LLM_API_KEY=ollama
LLM_MODEL=qwen2.5:1.5b
LLM_FALLBACK_MODEL=qwen2.5:0.5b
EMBED_MODEL=nomic-embed-text
MAX_TOKENS=512
TIMEOUT_S=60
DAILY_TOKEN_BUDGET=200000
PROMPT_VERSION=answer_v1
# Reliability: retries, fallback, cache and simulated failures
MAX_RETRIES=3
RETRY_BASE_S=1
RETRY_MAX_WAIT_S=20
RETRY_DEADLINE_S=90
CACHE_TTL_S=3600
LLM_FAULT_RATE=0
```

Your own `.env` doesn't need the new lines: the defaults in `settings.py` apply. Keep `LLM_FAULT_RATE=0` there; you will turn faults on for single commands only.

3. The cache will write to a `cache/` folder that must not be committed. Replace `.gitignore` with:

```text
.venv/
.env
__pycache__/
*.db
usage.jsonl
traces/
cache/
```

## 3. Retries, fallback and cache in the client

Replace `copilot/llm.py` with this complete version. `stream_chat()` is unchanged; `chat()` now goes through several layers:

```python
"""One small client for any OpenAI-compatible chat completions API (Ollama locally, or a hosted provider).

chat() adds, around every call: a budget check, retries with backoff and jitter, a fallback model,
a small disk cache, simulated failures for testing (LLM_FAULT_RATE) and a usage record.
"""

import hashlib
import json
import logging
import random
import re
import time
from dataclasses import asdict, dataclass
from pathlib import Path

import httpx

from copilot import usage
from copilot.settings import settings

log = logging.getLogger("copilot.llm")

CACHE_DIR = Path("cache")
RETRYABLE = {408, 409, 429, 500, 502, 503, 504, 529}


@dataclass
class ChatResult:
    text: str
    model: str
    input_tokens: int
    output_tokens: int
    latency_ms: float
    tool_calls: list | None = None
    answered_by: str | None = None
    cached: bool = False


class LLMError(Exception):
    def __init__(self, message: str, status: int | None = None, retry_after: float | None = None):
        super().__init__(message)
        self.status = status
        self.retry_after = retry_after

    @property
    def retryable(self) -> bool:
        return self.status is None or self.status in RETRYABLE  # None = timeout or connection error


def _headers() -> dict:
    return {"Authorization": f"Bearer {settings.LLM_API_KEY}"}


def _check_budget() -> None:
    spent = usage.tokens_today()
    if spent >= settings.DAILY_TOKEN_BUDGET:
        raise usage.BudgetExceeded(
            f"Daily token budget spent: {spent} of {settings.DAILY_TOKEN_BUDGET} tokens used today. "
            "Raise DAILY_TOKEN_BUDGET or try again tomorrow."
        )


def _maybe_inject_fault() -> None:
    """For testing only: with LLM_FAULT_RATE=0.5, half of all calls fail with a simulated 429 before reaching the server."""
    if settings.LLM_FAULT_RATE > 0 and random.random() < settings.LLM_FAULT_RATE:
        raise LLMError("simulated 429 (LLM_FAULT_RATE)", status=429, retry_after=None)


def _post_once(body: dict) -> dict:
    _maybe_inject_fault()
    timeout = httpx.Timeout(settings.TIMEOUT_S, connect=5.0)
    try:
        r = httpx.post(f"{settings.LLM_BASE_URL}/chat/completions", json=body, headers=_headers(), timeout=timeout)
    except httpx.TimeoutException as e:
        raise LLMError(f"timeout calling {body['model']}: {e}") from e
    except httpx.HTTPError as e:
        raise LLMError(f"could not reach the model server at {settings.LLM_BASE_URL}: {e}") from e
    if r.status_code != 200:
        retry_after = r.headers.get("retry-after")
        raise LLMError(
            f"HTTP {r.status_code} from {body['model']}: {r.text[:300]}",
            status=r.status_code,
            retry_after=float(retry_after) if retry_after and retry_after.isdigit() else None,
        )
    return r.json()


def _post_with_retries(body: dict) -> dict:
    """Retry timeouts, 429 and 5xx with exponential backoff and jitter, honouring Retry-After,
    up to MAX_RETRIES retries and RETRY_DEADLINE_S seconds in total. Other errors are raised at once."""
    start = time.monotonic()
    attempt = 0
    while True:
        try:
            return _post_once(body)
        except LLMError as e:
            if not e.retryable or attempt >= settings.MAX_RETRIES:
                raise
            wait = e.retry_after if e.retry_after is not None else settings.RETRY_BASE_S * 2 ** attempt
            wait = min(wait, settings.RETRY_MAX_WAIT_S) + random.uniform(0, settings.RETRY_BASE_S)
            if time.monotonic() - start + wait > settings.RETRY_DEADLINE_S:
                raise LLMError(f"gave up after {attempt + 1} attempts (deadline): {e}", status=e.status) from e
            attempt += 1
            log.warning("model call failed (%s); retry %d in %.1f s", e, attempt, wait)
            usage.record(body["model"], 0, 0, 0, error=str(e)[:120], retry=attempt, wait_s=round(wait, 2))
            time.sleep(wait)


def _cache_key(body: dict, prompt_version: str) -> str:
    def norm(text):
        return re.sub(r"\s+", " ", str(text)).strip().lower()

    material = {
        "model": body["model"],
        "prompt_version": prompt_version,
        "messages": [{"role": m["role"], "content": norm(m.get("content", ""))} for m in body["messages"]],
        "max_tokens": body["max_tokens"],
        "temperature": body["temperature"],
        "response_format": body.get("response_format"),
    }
    return hashlib.sha256(json.dumps(material, sort_keys=True).encode()).hexdigest()


def _cache_get(key: str) -> ChatResult | None:
    path = CACHE_DIR / f"{key}.json"
    if settings.CACHE_TTL_S <= 0 or not path.exists():
        return None
    if time.time() - path.stat().st_mtime > settings.CACHE_TTL_S:
        path.unlink(missing_ok=True)  # expired
        return None
    return ChatResult(**json.loads(path.read_text(encoding="utf-8")))


def _cache_put(key: str, result: ChatResult) -> None:
    if settings.CACHE_TTL_S <= 0:
        return
    CACHE_DIR.mkdir(exist_ok=True)
    (CACHE_DIR / f"{key}.json").write_text(json.dumps(asdict(result)), encoding="utf-8")


def chat(messages, *, model=None, max_tokens=None, temperature=0.2, response_format=None, tools=None,
         user="local", prompt_version=None, cache=True) -> ChatResult:
    """Send one chat request and return the text, token counts and latency.

    Tries `model` (default LLM_MODEL) with retries; if it is missing or keeps failing, tries
    LLM_FALLBACK_MODEL once more with retries and sets answered_by to the model that answered."""
    model = model or settings.LLM_MODEL
    prompt_version = prompt_version or settings.PROMPT_VERSION
    body = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens or settings.MAX_TOKENS,
        "temperature": temperature,
    }
    if response_format:
        body["response_format"] = response_format
    if tools:
        body["tools"] = tools

    _check_budget()
    use_cache = cache and not tools
    key = _cache_key(body, prompt_version) if use_cache else None
    if key and (hit := _cache_get(key)):
        hit.cached, hit.latency_ms = True, 0.0
        usage.record(hit.model, 0, 0, 0, user=user, answered_by=hit.answered_by, cached=True, prompt_version=prompt_version)
        return hit

    start = time.perf_counter()
    candidates = [model]
    if settings.LLM_FALLBACK_MODEL and settings.LLM_FALLBACK_MODEL != model:
        candidates.append(settings.LLM_FALLBACK_MODEL)
    last_error = None
    for name in candidates:
        try:
            data = _post_with_retries({**body, "model": name})
            break
        except LLMError as e:
            last_error = e
            # fall back only on errors another model can fix: overloads, timeouts, a missing model
            if not (e.retryable or e.status == 404):
                raise
            log.warning("model %s failed: %s", name, e)
    else:
        raise LLMError(f"all models failed; last error: {last_error}", status=last_error.status)

    latency_ms = (time.perf_counter() - start) * 1000
    message = data["choices"][0]["message"]
    u = data.get("usage") or {}
    result = ChatResult(
        text=message.get("content") or "",
        model=data.get("model", name),
        input_tokens=u.get("prompt_tokens", 0),
        output_tokens=u.get("completion_tokens", 0),
        latency_ms=latency_ms,
        tool_calls=message.get("tool_calls"),
        answered_by=name,
    )
    usage.record(result.model, result.input_tokens, result.output_tokens, latency_ms, user=user,
                 answered_by=name, fallback=name != model, prompt_version=prompt_version)
    # Cache only answers from the model that was asked for. A fallback answer stored under the
    # primary model's key would keep being served after the primary model recovers.
    if key and name == model:
        _cache_put(key, result)
    return result


class StreamResponse:
    """Iterate over it to get text deltas as they arrive. After the loop, read .text, .ttft_ms,
    .latency_ms and the token counts. Usage is recorded when the stream ends."""

    def __init__(self, messages, *, model=None, max_tokens=None, temperature=0.2, user="local"):
        self.model = model or settings.LLM_MODEL
        self.user = user
        self.body = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens or settings.MAX_TOKENS,
            "temperature": temperature,
            "stream": True,
            "stream_options": {"include_usage": True},
        }
        self.text = ""
        self.ttft_ms = None
        self.latency_ms = None
        self.input_tokens = 0
        self.output_tokens = 0
        self.finish_reason = None
        self._gen = self._run()

    def __iter__(self):
        return self

    def __next__(self) -> str:
        return next(self._gen)

    def _run(self):
        _check_budget()
        start = time.perf_counter()
        parts = []
        timeout = httpx.Timeout(settings.TIMEOUT_S, connect=5.0)
        try:
            with httpx.stream("POST", f"{settings.LLM_BASE_URL}/chat/completions", json=self.body,
                              headers=_headers(), timeout=timeout) as r:
                if r.status_code != 200:
                    r.read()
                    raise LLMError(f"model call failed with HTTP {r.status_code}: {r.text[:300]}", status=r.status_code)
                for line in r.iter_lines():
                    if not line.startswith("data: ") or line == "data: [DONE]":
                        continue
                    chunk = json.loads(line[len("data: "):])
                    if chunk.get("usage"):
                        self.input_tokens = chunk["usage"].get("prompt_tokens", 0)
                        self.output_tokens = chunk["usage"].get("completion_tokens", 0)
                    for choice in chunk.get("choices", []):
                        delta = (choice.get("delta") or {}).get("content") or ""
                        if choice.get("finish_reason"):
                            self.finish_reason = choice["finish_reason"]
                        if delta:
                            if self.ttft_ms is None:
                                self.ttft_ms = (time.perf_counter() - start) * 1000
                            parts.append(delta)
                            yield delta
        except httpx.HTTPError as e:
            raise LLMError(f"stream failed: {e}") from e
        self.latency_ms = (time.perf_counter() - start) * 1000
        self.text = "".join(parts)
        usage.record(self.model, self.input_tokens, self.output_tokens, self.latency_ms, user=self.user,
                     streamed=True, ttft_ms=round(self.ttft_ms or 0))


def stream_chat(messages, **kw) -> StreamResponse:
    """Stream a chat answer:  s = stream_chat(msgs); for delta in s: print(delta, end="")"""
    return StreamResponse(messages, **kw)
```

How a call flows now:

1. **Budget check**, as before.
2. **Cache**: the key is a hash of the model, the prompt version, the normalised messages (lower case, collapsed spaces) and the parameters. A fresh entry (younger than `CACHE_TTL_S`) is returned at once with `cached=True`, logged with zero tokens. Calls with tools are never cached.
3. **Fault injection**: with `LLM_FAULT_RATE` above 0, that share of calls fails with a simulated 429 before reaching Ollama.
4. **Retries**: timeouts, 429 and 5xx are retried up to `MAX_RETRIES` times. The wait is `Retry-After` if the server sent one, otherwise 1, 2, 4 seconds (capped at `RETRY_MAX_WAIT_S`), plus random jitter. If the next wait would pass `RETRY_DEADLINE_S`, it gives up. Each retry is logged in `usage.jsonl` with the error and the wait. Errors like 400 or 401 are raised at once.
5. **Fallback**: if the primary model is missing (404) or still failing after its retries, the same request goes to `LLM_FALLBACK_MODEL`, with its own retries. `answered_by` records which model answered, and the usage line has `"fallback": true`. A fallback answer is not written to the cache: it is stored under the primary model's key, so it would keep being served after the primary model recovers.

This response cache is not the same as a provider's **prompt caching**. Prompt caching still calls the model and bills the reused start of the prompt at a discount. A response cache returns a stored answer with no model call at all, so it saves the whole call, but it can serve a stale answer after a policy changes (keep `CACHE_TTL_S` short) and must never return one customer's answer to another. The key here holds the full messages, so a question that includes a customer's own data gets its own entry; never cache by the question alone.

## 4. Show answered_by and the cache in the ask command

Replace `copilot/ask.py`:

```python
"""Ask the Copilot one question from the command line:  uv run python -m copilot.ask "How do I return a tent?" """

import sys

from copilot.llm import LLMError, chat
from copilot.usage import BudgetExceeded

SYSTEM = (
    "You are the TrailMart Support Copilot, a helpful assistant for TrailMart, an online shop for outdoor gear. "
    "Answer in at most 4 short sentences. If you are not sure, say so and suggest contacting support@example.com."
)


def main() -> int:
    question = " ".join(sys.argv[1:]).strip()
    if not question:
        print('Usage: uv run python -m copilot.ask "your question"')
        return 2
    try:
        result = chat([{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}])
    except BudgetExceeded as e:
        print(f"Refused: {e}")
        return 1
    except LLMError as e:
        print(f"Error: {e}")
        return 1
    print(result.text)
    source = "cache" if result.cached else f"{result.latency_ms:.0f} ms"
    print(f"\n[answered_by {result.answered_by} | {result.input_tokens} in, {result.output_tokens} out | {source}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

## 5. Simulate failures and read the log

1. Start with an empty log so the results are easy to read:

```bash
rm -f usage.jsonl
```

2. **Injected 429s.** Ask three different questions with 70% of calls failing:

```bash
for q in "Can I return boots I have worn outside?" "How long does delivery to Chennai take?" "How do I clean a tent?"; do
  LLM_FAULT_RATE=0.7 uv run python -m copilot.ask "$q"
done
```

You see lines like `model call failed (simulated 429 (LLM_FAULT_RATE)); retry 1 in 1.6 s`, then `retry 2 in 2.4 s`, with growing waits, and then an answer. Now and then all retries of the main model fail and the answer comes from `qwen2.5:0.5b`, which the footer shows as `answered_by qwen2.5:0.5b`.

3. **Everything fails.** Make every call fail, to see the cap and the clean error:

```bash
LLM_FAULT_RATE=1 uv run python -m copilot.ask "Do you deliver on Sundays?"
```

After three retries of each model (about 15 to 20 seconds of waiting in total), it prints `Error: all models failed; last error: ...` instead of a stack trace.

4. **A missing primary model.** Point the main model at one you haven't pulled:

```bash
LLM_MODEL=qwen2.5:3b uv run python -m copilot.ask "Can I return boots I have worn outside?"
```

You see `model qwen2.5:3b failed: HTTP 404 ... not found`, with no retries (a missing model won't appear by waiting), then an answer with `answered_by qwen2.5:0.5b`.

5. **The cache.** Ask a question you asked in step 2 again, with different spacing and capitals:

```bash
uv run python -m copilot.ask "can I return boots I have worn   OUTSIDE?"
```

The answer appears instantly, and the footer ends in `| cache]`.

6. Read the log:

```bash
grep -c '"retry"' usage.jsonl
grep '"fallback": true' usage.jsonl
grep '"cached": true' usage.jsonl
```

The first command counts the retry lines; the second shows the calls answered by the fallback model; the third shows the cache hit with zero tokens.

## 6. Tests, then commit

1. Create `tests/test_reliability.py`. It replaces the HTTP call with a scripted one, and replaces `time.sleep`, so the tests check the retry, fallback and cache logic in well under a second:

```python
import dataclasses

import pytest

from copilot import llm, usage

OK = {"model": "m", "choices": [{"message": {"content": "hello"}}], "usage": {"prompt_tokens": 5, "completion_tokens": 2}}


@pytest.fixture(autouse=True)
def isolate(tmp_path, monkeypatch):
    monkeypatch.setattr(usage, "USAGE_FILE", tmp_path / "usage.jsonl")
    monkeypatch.setattr(llm, "CACHE_DIR", tmp_path / "cache")
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)  # no real waiting in tests
    fast = dataclasses.replace(llm.settings, LLM_MODEL="primary", LLM_FALLBACK_MODEL="fallback",
                               RETRY_BASE_S=0.01, MAX_RETRIES=3, CACHE_TTL_S=3600, LLM_FAULT_RATE=0.0)
    monkeypatch.setattr(llm, "settings", fast)


def scripted(monkeypatch, outcomes):
    """Replace the HTTP call: each outcome is an int status (raise) or 'ok'."""
    calls = []

    def _post_once(body):
        calls.append(body["model"])
        outcome = outcomes[len(calls) - 1]
        if outcome == "ok":
            return {**OK, "model": body["model"]}
        raise llm.LLMError(f"HTTP {outcome}", status=outcome)

    monkeypatch.setattr(llm, "_post_once", _post_once)
    return calls


def test_429_is_retried_then_succeeds(monkeypatch):
    calls = scripted(monkeypatch, [429, 429, "ok"])
    r = llm.chat([{"role": "user", "content": "hi"}])
    assert r.text == "hello" and calls == ["primary"] * 3 and r.answered_by == "primary"


def test_400_is_not_retried(monkeypatch):
    calls = scripted(monkeypatch, [400])
    with pytest.raises(llm.LLMError):
        llm.chat([{"role": "user", "content": "hi"}])
    assert calls == ["primary"]


def test_missing_model_falls_back(monkeypatch):
    calls = scripted(monkeypatch, [404, "ok", "ok"])
    r = llm.chat([{"role": "user", "content": "hi"}])
    assert calls == ["primary", "fallback"] and r.answered_by == "fallback"
    # a fallback answer is not cached, so the next call tries the primary model again
    again = llm.chat([{"role": "user", "content": "hi"}])
    assert calls == ["primary", "fallback", "primary"] and not again.cached


def test_repeated_question_comes_from_cache(monkeypatch):
    calls = scripted(monkeypatch, ["ok"])
    first = llm.chat([{"role": "user", "content": "Do you ship to Pune?"}])
    second = llm.chat([{"role": "user", "content": "  do you ship to   PUNE? "}])
    assert calls == ["primary"]
    assert not first.cached and second.cached and second.text == "hello"
```

2. Run all tests:

```bash
uv run pytest
```

Expected: `12 passed`.

3. Commit and push:

```bash
git status --short
git add .
git commit -m "Retries with backoff and jitter, fallback model, response cache, fault injection"
git push
```

`git status --short` must not list `cache/` or `usage.jsonl`.

## Check your work

- With `LLM_FAULT_RATE=0.7`, injected 429s are retried with growing waits, and the retries are in `usage.jsonl`.
- With a missing primary model, the answer comes from `qwen2.5:0.5b` and the log line has `"answered_by": "qwen2.5:0.5b"` and `"fallback": true`.
- A repeated question is served from the cache (`| cache]` in the footer, `"cached": true` in the log).
- `uv run pytest` reports `12 passed`.

## Clean up

Make sure `LLM_FAULT_RATE` is `0` (or absent) in your `.env`. Stop the Codespace when you take a break (**Code > Codespaces > ... > Stop codespace**); it keeps your files, the cache and both models. Keep everything for the next lab. You can delete the `cache/` folder at any time to start with an empty cache.
