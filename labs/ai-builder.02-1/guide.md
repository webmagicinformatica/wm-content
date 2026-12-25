# Lab: Stream answers and return validated JSON

**Goal.** Make the Copilot feel fast and give it machine-readable output. You add `stream_chat()`, which prints the answer as it is generated and measures time to first token, and a triage step that turns a customer message into a validated `TicketTriage` object, with a business check on the order id and one retry that shows the model its own error.

**Where and cost.** Your `ai-builder-lab` Codespace from the previous lab, with Ollama running inside it. No API key or paid service. Time: about 30 minutes; the model calls take a few seconds each on the Codespace's CPU.

**Before you start.** Continue in your `ai-builder-lab` Codespace from the previous lab. In its terminal:

```bash
docker start ollama
cd /workspaces/ai-builder-lab
uv sync
```

`docker start ollama` prints `ollama`; if it says the container doesn't exist, run the `docker run` and `ollama pull qwen2.5:1.5b` commands from the previous lab again.

## 1. Add stream_chat() to the client

Streaming uses the same `/chat/completions` endpoint with `"stream": true`. The server sends server-sent events (lines starting with `data: `), each with a small text delta; with `stream_options.include_usage` the last event carries the token counts, and `data: [DONE]` ends the stream.

1. Replace `copilot/llm.py` with this complete version. `chat()` is unchanged; `StreamResponse` and `stream_chat()` are new:

```python
"""One small client for any OpenAI-compatible chat completions API (Ollama locally, or a hosted provider)."""

import json
import time
from dataclasses import dataclass

import httpx

from copilot import usage
from copilot.settings import settings


@dataclass
class ChatResult:
    text: str
    model: str
    input_tokens: int
    output_tokens: int
    latency_ms: float
    tool_calls: list | None = None
    answered_by: str | None = None


class LLMError(Exception):
    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


def _headers() -> dict:
    return {"Authorization": f"Bearer {settings.LLM_API_KEY}"}


def _check_budget() -> None:
    spent = usage.tokens_today()
    if spent >= settings.DAILY_TOKEN_BUDGET:
        raise usage.BudgetExceeded(
            f"Daily token budget spent: {spent} of {settings.DAILY_TOKEN_BUDGET} tokens used today. "
            "Raise DAILY_TOKEN_BUDGET or try again tomorrow."
        )


def chat(messages, *, model=None, max_tokens=None, temperature=0.2, response_format=None, tools=None, user="local") -> ChatResult:
    """Send one chat request and return the text, token counts and latency."""
    _check_budget()
    model = model or settings.LLM_MODEL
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

    start = time.perf_counter()
    try:
        r = httpx.post(f"{settings.LLM_BASE_URL}/chat/completions", json=body, headers=_headers(), timeout=settings.TIMEOUT_S)
    except httpx.HTTPError as e:
        raise LLMError(f"could not reach the model server at {settings.LLM_BASE_URL}: {e}") from e
    latency_ms = (time.perf_counter() - start) * 1000
    if r.status_code != 200:
        raise LLMError(f"model call failed with HTTP {r.status_code}: {r.text[:300]}", status=r.status_code)

    data = r.json()
    message = data["choices"][0]["message"]
    u = data.get("usage") or {}
    result = ChatResult(
        text=message.get("content") or "",
        model=data.get("model", model),
        input_tokens=u.get("prompt_tokens", 0),
        output_tokens=u.get("completion_tokens", 0),
        latency_ms=latency_ms,
        tool_calls=message.get("tool_calls"),
        answered_by=model,
    )
    usage.record(result.model, result.input_tokens, result.output_tokens, latency_ms, user=user)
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

`stream_chat()` returns an object you loop over to get the text pieces. When the loop ends it has `.text` (the whole answer), `.ttft_ms`, `.latency_ms` and the token counts, and the call is in `usage.jsonl` with `"streamed": true` and `ttft_ms`.

2. Create the folder `scripts` and the file `scripts/stream_vs_block.py`, which asks the same question twice, streamed and blocking:

```python
"""Compare a streamed and a blocking answer to the same question:  uv run python -m scripts.stream_vs_block"""

from copilot.llm import chat, stream_chat

QUESTION = "I want to return a tent I bought three weeks ago. What should I do?"
MESSAGES = [
    {"role": "system", "content": "You are TrailMart's support assistant. Answer in about 5 sentences."},
    {"role": "user", "content": QUESTION},
]

print("--- streamed ---")
s = stream_chat(MESSAGES)
for delta in s:
    print(delta, end="", flush=True)
print(f"\n\nstreamed: first token after {s.ttft_ms:.0f} ms, finished after {s.latency_ms:.0f} ms, "
      f"{s.output_tokens} output tokens")

print("\n--- blocking ---")
r = chat(MESSAGES)
print(r.text)
print(f"\nblocking: nothing to show for {r.latency_ms:.0f} ms, then the whole answer at once")
```

3. Run it:

```bash
uv run python -m scripts.stream_vs_block
```

The streamed answer starts typing itself out almost at once, then a summary line such as `streamed: first token after 380 ms, finished after 11647 ms, 260 output tokens`. The blocking call shows nothing until it prints a line such as `blocking: nothing to show for 7011 ms, then the whole answer at once`. Your numbers differ, and the two totals are not comparable, because the two calls generate answers of different lengths (here the streamed one was longer). Compare the streamed first token with the blocking total: that gap is the speed a user feels.

## 2. Define TicketTriage and send its JSON Schema

1. Create `copilot/schemas.py`:

```python
"""Structured outputs: the shapes we ask the model to fill, as Pydantic models."""

import re
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator

ORDER_ID = re.compile(r"^TM-\d{5}$")


class Category(str, Enum):
    returns = "returns"
    delivery = "delivery"
    product = "product"
    account = "account"
    other = "other"


class Priority(str, Enum):
    low = "low"
    normal = "normal"
    high = "high"


class TicketTriage(BaseModel):
    # Strict structured output needs every field required and no extra properties.
    # "Unknown" is therefore a required field that may be null (str | None, no default), not an optional one.
    model_config = ConfigDict(extra="forbid")  # adds "additionalProperties": false to the schema

    category: Category = Field(description="The main topic of the customer's message")
    priority: Priority = Field(description="high if the customer is blocked or upset, low for general questions")
    order_id: str | None = Field(
        description="The order id exactly as written by the customer, like TM-12345. null if there is none.",
    )
    summary: str = Field(description="One sentence of at most 25 words")

    # A business check in code: it is not part of the JSON Schema sent to the model.
    @field_validator("order_id")
    @classmethod
    def order_id_format(cls, v: str | None) -> str | None:
        if v is not None and not ORDER_ID.match(v):
            raise ValueError(f"order_id {v!r} must be TM- followed by exactly 5 digits, or null if the message has none")
        return v


def response_format(model_cls: type[BaseModel], name: str | None = None) -> dict:
    """The OpenAI-compatible response_format that constrains output to this model's JSON Schema.
    strict: providers that support it (OpenAI, for example) then guarantee the shape; Ollama enforces it anyway."""
    return {
        "type": "json_schema",
        "json_schema": {"name": name or model_cls.__name__, "strict": True, "schema": model_cls.model_json_schema()},
    }
```

Look at three choices. `Category` and `Priority` are enums, so the model can only pick listed values. `order_id` is required but nullable (`str | None` with no default): it is always present and may be `null`, so the model is never forced to invent one. Strict structured output, which `response_format()` asks for with `"strict": true`, needs exactly this: every field required and no extra properties (`extra="forbid"` adds `"additionalProperties": false`). Providers such as OpenAI reject an optional field in strict mode; Ollama constrains the output either way. And the order-id format check is a Pydantic validator in code: it runs on every parse, but it isn't part of the schema sent to the model.

2. See the JSON Schema that Pydantic generates:

```bash
uv run python -c "import json; from copilot.schemas import TicketTriage; print(json.dumps(TicketTriage.model_json_schema(), indent=2))"
```

You see `properties` for the four fields, all four listed under `required`, `"additionalProperties": false`, the enum values under `$defs`, `order_id` allowing `string` or `null`, and the descriptions. This schema goes to Ollama in `response_format`, which constrains the model's output to this shape.

## 3. Business checks and one retry

1. Create `copilot/triage.py`. It sends the schema, parses the answer with Pydantic, and on a validation error retries once with the error message; after a second failure it logs the problem and returns `None`, the signal to hand the message to a person:

```python
"""Triage a customer message into a validated TicketTriage, with one retry that shows the model its error.

    uv run python -m copilot.triage "My tent pole snapped, order TM-48213"
"""

import json
import logging
import sys

from pydantic import ValidationError

from copilot.llm import chat
from copilot.schemas import TicketTriage, response_format

log = logging.getLogger("copilot.triage")

SYSTEM = (
    "You triage customer messages for TrailMart, an online outdoor-gear shop. "
    "Fill the JSON fields from the message only. Never invent an order id: use null if the message has none."
)


def triage(message: str, *, model: str | None = None, user: str = "local") -> TicketTriage | None:
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": message}]
    fmt = response_format(TicketTriage)
    for attempt in (1, 2):
        result = chat(messages, model=model, response_format=fmt, temperature=0, max_tokens=200, user=user)
        try:
            return TicketTriage.model_validate_json(result.text)
        except ValidationError as e:
            errors = "; ".join(err["msg"] for err in e.errors())
            log.warning("triage attempt %d failed: %s | output: %s", attempt, errors, result.text[:200])
            # one retry: show the model its own answer and exactly what was wrong
            messages += [
                {"role": "assistant", "content": result.text},
                {"role": "user", "content": f"That JSON failed validation: {errors}. Return corrected JSON only."},
            ]
    log.error("triage failed twice; sending to a human: %r", message[:100])
    return None


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    message = " ".join(sys.argv[1:]) or "Hi, my tent arrived with a broken pole. Order TM-48213."
    t = triage(message)
    print(json.dumps(t.model_dump(mode="json"), indent=2) if t else "Could not triage: sent to a human.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

2. Try a message with a wrong order id (four digits instead of five):

```bash
uv run python -m copilot.triage "My order TM-4821 never came, I'm very angry"
```

Expected: a `WARNING copilot.triage: triage attempt 1 failed: Value error, order_id 'TM-4821' must be TM- followed by exactly 5 digits...` line with the model's first answer, then the corrected JSON with `"order_id": null`, category `delivery` and priority `high`. A small model may word the summary differently, and occasionally it gets the field right first time. Run it again to see the retry. From the next lab on, the Copilot keeps a response cache, and a repeated run then returns the stored answer: put `CACHE_TTL_S=0` in front of the command (or delete the `cache/` folder) when you want a fresh model call.

## 4. Run the five sample messages

1. Create `scripts/triage_samples.py` with five realistic messages:

```python
"""Triage five sample customer messages:  uv run python -m scripts.triage_samples"""

import logging

from copilot.triage import triage

SAMPLES = [
    "Hi, my tent arrived with a broken pole. Order TM-48213. I need it for a trip on Saturday.",
    "Where is my parcel? It was meant to arrive on Monday. Order number TM-50117.",
    "Do your hiking boots run small? I'm usually a size 9.",
    "I can't log in to my account, the reset email never arrives.",
    "My order TM-4821 still hasn't shipped and I'm really annoyed.",
]

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)

for text in SAMPLES:
    print(f"\n> {text}")
    t = triage(text)
    print(f"  {t.model_dump(mode='json')}" if t else "  -> handled failure: sent to a human")
```

2. Run it (about a minute or two in total):

```bash
uv run python -m scripts.triage_samples
```

Each message prints a dictionary with `category`, `priority`, `order_id` and `summary`. The tent message gets `TM-48213`, the parcel message `TM-50117`, the boots and login messages `None`, and the last message shows the retry warning and ends with `order_id` `None`, or with the line `handled failure: sent to a human` if both attempts failed. Either outcome is correct: nothing invalid gets through, and every failure is logged.

## 5. Tests, then commit

1. Create `tests/test_schemas.py`. The retry tests replace `chat()` with a fake that returns prepared answers, so they need no model:

```python
import pytest
from pydantic import ValidationError

from copilot import triage as triage_mod
from copilot.llm import ChatResult
from copilot.schemas import TicketTriage, response_format

GOOD = '{"category": "delivery", "priority": "high", "order_id": "TM-50117", "summary": "Parcel is late."}'
BAD_ID = '{"category": "delivery", "priority": "high", "order_id": "TM-4821", "summary": "Parcel is late."}'
NO_ID = '{"category": "delivery", "priority": "high", "order_id": null, "summary": "Parcel is late."}'


def test_valid_ticket_parses():
    t = TicketTriage.model_validate_json(GOOD)
    assert t.order_id == "TM-50117"
    assert t.category.value == "delivery"


def test_bad_order_id_is_rejected():
    with pytest.raises(ValidationError):
        TicketTriage.model_validate_json(BAD_ID)


def test_unknown_category_is_rejected():
    with pytest.raises(ValidationError):
        TicketTriage.model_validate_json(GOOD.replace("delivery", "refunds"))


def test_schema_is_sent_as_response_format():
    fmt = response_format(TicketTriage)
    assert fmt["type"] == "json_schema"
    schema = fmt["json_schema"]["schema"]
    assert "order_id" in schema["properties"]
    # strict mode: every field required (order_id is required but nullable), no extra properties
    assert fmt["json_schema"]["strict"] is True
    assert set(schema["required"]) == set(schema["properties"])
    assert schema["additionalProperties"] is False


def fake_chat(outputs):
    calls = []

    def _chat(messages, **kw):
        calls.append(list(messages))
        return ChatResult(text=outputs[len(calls) - 1], model="fake", input_tokens=1, output_tokens=1, latency_ms=1.0)

    return _chat, calls


def test_triage_retries_once_with_the_error(monkeypatch):
    _chat, calls = fake_chat([BAD_ID, NO_ID])
    monkeypatch.setattr(triage_mod, "chat", _chat)
    t = triage_mod.triage("My order TM-4821 is late")
    assert t is not None and t.order_id is None
    assert len(calls) == 2
    assert "failed validation" in calls[1][-1]["content"]


def test_triage_gives_up_after_two_failures(monkeypatch):
    _chat, calls = fake_chat([BAD_ID, BAD_ID])
    monkeypatch.setattr(triage_mod, "chat", _chat)
    assert triage_mod.triage("My order TM-4821 is late") is None
    assert len(calls) == 2
```

2. Run all tests:

```bash
uv run pytest
```

Expected: `8 passed`.

3. Look at the log of your streamed calls, then commit and push:

```bash
grep streamed usage.jsonl | tail -2
git add .
git commit -m "Streaming with time to first token, TicketTriage structured output with validation and retry"
git push
```

## Check your work

- `uv run python -m scripts.stream_vs_block` prints the first words in well under the total time, and reports `ttft_ms`.
- All five sample messages produce valid `TicketTriage` objects, or a logged, handled failure; no invented order id survives.
- `uv run pytest` reports `8 passed`.

## Clean up

Stop the Codespace when you take a break (**Code > Codespaces > ... > Stop codespace**); it keeps your files and the downloaded model. Keep everything for the next lab.
