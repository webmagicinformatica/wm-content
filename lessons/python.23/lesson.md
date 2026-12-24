# Doing many things at once: threads, asyncio and when it helps

A script checks the health endpoints of two hundred services, one after another. Each check takes about half a second, almost all of it spent waiting for the network, so the whole run takes well over a minute while your computer does almost nothing. Running the checks **concurrently**, so their waiting overlaps, can bring that down to a few seconds. This lesson shows two ways to do it, and how to tell when it won't help.

## I/O-bound or CPU-bound?

| Kind of work | What the time is spent on | Examples | What helps |
|---|---|---|---|
| **I/O-bound** | Waiting for networks, disks or other programs | API calls, downloads, database queries | Threads or asyncio |
| **CPU-bound** | Computing | Pure-Python parsing of huge logs, number crunching | Multiple processes |

Most automation work (calling APIs, cloud SDKs and web pages) is I/O-bound. While one request waits, another could be sent: twenty calls that each wait a fifth of a second take about four seconds one after another, but with ten running at once their waits overlap and they finish in well under a second. A good waiter works the same way: they don't stand at one table while the kitchen cooks; they take other orders and come back when the food is ready.

## Measure first

Use `time.perf_counter()` before and after the slow part:

```python
start = time.perf_counter()
results = [check(u) for u in urls]
print(f"{time.perf_counter() - start:.1f}s")
```

If a script runs once a day and takes two seconds, leave it alone. Concurrency adds complexity; add it only where the waiting is real.

## Option 1: a thread pool

`concurrent.futures.ThreadPoolExecutor` runs a function on many inputs using a pool of **threads**. Your function stays ordinary, synchronous code:

```python
from concurrent.futures import ThreadPoolExecutor
import httpx

client = httpx.Client(timeout=10)

def check(url: str) -> int:
    return client.get(url).status_code

with ThreadPoolExecutor(max_workers=10) as pool:
    results = list(pool.map(check, urls))
```

- `max_workers` limits how many calls run at the same time.
- `pool.map` returns results in the same order as the inputs.
- If a call raises an exception, it is raised again when you read that result, so catch errors inside `check` if one failure should not stop the rest.

This is the quickest win for an existing script: change one loop, keep everything else.

## Option 2: asyncio

**asyncio** runs many tasks in a single thread with an **event loop**. A function defined with `async def` is a **coroutine**; at each `await`, it pauses and lets the loop run other tasks until its result is ready.

```python
import asyncio
import httpx

async def check(client: httpx.AsyncClient, sem: asyncio.Semaphore, url: str) -> int:
    async with sem:
        r = await client.get(url)
        return r.status_code

async def main(urls: list[str]) -> None:
    sem = asyncio.Semaphore(5)
    async with httpx.AsyncClient(timeout=10) as client:
        results = await asyncio.gather(*(check(client, sem, u) for u in urls),
                                       return_exceptions=True)
    for url, res in zip(urls, results):
        if isinstance(res, Exception):
            print(url, "failed:", type(res).__name__)

asyncio.run(main(urls))
```

- `asyncio.run` starts the event loop and runs `main`.
- `asyncio.gather` runs many coroutines at once and collects their results in order. With `return_exceptions=True`, one failure comes back as a value instead of cancelling the others.
- You need **async libraries**: `httpx.AsyncClient`, not the synchronous client and not requests. A blocking call inside a coroutine stops the whole loop.

asyncio scales to thousands of waiting tasks cheaply, and many modern libraries (including AI and cloud SDKs) offer async clients.

## Limit concurrency with a Semaphore

Sending two hundred requests at the same instant can trip an API's rate limit or overload a small service. A **Semaphore** works like a turnstile: `asyncio.Semaphore(5)` lets only five tasks inside the `async with sem:` block at a time. With threads, `max_workers` plays the same role.

## CPU-bound work, the GIL and free threading

In the standard build of CPython, the **global interpreter lock** (GIL) allows only one thread to run Python code at a time. Threads still help I/O-bound work, because the lock is released while waiting, but they don't speed up pure computation.

- For CPU-bound work, use **processes**: `concurrent.futures.ProcessPoolExecutor` (same interface as the thread pool) or the `multiprocessing` module. Each process has its own interpreter.
- Python 3.14 made the **free-threaded build** (Python without the GIL) officially supported. It lets threads run Python code in parallel, but it is a separate build and not every library supports it yet. Treat it as something to know about, not the default.

## Which to choose

| Situation | Choice |
|---|---|
| An existing synchronous script with many API calls | `ThreadPoolExecutor` |
| New code with many concurrent requests, async libraries available | asyncio |
| Heavy computation | `ProcessPoolExecutor` |
| A few calls, or a script that is already fast enough | Nothing: keep it simple |

## Try it

1. Make a list of 20 URLs on a site you own or a public test service.
2. Time a plain loop that fetches them with an `httpx.Client(timeout=10)`.
3. Time the same with `ThreadPoolExecutor(max_workers=10)`.
4. Time the asyncio version with a `Semaphore(5)` and compare all three.
5. Clean up: delete the script.

## Common mistakes

- Adding concurrency to code that is CPU-bound, or already fast enough.
- Calling a blocking function, such as `requests.get` or `time.sleep`, inside `async def` code.
- Forgetting to limit concurrency and hitting rate limits.
- Letting one failed task cancel or hide the others; handle errors per task.
- Sharing and changing the same list or dict from many threads without care.

## Key terms

- **Concurrency**: making progress on several tasks by overlapping their waiting.
- **I/O-bound**: work that is mostly waiting on networks, disks or other programs.
- **CPU-bound**: work that is mostly computation.
- **Thread pool**: a fixed set of threads that run submitted calls.
- **Event loop**: the asyncio scheduler that switches between coroutines at each `await`.
- **Semaphore**: a counter that limits how many tasks may run a section at once.
- **GIL**: the global interpreter lock that lets one thread run Python code at a time in the standard build.
