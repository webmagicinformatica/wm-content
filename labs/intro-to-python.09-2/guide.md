# Lab: Ship opsctl: wheel, container image and a CI pipeline

**Goal:** package `opsctl` three ways. You build a wheel with `uv build` and install it as a tool, build a small multi-stage container image that runs as a non-root user, and add a GitHub Actions workflow that runs Ruff, mypy and pytest on Python 3.13, 3.14 and 3.15. You watch a run fail on a broken test and pass again, then tag the release `v0.1.0` and record it in a changelog.

**Where and cost:** your `py-lab` repository in a GitHub Codespace, with uv and Python 3.15 from the first lab, and Docker, which the default Codespace image already includes. About 35 minutes. GitHub Actions minutes for private repositories come from a monthly free allowance on personal accounts, and this workflow uses a few minutes per push; check the current GitHub billing documentation. No cloud account is needed.

## Before you start

- You finished the testing lab: `uv run pytest`, `uv run ruff check` and `uv run mypy src` all pass, and pre-commit is installed.
- Open your Codespace and a terminal, and check that `pwd` prints `/workspaces/py-lab`.
- Check Docker works: `docker version` prints a **Client** and a **Server** section.

## Support more than one Python version

The CI matrix tests three Python versions, so the code must run on all of them. Two things tie it to 3.15 today: `requires-python = ">=3.15"`, and the `lazy from ... import` in `__init__.py`, which is 3.15-only syntax.

1. In `pyproject.toml`, change the project's Python requirement and description:

   ```toml
   description = "Small operations tools: inventory, logs, health checks and cloud storage."
   requires-python = ">=3.13"
   ```

   Leave `version = "0.1.0"` as it is.

2. Replace the contents of `src/opsctl/__init__.py` so the import happens inside `main` instead. It still loads `opsctl.inventory` only when the command runs, on any Python version:

   ```python
   from rich.console import Console

   console = Console()


   def main() -> None:
       from opsctl.inventory import (
           MONITORED,
           SAMPLE,
           load_inventory,
           summarise,
           top_by_memory,
           unmonitored,
       )

       records = load_inventory(SAMPLE)
       summary = summarise(records)

       console.print("[bold]Servers by region[/]")
       for region, count in summary["by_region"].most_common():
           names = ", ".join(summary["names_by_region"][region])
           console.print(f"  {region:<9} {count:>2}  {names}")

       console.print("[bold]Servers by state[/]")
       for state, count in summary["by_state"].most_common():
           console.print(f"  {state:<9} {count:>2}")

       console.print("[bold]Not monitored[/]")
       for name in sorted(unmonitored(records, MONITORED)):
           console.print(f"  [yellow]{name}[/]")

       console.print("[bold]Top 3 by memory[/]")
       for r in top_by_memory(records):
           console.print(f"  {r['name']:<9} {r['memory']:>3} GB")
   ```

3. Update the lockfile for the wider range of versions, and check everything still passes:

   ```bash
   uv lock
   uv run pytest -q
   uv run --python 3.13 pytest -q
   ```

   For the second run, uv downloads Python 3.13 if it needs to and rebuilds the project's `.venv` with it. Both runs print `24 passed`. Then run `uv sync`: because `.python-version` says 3.15, uv rebuilds `.venv` with Python 3.15 again.

## Build a wheel

4. Build the package:

   ```bash
   uv build
   ls dist
   ```

   uv prints `Successfully built dist/opsctl-0.1.0.tar.gz` and `Successfully built dist/opsctl-0.1.0-py3-none-any.whl`. The **wheel** (`.whl`) is a ready-to-install zip of your package and its metadata; the `.tar.gz` is the source distribution. `py3-none-any` means it is pure Python and installs on any platform.

5. Look inside, then install the wheel as a tool in its own fresh environment:

   ```bash
   unzip -l dist/opsctl-0.1.0-py3-none-any.whl
   uv tool install --force dist/opsctl-0.1.0-py3-none-any.whl
   cd ~ && opsctl --version && opsctl inventory --state stopped && cd /workspaces/py-lab
   ```

   The listing shows the `opsctl/` modules and an `opsctl-0.1.0.dist-info/` folder with `entry_points.txt`, which creates the `opsctl` command. `--force` replaces the editable install from the CLI lab. The command prints `opsctl 0.1.0` and the two stopped servers.

6. Keep `dist` out of Git:

   ```bash
   echo 'dist/' >> .gitignore
   ```

## Build a container image

7. Create `Dockerfile` in the repository root:

   ```dockerfile
   # Build stage: uv installs the locked dependencies, then the project
   FROM python:3.15-slim AS build
   COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /bin/uv
   ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=0
   WORKDIR /app
   COPY pyproject.toml uv.lock README.md ./
   RUN uv sync --locked --no-dev --no-install-project
   COPY src ./src
   RUN uv sync --locked --no-dev --no-editable

   # Final stage: only the virtual environment, run as a non-root user
   FROM python:3.15-slim
   RUN useradd --create-home app
   COPY --from=build --chown=app:app /app/.venv /app/.venv
   ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
   USER app
   WORKDIR /home/app
   ENTRYPOINT ["opsctl"]
   CMD ["--help"]
   ```

   - The **build stage** copies the `uv` binary from uv's official image, installs the locked dependencies first and the project second. Docker caches each step, so editing your code doesn't reinstall every dependency: only the last steps run again.
   - `--locked` fails if `uv.lock` doesn't match `pyproject.toml`, `--no-dev` leaves out pytest, Ruff and mypy, and `--no-editable` copies the package into the environment so the source folder isn't needed.
   - The **final stage** starts again from a clean Python image and copies only the finished `.venv`, so no build tools ship. `USER app` runs the tool as an ordinary user.

8. Create `.dockerignore`, so local clutter and secrets never enter the build:

   ```bash
   printf '.venv\n__pycache__\n*.pyc\ndist\nout\n.git\n.env\n' > .dockerignore
   ```

9. Build the image and run it:

   ```bash
   docker build -t opsctl:0.1.0 .
   docker run --rm opsctl:0.1.0
   docker run --rm opsctl:0.1.0 inventory --state stopped
   docker run --rm --entrypoint id opsctl:0.1.0
   ```

   The first build takes a minute or two. Then `docker run` prints the `opsctl` help text (the default `CMD` is `--help`), the second command prints the table of two stopped servers, and `id` prints `uid=1000(app)`: the container doesn't run as root.

10. Prove the layer cache works: add a comment line to `src/opsctl/urls.py`, run `docker build -t opsctl:0.1.0 .` again, and watch the dependency step report `CACHED`. Only the project install runs again. Remove the comment.

## Add a CI pipeline

11. Create the folder `.github/workflows` and the file `.github/workflows/ci.yml`:

    ```yaml
    name: CI

    on:
      push:
        branches: [main]
      pull_request:

    jobs:
      test:
        runs-on: ubuntu-latest
        strategy:
          fail-fast: false
          matrix:
            python-version: ["3.13", "3.14", "3.15"]
        steps:
          - uses: actions/checkout@v7
          - uses: astral-sh/setup-uv@v10.4.2
            with:
              python-version: ${{ matrix.python-version }}
              enable-cache: true
          - run: uv sync --locked
          - run: uv run ruff check
          - run: uv run ruff format --check
          - run: uv run mypy src
          - run: uv run pytest
    ```

    - The **matrix** runs the same job three times, once per Python version. `fail-fast: false` lets every version finish, so you see all failures at once.
    - `actions/checkout` fetches the code. `astral-sh/setup-uv` installs uv and the matrix's Python, and caches downloads between runs. The versions shown were current in December 2026; check each action's releases page for newer ones.
    - The steps are the same checks you run locally: `uv sync --locked` fails if the lockfile is out of date, then Ruff, mypy and pytest.

12. Commit and push:

    ```bash
    git add .gitignore .dockerignore Dockerfile .github pyproject.toml uv.lock src/opsctl/__init__.py
    git commit -m "Add a Dockerfile and CI, support Python 3.13 to 3.15"
    git push
    ```

13. On github.com, open your `py-lab` repository and select the **Actions** tab. Open the **CI** run for your commit. After a minute or two, all three jobs, **test (3.13)**, **test (3.14)** and **test (3.15)**, show a green tick.

## Break a test, then fix it

14. In `tests/test_inventory.py`, change `"total_memory"] == 56` to `"total_memory"] == 57`. The pre-commit hook only runs Ruff and mypy, so this commit goes through:

    ```bash
    git commit -am "Break a test on purpose"
    git push
    ```

    In the **Actions** tab, the new run turns red. Open a failed job and the **Run uv run pytest** step: it shows `assert 56 == 57` and `1 failed, 23 passed`.

15. Change it back to `56`, then commit and push. The next run is green on all three versions.

    ```bash
    git commit -am "Fix the test"
    git push
    ```

## Tag the release

16. Create `CHANGELOG.md` in the repository root:

    ```markdown
    # Changelog

    ## 0.1.0 (2026-12-24)

    - First release of opsctl: inventory, logs, health, repos, check-urls and upload commands.
    - Wheel built with uv; container image runs as a non-root user.
    - CI runs Ruff, mypy and pytest on Python 3.13, 3.14 and 3.15.
    ```

    Use today's date.

17. Commit it, tag the commit and push the tag:

    ```bash
    git add CHANGELOG.md
    git commit -m "Release 0.1.0"
    git tag v0.1.0
    git push
    git push origin v0.1.0
    ```

    On github.com, the tag appears under **Code > Tags**.

## Check your work

- The wheel installed with `uv tool install` and `opsctl --version` prints `opsctl 0.1.0`.
- The container prints the help text, and `id` inside it shows the non-root `app` user.
- The latest CI run is green on Python 3.13, 3.14 and 3.15, after the red run from the broken test.
- The repository has the `v0.1.0` tag and `CHANGELOG.md`.

## Clean up

- Remove the image and switch the tool back to your source folder, so the next lab's changes show up straight away:

  ```bash
  docker image rm opsctl:0.1.0
  uv tool install --force --editable .
  ```

- The CI workflow runs on every push and uses a few Actions minutes each time; leave it in place for the next lab. Commit your work and stop the Codespace when you take a break (**Code > Codespaces**, the **...** menu, **Stop codespace**).
