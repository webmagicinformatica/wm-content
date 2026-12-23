from h import *
L = Lesson("08", "llmops-timeouts-retries-fallbacks", "Resilient model calls that don't make outages worse")
L.l("t1","title","Your model provider slows down for ten minutes. Requests pile up, every client retries at once, and a small slowdown turns into a full outage of your helpdesk.")
L.l("t2","title","Timeouts, retries, circuit breakers, fallbacks and limits prevent that. Each one is simple, but the details decide whether they help or hurt.")
L.l("m1","timeouts","Model calls are slow and variable. A short answer may take one second, and a long one thirty, so a library's default timeout is rarely right.")
L.l("m2","timeouts","Set explicit timeouts. A short connect timeout catches a server that is down. A read timeout, based on your latency target, catches a server that is stuck.")
L.l("m3","timeouts","Streaming changes what you measure. Time to first token, and the idle time between chunks, matter more than the total time, because a long answer can legitimately stream for a while.")
L.l("r1","retry","Next, retries. Retry only what is retryable: timeouts, four twenty-nine rate limit errors, and five hundred series server errors. These are often temporary.", cap="Next, retries. Retry only what is retryable: timeouts, 429 rate limit errors, and 5xx server errors. These are often temporary.")
L.l("r2","retry","Never retry a four hundred bad request. The request itself is wrong, for example too long for the context window, so it will fail again and only waste time and tokens.", cap="Never retry a 400 bad request. The request itself is wrong, for example too long for the context window, so it will fail again and only waste time and tokens.")
L.l("r3","retry","The same goes for authentication errors. A wrong or expired key won't fix itself in a second.")
L.l("b1","backoff","When you retry, don't retry at once. Use exponential backoff: wait about one second, then two, then four.")
L.l("b2","backoff","Add jitter, a small random amount, so thousands of clients don't retry at the same moment. And if the provider sends a Retry-After header, honour it.")
L.l("b3","backoff","Then cap the attempts, for example one try and two retries. Without a cap, retries become a retry storm: every client multiplies its traffic exactly when the provider is struggling.")
L.l("c1","breaker","For longer problems, add a circuit breaker. After repeated failures, it opens, and your client stops calling the failing model for a while.")
L.l("c2","breaker","After a pause it lets a few trial requests through. If they succeed, it closes again. This protects the provider and keeps your users from waiting on timeouts.")
L.l("c3","breaker","While the circuit is open, a fallback can answer: a second model, or a second provider.")
L.l("c4","breaker","But a fallback changes answer quality. So evaluate the fallback model with the same eval set, and log which model answered every request, for example in a field called answered by.")
L.l("l1","limits","Providers also limit you, in requests per minute and in tokens per minute, per model and often per region.")
L.l("l2","limits","Spread the load over time, and queue work that can wait instead of sending it all at once.")
L.l("l3","limits","And give each user or team its own quota. Otherwise one busy client or one buggy script can use the whole limit and starve everyone else.")
L.l("l4","limits","And before a big launch, ask the provider for higher limits or reserved capacity. Asking on launch day is too late.")
L.l("k1","code","Here is the core of a retry loop. A set lists the retryable status codes, and the client uses a short connect timeout with a longer read timeout.")
L.l("k2","code","On a timeout or a retryable code, it waits two to the power of the attempt, plus a random jitter, and tries again, at most three times in total. Any other response ends the loop at once.")
L.l("q1","quiz","Quick question. A model call returns a four hundred error, because the prompt is too long for the context window. What should your client do?", cap="Quick question. A model call returns a 400 error, because the prompt is too long for the context window. What should your client do?")
L.l("q2","quiz","Fail fast without retrying. The request itself is invalid, so a retry would fail the same way. Shorten the prompt or return a clear error instead.")
L.l("s1","recap","So, set explicit connect and read timeouts from your latency target, and watch time to first token when streaming.")
L.l("s2","recap","Retry only timeouts, rate limits and server errors, with exponential backoff, jitter and a cap.")
L.l("s3","recap","Circuit breakers stop retry storms. Fallbacks need their own evals and a record of which model answered.")
L.l("s4","recap","And quotas per user or team keep one client from using the whole rate limit.")
L.l("o9","outro","Next, we'll look at caching: prompt caching, response caching and semantic caching.")

L.s("title","title","Timeouts, retries, fallbacks and rate limits for model calls",["Help the system recover, don't make it worse"])
L.s("timeouts","bullets","Explicit timeouts",["Model calls are **slow and variable**","Short **connect**, SLO-based **read** timeout","Streaming: watch **TTFT** and idle gaps"],
    [("m1","slow"),("m2","connect"),("m3","streaming")])
L.s("retry","compare","What to retry",["Retry | Don't retry","Timeouts | 400 bad request","429 rate limits | Prompt too long for context","5xx server errors | Wrong or expired key"],
    [("r1","timeouts"),("r1","twenty-nine"),("r1","hundred")])
L.s("backoff","bullets","Backoff, jitter and a cap",["**Exponential** backoff: 1 s, 2 s, 4 s","**Jitter** and honour **Retry-After**","**Cap** the attempts","Uncapped retries cause a **retry storm**"],
    [("b1","exponential"),("b2","jitter"),("b3","cap"),("b3","storm")])
L.s("breaker","diagram","Circuit breaker and fallback",["Repeated failures -> Circuit opens: stop calling","Circuit opens -> Trial requests: after a pause","Circuit opens -> Fallback model: answered_by"],
    [("c1","failures"),("c2","trial"),("c3","fallback")])
L.s("limits","bullets","Rate limits and quotas",["Limits in **requests** and **tokens** per minute","**Spread** the load, queue what can wait","**Quotas** per user or team"],
    [("l1","requests"),("l2","spread"),("l3","quota")])
L.s("code","code","A capped retry with backoff and jitter",["Retry **429** and **5xx** only","Backoff + **jitter**, at most 3 tries"],
    code="RETRYABLE = {429, 500, 502, 503, 504}\ntimeout = httpx.Timeout(30.0, connect=5.0)\n\nfor attempt in range(3):  # 1 try + 2 retries\n    try:\n        r = httpx.post(URL, json=body, timeout=timeout)\n        if r.status_code not in RETRYABLE:\n            break\n    except httpx.TimeoutException:\n        pass\n    time.sleep(2 ** attempt + random.random())  # backoff + jitter",
    language="python", cues=[("k1","set"),("k2","waits")])
L.s("quiz","quiz","A call fails with 400 because the prompt is too long for the context window. What should the client do?",["Retry at once, up to five times","Retry with exponential backoff","Fail fast and fix or reject the request","Open the circuit breaker for an hour"],[("q2","fail")],answer="C")
L.s("recap","recap","Quick recap",["Explicit **timeouts**; watch TTFT when streaming","Retry **429, 5xx, timeouts** with backoff, jitter, cap","**Circuit breakers**; evaluated, logged **fallbacks**","**Quotas** per user or team"],
    [("s1","timeouts"),("s2","retry"),("s3","circuit"),("s4","quotas")])
L.s("outro","outro","Thanks for learning with us",["Next: prompt, response and semantic caching"])

NOTES = r"""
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
"""
L.save(NOTES, "Model calls are slow and variable, so they need explicit timeouts, careful retries and a plan for failure. This lesson shows which errors to retry, why exponential backoff with jitter and a cap prevents retry storms, how circuit breakers and evaluated fallbacks work, and how per-user quotas protect your rate limits.",
 ["LLMOps","Resilience"], ["LLM retries","exponential backoff with jitter","circuit breaker","fallback model","429 rate limit","tokens per minute","LLM timeouts","resilient LLM calls","LLMOps"])
