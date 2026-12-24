# Lab: A GitHub API client with pagination, retries and models

**Goal:** write `opsctl.github`, a small client for the GitHub REST API. It uses one httpx `Client` with a base URL, a timeout and your Codespace's token, follows the `Link` header through every page of results, retries timeouts, 429 and 5xx responses with exponential backoff and jitter, fails at once on other 4xx errors, and validates every repository with a Pydantic model. A new `opsctl repos ORG` command prints the most-starred repositories and the requests you have left.

**Where and cost:** your `py-lab` repository in a GitHub Codespace, with uv and Python 3.15 from the first lab. About 35 minutes. It reads only public data through the GitHub API, which is free; it uses your free Codespaces allowance and no cloud account.

## Before you start

- You finished the earlier labs: the `opsctl` command has the `inventory`, `logs` and `health` subcommands.
- Open your Codespace and a terminal, and check that `pwd` prints `/workspaces/py-lab`.
- Check that the Codespace gave you a token:

  ```bash
  test -n "$GITHUB_TOKEN" && echo "token is set"
  ```

  It prints `token is set`. Codespaces creates this token for you automatically. Never print it, commit it or paste it anywhere. Without a token the code still works, but GitHub allows only 60 requests an hour instead of thousands.

## Add httpx and Pydantic

1. Add both libraries:

   ```bash
   uv add httpx pydantic
   ```

## Write the client

2. In the editor, create `src/opsctl/github.py` with this content:

   ```python
   """A small GitHub REST API client: pagination, retries and validated models."""
   import os
   import random
   import time
   from collections.abc import Iterator
   from datetime import datetime

   import httpx
   from pydantic import BaseModel, Field, ValidationError

   API = "https://api.github.com"
   RETRY_STATUS = {429, 500, 502, 503, 504}


   class Repo(BaseModel):
       name: str
       stars: int = Field(alias="stargazers_count")
       language: str | None
       archived: bool
       pushed_at: datetime | None


   def make_client(transport: httpx.BaseTransport | None = None) -> httpx.Client:
       headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
       token = os.environ.get("GITHUB_TOKEN")
       if token:
           headers["Authorization"] = f"Bearer {token}"
       return httpx.Client(base_url=API, headers=headers, timeout=10.0, transport=transport)


   def get_with_retries(client: httpx.Client, url: str, params: dict | None = None,
                        attempts: int = 5, base_delay: float = 1.0) -> httpx.Response:
       """GET with exponential backoff and jitter for timeouts, 429 and 5xx; other errors fail at once."""
       for attempt in range(1, attempts + 1):
           try:
               response = client.get(url, params=params)
           except httpx.TransportError as err:  # timeouts and connection errors
               problem = f"{type(err).__name__}"
           else:
               if response.status_code not in RETRY_STATUS:
                   response.raise_for_status()  # 4xx such as 404: no point retrying
                   return response
               problem = f"HTTP {response.status_code}"
           if attempt == attempts:
               raise RuntimeError(f"gave up on {url} after {attempts} attempts ({problem})")
           delay = base_delay * 2 ** (attempt - 1) + random.uniform(0, base_delay)
           print(f"{problem}, retrying in {delay:.1f}s (attempt {attempt} of {attempts})")
           time.sleep(delay)
       raise AssertionError("unreachable")


   def iter_repos(client: httpx.Client, org: str, per_page: int = 30) -> Iterator[tuple[dict, httpx.Response]]:
       """Yield every repository of an organisation, following the Link header page by page."""
       url: str | None = f"/orgs/{org}/repos"
       params: dict | None = {"type": "public", "per_page": per_page}
       while url:
           response = get_with_retries(client, url, params)
           for item in response.json():
               yield item, response
           url = response.links.get("next", {}).get("url")
           params = None  # the next URL already carries the query string


   def top_repos(org: str, n: int = 10, client: httpx.Client | None = None) -> tuple[list[Repo], int, str]:
       """The n most-starred repositories, how many records failed validation, and the rate limit left."""
       repos: list[Repo] = []
       invalid = 0
       remaining = "unknown"
       with client or make_client() as c:
           for item, response in iter_repos(c, org):
               remaining = response.headers.get("x-ratelimit-remaining", "unknown")
               try:
                   repos.append(Repo.model_validate(item))
               except ValidationError as err:
                   invalid += 1
                   print(f"skipping invalid record {item.get('name', '?')}: {err.error_count()} problem(s)")
                   print(err)
       repos.sort(key=lambda r: r.stars, reverse=True)
       return repos[:n], invalid, remaining
   ```

   How it works:

   - **One client.** `make_client` sets the base URL, the headers GitHub recommends, a 10-second timeout and the token as a bearer token, read from the environment. Reusing one client reuses connections, and the `transport` parameter lets tests plug in a fake server.
   - **Retries.** `get_with_retries` retries only failures that can fix themselves: timeouts and connection errors (`httpx.TransportError`), 429 Too Many Requests and 5xx server errors. The wait doubles each time (1, 2, 4, 8 seconds) plus a random **jitter**, so many clients don't retry in step. Any other error, such as 404, goes straight to `raise_for_status()`: retrying a missing organisation won't help.
   - **Pagination.** GitHub returns results in pages and puts the address of the next page in the `Link` header. httpx parses it into `response.links`, so `iter_repos` keeps requesting `links["next"]["url"]` until there is none. Because it is a generator, repositories flow out as each page arrives.
   - **Validation.** `Repo` declares the fields you need and their types. `Field(alias="stargazers_count")` maps GitHub's field name to `stars`, and `pushed_at` becomes a real `datetime`. A record that doesn't fit raises `ValidationError`, which says exactly which field was wrong, and the record is skipped.
   - **Rate limit.** Every response carries `x-ratelimit-remaining`, the number of requests left in the current hour.

## Watch retries and validation work

3. You can't make GitHub fail on demand, so test the retry logic against a fake server. Create `retry_demo.py` in the repository root:

   ```python
   """Watch the retry logic work against a fake GitHub that fails twice."""
   import httpx

   from opsctl.github import get_with_retries

   replies = iter([httpx.Response(503), httpx.Response(429), httpx.Response(200, json={"ok": True})])
   fake = httpx.MockTransport(lambda request: next(replies))

   with httpx.Client(base_url="https://api.github.com", transport=fake) as client:
       response = get_with_retries(client, "/zen", base_delay=0.5)
       print("final status:", response.status_code)

   not_found = httpx.MockTransport(lambda request: httpx.Response(404))
   with httpx.Client(base_url="https://api.github.com", transport=not_found) as client:
       try:
           get_with_retries(client, "/orgs/no-such-org/repos")
       except httpx.HTTPStatusError as err:
           print("no retry for", err.response.status_code)
   ```

   Run it:

   ```bash
   uv run retry_demo.py
   ```

   You see `HTTP 503, retrying in ...`, then `HTTP 429, retrying in ...` with a longer wait, then `final status: 200`. The second part prints `no retry for 404` straight away. `httpx.MockTransport` answers requests with your own function, with no network involved; you use the same idea for tests later in the course.

4. See what Pydantic reports for a bad record:

   ```bash
   uv run python -c "from opsctl.github import Repo; Repo.model_validate({'name': 'x', 'stargazers_count': 'lots', 'language': None, 'archived': False, 'pushed_at': None})"
   ```

   The traceback ends with `1 validation error for Repo`, the field `stargazers_count`, and `Input should be a valid integer, unable to parse string as an integer`. The bad data is caught where it enters your program, not three functions later.

5. Delete the demo:

   ```bash
   rm retry_demo.py
   ```

## Add the repos command

6. Add this command to the end of `src/opsctl/cli.py`:

   ```python
   @app.command()
   def repos(
       org: Annotated[str, typer.Argument(help="GitHub organisation, such as python.")],
       top: Annotated[int, typer.Option(help="How many repositories to show.")] = 10,
   ) -> None:
       """Show an organisation's most-starred public repositories."""
       import httpx

       from opsctl.github import top_repos

       try:
           best, invalid, remaining = top_repos(org, top)
       except httpx.HTTPStatusError as err:
           typer.echo(f"GitHub said {err.response.status_code} for {err.request.url}", err=True)
           raise typer.Exit(code=1)
       table = Table("Repository", "Stars", "Language", "Archived", "Last push")
       for r in best:
           pushed = r.pushed_at.date().isoformat() if r.pushed_at else "-"
           table.add_row(r.name, str(r.stars), r.language or "-", "yes" if r.archived else "no", pushed)
       console.print(table)
       if invalid:
           console.print(f"[yellow]{invalid} record(s) failed validation and were skipped[/]")
       console.print(f"GitHub API requests left this hour: {remaining}")
   ```

   The imports sit inside the function so the other commands don't load httpx and Pydantic. A 404 or other client error is reported in one line with exit status 1.

7. Run it against the Python Software Foundation's organisation, which has dozens of public repositories. At 30 a page, the client follows several pages:

   ```bash
   uv run opsctl repos python
   ```

   After a few seconds you see a table of the ten most-starred repositories, with `cpython` at the top, their stars, language, whether they are archived and the date of the last push. The last line shows the requests left this hour, such as `GitHub API requests left this hour: 4996`. The exact numbers change over time.

8. Try a smaller list and an organisation that doesn't exist:

   ```bash
   uv run opsctl repos python --top 3
   uv run opsctl repos no-such-org-for-py-lab-12345
   echo "exit status: $?"
   ```

   The first shows three rows. The second prints `GitHub said 404 for https://api.github.com/orgs/no-such-org-for-py-lab-12345/repos?...` once, with no retries, and `exit status: 1`.

## Commit and push

9. Save your work:

   ```bash
   git add pyproject.toml uv.lock src/opsctl
   git commit -m "Add the GitHub API client and the repos command"
   git push
   ```

## Check your work

- `opsctl repos python` prints the top ten repositories gathered from every page, and the remaining rate limit.
- An invalid record is reported by Pydantic with the field that failed, rather than crashing later.
- The retry demo retried the 503 and 429 responses and did not retry the 404.

## Clean up

You deleted `retry_demo.py` in step 5. Nothing else was created outside your repository, and the Codespace token expires on its own. Commit your work and stop the Codespace when you take a break (**Code > Codespaces**, the **...** menu, **Stop codespace**).
