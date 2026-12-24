# Python in containers and CI: Dockerfiles with uv and GitHub Actions

Your tool works on your laptop. A colleague's run fails because they have a different Python version, and a bug slipped into the main branch because nobody ran the tests before merging. Two habits fix both: package the tool in a **container image**, so it runs the same everywhere, and let **continuous integration** (CI) check every change, like a quality inspector at the factory gate who checks every box the same way, every time.

## A Dockerfile for a Python app with uv

A **container image** bundles your code, its dependencies and a Python interpreter into one artefact that runs the same on any machine with a container runtime. A **Dockerfile** is the recipe for building it.

```dockerfile
FROM python:3.15-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=0
WORKDIR /app
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --no-dev --no-install-project
COPY src ./src
RUN uv sync --locked --no-dev --no-editable

FROM python:3.15-slim
RUN useradd --create-home app
COPY --from=build --chown=app:app /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
USER app
ENTRYPOINT ["svc"]
```

Line by line, the important ideas:

- **A slim base image**: `python:3.15-slim` is a small official image with Python already installed.
- **uv from its official image**: copying the single `uv` binary is the quickest way to get it. Pin a version (here the 0.14 series) so builds don't change under you.
- **Dependencies before code, for layer caching.** Each instruction creates a **layer**, and Docker reuses a layer if nothing it depends on changed. Copying only `pyproject.toml` and `uv.lock` first, then running `uv sync --no-install-project`, means the slow dependency install is **cached** until the lockfile changes. Editing your code only rebuilds the last, fast layers.
- `--locked` fails the build if `uv.lock` is out of date with `pyproject.toml`, so the image always matches the lockfile. `--no-dev` leaves out test and lint tools.
- **Multi-stage build**: the first stage (`AS build`) has uv and build tools; the final stage copies only the finished virtual environment. The image you ship is smaller and has less in it to attack.
- **A non-root user**: `useradd` and `USER app` mean a compromised process can't change the system inside the container.
- `PYTHONUNBUFFERED=1` sends output straight to the logs instead of holding it in a buffer.

Add a **`.dockerignore`** so local clutter never enters the build:

```text
.venv
__pycache__
dist
.git
```

Build and run it with `docker build -t svc .` and `docker run --rm svc --help`.

## GitHub Actions for Python

**GitHub Actions** runs **workflows** (YAML files in `.github/workflows/`) on events such as a push or a pull request. A Python CI workflow with uv:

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

- `actions/checkout` fetches your repository; `astral-sh/setup-uv` installs uv and the requested Python. Check each action's releases page for the current version; the setup-uv project publishes full version tags such as `v10.4.2`.
- The **matrix** runs the same job once per Python version, in parallel. Your project's `requires-python` must allow the oldest version in the matrix (here `>=3.13`).
- `enable-cache: true` saves uv's download cache between runs, so later runs install dependencies much faster.
- The steps are the **same commands** you run locally and in pre-commit, so a green CI run means what you think it means.

## Cloud access from CI without keys

When a workflow must deploy or upload, use **OIDC**: grant the job `permissions: id-token: write`, and each cloud exchanges GitHub's short-lived token for short-lived credentials (an IAM role on AWS, a federated credential on Azure, workload identity federation on Google Cloud). No long-lived key is stored in the repository's secrets.

## Serverless is another target

You don't always need a container. **AWS Lambda**, **Azure Functions** and **Cloud Run functions** all run Python functions directly; you provide the code and its dependencies, and the platform runs it on demand. Check each platform's documentation for the Python versions it currently supports.

## Try it

1. In a uv project with a `[project.scripts]` command and `requires-python = ">=3.13"`, add the Dockerfile and `.dockerignore` above, changing `svc` to your command name.
2. Run `docker build -t svc .`, then `docker run --rm svc --help`. Change one line of code, build again, and notice the dependency layer is cached.
3. Run `docker run --rm --entrypoint id svc` to confirm the process is not root.
4. Add the workflow file, push it to a repository on GitHub, and open the **Actions** tab to watch three jobs run.
5. Clean up: `docker rmi svc`; delete the test repository if you created one.

## Common mistakes

- `COPY . .` before installing dependencies, so every code change reinstalls everything.
- Copying `.venv` from your laptop into the image; it belongs in `.dockerignore`.
- Running the container as root.
- Using `uv sync` without `--locked`, so CI quietly installs different versions from your lockfile.
- Storing cloud keys in CI secrets when OIDC is available.

## Key terms

- **Container image**: a packaged filesystem with your app, its dependencies and a runtime.
- **Layer**: one cached step of an image build.
- **Multi-stage build**: a Dockerfile with several stages, shipping only the last.
- **CI (continuous integration)**: automatically building and testing every change.
- **Workflow**: a GitHub Actions YAML file that defines jobs and their triggers.
- **Matrix**: running one job several times with different settings, such as Python versions.
