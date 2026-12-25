# Lab: Serve the Copilot with FastAPI, streaming and a chat UI

**Goal.** Put the TrailMart Copilot behind a real web API and give it a chat page. You write `api/main.py` with a typed `POST /ask`, a streaming `GET /ask/stream` that sends server-sent events and finishes with a sources event, `POST /feedback` and health checks; you protect it with an `X-API-Key` header, request ids and an input limit; you build a Streamlit chat page with sources and thumbs up or down; and you test the API with httpx in pytest.

**Where and cost.** Your `ai-builder-lab` Codespace, with Ollama running in Docker inside it. No API key or paid service is needed. Time: about 40 minutes. Model calls take a few seconds each on the Codespace's CPU.

**Before you start.** Continue in your `ai-builder-lab` Codespace from the previous lab. In its terminal:

```bash
docker start ollama
cd /workspaces/ai-builder-lab
uv sync
```

`docker start ollama` prints `ollama`. The API reuses your RAG code, so check that the index exists and answers:

```bash
uv run python -m copilot.ask "How long do I have to return boots?"
```

You should see an answer with a citation such as `[returns#1]`. If it says the index is missing, rebuild it with the command from the RAG lab before you continue.

## 1. Add the web dependencies and the API key setting

1. Add FastAPI, the uvicorn server and Streamlit:

```bash
uv add fastapi uvicorn streamlit
```

`uv` resolves the versions, updates `pyproject.toml` and `uv.lock`, and installs them. It ends with a list of added packages.

2. Make a random key for your own API and put it in `.env` (never in Git). This command prints a new key:

```bash
uv run python -c "import secrets; print(secrets.token_urlsafe(24))"
```

3. Open `.env` and add a line with the key you just printed, for example:

```text
APP_API_KEY=paste-the-printed-key-here
```

`copilot/settings.py` already reads `APP_API_KEY` from the environment, so nothing else changes there.

4. Document the new settings for the next person, without a real value, and keep the feedback log out of Git:

```bash
cat >> .env.example <<'EOF'

# The web API (api/main.py) and chat page (ui/app.py)
APP_API_KEY=change-me
API_URL=http://localhost:8000
EOF
echo "feedback.jsonl" >> .gitignore
```

## 2. Write the API

The API layer stays thin: it checks the key, gives each request an id, validates input, calls your existing modules and shapes the response. Retrieval, prompts and the model client stay in `copilot/`.

A note on async: `POST /ask` and the stream generator are plain `def` functions on purpose. Your `copilot.llm` client is synchronous, so FastAPI runs these functions in a worker thread pool and the server keeps accepting other requests while a model call waits. Inside an `async def` route, the same blocking call would freeze every request on that worker.

1. Create an empty `api/__init__.py`:

```bash
mkdir -p api ui
touch api/__init__.py
```

2. Create `api/main.py` with this complete content:

```python
"""The Copilot as a web API.

POST /ask          typed question in, typed answer with citations out
GET  /ask/stream   the same answer as server-sent events: token events, then one `done` event with sources
POST /feedback     thumbs up or down for one answer, stored with its request id
GET  /healthz      the process is up (no key needed)
GET  /readyz       the model server answers (no key needed)

Every route except the health checks needs the header `X-API-Key: <APP_API_KEY>`.
The model provider's key (LLM_API_KEY) never leaves the server.
"""

import json
import logging
import re
import secrets
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

import httpx
from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field

from copilot import usage
from copilot.llm import stream_chat
from copilot.rag.answer import answer
from copilot.rag.search import hybrid_search, rerank
from copilot.settings import settings

log = logging.getLogger("copilot.api")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

MAX_QUESTION_CHARS = 2000
FEEDBACK_FILE = Path("feedback.jsonl")
DONT_KNOW = "I don't know. I couldn't find this in the TrailMart help centre."
STREAM_SYSTEM = (
    "You are the TrailMart support assistant. Answer only from the passages below. "
    "After each fact, cite the passage id in square brackets, for example [returns#2]. "
    "If the passages don't contain the answer, say exactly: " + DONT_KNOW
)

app = FastAPI(title="TrailMart Copilot API", version="1.0.0")


# ---------- request ids ----------

@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    """Give every request an id (or keep the caller's X-Request-ID), return it, and log one line per request."""
    incoming = request.headers.get("x-request-id", "")
    request_id = incoming if re.fullmatch(r"[A-Za-z0-9-]{8,64}", incoming) else uuid.uuid4().hex
    request.state.request_id = request_id
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    log.info("request_id=%s %s %s status=%s ms=%.0f", request_id, request.method, request.url.path,
             response.status_code, (time.perf_counter() - start) * 1000)
    return response


# ---------- authentication ----------

def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    """Compare the X-API-Key header with APP_API_KEY in constant time. No key configured means no access."""
    expected = settings.APP_API_KEY
    if not expected:
        raise HTTPException(status_code=503, detail="APP_API_KEY is not set on the server.")
    if not x_api_key or not secrets.compare_digest(x_api_key, expected):
        raise HTTPException(status_code=401, detail="Missing or wrong X-API-Key header.")


def current_user(x_user_id: str = Header(default="web", pattern=r"^[A-Za-z0-9_.@-]{1,64}$")) -> str:
    """Who is asking. A real app takes this from its login session; here the UI sends X-User-Id."""
    return x_user_id


# ---------- models ----------

class AskIn(BaseModel):
    question: str = Field(min_length=3, max_length=MAX_QUESTION_CHARS, description="The customer's question.")


class Source(BaseModel):
    id: str
    title: str
    section: str | None = None


class AskOut(BaseModel):
    request_id: str
    answer: str
    citations: list[str]
    sources: list[Source]
    dont_know: bool


class FeedbackIn(BaseModel):
    request_id: str = Field(min_length=8, max_length=64, pattern=r"^[A-Za-z0-9-]+$")
    rating: Literal["up", "down"]
    comment: str = Field(default="", max_length=500)


class FeedbackOut(BaseModel):
    stored: bool
    request_id: str


# ---------- health ----------

@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.get("/readyz")
def readyz() -> JSONResponse:
    try:
        r = httpx.get(f"{settings.LLM_BASE_URL}/models",
                      headers={"Authorization": f"Bearer {settings.LLM_API_KEY}"}, timeout=3)
        ok = r.status_code == 200
    except httpx.HTTPError:
        ok = False
    return JSONResponse({"ready": ok}, status_code=200 if ok else 503)


# ---------- ask ----------

@app.post("/ask", response_model=AskOut, dependencies=[Depends(require_api_key)])
def ask(body: AskIn, request: Request, user: str = Depends(current_user)) -> AskOut:
    """A plain `def`: FastAPI runs it in a worker thread, so the slow model call doesn't block other requests."""
    try:
        result = answer(body.question, user=user)
    except usage.BudgetExceeded as e:
        raise HTTPException(status_code=429, detail=str(e)) from e
    return AskOut(
        request_id=request.state.request_id,
        answer=result.text,
        citations=[str(c) for c in result.citations],
        sources=[Source(id=c["id"], title=c["title"], section=c.get("section")) for c in result.sources],
        dont_know=bool(result.dont_know),
    )


def _sse(data: dict, event: str | None = None) -> str:
    """One server-sent event. JSON keeps spaces and line breaks inside tokens intact."""
    head = f"event: {event}\n" if event else ""
    return f"{head}data: {json.dumps(data, ensure_ascii=False)}\n\n"


def _stream_events(question: str, user: str, request_id: str):
    """A plain generator: Starlette iterates it in a worker thread, so the event loop stays free."""
    yield _sse({"request_id": request_id}, event="meta")
    try:
        chunks = rerank(question, hybrid_search(question, k=8), keep=4)
        if not chunks:
            yield _sse({"t": DONT_KNOW})
            yield _sse({"request_id": request_id, "sources": [], "citations": [], "dont_know": True,
                        "usage": {"input_tokens": 0, "output_tokens": 0}}, event="done")
            return
        passages = "\n\n".join(f"[{c['id']}] {c['title']}: {c['text']}" for c in chunks)
        messages = [
            {"role": "system", "content": STREAM_SYSTEM},
            {"role": "user", "content": f"Passages:\n{passages}\n\nQuestion: {question}"},
        ]
        stream = stream_chat(messages, user=user, max_tokens=settings.MAX_TOKENS)
        for delta in stream:
            yield _sse({"t": delta})
        ids = [c["id"] for c in chunks]
        cited = [i for i in dict.fromkeys(re.findall(r"\[([\w-]+#\d+)\]", stream.text)) if i in ids]
        sources = [{"id": c["id"], "title": c["title"], "section": c.get("section")} for c in chunks if c["id"] in cited]
        yield _sse({
            "request_id": request_id,
            "sources": sources,
            "citations": cited,
            "dont_know": DONT_KNOW in stream.text,
            "usage": {"input_tokens": stream.input_tokens, "output_tokens": stream.output_tokens,
                      "ttft_ms": round(stream.ttft_ms or 0)},
        }, event="done")
    except usage.BudgetExceeded as e:
        yield _sse({"request_id": request_id, "message": str(e)}, event="error")
    except Exception:  # never leak a stack trace to the browser
        log.exception("request_id=%s stream failed", request_id)
        yield _sse({"request_id": request_id, "message": "Something went wrong. Please try again."}, event="error")


@app.get("/ask/stream", dependencies=[Depends(require_api_key)])
def ask_stream(request: Request,
               q: str = Query(min_length=3, max_length=MAX_QUESTION_CHARS, description="The question."),
               user: str = Depends(current_user)) -> StreamingResponse:
    return StreamingResponse(
        _stream_events(q, user, request.state.request_id),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


# ---------- feedback ----------

@app.post("/feedback", response_model=FeedbackOut, dependencies=[Depends(require_api_key)])
def feedback(body: FeedbackIn, user: str = Depends(current_user)) -> FeedbackOut:
    row = {"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "user": user, **body.model_dump()}
    with FEEDBACK_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return FeedbackOut(stored=True, request_id=body.request_id)
```

What each part does:

- **`request_id_middleware`** keeps a caller's `X-Request-ID` (if it looks safe) or makes a new one, returns it in the response header and logs one line per request with the status and time.
- **`require_api_key`** compares the header with `APP_API_KEY` using `secrets.compare_digest`, which takes the same time for right and wrong keys. A wrong or missing key gets **401**; a server with no key configured refuses everything with 503 rather than running open.
- **`AskIn`** limits a question to 2,000 characters; a longer one gets **422** before any model call. The stream's `q` parameter has the same limit.
- **`_stream_events`** sends a `meta` event with the request id, one unnamed event per text delta (JSON, so spaces and new lines survive), and a final **`done`** event with the cited sources, the token usage and time to first token. Failures become an `error` event with a friendly message, never a stack trace.
- **`/healthz`** says the process is up; **`/readyz`** also checks that the model server answers. Neither needs the key, so a platform's health checker can call them.

## 3. Run the API and try it

1. Start the server:

```bash
uv run uvicorn api.main:app --reload --port 8000
```

You should see `Uvicorn running on http://127.0.0.1:8000` and `Application startup complete`. Leave it running.

2. Open the interactive docs. In the Codespace, open the **Ports** tab (next to **Terminal**), find port **8000**, and select the globe icon (**Open in Browser**). Add `/docs` to the address. You should see **TrailMart Copilot API** with `GET /healthz`, `GET /readyz`, `POST /ask`, `GET /ask/stream` and `POST /feedback`. Keep the port's **Visibility** as **Private**.

3. Open a second terminal (**Terminal > New Terminal**) and load your key into a shell variable so you don't have to paste it:

```bash
cd /workspaces/ai-builder-lab
export APP_API_KEY=$(grep '^APP_API_KEY=' .env | cut -d= -f2-)
```

4. Call the API without a key, then with it:

```bash
curl -s -o /dev/null -w "%{http_code}\n" -X POST localhost:8000/ask \
  -H "Content-Type: application/json" -d '{"question": "Can I return damaged boots?"}'

curl -s -X POST localhost:8000/ask -H "X-API-Key: $APP_API_KEY" \
  -H "Content-Type: application/json" -d '{"question": "Can I return damaged boots?"}'
```

The first prints `401`. The second prints JSON with `request_id`, `answer`, `citations`, `sources` and `dont_know` after a few seconds.

5. Watch the stream arrive word by word (`-N` turns off curl's buffering):

```bash
curl -N "localhost:8000/ask/stream?q=How+long+does+standard+delivery+take" -H "X-API-Key: $APP_API_KEY"
```

You see `event: meta` with the request id, then many `data: {"t": "..."}` lines appearing one after another, and finally `event: done` with `sources`, `citations` and `usage`. In the server terminal, each request logs a line with its `request_id`.

6. Check the input limit. This sends a 2,001-character question:

```bash
curl -s -o /dev/null -w "%{http_code}\n" -X POST localhost:8000/ask -H "X-API-Key: $APP_API_KEY" \
  -H "Content-Type: application/json" -d "{\"question\": \"$(printf 'x%.0s' {1..2001})\"}"
```

It prints `422`, and no model call is made.

## 4. Build the chat page

Streamlit runs on the server and renders the page for the browser, so the API key in its environment never reaches the browser. The page streams the answer, labels it as AI-generated, shows the sources, offers a contact for a person, and records thumbs up or down with the request id.

1. Create `ui/app.py` with this complete content:

```python
"""TrailMart Copilot chat page (Streamlit).

Streamlit runs on the server, so the API key below stays on the server too: the browser only
sees the page. Run with:  uv run streamlit run ui/app.py
"""

import json
import os

import httpx
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
API_URL = os.getenv("API_URL", "http://localhost:8000")
API_KEY = os.getenv("APP_API_KEY", "")
USER_ID = os.getenv("UI_USER_ID", "web")
HEADERS = {"X-API-Key": API_KEY, "X-User-Id": USER_ID}

st.set_page_config(page_title="TrailMart Copilot", layout="centered")
st.title("TrailMart Copilot")
st.caption("Answers are AI-generated from the TrailMart help centre. Check the sources. "
           "Need a person? Email support@example.com.")

if "messages" not in st.session_state:
    st.session_state.messages = []  # dicts: role, content, sources, request_id, error


def send_feedback(request_id: str) -> None:
    value = st.session_state.get(f"fb_{request_id}")  # 0 = thumbs down, 1 = thumbs up
    if value is None:
        return
    rating = "up" if value == 1 else "down"
    try:
        r = httpx.post(f"{API_URL}/feedback", headers=HEADERS, timeout=10,
                       json={"request_id": request_id, "rating": rating})
        r.raise_for_status()
        st.toast("Thanks for the feedback.")
    except httpx.HTTPError:
        st.toast("Couldn't save your feedback. Please try again.")


def show_sources(sources: list[dict]) -> None:
    if sources:
        st.markdown("**Sources:** " + ", ".join(f"{s['title']} ({s['id']})" for s in sources))


def show_assistant(msg: dict) -> None:
    st.markdown(msg["content"])
    if msg.get("error"):
        st.error(msg["error"])
        return
    show_sources(msg.get("sources", []))
    if msg.get("request_id"):
        st.feedback("thumbs", key=f"fb_{msg['request_id']}", on_change=send_feedback, args=(msg["request_id"],))


def stream_answer(question: str, result: dict):
    """Yield text as it arrives; fill `result` with the request id, sources or error from the other events."""
    try:
        with httpx.stream("GET", f"{API_URL}/ask/stream", params={"q": question}, headers=HEADERS,
                          timeout=httpx.Timeout(90, connect=5)) as r:
            if r.status_code == 401:
                result["error"] = "The app's API key is missing or wrong. Check APP_API_KEY."
                return
            if r.status_code == 422:
                result["error"] = "Please ask a question between 3 and 2,000 characters."
                return
            r.raise_for_status()
            event = "message"
            for line in r.iter_lines():
                if line.startswith("event: "):
                    event = line[len("event: "):]
                elif line.startswith("data: "):
                    data = json.loads(line[len("data: "):])
                    if event == "message":
                        yield data["t"]
                    elif event == "meta":
                        result["request_id"] = data["request_id"]
                    elif event == "done":
                        result["sources"] = data.get("sources", [])
                    elif event == "error":
                        result["error"] = data.get("message", "Something went wrong. Please try again.")
                    event = "message"
    except httpx.HTTPError:
        result["error"] = "The Copilot is not reachable right now. Please try again in a minute."


for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "user":
            st.markdown(msg["content"])
        else:
            show_assistant(msg)

if question := st.chat_input("Ask about orders, returns or delivery"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        result: dict = {}
        text = st.write_stream(stream_answer(question, result))
        msg = {"role": "assistant", "content": text or "", **result}
        if msg.get("error"):
            st.error(msg["error"])
        else:
            show_sources(msg.get("sources", []))
    st.session_state.messages.append(msg)
    st.rerun()  # redraw so the new answer gets its feedback buttons
```

2. In a third terminal, start the page. It reads `APP_API_KEY` and `API_URL` from `.env`:

```bash
cd /workspaces/ai-builder-lab
uv run streamlit run ui/app.py --server.port 8501 --server.headless true
```

3. In the **Ports** tab, open port **8501** in the browser. You see **TrailMart Copilot** with the AI-generated note and an input box at the bottom.

4. Ask `Can I return boots that arrived damaged?`. The answer appears word by word, then a **Sources** line and a thumbs up and thumbs down pair. Select one; a small "Thanks for the feedback." message appears.

5. Check the feedback file, which the API wrote with the request id:

```bash
tail -n 2 feedback.jsonl
```

Each line has `request_id`, `rating`, `user` and a time stamp. The same `request_id` appears in the API's log line for that question, which is how you'll find the trace for a thumbs down later.

6. Try your browser's device mode (in Chrome or Edge: **F12**, then the phone icon) at a phone width. The input stays at the bottom and the text wraps without sideways scrolling.

## 5. Test the API with httpx in pytest

These tests use FastAPI's `TestClient`, which sends real HTTP requests through httpx to the app in memory. The model and search are replaced by small fakes, so the tests are fast and don't need Ollama.

1. Create `tests/test_api.py`:

```python
"""API tests with httpx through FastAPI's TestClient. The model and search are replaced by fakes, so the tests
are fast and need no Ollama."""

import dataclasses
import json

import pytest
from fastapi.testclient import TestClient

import api.main as main
from copilot.rag.answer import Answer

KEY = "test-key-123"
CHUNKS = [{"id": "returns#2", "doc": "returns", "title": "Returns", "section": "Damaged items",
           "page": None, "text": "Damaged items can be refunded.", "score": 0.9}]


class FakeStream:
    def __init__(self, parts):
        self.parts, self.text = parts, ""
        self.input_tokens, self.output_tokens, self.ttft_ms = 42, 7, 120.0

    def __iter__(self):
        for p in self.parts:
            self.text += p
            yield p


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "settings", dataclasses.replace(main.settings, APP_API_KEY=KEY))
    monkeypatch.setattr(main, "FEEDBACK_FILE", tmp_path / "feedback.jsonl")
    monkeypatch.setattr(main, "answer", lambda q, user="local": Answer("Yes, within 30 days [returns#2].", ["returns#2"], CHUNKS, False))
    monkeypatch.setattr(main, "hybrid_search", lambda q, k=8, category=None: CHUNKS)
    monkeypatch.setattr(main, "rerank", lambda q, chunks, keep=4, **kw: chunks[:keep])
    monkeypatch.setattr(main, "stream_chat", lambda messages, **kw: FakeStream(["Damaged ", "items can be ", "refunded [returns#2]."]))
    return TestClient(main.app)


def auth(**extra):
    return {"X-API-Key": KEY, **extra}


def test_healthz_needs_no_key(client):
    r = client.get("/healthz")
    assert r.status_code == 200 and r.json() == {"status": "ok"}


def test_missing_or_wrong_key_is_401(client):
    assert client.post("/ask", json={"question": "Can I return boots?"}).status_code == 401
    assert client.post("/ask", json={"question": "Can I return boots?"}, headers={"X-API-Key": "wrong"}).status_code == 401
    assert client.get("/ask/stream", params={"q": "returns?"}).status_code == 401


def test_ask_returns_typed_answer_and_request_id(client):
    r = client.post("/ask", json={"question": "Can I return damaged boots?"}, headers=auth())
    assert r.status_code == 200
    body = r.json()
    assert body["citations"] == ["returns#2"] and body["dont_know"] is False
    assert body["sources"][0]["id"] == "returns#2"
    assert r.headers["X-Request-ID"] == body["request_id"]


def test_question_too_long_is_422(client):
    r = client.post("/ask", json={"question": "x" * 2001}, headers=auth())
    assert r.status_code == 422


def test_stream_sends_tokens_then_done_with_sources(client):
    with client.stream("GET", "/ask/stream", params={"q": "damaged boots refund?"}, headers=auth()) as r:
        assert r.status_code == 200
        assert r.headers["content-type"].startswith("text/event-stream")
        events, event = [], "message"
        for line in r.iter_lines():
            if line.startswith("event: "):
                event = line[7:]
            elif line.startswith("data: "):
                events.append((event, json.loads(line[6:])))
                event = "message"
    names = [e for e, _ in events]
    assert names[0] == "meta" and names[-1] == "done"
    text = "".join(d["t"] for e, d in events if e == "message")
    assert text == "Damaged items can be refunded [returns#2]."
    done = events[-1][1]
    assert done["citations"] == ["returns#2"] and done["sources"][0]["id"] == "returns#2"
    assert done["usage"]["output_tokens"] == 7


def test_feedback_is_stored_with_request_id(client):
    rid = client.post("/ask", json={"question": "Can I return boots?"}, headers=auth()).json()["request_id"]
    r = client.post("/feedback", json={"request_id": rid, "rating": "down", "comment": "too vague"}, headers=auth())
    assert r.status_code == 200 and r.json()["stored"] is True
    row = json.loads(main.FEEDBACK_FILE.read_text().splitlines()[-1])
    assert row["request_id"] == rid and row["rating"] == "down"
```

2. Run the whole test suite:

```bash
uv run pytest -q
```

All tests pass, including six new ones (for example `6 passed` plus your earlier tests). A deprecation warning from the test client is harmless.

## 6. Commit and push

Stop the Streamlit and uvicorn servers with **Ctrl+C** in their terminals, then:

```bash
git add api ui tests/test_api.py pyproject.toml uv.lock .env.example .gitignore
git status --short
git commit -m "Serve the Copilot with FastAPI, SSE streaming, feedback and a Streamlit chat page"
git push
```

`git status --short` must not list `.env` or `feedback.jsonl`; if it does, check `.gitignore` before committing.

## Check your work

- The chat page streams answers with a **Sources** line under each one.
- `feedback.jsonl` holds your thumbs up or down with the `request_id` of the answer.
- `curl` without the `X-API-Key` header gets `401`; a 2,001-character question gets `422`.
- `uv run pytest -q` passes, and the commit is on GitHub.

## Clean up

Stop the uvicorn and Streamlit servers with **Ctrl+C**. Stop the Codespace when you take a break (**Codespaces** menu in the bottom-left corner > **Stop Current Codespace**); it keeps your files and the downloaded models. Keep everything for the next lab, which packages this API and page into containers.
