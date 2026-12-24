# Lab: Test opsctl with fixtures and mocks, then add Ruff and mypy

**Goal:** give `opsctl` a real test suite and quality gates. You write pytest tests for the inventory parser with `parametrize`, for the log analyser with the `tmp_path` and `monkeypatch` fixtures, for the GitHub client with `httpx.MockTransport` (pagination, a retried 429 and a 404 that must not retry), and for the CLI with Typer's `CliRunner`. Then you add Ruff and mypy, fix what they find, and wire them into a pre-commit hook that blocks a bad commit.

**Where and cost:** your `py-lab` repository in a GitHub Codespace, with uv and Python 3.15 from the first lab. About 40 minutes. It uses your free Codespaces allowance only, and no test touches the network.

## Before you start

- You finished the earlier labs: `src/opsctl/` holds `inventory.py`, `logs.py`, `health.py`, `github.py`, `urls.py`, `s3.py`, `storage.py` and `cli.py`, and `tests/test_storage.py` passes.
- Open your Codespace and a terminal, and check that `pwd` prints `/workspaces/py-lab`.

## Test the inventory parser with parametrize

1. Create `tests/test_inventory.py`:

   ```python
   import pytest

   from opsctl.inventory import load_inventory, parse_line, summarise, top_by_memory, unmonitored


   @pytest.mark.parametrize(
       ("line", "expected"),
       [
           (
               "web-01 eu-west running 4 16",
               {"name": "web-01", "region": "eu-west", "state": "running", "cpu": 4, "memory": 16},
           ),
           (
               "  db-01 us-east stopped 16 64  ",
               {"name": "db-01", "region": "us-east", "state": "stopped", "cpu": 16, "memory": 64},
           ),
           ("", None),
           ("# a comment", None),
           ("web-03 eu-west running four 16", None),
           ("too few fields", None),
       ],
   )
   def test_parse_line(line, expected):
       assert parse_line(line) == expected


   def test_summary_and_helpers():
       records = load_inventory("a r1 running 2 8\nb r1 stopped 4 32\nc r2 running 8 16\n")
       summary = summarise(records)
       assert summary["by_state"] == {"running": 2, "stopped": 1}
       assert summary["total_memory"] == 56
       assert unmonitored(records, {"a"}) == {"b", "c"}
       assert [r["name"] for r in top_by_memory(records, 2)] == ["b", "c"]
   ```

   `parametrize` runs `test_parse_line` once per pair, and each case is reported as its own test. Adding a new edge case is one more line in the list.

## Test the log analyser with tmp_path and monkeypatch

2. Create `tests/test_logs.py`:

   ```python
   import pytest

   from opsctl import logs


   @pytest.fixture
   def project(tmp_path, monkeypatch):
       """A throwaway project folder with a config and one log file, as the current directory."""
       (tmp_path / "logs").mkdir()
       (tmp_path / "logs" / "app.log").write_text(
           "2026-12-20T02:00:01 INFO api ok\n2026-12-20T02:00:02 ERROR api failed\nnot a log line\n",
           encoding="utf-8",
       )
       (tmp_path / "config.yaml").write_text("log_dir: logs\nlevels: [ERROR]\n", encoding="utf-8")
       monkeypatch.chdir(tmp_path)
       monkeypatch.delenv("OUTPUT_DIR", raising=False)
       return tmp_path


   def test_analyse_counts_levels_and_unparsed(project):
       levels, services, unparsed = logs.analyse(project / "logs")
       assert levels == {"INFO": 1, "ERROR": 1}
       assert services == {"api": 2}
       assert unparsed == 1


   def test_output_dir_comes_from_the_environment(project, monkeypatch):
       monkeypatch.setenv("OUTPUT_DIR", "elsewhere")
       assert logs.load_config(project / "config.yaml")["output_dir"] == "elsewhere"


   def test_missing_key_exits_with_a_message(project):
       (project / "config.yaml").write_text("levels: [ERROR]\n", encoding="utf-8")
       with pytest.raises(SystemExit, match="missing 'log_dir'"):
           logs.load_config(project / "config.yaml")


   def test_main_writes_both_reports(project):
       logs.main()
       assert (project / "out" / "report.json").exists()
       assert (
           (project / "out" / "report.csv").read_text(encoding="utf-8").startswith("kind,name,count")
       )
   ```

   - `tmp_path` gives each test a fresh, empty folder that pytest cleans up, so tests never touch your real `logs` or `out` folders.
   - `monkeypatch.chdir` and `monkeypatch.setenv` change the working directory and environment for one test only, and undo the change afterwards.
   - The `project` fixture builds the setup once, and any test that names it as a parameter gets it.

## Test the GitHub client with a fake transport

3. Create `tests/test_github.py`:

   ```python
   import httpx
   import pytest

   from opsctl import github


   @pytest.fixture(autouse=True)
   def no_sleep(monkeypatch):
       """Retries would wait for real; make every sleep instant."""
       monkeypatch.setattr(github.time, "sleep", lambda seconds: None)


   def repo(name, stars):
       return {
           "name": name,
           "stargazers_count": stars,
           "language": "Python",
           "archived": False,
           "pushed_at": None,
       }


   def test_follows_every_page():
       def handler(request):
           if request.url.params.get("page") == "2":
               return httpx.Response(200, json=[repo("c", 30)])
           next_link = '<https://api.github.com/orgs/acme/repos?page=2>; rel="next"'
           return httpx.Response(200, json=[repo("a", 10), repo("b", 20)], headers={"link": next_link})

       client = github.make_client(httpx.MockTransport(handler))
       best, invalid, _ = github.top_repos("acme", 2, client=client)
       assert [r.name for r in best] == ["c", "b"]
       assert invalid == 0


   def test_retries_a_429_then_succeeds():
       replies = iter([httpx.Response(429), httpx.Response(200, json=[])])
       calls = []

       def handler(request):
           calls.append(request)
           return next(replies)

       client = github.make_client(httpx.MockTransport(handler))
       assert github.get_with_retries(client, "/zen").status_code == 200
       assert len(calls) == 2


   def test_does_not_retry_a_404():
       calls = []

       def handler(request):
           calls.append(request)
           return httpx.Response(404)

       client = github.make_client(httpx.MockTransport(handler))
       with pytest.raises(httpx.HTTPStatusError):
           github.get_with_retries(client, "/orgs/missing/repos")
       assert len(calls) == 1


   def test_invalid_records_are_counted_not_crashed():
       def handler(request):
           return httpx.Response(200, json=[repo("a", 1), {"name": "bad", "stargazers_count": "lots"}])

       best, invalid, _ = github.top_repos(
           "acme", client=github.make_client(httpx.MockTransport(handler))
       )
       assert [r.name for r in best] == ["a"]
       assert invalid == 1
   ```

   Each test hands `make_client` a `MockTransport` whose function plays the part of GitHub: two pages joined by a `Link` header, a 429 followed by a 200, a 404, and a record Pydantic must reject. The `calls` lists prove how many requests were made. The `autouse` fixture replaces `time.sleep`, so retries don't slow the suite down.

## Test the CLI with CliRunner

4. Create `tests/test_cli.py`:

   ```python
   import json

   from typer.testing import CliRunner

   from opsctl.cli import app

   runner = CliRunner()


   def test_help_lists_the_commands():
       result = runner.invoke(app, ["--help"])
       assert result.exit_code == 0
       for command in ("inventory", "logs", "health"):
           assert command in result.output


   def test_inventory_json_is_valid():
       result = runner.invoke(app, ["inventory", "--output", "json", "--state", "stopped"])
       assert result.exit_code == 0
       data = json.loads(result.output)
       assert {s["name"] for s in data["servers"]} == {"batch-01", "old-01"}


   def test_bad_option_is_a_usage_error():
       result = runner.invoke(app, ["inventory", "--output", "yaml"])
       assert result.exit_code == 2


   def test_failing_health_check_exits_2(monkeypatch):
       monkeypatch.setenv("DISK_MAX_PERCENT", "0")
       result = runner.invoke(app, ["health"])
       assert result.exit_code == 2
   ```

   `CliRunner.invoke` runs the Typer app in the same process and captures its output and exit code, so you can check exactly what a user would see.

5. Run the whole suite:

   ```bash
   uv run pytest -q
   ```

   You see `24 passed` (19 new tests plus the 5 storage tests), in about a second. To prove nothing uses the network, the GitHub tests only ever talk to the fake transport, and the S3 tests to moto's in-memory mock.

## Add Ruff and mypy

6. Add the tools as development dependencies:

   ```bash
   uv add --dev ruff mypy pre-commit
   ```

7. Configure them. Add these sections to the end of `pyproject.toml`:

   ```toml
   [tool.ruff]
   line-length = 100

   [tool.ruff.lint]
   select = ["E", "F", "I", "B", "UP"]

   [tool.mypy]
   python_version = "3.15"
   ignore_missing_imports = true
   ```

   `E` and `F` are the classic pycodestyle and Pyflakes checks, `I` sorts imports, `B` (flake8-bugbear) finds likely bugs, and `UP` (pyupgrade) suggests modern syntax. `ignore_missing_imports` stops mypy complaining about libraries that ship without type information.

8. Format the code and apply the safe fixes:

   ```bash
   uv run ruff format
   uv run ruff check --fix
   ```

   `ruff format` rewraps long lines and normalises quotes and spacing across all the files. `ruff check --fix` sorts imports and fixes what it safely can, then lists what is left. With the code from these labs you will probably see about seven findings, of two kinds:

   - **B904** in `health.py` and in the `repos` command of `cli.py`: raising a new exception inside `except` without `from`.
   - **E501**, line too long, for a few long docstrings and one f-string in `github.py`, `s3.py` and `storage.py`.

9. Fix them by hand:

   - In `health.py`, change `except ValueError:` to `except ValueError as err:` and add ` from err` to the end of the `raise CheckFailed(...)` line, so the original error stays attached.
   - In `cli.py`, add ` from None` to the end of `raise typer.Exit(code=1)`: the GitHub error has already been reported, so it shouldn't be chained.
   - Shorten each long docstring so it fits in 100 characters, and split the long f-string in `github.py` into two adjacent f-strings on separate lines; Python joins them.

   Run `uv run ruff check` until it prints `All checks passed`.

10. Run mypy on the package:

    ```bash
    uv run mypy src
    ```

    You will probably see one error in `logs.py`: `"object" has no attribute "items"`. mypy worked out that `report` is a dictionary whose values have different types, so it only knows each value is an `object`. Fix it by building the reported counts in their own variable, which has a precise type. In `main` in `logs.py`, add this line just before `report = {`:

    ```python
    reported = {lvl: levels.get(lvl, 0) for lvl in config["levels"]}
    ```

    Then use it twice: change the `"reported": ...` entry to `"reported": reported,`, and change `for lvl, count in report["reported"].items():` to `for lvl, count in reported.items():`. Run `uv run mypy src` again: `Success: no issues found`. Run `uv run pytest -q` to check nothing broke.

## Block bad commits with pre-commit

11. Create `.pre-commit-config.yaml` in the repository root:

    ```yaml
    repos:
      - repo: local
        hooks:
          - id: ruff-check
            name: ruff check
            entry: uv run ruff check
            language: system
            types: [python]
          - id: ruff-format
            name: ruff format
            entry: uv run ruff format --check
            language: system
            types: [python]
          - id: mypy
            name: mypy
            entry: uv run mypy src
            language: system
            types: [python]
            pass_filenames: false
    ```

    `repo: local` with `language: system` runs the tools already in your uv environment, so the hook always uses the versions in `uv.lock`.

12. Install the Git hook, then commit everything so far:

    ```bash
    uv run pre-commit install
    git add -A
    git commit -m "Add tests, Ruff, mypy and pre-commit"
    ```

    Before the commit is made you see `ruff check ... Passed`, `ruff format ... Passed` and `mypy ... Passed`.

13. Now try to commit a lint error:

    ```bash
    printf '\nimport os\n' >> src/opsctl/urls.py
    git add src/opsctl/urls.py
    git commit -m "This should be blocked"
    ```

    `ruff check` fails with `F401 os imported but unused` (and `E402`, because the import isn't at the top), `ruff format` fails too, and no commit is made. Undo the change:

    ```bash
    git restore --staged src/opsctl/urls.py
    git checkout src/opsctl/urls.py
    git status --short
    ```

    `git status` prints nothing: the working tree is clean again.

14. Push:

    ```bash
    git push
    ```

## Check your work

- `uv run pytest` passes all 24 tests with no network access.
- `uv run ruff check` prints `All checks passed` and `uv run mypy src` reports no issues.
- A commit with an unused import is blocked by the pre-commit hook.

## Clean up

You reverted the deliberate lint error in step 13. Commit your work and stop the Codespace when you take a break (**Code > Codespaces**, the **...** menu, **Stop codespace**).
