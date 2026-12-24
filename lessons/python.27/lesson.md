# Testing code that talks to APIs and clouds: fixtures, mocks and fakes

Your script retries an API call when it gets a 429, and uploads a report to cloud storage. How do you test that? Calling the real API is slow, needs a token, and never returns a 429 when you want one. Uploading to a real bucket needs an account and costs money. Pilots practise engine failures in a flight simulator long before they meet one in the air; your tests can do the same with **fixtures**, **mocks** and **fakes**.

## What good tests need

Unit tests should be:

- **fast**: hundreds of them run in seconds;
- **repeatable**: the same result every time, on any machine, with no network;
- **free**: no cloud bills and no real accounts.

Real APIs and clouds fail all three. So most tests replace them with stand-ins, and a few separate **integration tests** check the real thing.

## Fixtures for setup

A pytest **fixture** is a function that prepares something a test needs. A test asks for it by naming it as a parameter. Fixtures you share across files go in `conftest.py`, which pytest loads automatically.

Two built-in fixtures cover most script needs:

- **`tmp_path`**: a fresh temporary folder (a `pathlib.Path`) for each test, removed for you later.
- **`monkeypatch`**: sets environment variables or replaces attributes for one test, and undoes the change afterwards: `monkeypatch.setenv("DISK_THRESHOLD", "75")`, `monkeypatch.delenv("TOKEN", raising=False)`, `monkeypatch.setattr("time.sleep", lambda s: None)`.

```python
# conftest.py
import pytest

@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda seconds: None)   # retries run instantly
```

## Mocks with unittest.mock

A **mock** is an object that accepts any call and records it. The standard library's `unittest.mock` provides:

| Tool | What it does |
|---|---|
| `Mock()` | An object whose every attribute and method is another mock |
| `m.method.return_value = x` | Makes the call return `x` |
| `m.method.side_effect = TimeoutError()` | Makes the call raise, to test error paths |
| `side_effect = [a, b]` | Returns `a`, then `b` on successive calls |
| `m.method.assert_called_once_with(...)` | Checks how it was called |
| `patch("module.name")` | Temporarily replaces a name inside a module |

```python
from unittest.mock import Mock

def test_upload_calls_put_object() -> None:
    s3 = Mock()
    upload_report(s3, "my-bucket", b"{}")
    s3.put_object.assert_called_once_with(Bucket="my-bucket", Key="reports/daily.json", Body=b"{}")
```

Patch a name **where it is used**, not where it is defined: if `checker.py` does `import time`, patch `"checker.time.sleep"` or `"time.sleep"`, but if it does `from time import sleep`, patch `"checker.sleep"`.

## Faking HTTP

With httpx, **`httpx.MockTransport`** takes a function that receives each request and returns a canned response. No network is involved, and you can return any status code you like, which is exactly what you need to test retries:

```python
def make_client(*responses: httpx.Response) -> tuple[httpx.Client, list]:
    queue, calls = list(responses), []
    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return queue.pop(0)
    return httpx.Client(transport=httpx.MockTransport(handler), base_url="https://api.example.com"), calls

def test_retries_after_429() -> None:
    client, calls = make_client(httpx.Response(429), httpx.Response(200, json={"ok": True}))
    assert fetch_status(client, "/health") == {"ok": True}
    assert len(calls) == 2

def test_404_is_not_retried() -> None:
    client, calls = make_client(httpx.Response(404))
    with pytest.raises(httpx.HTTPStatusError):
        fetch_status(client, "/health")
    assert len(calls) == 1
```

The **respx** library offers the same idea with route matching, and the **responses** library does it for requests.

## Faking clouds

- **AWS**: moto's `mock_aws` (as a decorator or a `with` block) makes boto3 talk to an in-memory fake. Create a bucket, run your code, and read the object back, all without an account.
- **Azure and Google Cloud**: the simplest approach is to **pass the client in** and give the test a `Mock` or a small fake class. Azure Storage also has a local emulator, Azurite.

```python
@mock_aws
def test_upload_with_moto() -> None:
    s3 = boto3.client("s3", region_name="us-east-1")
    s3.create_bucket(Bucket="my-bucket")
    upload_report(s3, "my-bucket", b"{}")
    assert s3.get_object(Bucket="my-bucket", Key="reports/daily.json")["Body"].read() == b"{}"
```

## Design for testing: pass clients in

A function that creates its own client deep inside (`boto3.client("s3")` in the middle of the logic) is hard to test. A function that **receives** its client as a parameter (**dependency injection**) can get a real client in production and a fake in tests, with no patching at all. Build clients once at the top of the program, and hand them down.

## The test pyramid

- **Many unit tests** with fakes and mocks: fast, run on every change.
- **A few integration tests** against real services, for what mocks can't prove: permissions, networking, real API behaviour. Mark them (`@pytest.mark.integration`, registered in your pytest configuration) and run them separately: `pytest -m "not integration"` for everyday runs, `pytest -m integration` when you have credentials.

## Try it

1. In a project with httpx, boto3, moto and pytest installed, save a small `fetch_status` function with a retry loop like the one above as `checker.py`.
2. Add the `conftest.py` that removes the sleep, and the two HTTP tests.
3. Run `uv run pytest -q`. Then break the retry loop on purpose (retry 404 too) and watch a test fail.
4. Add the moto test for an upload function.
5. Clean up: nothing to clean up; every fake lived in memory.

## Common mistakes

- Tests that call the real network, then fail randomly or need secrets in CI.
- Patching a name where it is defined instead of where it is used, so the real function still runs.
- Mocks so detailed that the test only repeats the code line by line.
- Real `time.sleep` calls in retry tests, making the suite slow.
- No integration tests at all, so a permissions mistake is only found in production.

## Key terms

- **Fixture**: a pytest function that prepares something a test needs.
- **`conftest.py`**: a file of shared fixtures that pytest loads automatically.
- **Mock**: a stand-in object that records calls and returns what you configure.
- **`side_effect`**: a mock setting that raises an error or returns a sequence of values.
- **Fake**: a working, simplified version of a dependency, such as moto or a MockTransport.
- **Dependency injection**: passing dependencies such as clients in, instead of creating them inside.
- **Integration test**: a test that uses real services.
