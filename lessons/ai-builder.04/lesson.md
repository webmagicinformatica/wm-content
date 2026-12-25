# Streaming LLM responses: why your AI app feels slow

A customer asks the support assistant a question and watches a spinner. Eight seconds later, a full answer appears all at once. The answer is good, but the customer has already decided the app is slow, and may have clicked away. The same answer, starting to appear after half a second and typing itself out, would have felt fast.

## Perceived speed is time to first token

Two numbers describe the speed of a model call:

- **Time to first token (TTFT)**: how long until the first piece of the answer arrives.
- **Total time**: how long until the last piece arrives.

For a chat interface, people judge speed by TTFT. A 10-second answer that starts in 0.5 seconds feels fast, because the user starts reading at once. Without streaming, TTFT and total time are the same: nothing shows until everything is ready.

## How streaming works

When you ask for a stream, the API keeps the HTTP connection open and sends the answer as a series of **server-sent events (SSE)**: lines of text that start with `data:`, each carrying a small JSON object.

1. Each event carries a **delta**: a small piece of new text, often a word or part of one.
2. Your client prints or forwards each delta as it arrives, and also appends it to a buffer, so you have the full text at the end for logging.
3. Near the end, an event carries the **stop reason** (for example, the model finished, or it hit `max_tokens`).
4. Token **usage** comes at the end of the stream. In the OpenAI-compatible format you ask for it with `stream_options: {"include_usage": true}`, and it arrives in the last chunk.
5. The stream ends with `data: [DONE]`.

Provider SDKs (OpenAI, Anthropic, Google Gemini) have stream helpers that parse the events for you. Their event names differ, but the idea is the same.

## Streaming in code

With the OpenAI-compatible API you add `"stream": true` to the request and read the response line by line. The same request works against a local Ollama server and most hosted providers, but compatibility layers differ in details such as usage reporting, so check each provider's compatibility notes:

```python
import json, time
import httpx

body = {
    "model": "qwen2.5:1.5b",
    "messages": [{"role": "user", "content": "How do I return a tent?"}],
    "stream": True,
    "stream_options": {"include_usage": True},
}
start = time.perf_counter()
ttft, parts, usage = None, [], None
with httpx.stream("POST", "http://localhost:11434/v1/chat/completions", json=body, timeout=60) as r:
    for line in r.iter_lines():
        if not line.startswith("data: ") or line == "data: [DONE]":
            continue
        chunk = json.loads(line[6:])
        if chunk.get("usage"):
            usage = chunk["usage"]
        for choice in chunk.get("choices", []):
            text = choice["delta"].get("content") or ""
            if text and ttft is None:
                ttft = time.perf_counter() - start
            parts.append(text)
            print(text, end="", flush=True)
total = time.perf_counter() - start
print(f"\nTTFT {ttft:.2f}s, total {total:.2f}s, usage {usage}")
```

The full answer is `"".join(parts)`: log that, not the individual pieces.

## What changes when you stream

- **Timeouts.** A single "read timeout" no longer fits. Set a limit for time to first token, and an **idle timeout** for the gap between chunks. A long answer can legitimately stream for a while; a stream that stops sending is the real problem.
- **Errors mid-stream.** The request can start successfully and then fail halfway. Decide what the user sees: the partial text with a note, or a retry.
- **Structured output and tool calls arrive in pieces.** A JSON object or a tool call's arguments are split across many deltas. Assemble them completely and validate them before you use them.
- **Web apps.** Your server reads the model's stream and forwards deltas to the browser, usually as its own SSE stream or over a WebSocket. Make sure proxies in between don't buffer the response.

## When not to stream

Streaming helps when a person is watching. It adds nothing, and some complexity, when:

- a **background job** or **batch** process will read the result later;
- the answer **must be validated before anyone sees it** (for example JSON that feeds another system, or a reply that must pass a policy check first).

## Measure it

For every call, log **TTFT**, **total time** and **output tokens per second** (output tokens divided by the time from first to last token). TTFT tells you about queueing and prompt length; tokens per second tells you about the model and the server. A long prompt usually raises TTFT, because the model must read the whole input before it writes anything.

## Try it

1. Start any model server that offers the OpenAI-compatible API (for example Ollama), or use a hosted provider with a key.
2. Run the code above, then run it again with `"stream": False` and time the whole call.
3. Compare: the streamed TTFT should be a fraction of the blocking time.
4. Double the length of the question with extra context and see how TTFT changes. Nothing to clean up.

## Common mistakes

- Measuring only total time and wondering why users call the app slow.
- Using one read timeout that kills long but healthy streams.
- Parsing JSON from a partial stream before it is complete.
- Forgetting to ask for usage in the stream, then logging no token counts.
- Streaming output that must be checked before anyone may see it.

## Key terms

- **Streaming**: receiving the answer in pieces as it is generated.
- **Server-sent events (SSE)**: a simple HTTP format for a stream of `data:` lines from server to client.
- **Delta**: the new piece of text in one streamed event.
- **TTFT**: time to first token.
- **Idle timeout**: the longest allowed gap between two chunks of a stream.
