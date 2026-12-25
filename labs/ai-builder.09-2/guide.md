# Lab: Package the Copilot with Docker and Docker Compose

**Goal.** Package the API and the chat page from the previous lab as one small, secure container image, and run it together with Ollama using Docker Compose. You write a multi-stage `Dockerfile` for the uv project (dependencies from the lock file first, a non-root user, no secrets), a `.dockerignore`, and a `compose.yaml` that passes the API key and model settings at run time from `.env`. Then you prove with `docker history` that no secret is in any layer, and tag the image with the Git commit.

**Where and cost.** Your `ai-builder-lab` Codespace. Docker is already installed in Codespaces. No paid service. Time: about 35 minutes; the first build downloads the Python base image and your dependencies, later builds take seconds.

**Before you start.** Continue in your `ai-builder-lab` Codespace from the previous lab:

```bash
docker start ollama
cd /workspaces/ai-builder-lab
uv sync
```

Check that the API tests still pass with `uv run pytest -q`, and that `index.db` exists (`ls -l index.db`): the image ships the help-centre index so the API can answer.

## 1. Write the .dockerignore

The build context is everything Docker sends to the builder. Keep secrets, local environments, Git history and runtime logs out of it completely, so they can't end up in an image by accident.

1. Create `.dockerignore` in the repository root:

```text
# Never send these to the Docker builder: secrets, local environments, history, runtime logs
.env
.env.*
!.env.example
.venv/
.git/
.github/
__pycache__/
*.pyc
.pytest_cache/
cache/
traces/
evals/results/
usage.jsonl
feedback.jsonl
pending_actions.jsonl
# local databases, except the help-centre index the API needs
*.db
!index.db
# source data and anything not needed to serve the API
data/
scripts/
tests/
notebooks/
*.md
```

The `!` lines are exceptions: `.env.example` (no real values) may go in, and `index.db` is the one database the API needs. Everything else ending in `.db`, such as the invoices database, stays out.

## 2. Write the Dockerfile

1. Create `Dockerfile` in the repository root:

```dockerfile
# syntax=docker/dockerfile:1
# TrailMart Copilot image: one image runs the API (default) or the Streamlit page (compose overrides the command).

# ---- build stage: install the locked dependencies into /app/.venv ----
FROM python:3.12-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app
# 1) only the dependency files: this slow layer is cached until uv.lock changes
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project
# 2) then the code and the data the app reads at run time
COPY copilot ./copilot
COPY api ./api
COPY ui ./ui
COPY prompts ./prompts
COPY index.db ./index.db

# ---- final stage: no uv, no build cache, a non-root user ----
FROM python:3.12-slim
# the app user owns /app, so it can write usage.jsonl, feedback.jsonl and cache/ there
RUN useradd --create-home --uid 1000 app && install -d -o app -g app /app
WORKDIR /app
COPY --from=build --chown=app:app /app /app
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1
USER app
EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

How it is built, layer by layer:

- **Build stage.** It copies the `uv` binary from the official uv image (a pinned minor version, `0.11`, so builds are repeatable), then **only** `pyproject.toml` and `uv.lock`, and runs `uv sync --frozen --no-dev --no-install-project`. `--frozen` installs exactly what the lock file says and fails if it is out of date; `--no-dev` leaves out pytest. Because the code isn't copied yet, this slow layer stays cached until the lock file changes. The `--mount=type=cache` line keeps uv's download cache between builds without storing it in the image.
- **Code last.** `copilot/`, `api/`, `ui/`, `prompts/` and `index.db` are copied after the install, so a code change rebuilds only these small layers.
- **Final stage.** A fresh `python:3.12-slim` with a user called `app` that owns `/app`. Only the finished `/app` folder (code plus `.venv`) is copied in. The uv tool and its cache stay in the build stage. `USER app` means the server never runs as root.
- **No secrets.** There is no `ENV` or `ARG` with a key and no `COPY .env`. Keys arrive when the container starts.

2. Build the image:

```bash
docker build -t copilot:dev .
```

The first build takes a minute or two and ends with `naming to docker.io/library/copilot:dev`. If it fails at `uv sync --frozen` with a message that the lock file needs updating, run `uv lock`, then build again.

3. Change one line of code (for example add a comment at the top of `api/main.py`) and build again:

```bash
docker build -t copilot:dev .
```

This time the steps up to and including `uv sync` say `CACHED`, and the build finishes in a few seconds. Undo your change.

4. Check the size and the layers:

```bash
docker images copilot
docker history copilot:dev
```

`docker images` shows the size on disk (several hundred megabytes, mostly Python and your dependencies such as Streamlit). `docker history` lists each layer with the step that created it: the `COPY` lines and the `RUN useradd` line are yours; the rest come from the base image.

5. Confirm the container runs as `app` and holds no `.env`:

```bash
docker run --rm copilot:dev sh -c 'id; ls -a /app'
```

The first line shows `uid=1000(app)`. The listing shows `.venv`, `api`, `copilot`, `index.db`, `prompts`, `pyproject.toml`, `ui` and `uv.lock`, and no `.env`.

## 3. Write compose.yaml

One file runs three services: Ollama, the API and the chat page. The API reaches Ollama by its service name `ollama`, not `localhost`, because each container has its own network address. Settings and keys come from `.env` when the containers start.

1. Create `compose.yaml`:

```yaml
# docker compose up --build   starts Ollama, the API (port 8000) and the chat page (port 8501).
# Settings and keys come from .env at run time; nothing secret is in the image.
services:
  ollama:
    image: ollama/ollama
    volumes:
      - ollama:/root/.ollama          # the models you already pulled
    healthcheck:
      test: ["CMD", "ollama", "list"]
      interval: 10s
      timeout: 5s
      retries: 10

  api:
    build: .
    image: copilot:${IMAGE_TAG:-dev}
    env_file: .env
    environment:
      LLM_BASE_URL: http://ollama:11434/v1   # the service name, not localhost
    ports:
      - "8000:8000"
    depends_on:
      ollama:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/healthz')"]
      interval: 10s
      timeout: 5s
      retries: 10

  ui:
    image: copilot:${IMAGE_TAG:-dev}
    pull_policy: never                       # built by the api service above
    command: ["streamlit", "run", "ui/app.py", "--server.port", "8501", "--server.address", "0.0.0.0", "--server.headless", "true"]
    env_file: .env
    environment:
      API_URL: http://api:8000
    ports:
      - "8501:8501"
    depends_on:
      api:
        condition: service_healthy

volumes:
  ollama:
    external: true   # created by your earlier `docker run -v ollama:/root/.ollama ...`
```

Notes:

- `env_file: .env` passes your `APP_API_KEY`, model names and other settings at run time. `environment:` values win over `.env`, so `LLM_BASE_URL` points at the `ollama` service whatever your `.env` says.
- The `ollama` volume is **external**: it is the same `ollama` volume your standalone Ollama container uses, so the models you pulled are reused, not downloaded again.
- The `ui` service reuses the image the `api` service builds and only changes the command.
- The health checks make Compose start the API after Ollama answers, and the page after the API answers.

2. Check the file:

```bash
docker compose config --quiet && echo "compose.yaml is valid"
```

It prints `compose.yaml is valid`. If it complains about a missing `.env`, create it as in the previous lab.

## 4. Start everything with one command

1. Stop the standalone Ollama container to free memory (the Compose stack runs its own, sharing the same models):

```bash
docker stop ollama
```

2. Start the stack:

```bash
docker compose up --build
```

You see log lines from `ollama-1`, `api-1` and `ui-1`. Wait until the API logs `Application startup complete` and the UI logs its URL. Leave this terminal running.

3. In the **Ports** tab, open port **8501** in the browser and ask `How long does standard delivery take?`. The answer streams in with a **Sources** line, exactly as before, but now every part runs in a container.

4. In a second terminal, check the services and the API from outside:

```bash
cd /workspaces/ai-builder-lab
docker compose ps
curl -s localhost:8000/healthz
```

`docker compose ps` shows `ollama`, `api` and `ui` with the status `Up` and `(healthy)`. The curl prints `{"status":"ok"}`.

## 5. Prove no secret is in any layer

1. Search the image's history for anything that looks like a key or the `.env` file:

```bash
docker history --no-trunc copilot:dev --format '{{.CreatedBy}}' | grep -i -E 'api_key|secret|token|\.env' || echo "no secrets in the layer history"
```

It prints `no secrets in the layer history`. (The base image sets a `GPG_KEY` variable: that is the public fingerprint Python's maintainers sign releases with, not a secret, and this search doesn't match it.)

2. Check the variables baked into the image:

```bash
docker image inspect copilot:dev --format '{{json .Config.Env}}'
```

You see `PATH`, `LANG`, `PYTHON_VERSION`, `PYTHONUNBUFFERED` and the base image's values, and no `APP_API_KEY` or `LLM_API_KEY`.

3. Now look at the running container: the key is there, because Compose passed it at run time, and only there:

```bash
docker compose exec api printenv APP_API_KEY
```

It prints your key. Anyone who pulls the image gets no key; only the place that runs the container provides one.

## 6. Tag with the commit, scan, commit and push

1. Commit the new files first, so the tag points at the code inside the image:

```bash
git add Dockerfile .dockerignore compose.yaml
git commit -m "Package the API and chat page with Docker and Docker Compose"
git push
```

2. Tag the image with the short commit id:

```bash
export IMAGE_TAG=$(git rev-parse --short HEAD)
docker tag copilot:dev copilot:$IMAGE_TAG
docker images copilot
```

You now see `copilot:dev` and `copilot:<commit>` with the same image id. With `IMAGE_TAG` exported, `docker compose up --build` builds and runs `copilot:<commit>` directly, because `compose.yaml` uses `copilot:${IMAGE_TAG:-dev}`.

3. Optional: scan the image for known vulnerabilities with Trivy, run as a container so nothing is installed:

```bash
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy image --severity HIGH,CRITICAL copilot:dev
```

It lists any known high or critical issues in the base image and packages. Most are fixed by rebuilding on a newer base image or upgrading the package with `uv lock --upgrade-package <name>`.

## Check your work

- `docker compose up --build` starts `ollama`, `api` and `ui`, and the chat page on port 8501 answers a question with sources.
- `docker history` and `docker image inspect` show no key and no `.env`; the key appears only inside the running container.
- `copilot:<commit>` exists, and `Dockerfile`, `.dockerignore` and `compose.yaml` are pushed to GitHub.

## Clean up

Stop the stack with **Ctrl+C** in its terminal, then remove its containers and start your standalone Ollama again for the next lab:

```bash
docker compose down
docker start ollama
```

`docker compose down` removes the stack's containers and network but keeps the external `ollama` volume and your images. Keep `copilot:dev` and `copilot:<commit>`: the cloud lab pushes this image. Stop the Codespace when you take a break; it keeps your files and the downloaded models.
