# Lab: Move the prompt and model settings into versioned config

**Goal:** treat prompts and model settings as versioned, reviewed code. You add a stricter prompt version, `answer_v2`, pin the model, fallback, temperature and maximum tokens for each prompt version in `config/models.yaml`, add a `/triage` endpoint that returns JSON validated with Pydantic (with one retry when the JSON is invalid), and switch prompt versions with one environment variable.

**Where and cost:** your `llmops-lab` GitHub Codespace, with Ollama running in it. About 15 minutes. Free within your Codespaces allowance.

**Before you start:** continue in your `llmops-lab` Codespace from the resilience lab. If it was stopped, open it and run `docker start ollama`. Stop the app if it is running.

## 1. Add prompt version 2

1. Create `helpdesk/prompts/answer_v2.txt`:

```bash
cat > helpdesk/prompts/answer_v2.txt <<'EOF'
You are the support assistant for Nimbus Notes, a note-taking app. Each message gives you help articles and a customer's question.

Rules:
- Answer only from the help articles in the message. Never use other knowledge.
- End the answer with the id of the article you used in square brackets, for example [billing].
- If the question is not about Nimbus Notes, or the articles do not answer it, reply only with this sentence:
  Sorry, I can only help with Nimbus Notes questions. Please contact support@nimbusnotes.example.
- Keep the answer under 80 words.
---
Help articles:
{context}

Question: {question}

Answer only from the help articles above and cite the article id in square brackets. If they do not answer the question, reply only: Sorry, I can only help with Nimbus Notes questions. Please contact support@nimbusnotes.example.
EOF
```

   The part above the `---` line becomes the system message; the part below becomes the user message, with the articles and the question filled in. Small models follow the instruction closest to the question much better than rules at the top of a long system message, so v2 repeats the two key rules (answer only from the articles, refuse politely otherwise) right after the question. Version 1 has no `---` line and keeps working as before.

2. Create the triage prompt, `helpdesk/prompts/triage_v1.txt`:

```bash
cat > helpdesk/prompts/triage_v1.txt <<'EOF'
You sort customer messages for Nimbus Notes support.
Reply with one JSON object and nothing else, in this form:
{"category": "<billing|account|sync|sharing|other>", "urgent": <true|false>}
Use "account" for sign-in and password problems. Set urgent to true only if the customer cannot use the app at all or mentions losing data or money.
EOF
```

## 2. Pin model settings per prompt version

3. Create `config/models.yaml`:

```bash
mkdir -p config
cat > config/models.yaml <<'EOF'
# Model settings for each prompt version. Change them in a pull request, like code.
# Each prompt version is tested with the models named here; pin exact tags, never "latest".
answer_v1:
  model: qwen2.5:1.5b
  fallback_model: qwen2.5:0.5b
  temperature: 0.2
  max_tokens: 300
answer_v2:
  model: qwen2.5:1.5b
  fallback_model: qwen2.5:0.5b
  temperature: 0.1
  max_tokens: 200
triage_v1:
  model: qwen2.5:1.5b
  fallback_model: qwen2.5:0.5b
  temperature: 0
  max_tokens: 60
EOF
```

   Each prompt version names the exact model tags it was tested with. A change to a prompt or a model is now a reviewed change to this file, not an edit on a server.

4. Replace `helpdesk/config.py` so it loads that file. The environment chooses the prompt version; `LLM_MODEL` and `LLM_FALLBACK_MODEL` can still override the file, which the drills in later labs use:

```bash
cat > helpdesk/config.py <<'EOF'
"""Settings. Model settings per prompt version come from config/models.yaml; the environment picks the version."""
import os
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
TIMEOUT_S = float(os.getenv("LLM_TIMEOUT_S", "30"))
API_KEY = os.getenv("LLM_API_KEY", "not-needed-for-ollama")
PROMPT_VERSION = os.getenv("PROMPT_VERSION", "answer_v1")
TRIAGE_VERSION = os.getenv("TRIAGE_VERSION", "triage_v1")
MODELS = yaml.safe_load((ROOT / "config" / "models.yaml").read_text())


def settings(version):
    """Model settings for one prompt version. LLM_MODEL and LLM_FALLBACK_MODEL, when set, override the file
    (useful for drills and tests)."""
    if version not in MODELS:
        raise KeyError(f"prompt version {version!r} is not in config/models.yaml")
    s = dict(MODELS[version])
    s["model"] = os.getenv("LLM_MODEL", s["model"])
    s["fallback_model"] = os.getenv("LLM_FALLBACK_MODEL", s["fallback_model"])
    return s


ANSWER = settings(PROMPT_VERSION)
MODEL = ANSWER["model"]
FALLBACK_MODEL = ANSWER["fallback_model"]
EOF
```

5. Add PyYAML to the requirements and install it:

   ```bash
   echo "PyYAML==6.0.2" >> requirements.txt
   pip install -r requirements.txt
   ```

## 3. Add the triage endpoint

6. Replace `helpdesk/app.py`. `build_messages` now supports the `---` split, `/ask` passes the pinned settings to `llm.chat`, and the new `/triage` endpoint asks for JSON (`response_format` set to `json_object`), validates it against the `Triage` model (`category` must be one of five values, `urgent` a boolean), and on invalid JSON asks the model once more, showing it the error:

```bash
cat > helpdesk/app.py <<'EOF'
import logging
import time
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ValidationError

from helpdesk import cache, config, llm, retrieve

app = FastAPI(title="Nimbus Notes helpdesk")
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
    key = cache.make_key(config.MODEL, config.PROMPT_VERSION, q.question)
    hit = cache.get(key)
    if hit:
        return {**hit, "cached": True, "latency_ms": round((time.perf_counter() - started) * 1000)}
    docs = retrieve.search(q.question)
    try:
        result = llm.chat(build_messages(q.question, docs), **config.ANSWER)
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

7. Replace `tests/test_app.py`; it adds a test where the fake model first returns an invalid category and then valid JSON:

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


def test_triage_retries_once_on_invalid_json(monkeypatch):
    replies = iter(['{"category": "refunds"}', '{"category": "billing", "urgent": false}'])

    def fake_json_chat(messages, **kwargs):
        return {"text": next(replies), "model": "fake", "answered_by": "primary",
                "input_tokens": 50, "output_tokens": 10, "latency_ms": 5}

    monkeypatch.setattr(app_module.llm, "chat", fake_json_chat)
    r = TestClient(app_module.app).post("/triage", json={"question": "I was charged twice"})
    assert r.status_code == 200
    assert r.json()["category"] == "billing"
    assert r.json()["attempts"] == 2
EOF
```

8. Run the tests:

   ```bash
   python -m pytest -q
   ```

   The last line reads `4 passed`.

## 4. Try both prompt versions

9. Start the app with version 1 (the default):

   ```bash
   uvicorn helpdesk.app:app --port 8000
   ```

10. In a second terminal, triage three sample messages:

    ```bash
    for q in "I was charged twice for Pro this month and want my money back" \
             "My notes stopped syncing between my phone and laptop" \
             "I can't sign in and I have a meeting in 10 minutes"; do
      curl -s localhost:8000/triage -H 'Content-Type: application/json' -d "{\"question\": \"$q\"}"; echo
    done
    ```

    Each line is validated JSON, for example `{"category":"billing","urgent":true,"model":"qwen2.5:1.5b","prompt_version":"triage_v1","attempts":1}`. The `urgent` values may differ from run to run; the category and the shape are what the validation guarantees. If you see `"attempts":2`, the first reply was invalid and the retry fixed it; the app's terminal shows a warning with the invalid reply.

11. Ask the off-topic question with version 1:

    ```bash
    scripts/ask.sh "What is the capital of France?"
    ```

    You usually get `The capital of France is Paris.` with `"prompt_version": "answer_v1"`.

12. Switch to version 2: stop the app with **Ctrl+C** and start it with the new version:

    ```bash
    PROMPT_VERSION=answer_v2 uvicorn helpdesk.app:app --port 8000
    ```

13. Ask the same off-topic question and one on-topic question:

    ```bash
    scripts/ask.sh "What is the capital of France?"
    scripts/ask.sh "How do I reset my password?"
    ```

    The off-topic answer is now `Sorry, I can only help with Nimbus Notes questions. Please contact support@nimbusnotes.example.`, and both responses show `"prompt_version": "answer_v2"` and `"model": "qwen2.5:1.5b"`. The on-topic answer often cites `[password]`. Small models follow format rules unevenly, so not every answer will cite; the eval suite in the next lab measures how often.

14. Stop the app with **Ctrl+C**, then commit and push:

    ```bash
    git add .
    git commit -m "Prompts and model settings as versioned config; add /triage"
    git push
    ```

## Check your work

- `config/models.yaml` pins the model, fallback model, temperature and max tokens for `answer_v1`, `answer_v2` and `triage_v1`, and `helpdesk/config.py` loads it.
- With `PROMPT_VERSION=answer_v2`, the off-topic question gets the polite refusal, and every `/ask` response shows its `prompt_version` and `model`.
- `/triage` returned validated JSON with a category and `urgent` for three sample questions, and `python -m pytest -q` shows `4 passed`.

## Clean up

Nothing to clean up. Stop the Codespace when you take a break (it keeps your files and the downloaded models); keep everything for the next lab.
