# FastAPI for AI apps: endpoints, async and streaming with SSE

Your assistant works in a notebook. Now a web page, a mobile app and a teammate's script all need to call it. They need a stable address, a clear request format, and answers that start appearing quickly instead of after ten silent seconds. A small web API in front of your code gives you all three.

## Why FastAPI fits AI work

FastAPI is a Python web framework built around three ideas that suit AI services well:

- **Typed request and response models.** You describe the body of a request and a response as Pydantic classes. FastAPI validates incoming JSON against them and returns a clear 422 error when a field is missing or the wrong type.
- **Automatic OpenAPI docs.** From those types it generates an OpenAPI description and an interactive page at `/docs`, where you can try every endpoint from the browser.
- **Async support.** Handlers can be `async def`, so one worker process can wait on many slow calls at the same time.

## Async model calls

A model call spends almost all of its time waiting: on the network, and on the provider generating tokens. With a blocking client, a worker that waits on one call can do nothing else. With an async HTTP client such as `httpx.AsyncClient`, the worker starts the call, moves on to other requests while it waits, and comes back when bytes arrive. For an AI API, where a single call can take several seconds, that is the difference between serving a handful of users and serving many on the same machine.

Two rules keep this working:

- Inside an `async def` handler, never call blocking code directly. If a library only has a blocking API, run it in a thread pool (FastAPI does this for you when the handler is a plain `def`).
- Set timeouts on every call. A model call with no timeout can hold a connection open for minutes.

## Streaming with server-sent events

Users judge speed by when the first words appear, not when the last one does. Streaming sends tokens as the model produces them.

**Server-sent events (SSE)** are a simple, standard way to do this over plain HTTP. The server keeps the response open with the content type `text/event-stream` and writes small text messages, each starting with `data:` and ending with a blank line. Browsers read them with the built-in `EventSource` object or with `fetch`.

In FastAPI you return a `StreamingResponse` that wraps a generator. A good stream for an AI answer has three kinds of event:

1. **token** events carrying each small piece of text;
2. a final **done** event carrying the sources, the token usage and the request id;
3. an **error** event if something fails half way, so the client can show a message instead of hanging.

## Production basics

| Concern | What to add |
|---|---|
| Health | `GET /healthz` for "the process is up"; a readiness check that the model endpoint answers |
| Request ids | Generate one per request, return it in a header and log it everywhere |
| Timeouts | On every model call and on the whole request |
| Input limits | A maximum question length, enforced by the Pydantic model |
| Authentication | An API key header for service-to-service calls, or your app's login session |

**Never expose the provider key to the browser.** The browser calls your API with your own key or session; only the server holds the model provider's key, read from the environment or a secrets store.

## Keep the API layer thin

The API should parse the request, check access, call one function and shape the response. The model client, retrieval and agent code live in their own modules (for example `copilot/llm.py` and `copilot/rag/`). That way the same functions serve the API, the command line, the tests and the evaluation runs, and a change to the web layer can't break your retrieval.

## Worked example

```python
import json

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

app = FastAPI(title="TrailMart Copilot")

class AskIn(BaseModel):
    question: str = Field(min_length=3, max_length=2000)

class Source(BaseModel):
    id: str
    title: str
    section: str | None = None

class AskOut(BaseModel):
    answer: str
    sources: list[Source]

@app.post("/ask", response_model=AskOut)
async def ask(body: AskIn) -> AskOut:
    result = await answer_async(body.question)   # your own module
    return AskOut(answer=result.text,
                  sources=[Source(id=c["id"], title=c["title"], section=c.get("section")) for c in result.sources])

@app.get("/ask/stream")
async def ask_stream(q: str):
    async def events():
        stream = stream_answer(q)                # your own module
        async for piece in stream:
            yield f"data: {json.dumps({'t': piece})}\n\n"   # JSON keeps spaces and line breaks intact
        yield f"event: done\ndata: {json.dumps({'sources': stream.sources})}\n\n"
    return StreamingResponse(events(), media_type="text/event-stream")
```

Run it with `uvicorn api.main:app --reload`, open `/docs`, and you'll see both endpoints with their request and response shapes. Call the stream with `curl -N` and the events arrive one by one.

## Try it

1. Create a virtual environment and install `fastapi`, `uvicorn` and `httpx`.
2. Save a small app with `POST /ask` that echoes the question and a `GET /ask/stream` that yields five words with a short `asyncio.sleep` between them.
3. Start it with `uvicorn main:app --reload` and open `http://localhost:8000/docs`.
4. Run `curl -N "http://localhost:8000/ask/stream?q=hello"` and watch the events arrive one at a time.
5. Clean up: stop the server with Ctrl+C and delete the virtual environment if you don't need it.

## Common mistakes

- Calling a blocking model client inside `async def`, which freezes every other request on that worker.
- Streaming text with no final event, so the client never learns the sources or that the answer is complete.
- No length limit on the question, so one request can send a huge prompt and a huge bill.
- Putting the provider key in front-end code or a browser request.
- Putting retrieval and prompt logic inside the route functions, where tests and evals can't reach it.

## Key terms

- **Pydantic model**: a Python class that describes and validates data.
- **OpenAPI**: a standard description of an HTTP API; FastAPI generates it and the `/docs` page from your types.
- **Async**: code that can pause while waiting for input or output and let other work run.
- **Server-sent events (SSE)**: a one-way stream of text events from server to browser over HTTP.
- **Request id**: a unique id for one request, used to connect logs, traces and feedback.
