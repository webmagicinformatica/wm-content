# LLM API errors, rate limits and retries: 429, 5xx and backoff

It's the first busy Monday after launch. The support assistant starts returning a red error box to every customer. The logs show status 429 again and again. Your code retried each failed call at once, three times, so the traffic quadrupled exactly when the provider was asking you to slow down.

Errors from model APIs are normal. Handling them well means knowing which ones fix themselves, waiting the right way, and failing gracefully when waiting isn't enough.

## The error families

| Status | Meaning | Retry? |
|---|---|---|
| 400 | Bad request: prompt too long for the context window, invalid parameters | No: fix the request |
| 401 / 403 | Missing, wrong or expired key; no permission | No: fix the key |
| 404 | Unknown model name or endpoint | No |
| 429 | Rate limit reached | Yes, after waiting |
| 500 / 502 / 503 / 504 | Server or gateway error | Yes, with backoff |
| Overload errors | The provider is overloaded (for example Anthropic's 529) | Yes, with backoff, or fall back |
| Timeouts, dropped connections | Network or slow server | Yes, carefully |

The rule: **4xx errors never fix themselves, with three exceptions: 429, 408 (request timeout) and 409 (conflict, which some APIs return for a briefly locked resource).** Retrying the others wastes time and money. 429, 408, 409, 5xx, overloads and timeouts usually do, and the official SDKs of major providers retry the same set.

## How rate limits are measured

Providers limit **requests per minute (RPM)** and **tokens per minute (TPM)**. Some count input and output tokens separately. Limits apply per key, per project or per organisation, and usually per model. Check your account's current limits in the provider's console or documentation.

Responses often include **rate-limit headers** that say how much is left and when it resets, and a 429 often includes a **`Retry-After`** header. Read them: they are the provider telling you exactly how long to wait.

## Retry the right way

- **Exponential backoff**: wait about 1 second, then 2, then 4.
- **Jitter**: add a random amount to each wait, so thousands of clients don't retry at the same instant.
- **Honour `Retry-After`**: if the server says wait 10 seconds, wait at least 10.
- **Cap the attempts**: for example one try and up to three retries.
- **Set an overall deadline**: a user-facing request might give up after 20 or 30 seconds in total, whatever the attempt count.
- **Don't double-retry**: provider SDKs retry some errors for you by default. If you also wrap them in your own retry loop, three times three becomes nine attempts. Configure one layer.

## Timeouts

Use two timeouts:

- a **short connect timeout** (a few seconds) to detect a server that can't be reached;
- a **read timeout** based on your latency target and the longest answer you allow.

With streaming, measure time to first token and the idle gap between chunks instead of one long read timeout.

## Fail gracefully

When retries run out:

- **Fallback model or provider** for overloads and outages. It may answer differently, so test it with your evaluation set, and record which model answered.
- **A queue** for batch work: put the job back and process it later.
- **A friendly message** for users ("The assistant is busy, please try again in a minute"), never a stack trace.

## Log every error

Log the **status code**, the provider's **request id** (from the response headers or body), the **model**, the attempt number and the wait. When you report a problem to the provider, the request id is the first thing they will ask for.

## Worked example: a retry loop

```python
import random, time
import httpx

RETRYABLE = {408, 409, 429, 500, 502, 503, 504, 529}

def retry_after(r):
    value = r.headers.get("retry-after", "")
    return float(value) if value.isdigit() else 0  # it can also be a date; ignore that form here

def post_with_retries(url, body, attempts=4, deadline_s=30.0):
    start = time.monotonic()
    timeout = httpx.Timeout(30.0, connect=5.0)
    for attempt in range(attempts):
        try:
            r = httpx.post(url, json=body, timeout=timeout)
            if r.status_code not in RETRYABLE:
                r.raise_for_status()          # 400, 401, 404: fail now
                return r.json()
            wait = retry_after(r) or 2 ** attempt
        except (httpx.TimeoutException, httpx.ConnectError):
            wait = 2 ** attempt               # timeouts and dropped connections get the same backoff
        if attempt == attempts - 1:
            break                             # no point waiting after the last attempt
        wait += random.uniform(0, 1)          # jitter
        if time.monotonic() - start + wait > deadline_s:
            break
        time.sleep(wait)
    raise RuntimeError("model unavailable after retries")
```

A typical run against an overloaded server: 429, wait 1.4 s, 429, wait 2.3 s, then 200. The caller catches `RuntimeError` and tries the fallback model. A 400 is raised at once, because a retry or a fallback would fail the same way.

## Try it

1. Point the function above at a local model server and make a normal call.
2. Change the model name to one that doesn't exist and confirm the error is raised at once, with no retries.
3. Stop the server and confirm the connection errors are retried with growing waits, and that the deadline ends the loop.
4. Start the server again. Nothing to clean up.

## Common mistakes

- Retrying a 400 or 401, which can never succeed.
- Retrying immediately with no backoff or jitter, which makes an overload worse.
- Ignoring `Retry-After`.
- Wrapping an SDK that already retries in another retry loop.
- Showing users a raw error, or logging errors without a request id.

## Key terms

- **Rate limit**: the maximum requests or tokens allowed per minute for a key, project or model.
- **Exponential backoff**: waiting longer after each failed attempt.
- **Jitter**: randomness added to waits so clients spread out.
- **Retry-After**: a response header that says how long to wait before retrying.
- **Fallback**: a second model or provider used when the first fails.
