# Calling HTTP APIs with httpx and requests

Almost every service you automate has a web API: your Git host, your ticketing system, your monitoring platform, your cloud. A script that can call those APIs can open an issue when a check fails, list the repositories in an organisation, or read a dashboard's numbers. This lesson shows how to make those calls from Python, and how to make them safely.

## HTTP in one minute

An API call is like ordering at a counter: you ask in a fixed format, and you get back an answer with a ticket number that says whether it worked.

A **request** has four parts:

- a **method**: `GET` to read, `POST` to create, `PUT` or `PATCH` to change, `DELETE` to remove;
- a **URL**, such as `https://api.github.com/repos/python/cpython`, often with **query parameters** after a `?`;
- **headers**, such as `Authorization` and `Accept`;
- an optional **body**, usually JSON, for `POST`, `PUT` and `PATCH`.

A **response** has a **status code**, headers and a body.

| Status class | Meaning | Examples |
|---|---|---|
| 2xx | Success | 200 OK, 201 Created, 204 No Content |
| 4xx | Your request is wrong | 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 429 Too Many Requests |
| 5xx | The server failed | 500 Internal Server Error, 502, 503, 504 |

## requests and httpx

Two libraries do most of this work in Python:

- **requests** has been the standard for many years. You will find it in countless scripts and tutorials.
- **httpx** has a very similar API, and adds **HTTP/2** support and an **async** client for concurrent code.

The examples here use httpx; with requests the calls look almost the same (`requests.get(...)`, `requests.Session()`). Add either with your package manager, for example `uv add httpx`.

## A single request

```python
import httpx

r = httpx.get("https://api.github.com/search/repositories",
              params={"q": "language:python", "per_page": 5}, timeout=10)
r.raise_for_status()
data = r.json()
```

- `params=` builds the query string and escapes it correctly.
- `r.status_code` is the number; `r.json()` parses the JSON body into dicts and lists.
- `r.raise_for_status()` raises `httpx.HTTPStatusError` for any 4xx or 5xx. Without it, a 404 is just another response and your script carries on with an error page.

To send JSON, pass `json=`. httpx turns the dict into a JSON body and sets the `Content-Type: application/json` header:

```python
r = client.post("/repos/my-org/octo-app/issues", json={"title": "Disk full on web-01"})
```

## Always set a timeout

A request without a timeout can wait for a very long time on a server that never answers, and your script hangs with it. httpx applies a default timeout of five seconds; requests applies **none** unless you pass `timeout=`. Set one explicitly in both, so the behaviour is clear to anyone reading the code.

## Reuse a Client

For more than one call, create a **Client** (a `Session` in requests):

- it reuses connections (**connection pooling**), which is much faster than opening a new connection per call;
- `base_url=` lets you write short paths such as `/repos/python/cpython`;
- default `headers=` and `timeout=` apply to every call.

Use it in a `with` block so connections are closed when you are done.

## Authentication

Most APIs want a token in a header, often `Authorization: Bearer <token>`. Read the token from an environment variable, never from the code:

```python
headers = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}
```

Never print or log the headers that carry it.

## Errors to handle

| Exception | When |
|---|---|
| `httpx.TimeoutException` | The server took longer than the timeout |
| `httpx.ConnectError` | No connection: DNS failure, refused connection |
| `httpx.HTTPStatusError` | `raise_for_status()` saw a 4xx or 5xx |
| `httpx.RequestError` | The parent of the network errors above |

Timeouts, connection errors and some 5xx responses can be temporary. Most **4xx errors are not**: a 400 means the request is malformed, a 401 means your token is wrong, a 403 means you aren't allowed, and a 404 means the thing isn't there. Sending the same request again will not fix them, so don't retry 400, 401, 403 or 404. The exception is **429 Too Many Requests**, which means "slow down and try later": the rate-limits lesson handles it.

## Worked example: the GitHub REST API

```python
import os
import httpx

headers = {
    "Accept": "application/vnd.github+json",
    "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
}

with httpx.Client(base_url="https://api.github.com", headers=headers, timeout=10) as client:
    try:
        r = client.get("/repos/python/cpython")
        r.raise_for_status()
        repo = r.json()
        print(repo["full_name"], repo["stargazers_count"])
    except httpx.HTTPStatusError as err:
        print("GitHub said:", err.response.status_code)
    except httpx.RequestError as err:
        print("Network problem:", err)
```

## Try it

1. In a project, run `uv add httpx`.
2. In the REPL, run `import httpx` and `r = httpx.get("https://api.github.com/repos/python/cpython", timeout=10)`. Look at `r.status_code`, `r.headers["content-type"]` and `r.json()["description"]`.
3. Request a repository that doesn't exist and call `r.raise_for_status()`; read the exception.
4. Save the worked example as a script. If you have a token, set `GITHUB_TOKEN` in your shell and run it.
5. Clean up: delete the script, and unset `GITHUB_TOKEN` if you set it.

## Common mistakes

- No timeout with requests, so a script hangs forever.
- Forgetting `raise_for_status()` and parsing an error page as if it were data.
- Creating a new connection for each of hundreds of calls instead of reusing a Client.
- Putting a token in the code, or printing the request headers while debugging.
- Retrying a 401 or 404, which can never succeed.

## Key terms

- **HTTP method**: the verb of a request, such as GET or POST.
- **Status code**: the three-digit result of a request; 2xx success, 4xx client error, 5xx server error.
- **Query parameters**: `key=value` pairs after `?` in a URL.
- **Bearer token**: a secret sent in the `Authorization` header to prove who you are.
- **Client**: a reusable httpx object that keeps connections, a base URL and default headers.
- **Timeout**: the longest a call may wait before giving up.
