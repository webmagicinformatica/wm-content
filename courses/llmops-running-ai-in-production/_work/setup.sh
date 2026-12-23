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
