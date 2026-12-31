# Lab: Create the TrailMart repository, run a local model and add a cost meter

**Goal.** Start the TrailMart Support Copilot: a private repository with a reproducible uv project, a small open model running locally in Ollama, a `chat()` function that returns text, tokens and latency, and a cost meter that logs every call and refuses calls once a daily token budget is spent.

**Where and cost.** A 4-core GitHub Codespace on your own private repository. Personal GitHub accounts include a monthly Codespaces allowance at no charge; a 4-core machine uses it about twice as fast as a 2-core one, so stop the Codespace when you take a break (check GitHub's current Codespaces billing page for the allowance). The model runs inside the Codespace, so no API key, credit card or cloud account is needed. Time: about 30 minutes, most of it waiting for downloads.

**Before you start.** You need a GitHub account and a browser. Nothing to install on your own computer.

## 1. Create the repository and open a Codespace

1. Sign in to GitHub. Select **+** (top right) > **New repository**.
2. Fill in the form:
   - **Repository name**: `ai-builder-lab`
   - Visibility: **Private**
   - Tick **Add a README file**.
3. Select **Create repository**.
4. On the repository page, select **Code** > **Codespaces** tab, then the **...** menu > **New with options...**.
5. Set **Machine type** to **4-core**. Leave branch `main` and the default dev container configuration. Select **Create codespace**.

A VS Code editor opens in the browser with a terminal at the bottom, in the folder `/workspaces/ai-builder-lab`. Every command in this lab runs in that terminal.

## 2. Initialise the project with uv

1. Install uv (Astral's Python package and project manager) and load it into the current shell:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env
uv --version
```

The last command prints `uv` and a version number.

2. Create the project with Python 3.12 and add the packages:

```bash
uv init --python 3.12 --no-package
rm -f main.py
uv add httpx pydantic python-dotenv
uv add --dev pytest
```

uv downloads Python 3.12 if the Codespace doesn't have it, creates `.venv`, writes `pyproject.toml`, `.python-version` and `uv.lock`, and prints the packages it installed. Your existing README is kept. `--no-package` keeps this a plain application: from uv 0.12, `uv init` otherwise adds a `src` folder and a build step that these labs don't use.

3. Tell pytest where the code lives by adding a small block to the end of `pyproject.toml`:

```bash
cat >> pyproject.toml <<'EOF'

[tool.pytest.ini_options]
pythonpath = ["."]
testpaths = ["tests"]
EOF
```

4. Create the `.gitignore` before anything else, so secrets and logs can never be committed by accident. Create a file named `.gitignore` in the repository root with exactly this content:

```text
.venv/
.env
__pycache__/
*.db
usage.jsonl
traces/
```

## 3. Start Ollama and call it with curl

1. Start the Ollama server in Docker (the Codespace has Docker already) and download the model. The model is about 1 GB, so the pull takes a minute or two:

```bash
docker run -d --name ollama -p 11434:11434 -v ollama:/root/.ollama ollama/ollama
docker exec ollama ollama pull qwen2.5:1.5b
docker exec ollama ollama list
```

The last command lists `qwen2.5:1.5b`. It is used throughout the labs because it is small enough for a Codespace CPU, has been stable for a long time, and returns plain answers without separate reasoning tokens, which keeps token counts easy to read. A newer small model works too: pull it and set `LLM_MODEL` in `.env`. If VS Code shows a pop-up about a forwarded port 11434, you can close it: the port only needs to be reachable inside the Codespace.

2. Call Ollama's OpenAI-compatible chat completions endpoint:

```bash
curl -s http://localhost:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "qwen2.5:1.5b", "max_tokens": 60,
       "messages": [{"role": "user", "content": "In one sentence: how do I return a tent?"}]}' | python3 -m json.tool
```

After a few seconds you get JSON. Find two parts:

- `choices[0].message.content`: the answer.
- `usage`: `prompt_tokens` (input), `completion_tokens` (output) and `total_tokens`. This block is what every hosted provider bills you for, and it is what your cost meter will record.

## 4. Settings in one place

1. Create `.env.example`. It lists every setting with a safe default and is committed, so it must never hold a real key:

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
```

2. Make your own local copy, which Git ignores:

```bash
cp .env.example .env
```

3. Create the folder `copilot` with an empty-looking package file `copilot/__init__.py`:

```python
"""The TrailMart Support Copilot."""
```

4. Create `copilot/settings.py`. Every other file reads configuration from here and nowhere else:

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

    def __getattr__(self, name: str):
        # settings.llm_model works as well as settings.LLM_MODEL
        if name.upper() != name:
            return getattr(self, name.upper())
        raise AttributeError(name)


def load_settings() -> Settings:
    return Settings()


settings = load_settings()
```

Real environment variables win over `.env`, so you can override one setting for a single command, for example `DAILY_TOKEN_BUDGET=50 uv run ...`. You will use that in a moment.

## 5. The cost meter

Create `copilot/usage.py`. It appends one JSON line per call to `usage.jsonl`, adds an illustrative cost from a made-up price table, and totals today's tokens:

```python
"""The cost meter: one JSON line per model call in usage.jsonl, and a daily token budget."""

import json
from datetime import datetime, timezone
from pathlib import Path

USAGE_FILE = Path("usage.jsonl")

# ILLUSTRATIVE prices in US dollars per million tokens: (input, output).
# They are made up so you can see the arithmetic. They are NOT any provider's real prices,
# and local Ollama calls cost you nothing. Check your provider's current pricing page.
ILLUSTRATIVE_PRICES = {
    "default": (0.50, 2.00),
}


class BudgetExceeded(Exception):
    """Raised before a call when the daily token budget is already spent."""


def illustrative_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    price_in, price_out = ILLUSTRATIVE_PRICES.get(model, ILLUSTRATIVE_PRICES["default"])
    return round((input_tokens * price_in + output_tokens * price_out) / 1_000_000, 8)


def record(model: str, input_tokens: int, output_tokens: int, latency_ms: float, user: str = "local", **extra) -> dict:
    row = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "user": user,
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "latency_ms": round(latency_ms),
        "illustrative_cost_usd": illustrative_cost(model, input_tokens, output_tokens),
        **extra,
    }
    with USAGE_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    return row


def _rows():
    if not USAGE_FILE.exists():
        return
    with USAGE_FILE.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def tokens_today(user: str | None = None) -> int:
    today = datetime.now(timezone.utc).date().isoformat()
    total = 0
    for row in _rows():
        if row["ts"][:10] != today:
            continue
        if user is not None and row.get("user") != user:
            continue
        total += row.get("input_tokens", 0) + row.get("output_tokens", 0)
    return total
```

The prices are illustrative on purpose. For a hosted model you would copy the current prices from the provider's pricing page into `ILLUSTRATIVE_PRICES`.

## 6. The chat() function and a command to ask questions

1. Create `copilot/llm.py`. It checks the budget, posts to `{LLM_BASE_URL}/chat/completions` with httpx, and records usage:

```python
"""One small client for any OpenAI-compatible chat completions API (Ollama locally, or a hosted provider)."""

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
```

2. Create `copilot/ask.py`, a small command line front end:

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
    print(f"\n[{result.model} | {result.input_tokens} in, {result.output_tokens} out | {result.latency_ms:.0f} ms]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

3. Ask the Copilot a question:

```bash
uv run python -m copilot.ask "How do I return a tent?"
```

After a few seconds you see an answer of a few sentences, then a line like `[qwen2.5:1.5b | 67 in, 92 out | 5178 ms]`. Your numbers will differ. The answer may invent TrailMart policies: the model knows nothing about TrailMart yet. Grounding it in real help pages comes later.

4. Look at the log:

```bash
cat usage.jsonl
```

One line per call, with `input_tokens`, `output_tokens`, `latency_ms` and `illustrative_cost_usd`.

## 7. Prove the budget works

Run one question with a tiny budget for this command only:

```bash
DAILY_TOKEN_BUDGET=50 uv run python -m copilot.ask "Do you ship to Pune?"
echo "exit code: $?"
```

Because today's log already holds more than 50 tokens, no request is sent. You see `Refused: Daily token budget spent: 159 of 50 tokens used today. Raise DAILY_TOKEN_BUDGET or try again tomorrow.` (with your own numbers) and `exit code: 1`. Run the same command without `DAILY_TOKEN_BUDGET=50` and it answers again.

## 8. Add a test, commit and push

1. Create `tests/test_usage.py`. The tests use a temporary log file and never call the model, so they run in a fraction of a second:

```python
import dataclasses

import pytest

from copilot import llm, usage


@pytest.fixture(autouse=True)
def temp_usage_file(tmp_path, monkeypatch):
    monkeypatch.setattr(usage, "USAGE_FILE", tmp_path / "usage.jsonl")


def test_record_appends_a_line_with_tokens_and_cost():
    row = usage.record("qwen2.5:1.5b", 1000, 200, 1234.5)
    assert row["input_tokens"] == 1000
    assert row["output_tokens"] == 200
    assert row["illustrative_cost_usd"] > 0
    assert usage.tokens_today() == 1200
    assert usage.tokens_today(user="someone-else") == 0


def test_chat_refuses_when_budget_is_spent(monkeypatch):
    usage.record("qwen2.5:1.5b", 40, 20, 10.0)
    tiny = dataclasses.replace(llm.settings, DAILY_TOKEN_BUDGET=50)
    monkeypatch.setattr(llm, "settings", tiny)
    with pytest.raises(usage.BudgetExceeded):
        llm.chat([{"role": "user", "content": "hello"}])
```

2. Run the tests:

```bash
uv run pytest
```

Expected: `2 passed`.

3. Check that nothing secret is about to be committed, then commit and push:

```bash
git status --short
git add .
git commit -m "Project setup, chat() client and cost meter"
git push
```

`git status --short` must not list `.env`, `.venv/` or `usage.jsonl`. If it does, fix `.gitignore` before you commit.

**Optional: a hosted provider.** If you have a key for a provider with an OpenAI-compatible endpoint, put the base URL from its documentation, the model name and the key in your `.env` (never in `.env.example`), or better, add the key as a Codespaces secret (**Settings > Secrets and variables > Codespaces** on your repository). The same code then calls the hosted model. Remember that those calls cost money.

## Check your work

- `uv run python -m copilot.ask "..."` answers through Ollama and prints the model, tokens and latency.
- Every call adds a line to `usage.jsonl` with input and output tokens and an illustrative cost.
- `DAILY_TOKEN_BUDGET=50 uv run python -m copilot.ask "..."` is refused with a clear message and sends no request.
- `uv run pytest` reports `2 passed`, and your commit on GitHub has no `.env` file.

## Clean up

Stop the Codespace when you take a break: **Code > Codespaces**, then **...** > **Stop codespace** next to it (or close the tab and let it time out). Stopping keeps your files and the downloaded model. Keep everything for the next lab. When you come back, start the Ollama container again with `docker start ollama`.
