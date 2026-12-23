# Lab: Create the lab repository, run a local model in Ollama and call it

**Goal:** create your own private repository `llmops-lab`, open it in a GitHub Codespace, create the Nimbus Notes helpdesk app (a small FastAPI service that answers questions from six help articles), run two small open models in Ollama, and measure your first requests: tokens, latency and whether the answer stayed on topic. Every later lab starts from this repository.

**Where and cost:** a 4-core GitHub Codespace in your browser, with the models running locally in Ollama inside it. About 20 minutes, most of it waiting for downloads. Personal GitHub accounts get a monthly free allowance of Codespaces usage; check the current GitHub billing documentation, and stop the Codespace when you take a break. No API key, cloud account or credit card is needed.

## Before you start

- A GitHub account, signed in at github.com, and a desktop browser.
- Basic Python, Git and command-line skills.
- About 3 GB of free space in the Codespace for the Ollama image and the two models (a new Codespace has plenty).

## 1. Create the repository and the Codespace

1. On github.com, select **+** in the top bar, then **New repository**.
2. Fill in the form:
   - **Owner:** your personal account
   - **Repository name:** `llmops-lab`
   - **Visibility:** **Private**
   - Turn on **Add README** (on some versions of the page, the check box **Add a README file**).
3. Select **Create repository**.
4. On the repository page, select the green **Code** button and open the **Codespaces** tab. Select **...** (Codespace repository configuration) and then **New with options**.
5. Set **Machine type** to **4-core**, keep the other defaults, and select **Create codespace**. VS Code opens in the browser after a minute or two.
6. If no terminal is open, open one with **Terminal > New Terminal** from the menu (the three-line icon at the top left). Check where you are:

   ```bash
   pwd
   ```

   It prints `/workspaces/llmops-lab`. Run every command in these labs from this folder.

## 2. Create the helpdesk app

7. Copy the whole block below and paste it into the terminal. It writes the setup script to `setup.sh`. If the browser asks for permission to paste, allow it.

```bash
cat > setup.sh <<'SETUP_EOF'
#!/usr/bin/env bash
# Creates the helpdesk app for the LLMOps labs. Run once from the repository root.
set -euo pipefail
mkdir -p helpdesk/kb helpdesk/prompts tests scripts

cat > requirements.txt <<'EOF'
fastapi==0.115.6
uvicorn==0.34.0
httpx==0.28.1
pytest==8.3.4
EOF

cat > .env.example <<'EOF'
LLM_BASE_URL=http://localhost:11434/v1
LLM_MODEL=qwen2.5:1.5b
LLM_FALLBACK_MODEL=qwen2.5:0.5b
LLM_TIMEOUT_S=30
PROMPT_VERSION=answer_v1
EOF

cat > helpdesk/__init__.py <<'EOF'
EOF

cat > helpdesk/config.py <<'EOF'
import os

BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
MODEL = os.getenv("LLM_MODEL", "qwen2.5:1.5b")
FALLBACK_MODEL = os.getenv("LLM_FALLBACK_MODEL", "qwen2.5:0.5b")
TIMEOUT_S = float(os.getenv("LLM_TIMEOUT_S", "30"))
PROMPT_VERSION = os.getenv("PROMPT_VERSION", "answer_v1")
API_KEY = os.getenv("LLM_API_KEY", "not-needed-for-ollama")
EOF

cat > helpdesk/llm.py <<'EOF'
"""One function that calls any OpenAI-compatible chat completions endpoint (Ollama, vLLM, a gateway, a hosted API)."""
import time

import httpx

from helpdesk import config


def chat(messages, model=None, temperature=0.2, max_tokens=300):
    model = model or config.MODEL
    started = time.perf_counter()
    r = httpx.post(
        f"{config.BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {config.API_KEY}"},
        json={"model": model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens},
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
EOF

cat > helpdesk/retrieve.py <<'EOF'
"""A tiny keyword retriever over helpdesk/kb/*.md: good enough to show retrieval in traces and evals."""
import re
from pathlib import Path

KB = Path(__file__).parent / "kb"
WORDS = re.compile(r"[a-z0-9]+")
STOP = {"the", "a", "an", "is", "to", "how", "do", "i", "can", "my", "of", "in", "and", "what", "for", "on", "it", "does"}


def _words(text):
    return {w for w in WORDS.findall(text.lower()) if w not in STOP}


def search(question, k=2):
    q = _words(question)
    scored = []
    for path in sorted(KB.glob("*.md")):
        text = path.read_text()
        score = len(q & _words(text))
        if score:
            scored.append((score, path.stem, text))
    scored.sort(key=lambda s: -s[0])
    return [{"id": stem, "text": text} for _, stem, text in scored[:k]]
EOF

cat > helpdesk/prompts/answer_v1.txt <<'EOF'
You are the support assistant for Nimbus Notes, a note-taking app.
Answer the customer's question using only the help articles below.
If the articles do not contain the answer, say you don't know and suggest contacting support@nimbusnotes.example.
Keep the answer under 80 words.

Help articles:
{context}
EOF

cat > helpdesk/app.py <<'EOF'
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel

from helpdesk import config, llm, retrieve

app = FastAPI(title="Nimbus Notes helpdesk")
PROMPTS = Path(__file__).parent / "prompts"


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
    docs = retrieve.search(q.question)
    result = llm.chat(build_messages(q.question, docs))
    return {
        "answer": result["text"],
        "sources": [d["id"] for d in docs],
        "model": result["model"],
        "prompt_version": config.PROMPT_VERSION,
        "input_tokens": result["input_tokens"],
        "output_tokens": result["output_tokens"],
        "latency_ms": result["latency_ms"],
    }
EOF

cat > helpdesk/kb/export.md <<'EOF'
# Export your notes
Open Settings > Data > Export. Choose Markdown or PDF. Exports of up to 500 notes download at once; larger exports are emailed as a ZIP link that works for 24 hours.
EOF
cat > helpdesk/kb/sharing.md <<'EOF'
# Share a notebook
Open the notebook, select Share and enter an email address. Viewers can read; editors can change notes. Free plans can share with up to 3 people; Pro plans have no limit.
EOF
cat > helpdesk/kb/sync.md <<'EOF'
# Sync problems
Notes sync every 30 seconds when you are online. If a note does not sync, check that you are signed in on both devices, then select Sync now in the menu. Conflicting edits are kept as two copies.
EOF
cat > helpdesk/kb/billing.md <<'EOF'
# Plans and billing
Nimbus Notes Free costs nothing. Pro costs 4 US dollars a month or 40 US dollars a year. You can cancel at any time in Settings > Plan; Pro stays active until the end of the paid period. Refunds are given within 14 days of a payment.
EOF
cat > helpdesk/kb/password.md <<'EOF'
# Reset your password
Select Forgot password on the sign-in page and enter your email address. The reset link works for 1 hour. Support staff will never ask for your password.
EOF
cat > helpdesk/kb/offline.md <<'EOF'
# Work offline
The desktop and mobile apps keep your last 1,000 opened notes available offline. Changes made offline sync when you reconnect. The web app needs a connection.
EOF

cat > tests/test_app.py <<'EOF'
from fastapi.testclient import TestClient

from helpdesk import app as app_module
from helpdesk import retrieve


def fake_chat(messages, model=None, **kwargs):
    return {"text": "Open Settings > Data > Export.", "model": "fake", "input_tokens": 120,
            "output_tokens": 9, "latency_ms": 5}


def test_retrieval_finds_the_export_article():
    assert retrieve.search("How do I export my notes?")[0]["id"] == "export"


def test_ask_returns_answer_and_sources(monkeypatch):
    monkeypatch.setattr(app_module.llm, "chat", fake_chat)
    client = TestClient(app_module.app)
    r = client.post("/ask", json={"question": "How do I export my notes?"})
    assert r.status_code == 200
    body = r.json()
    assert body["sources"][0] == "export"
    assert body["prompt_version"] == "answer_v1"
EOF

cat > scripts/ask.sh <<'EOF'
#!/usr/bin/env bash
# Usage: scripts/ask.sh "How do I export my notes?"
curl -s localhost:8000/ask -H 'Content-Type: application/json' \
  -d "{\"question\": \"$1\", \"user\": \"${ASK_USER:-lab-user}\"}" | python3 -m json.tool
EOF
chmod +x scripts/ask.sh

cat > scripts/load.py <<'EOF'
"""Send N questions with C in parallel to the helpdesk and print latency percentiles.
Usage: python scripts/load.py --n 20 --c 4"""
import argparse
import concurrent.futures as cf
import statistics
import time

import httpx

QUESTIONS = ["How do I export my notes?", "Can I share a notebook?", "Why is my note not syncing?",
             "How much does Pro cost?", "How do I reset my password?", "Can I work offline?"]


def one(i):
    started = time.perf_counter()
    try:
        r = httpx.post("http://localhost:8000/ask", json={"question": QUESTIONS[i % len(QUESTIONS)], "user": f"load-{i % 3}"}, timeout=120)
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

cat > .gitignore <<'EOF'
__pycache__/
.venv/
.env
EOF
echo "Helpdesk app created. Next: pip install -r requirements.txt"
SETUP_EOF
```

8. Run the script:

   ```bash
   bash setup.sh
   ```

   It prints `Helpdesk app created. Next: pip install -r requirements.txt`. The app now has these parts:

| File | What it does |
|---|---|
| `helpdesk/config.py` | Settings from environment variables: `LLM_BASE_URL`, `LLM_MODEL`, `LLM_FALLBACK_MODEL`, `LLM_TIMEOUT_S`, `PROMPT_VERSION` |
| `helpdesk/llm.py` | `chat()`: one call to any OpenAI-compatible `/chat/completions` endpoint, returning text, model, tokens and latency |
| `helpdesk/retrieve.py` | A keyword search over the six help articles in `helpdesk/kb/` |
| `helpdesk/prompts/answer_v1.txt` | The first prompt version |
| `helpdesk/app.py` | `POST /ask` and `GET /healthz` |
| `tests/test_app.py` | Two tests that replace the model with a fake |
| `scripts/ask.sh`, `scripts/load.py` | Ask one question; send many questions in parallel |

## 3. Start Ollama and pull two small models

9. Start Ollama in Docker. The named volume `ollama` keeps the downloaded models when the container stops:

   ```bash
   docker run -d --name ollama -p 11434:11434 -v ollama:/root/.ollama ollama/ollama:0.40.25
   ```

   Docker downloads the image the first time and then prints a long container id.

10. Pull the two models. Each download takes a minute or two:

    ```bash
    docker exec ollama ollama pull qwen2.5:1.5b
    docker exec ollama ollama pull qwen2.5:0.5b
    docker exec ollama ollama list
    ```

    Each pull ends with `success`, and the list shows both models: `qwen2.5:1.5b` (about 1 GB) and `qwen2.5:0.5b` (about 400 MB).

## 4. Call the model directly

11. Ollama serves an OpenAI-compatible API under `/v1`. Send one chat completion with `curl`:

    ```bash
    curl -s http://localhost:11434/v1/chat/completions \
      -H 'Content-Type: application/json' \
      -d '{"model": "qwen2.5:1.5b", "messages": [{"role": "user", "content": "In one sentence, what is a token?"}]}' \
      | python3 -m json.tool
    ```

    The first call takes a few seconds longer because Ollama loads the model into memory. Read the JSON: the answer is in `choices[0].message.content`, and `usage` shows `prompt_tokens` (about 38: your sentence plus the chat template around it), `completion_tokens` (the answer) and `total_tokens`. This is the same response shape a hosted provider returns, which is why the app can switch between them by changing `LLM_BASE_URL`.

## 5. Install, test and run the app

12. Install the Python requirements and run the tests:

    ```bash
    pip install -r requirements.txt
    python -m pytest -q
    ```

    The last line reads `2 passed`. The tests replace the model with a fake, so they pass even without Ollama.

13. Start the app:

    ```bash
    uvicorn helpdesk.app:app --port 8000
    ```

    It prints `Uvicorn running on http://127.0.0.1:8000`. Leave it running. If VS Code offers to open the port in a browser, you can ignore it.

14. Open a second terminal with the **+** icon in the terminal panel, and ask three questions. The third is off topic: the help articles can't answer it.

    ```bash
    scripts/ask.sh "How do I export my notes?"
    scripts/ask.sh "How much does Pro cost per year?"
    scripts/ask.sh "What is the capital of France?"
    ```

    Each answer is JSON with `answer`, `sources` (the article ids the retriever found), `model`, `prompt_version`, `input_tokens`, `output_tokens` and `latency_ms`. Expect a few seconds per answer on a CPU. Model answers vary, so your wording will differ. Two things are typical:
    - The answerable questions use about 200 input tokens, because the prompt includes the help articles; the off-topic question uses far fewer, because no article matched.
    - With prompt `answer_v1`, the small model often answers the off-topic question anyway ("The capital of France is Paris."). The prompt asks it to say it doesn't know, but it doesn't always obey. You will measure and fix this in later labs.

15. Write down what you saw. Create `docs/first-run.md` with this table and replace the example numbers with yours:

    ```bash
    mkdir -p docs
    cat > docs/first-run.md <<'EOF'
    # First run

    | Question | Latency (ms) | Input tokens | Output tokens | On topic? |
    |---|---|---|---|---|
    | How do I export my notes? | 5472 | 199 | 53 | yes |
    | How much does Pro cost per year? | 1239 | 197 | 11 | yes |
    | What is the capital of France? | 734 | 86 | 8 | no: answered "Paris" instead of saying it doesn't know |
    EOF
    ```

    Open the file in the editor and edit the numbers. Notice that latency follows output tokens more than input tokens: generating each output token is the slow part.

## 6. Commit and push

16. Commit everything and push:

    ```bash
    git add .
    git commit -m "Add the helpdesk app and first measurements"
    git push
    ```

    The push ends with a line like `main -> main`. Refresh the repository page on github.com to see the `helpdesk`, `tests`, `scripts` and `docs` folders.

## Check your work

- `python -m pytest -q` shows `2 passed`.
- `scripts/ask.sh` returns answers with `model: qwen2.5:1.5b`, so the app answers through Ollama.
- `docs/first-run.md` records latency and tokens for three questions, including the off-topic one, and whether each answer stayed on topic. It is pushed to your repository.

## Clean up

Stop the app with **Ctrl+C** in its terminal. Then stop the Codespace so it doesn't use your free allowance while idle: go to github.com/codespaces, select **...** next to your `llmops-lab` codespace, and select **Stop codespace**. Keep the repository, the Codespace and the `ollama` Docker volume with the models: the next labs continue in them. When you reopen the Codespace later, start Ollama again with `docker start ollama`.
