# Packaging with Docker: images, layers, secrets and Compose

"It works on my machine" is a bad answer when the machine is a laptop with the right Python, the right models and a `.env` file nobody else has. A container image packages your service with everything it needs, so the same thing runs in your Codespace, in CI and in the cloud.

## Images and layers

A **Dockerfile** is a list of build steps. Each instruction that changes files (`COPY`, `RUN`) creates a **layer**, and the image is the stack of layers. Docker caches layers: if an instruction and its inputs haven't changed, the cached layer is reused and the build is fast.

That gives you the most important rule for ordering a Dockerfile: **put what changes least first.**

1. A slim Python base image.
2. The dependency files only (`pyproject.toml` and `uv.lock`).
3. Install the dependencies from the lock file. This slow step is now cached until the lock file changes.
4. Copy your code, which changes on every commit.

If you copy the code before installing dependencies, every one-line code change reinstalls every package.

## Multi-stage builds and a non-root user

A **multi-stage build** uses one stage with build tools to install dependencies into a virtual environment, then copies only that environment and your code into a clean final stage. Compilers, caches and the uv tool itself stay out of the image you ship, so it is smaller and has less to attack.

Run the final stage as a **non-root user**. If someone breaks into the process, they get an ordinary user's rights in the container, not root's.

## Never bake secrets into images

Every layer is kept in the image, and anyone who can pull the image can read every layer with `docker history` or by unpacking it. A secret copied in one step and deleted in the next is still there in the earlier layer.

- Don't `COPY .env` or write keys with `ENV` or `ARG` in the Dockerfile.
- Pass secrets **at run time**: as environment variables from the platform, or as mounted secret files.
- If a build step truly needs a secret (for example a private package index), use BuildKit secret mounts (`RUN --mount=type=secret,...`), which are not stored in a layer.

## .dockerignore

The **build context** is everything Docker sends to the builder. A `.dockerignore` file keeps out what the image must never contain or doesn't need: `.env`, `.venv`, `.git`, data files, local databases, caches and logs. It also makes builds faster.

```text
.env
.venv
.git
__pycache__/
*.db
usage.jsonl
data/
```

## Worked example: a Dockerfile for a uv project

```dockerfile
FROM python:3.12-slim AS build
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY copilot ./copilot
COPY api ./api

FROM python:3.12-slim
RUN useradd --create-home app
WORKDIR /app
COPY --from=build /app /app
ENV PATH="/app/.venv/bin:$PATH"
USER app
EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build it twice. The second build after a code change reuses the dependency layer (you'll see `CACHED` in the output), and only the code layers are rebuilt. In production, pin the uv image to a specific version rather than `latest`.

## Docker Compose

An AI service rarely runs alone. **Docker Compose** describes several containers in one `compose.yaml` and starts them with `docker compose up`: your API, a database such as Postgres (or a vector database), and Ollama serving a local model. Services reach each other by name (`http://ollama:11434`), and settings come from an `env_file` at run time.

```yaml
services:
  api:
    build: .
    ports: ["8000:8000"]
    env_file: .env
    environment:
      LLM_BASE_URL: http://ollama:11434/v1
    depends_on: [db, ollama]
  db:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    secrets: [db_password]
  ollama:
    image: ollama/ollama
    volumes: ["ollama:/root/.ollama"]
secrets:
  db_password:
    file: ./db_password.txt
volumes:
  ollama: {}
```

## Tags and scanning

Tag every image with a version or the Git commit (`copilot-api:3f2a91c`), not only `latest`, so you know exactly what runs and can roll back. Scan images for known vulnerabilities with a scanner such as Docker Scout or Trivy, or the scanning in your container registry, and rebuild regularly to pick up base image fixes.

## Try it

1. In a project with a `pyproject.toml` and `uv.lock`, save the Dockerfile and `.dockerignore` above.
2. Run `docker build -t copilot-api:dev .`, change one line of code, and build again; note which steps say `CACHED`.
3. Run `docker history copilot-api:dev` and check that no step mentions a key or `.env`.
4. Clean up: `docker rmi copilot-api:dev`.

## Common mistakes

- Copying the whole project before installing dependencies, which defeats the cache.
- A secret in an `ENV` line, a build argument or a copied `.env` file.
- No `.dockerignore`, so `.git` and `.venv` go into the build context.
- Running as root, and shipping only `latest`.

## Key terms

- **Image / layer**: a packaged file system built from stacked, cached layers.
- **Multi-stage build**: a Dockerfile with a build stage and a smaller final stage.
- **Build context**: the files sent to the builder, filtered by `.dockerignore`.
- **Docker Compose**: a tool that runs several containers from one YAML file.
