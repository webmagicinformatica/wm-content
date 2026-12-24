# Lab: Fetch many URLs at once with threads and asyncio

**Goal:** check the status of 20 URLs three ways (one by one, with a pool of threads, and with asyncio) and time each with `time.perf_counter`. One URL hangs on purpose and one returns 404: both are reported while the other results still print. Then add an `opsctl check-urls FILE` command that uses the asyncio version.

**Where and cost:** your `py-lab` repository in a GitHub Codespace, with uv and Python 3.15 from the first lab. About 25 minutes. The URLs point at a small test server you run inside the Codespace, so the timings are predictable and no public website gets hammered. It uses your free Codespaces allowance only.

## Before you start

- You finished the earlier labs, including the GitHub API lab, which added httpx to the project.
- Open your Codespace and a terminal, and check that `pwd` prints `/workspaces/py-lab`.

## Start a slow test server

1. Create `slow_server.py` in the repository root. It uses only the standard library: every request waits half a second, like a slow service, and any path starting with `/hang` waits ten seconds.

   ```python
   """A local test server: every page takes half a second, /hang takes ten."""
   import time
   from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


   class Handler(BaseHTTPRequestHandler):
       def do_GET(self) -> None:
           if self.path.startswith("/hang"):
               time.sleep(10)
           else:
               time.sleep(0.5)
           status = 404 if self.path.startswith("/missing") else 200
           try:
               self.send_response(status)
               self.end_headers()
               self.wfile.write(b"ok\n")
           except BrokenPipeError:  # the client gave up waiting
               pass

       def log_message(self, *args) -> None:  # keep the terminal quiet
           pass


   ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
   ```

2. Start it in its own terminal. Open a second terminal with **Terminal > New Terminal** (or the **+** in the terminal panel), and run:

   ```bash
   uv run slow_server.py
   ```

   It prints nothing and keeps running. If the Codespace offers to open port 8000 in a browser, close the pop-up. Leave this terminal open, and switch back to the first one for the rest of the lab.

3. In the first terminal, create the list of URLs. Copy the whole block:

   ```bash
   for i in $(seq 1 18); do echo "http://127.0.0.1:8000/service/$i"; done > urls.txt
   echo "http://127.0.0.1:8000/missing/19" >> urls.txt
   echo "http://127.0.0.1:8000/hang/20" >> urls.txt
   wc -l urls.txt
   ```

   `wc` prints `20 urls.txt`: eighteen normal services, one that returns 404 and one that hangs.

## Write the three checkers

4. In the editor, create `src/opsctl/urls.py`:

   ```python
   """Check many URLs: one by one, with threads, and with asyncio."""
   import asyncio
   from concurrent.futures import ThreadPoolExecutor

   import httpx

   TIMEOUT = httpx.Timeout(3.0)


   def check(client: httpx.Client, url: str) -> tuple[str, str]:
       try:
           return url, str(client.get(url).status_code)
       except httpx.TimeoutException:
           return url, "timed out"
       except httpx.TransportError as err:
           return url, f"error: {type(err).__name__}"


   def check_sequential(urls: list[str]) -> list[tuple[str, str]]:
       with httpx.Client(timeout=TIMEOUT) as client:
           return [check(client, url) for url in urls]


   def check_threads(urls: list[str], workers: int = 10) -> list[tuple[str, str]]:
       with httpx.Client(timeout=TIMEOUT) as client, ThreadPoolExecutor(max_workers=workers) as pool:
           return list(pool.map(lambda url: check(client, url), urls))


   async def _check_async(client: httpx.AsyncClient, limit: asyncio.Semaphore, url: str) -> tuple[str, str]:
       async with limit:
           try:
               response = await client.get(url)
               return url, str(response.status_code)
           except httpx.TimeoutException:
               return url, "timed out"
           except httpx.TransportError as err:
               return url, f"error: {type(err).__name__}"


   async def _check_all(urls: list[str], concurrency: int) -> list[tuple[str, str]]:
       limit = asyncio.Semaphore(concurrency)
       async with httpx.AsyncClient(timeout=TIMEOUT) as client:
           return await asyncio.gather(*(_check_async(client, limit, url) for url in urls))


   def check_async(urls: list[str], concurrency: int = 5) -> list[tuple[str, str]]:
       return asyncio.run(_check_all(urls, concurrency))
   ```

   The three versions do the same job:

   - **Sequential.** One client, one request after another. Twenty half-second waits add up.
   - **Threads.** `ThreadPoolExecutor` runs `check` in 10 threads, and `pool.map` returns the results in the original order. Threads suit I/O-bound work like this: while one thread waits for the network, the others run. An httpx `Client` is safe to share between threads.
   - **asyncio.** `httpx.AsyncClient` makes requests that `await` the network instead of blocking. `asyncio.gather` runs one coroutine per URL and returns the results in order, and the `Semaphore(5)` lets only five requests run at a time, which is polite to real servers and avoids running out of connections.

   In every version, a timeout or connection error becomes a result such as `timed out` instead of an exception, so one bad URL can't stop the rest. The 3-second `TIMEOUT` is what turns the ten-second `/hang` URL into a timeout.

## Time them

5. Create `bench.py` in the repository root:

   ```python
   """Time three ways of checking the same 20 URLs."""
   import time
   from pathlib import Path

   from opsctl.urls import check_async, check_sequential, check_threads

   urls = Path("urls.txt").read_text(encoding="utf-8").split()

   for label, func in [("sequential", check_sequential), ("threads (10)", check_threads), ("asyncio (5)", check_async)]:
       start = time.perf_counter()
       results = func(urls)
       elapsed = time.perf_counter() - start
       failed = [f"{url} {status}" for url, status in results if status != "200"]
       print(f"{label:<13} {elapsed:5.1f}s  {len(results)} checked, problems: {failed}")
   ```

6. Run it:

   ```bash
   uv run bench.py
   ```

   It takes about 20 seconds in total. You see three lines like these (your times will vary a little):

   ```text
   sequential     12.6s  20 checked, problems: ['http://127.0.0.1:8000/missing/19 404', 'http://127.0.0.1:8000/hang/20 timed out']
   threads (10)    3.5s  20 checked, problems: [...same two...]
   asyncio (5)     4.6s  20 checked, problems: [...same two...]
   ```

   The sequential run pays for every wait one after another: 19 half-second pages plus the 3-second timeout. The concurrent versions overlap the waits, so they finish in a fraction of the time. asyncio is a little slower here only because the semaphore allows 5 requests at once against the threads' 10; you can see that in the next step.

7. Try one change to see the trade-off: in `bench.py`, replace `check_threads` in the list with `lambda u: check_threads(u, workers=2)` and run again. With only two workers, the thread version slows down to around 7 seconds. Then replace `check_async` with `lambda u: check_async(u, concurrency=10)`: asyncio now matches the ten threads. More concurrency helps I/O-bound work, up to what the server and network can take. Undo both changes.

## Add the check-urls command

8. Add this command to the end of `src/opsctl/cli.py`:

   ```python
   @app.command("check-urls")
   def check_urls(
       file: Annotated[Path, typer.Argument(help="A text file with one URL per line.")],
       concurrency: Annotated[int, typer.Option(help="How many requests at once.")] = 5,
   ) -> None:
       """Check every URL in a file at once; exit status 1 if any is not 200."""
       from opsctl.urls import check_async

       urls = file.read_text(encoding="utf-8").split()
       results = check_async(urls, concurrency)
       for url, status in results:
           colour = "green" if status == "200" else "red"
           console.print(f"[{colour}]{status:>9}[/]  {url}")
       if any(status != "200" for _, status in results):
           raise typer.Exit(code=1)
   ```

9. Run it with the test server still running:

   ```bash
   uv run opsctl check-urls urls.txt
   echo "exit status: $?"
   ```

   Eighteen green `200` lines, a red `404` and a red `timed out`, then `exit status: 1` because not every URL was healthy. A scheduler or CI job can act on that status.

## Stop the server and commit

10. In the second terminal, press **Ctrl+C** to stop the test server. Python prints a `KeyboardInterrupt` traceback as it stops; that's expected. Close that terminal.

11. Save your work:

    ```bash
    git add slow_server.py urls.txt bench.py src/opsctl
    git commit -m "Check many URLs with threads and asyncio"
    git push
    ```

## Check your work

- `uv run bench.py` prints three timings, and both concurrent versions are several times faster than the sequential one.
- The 404 and the timed-out URL are reported in every run, and the other 18 results still print.
- `opsctl check-urls urls.txt` lists every URL with its status and exits with status 1.

## Clean up

Make sure the test server is stopped (step 10); it only ran inside your Codespace. Commit your work and stop the Codespace when you take a break (**Code > Codespaces**, the **...** menu, **Stop codespace**).
