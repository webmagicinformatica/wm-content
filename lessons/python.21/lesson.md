# Pagination, rate limits and retries with backoff

Your script lists the repositories of an organisation and reports thirty of them. The organisation has four hundred. Nothing failed: the API simply sent the **first page**. Run the script in a loop, and the next surprise is a `429 Too Many Requests`. Real APIs split big answers into pages, limit how fast you may call them, and fail now and then. A reliable script handles all three.

## Pagination: getting every page

APIs return large collections in **pages**. There are three common styles:

| Style | How the next page is found | Example |
|---|---|---|
| Page numbers | `?page=2&per_page=100` | Many simple APIs |
| Cursor | The response contains a token: `?cursor=abc123` | Most large services |
| Link header | A `Link` response header with `rel="next"` | The GitHub REST API |

Whatever the style, the loop is the same: request a page, use its items, find the next page, and **stop when there is no next page**. Never stop just because a page was shorter than you expected; follow what the API tells you.

A **generator** is a neat way to hide the loop. It `yield`s items one at a time, so the caller just writes `for repo in all_items(...)` and never sees the pages. httpx parses `Link` headers for you into `r.links`:

```python
def all_items(client: httpx.Client, url: str) -> Iterator[dict]:
    while url:
        r = get_with_retry(client, url)
        yield from r.json()
        url = r.links.get("next", {}).get("url")
```

Ask for the largest page size the API allows (often a `per_page` parameter) to make fewer calls.

## Rate limits

Most APIs limit how many calls you may make in a period. When you go over, they answer **429 Too Many Requests**, and often a **`Retry-After`** header saying how long to wait (usually in seconds). Many also send headers with your remaining allowance, such as `X-RateLimit-Remaining` on GitHub; read them and slow down before you hit the limit. The right response is always to **slow down**, never to call faster.

## Which failures to retry

| Retry | Don't retry |
|---|---|
| Timeouts and connection errors | 400 Bad Request |
| 429 Too Many Requests | 401 Unauthorized, 403 Forbidden |
| 500, 502, 503, 504 (server and availability errors) | 404 Not Found, 422 validation errors |

A temporary failure may succeed a moment later. A client error will fail the same way every time, so a retry only wastes time and quota.

## Exponential backoff with jitter

Backoff is knocking on a busy door: wait a little, then a little longer, instead of hammering on it.

- **Exponential backoff**: wait 1, 2, 4, 8 seconds between attempts, doubling each time, up to a **cap**.
- **Jitter**: add a small random amount to each wait, so a hundred clients that failed together don't all retry at the same instant.
- **A maximum number of attempts**: after that, give up with a clear error.
- If the server sent `Retry-After`, wait at least that long.

```python
import random, time
import httpx

RETRYABLE = {429, 502, 503, 504}

def get_with_retry(client: httpx.Client, url: str, attempts: int = 5) -> httpx.Response:
    for attempt in range(attempts):
        try:
            r = client.get(url)
            if r.status_code not in RETRYABLE:
                return r.raise_for_status()   # 2xx: the response; other 4xx/5xx: raise
            try:
                wait = float(r.headers.get("Retry-After", 2 ** attempt))
            except ValueError:                # Retry-After can also be an HTTP date
                wait = 2 ** attempt
        except httpx.TransportError:          # timeouts and connection errors
            wait = 2 ** attempt
        time.sleep(min(wait, 30) + random.uniform(0, 1))
    raise RuntimeError(f"gave up after {attempts} attempts: {url}")
```

The **tenacity** library offers the same as a decorator, for example `@retry(stop=stop_after_attempt(5), wait=wait_random_exponential(max=30), retry=retry_if_exception_type(httpx.TransportError))`. A small loop like the one above is easy to read and test; tenacity is handy when many functions need the same policy.

## Idempotency: is it safe to repeat?

An operation is **idempotent** if doing it twice has the same effect as doing it once. Retrying a `GET` is safe: you just read again. Retrying a `POST` that **creates** something can create it twice, for example two tickets or two payments, if the first attempt actually succeeded but the answer was lost.

- Retry reads freely; retry writes only when you know they are idempotent (`PUT` and `DELETE` usually are).
- Some APIs accept an **idempotency key**, a unique ID you send in a header with a create request. If the server sees the same key again, it returns the first result instead of creating a duplicate.

## Cloud SDKs already do this

The AWS, Azure and Google Cloud SDKs retry temporary errors with backoff for you, and let you configure the number of attempts and the timeouts. Don't wrap an SDK call in your own retry loop as well, or one failure can turn into dozens of calls.

## Try it

1. Copy `all_items` and `get_with_retry` into a script with the imports `random`, `time`, `httpx` and `from collections.abc import Iterator`.
2. Call `all_items` on `https://api.github.com/orgs/python/repos?per_page=50` with an `httpx.Client(timeout=10)` and count the results.
3. Print `r.headers.get("X-RateLimit-Remaining")` inside `get_with_retry` and watch it fall.
4. Clean up: delete the script.

## Common mistakes

- Reading only the first page, so reports are silently incomplete.
- Retrying every error, including 400 and 401, or retrying forever.
- Retrying at fixed, short intervals with no jitter, which makes an overloaded service worse.
- Retrying a `POST` that creates something without an idempotency key.
- Adding your own retries on top of an SDK's built-in retries.

## Key terms

- **Pagination**: splitting a large result into pages that you request one after another.
- **Cursor**: an opaque token that points to the next page.
- **Rate limit**: the number of calls an API allows in a period; going over returns 429.
- **Exponential backoff**: waiting longer after each failed attempt, usually doubling.
- **Jitter**: a random addition to each wait so clients don't retry in step.
- **Idempotent**: safe to repeat; doing it twice has the same effect as once.
