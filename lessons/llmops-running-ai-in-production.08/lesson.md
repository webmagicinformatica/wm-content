# Timeouts, retries, fallbacks and rate limits for model calls

A provider slows down for ten minutes. Requests pile up, every client retries at once, and a small slowdown becomes a full outage. Timeouts, retries, circuit breakers, fallbacks and limits prevent this, but only if you get the details right.

## Timeouts

Model calls are slow and variable: a short answer may take one second and a long one thirty. Library defaults are rarely right.

- **Connect timeout**: short (a few seconds). It catches a server that is down or unreachable.
- **Read timeout**: based on your latency target (SLO) and the longest answer you allow, not on a default.
- **Streaming**: measure time to first token and the idle gap between chunks. A long answer may stream for a while; a stream that stops sending is the real problem.

## What to retry

| Retry (often temporary) | Don't retry (will fail again) |
|---|---|
| Timeouts | 400 bad request, for example a prompt too long for the context window |
| 429 rate limit errors | 401 or 403: wrong, expired or unauthorised key |
| 5xx server errors (500, 502, 503, 504) | Validation errors in your own request |

## Backoff, jitter and a cap

- **Exponential backoff**: wait about 1 s, then 2 s, then 4 s between attempts.
- **Jitter**: add a random amount so thousands of clients don't retry at the same moment.
- **Retry-After**: if the provider sends this header with a 429 or 503, wait at least that long.
- **Cap attempts**: for example one try plus two retries, and an overall deadline for the request.

Without a cap, retries cause a **retry storm**: every client multiplies its traffic exactly when the provider is struggling, which delays recovery. A **retry budget** (for example, retries may add at most a small share of extra traffic) limits this across a whole service.

## Circuit breakers

A circuit breaker watches failures to one model or provider:

1. **Closed**: calls flow normally.
2. **Open**: after repeated failures, calls stop for a while and fail fast (or go to a fallback).
3. **Half-open**: after a pause, a few trial requests go through. If they succeed, the circuit closes.

It protects the provider while it recovers and saves your users from waiting on timeouts.

## Fallbacks

A fallback is a second model or provider used when the first fails or is too slow. It keeps the feature available, but:

- it changes answer quality, cost and sometimes output format, so **evaluate the fallback** with the same eval set;
- **log which model answered** every request (the lab adds an `answered_by` field), and count fallbacks as a metric;
- decide in your SLOs whether a fallback answer counts as a good answer.

## Rate limits and quotas

Providers limit **requests per minute (RPM)** and **tokens per minute (TPM)**, usually per model and often per region or project. Check the current limits for your account in the provider's documentation.

- Spread load over time and queue work that can wait.
- Give each user, team or key a **quota**, in your app or gateway, so one busy client or buggy script can't use the whole limit.
- Ask for higher limits or reserved capacity before a launch, not during it.

## Worked example: a capped retry with fallback

```python
import random, time
import httpx

RETRYABLE = {429, 500, 502, 503, 504}
timeout = httpx.Timeout(30.0, connect=5.0)

def call(url: str, body: dict) -> dict:
    for attempt in range(3):  # 1 try + 2 retries
        try:
            r = httpx.post(url, json=body, timeout=timeout)
            if r.status_code not in RETRYABLE:
                r.raise_for_status()  # 400, 401...: fail now, no retry
                return r.json()
        except httpx.TimeoutException:
            pass
        time.sleep(2 ** attempt + random.random())  # backoff + jitter
    raise RuntimeError("model unavailable")
```

The caller tries the primary model and, on `RuntimeError`, calls the fallback model and sets `answered_by` accordingly. A 400 error is not caught as "unavailable": it surfaces at once, because a fallback would fail the same way.

## Try it

1. In your Codespace, with Ollama running, call a model name that doesn't exist:
   `curl -s -o /dev/null -w "%{http_code}\n" http://localhost:11434/v1/chat/completions -H "Content-Type: application/json" -d '{"model":"no-such-model","messages":[{"role":"user","content":"hi"}]}'`
2. Note the status code it returns, and decide whether your client should retry it.
3. Stop Ollama (`docker stop ollama`), repeat the call and note the error; then `docker start ollama`.
4. Write down which of the two cases is retryable, and why.

## Common mistakes

- Relying on default timeouts, which may be very long or very short.
- Retrying every error, including 400s, which wastes tokens and time.
- Retrying immediately with no jitter, so all clients hit the provider together.
- Using a fallback model nobody has evaluated, and not logging when it answered.
- One shared limit with no per-user quotas.

## Key terms

- **Exponential backoff**: waiting longer after each failed attempt.
- **Jitter**: random variation added to waits.
- **Retry storm**: synchronised retries that amplify an outage.
- **Circuit breaker**: stops calls to a failing dependency for a while.
- **RPM / TPM**: requests and tokens per minute.
