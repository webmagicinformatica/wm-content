# Containerise the app: a Dockerfile you can explain in an interview

"Walk me through your Dockerfile" is one of the most common DevOps interview requests. The interviewer is not checking whether you can copy one from a blog. They want to hear why each line is there: why this base image, why this order, why this user. A short Dockerfile you can defend line by line is worth more than a clever one you can't explain.

## The Dockerfile

Here is the Dockerfile for the portfolio app. It sits at the root of the `devops-portfolio-app` repository next to `app.py` and `requirements.txt`.

```dockerfile
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

RUN useradd --create-home --uid 10001 appuser
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=2)"

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "4", "app:app"]
```

And `requirements.txt` pins exact versions, so every build installs the same packages:

```text
flask==3.1.3
gunicorn==27.0.1
```

## Line by line

**A slim base image with a pinned version.** `python:3.12-slim` is the official Python image without compilers and extra tools, so it is much smaller than the full image. The tag pins the Python version. `latest` would change underneath you: a rebuild next month could bring a new Python and break the app with no change in your code. For even stricter builds, teams pin a patch version or the image digest (`python:3.12-slim@sha256:...`).

**The two environment variables.** `PYTHONDONTWRITEBYTECODE=1` stops Python writing `.pyc` files into the image. `PYTHONUNBUFFERED=1` sends output straight to the logs, so `docker logs` shows it at once.

**Requirements first, code second.** Docker builds an image in layers, one per instruction, and reuses a cached layer when its inputs haven't changed. Dependencies change rarely; code changes all the time. Copying `requirements.txt` and running `pip install` before copying `app.py` means a code change rebuilds only the last layers, and the slow install comes from the cache. `--no-cache-dir` keeps pip's download cache out of the image.

**A non-root user.** By default a container runs as root. If someone exploits the app, they get root inside the container, which makes escaping it or damaging mounted files easier. `useradd` creates `appuser` and `USER appuser` makes every later instruction and the running app use it.

**EXPOSE 8000.** This documents the port the app listens on. It does not publish the port; `docker run -p` or a Compose file does that.

**A production server.** `flask run` starts the Flask development server, which is meant for local development only. Gunicorn is a production WSGI server (the standard interface between Python web apps and servers): it manages worker processes and handles many requests safely. `app:app` means "the `app` object in `app.py`". One worker with four threads is plenty for this small app, and a single process will matter later when you add in-memory metrics.

**A health check.** `HEALTHCHECK` makes Docker call `/healthz` every 30 seconds and mark the container `healthy` or `unhealthy`. The slim image has no `curl`, so the check uses Python's standard library. Kubernetes ignores `HEALTHCHECK` and uses its own liveness and readiness probes, which you would point at the same `/healthz` path.

## Keep the image small: `.dockerignore`

`COPY` sends files from the build context, the folder you build from. A `.dockerignore` file lists what must never be sent, which keeps the image small and secrets out:

```text
.git
.github
.venv
__pycache__
*.pyc
.pytest_cache
.env
docs
```

## Build and run it

```bash
docker build -t devops-portfolio-app .
docker run --rm -d -p 8000:8000 --name portfolio devops-portfolio-app
curl http://localhost:8000/healthz
docker ps
```

`curl` prints `{"status":"ok"}`. After about 10 seconds, `docker ps` shows the container as `(healthy)`.

## Follow-up questions to expect

- **How big is the image, and how would you shrink it?** Check with `docker images`. Use a slim base, fewer layers of junk, `--no-cache-dir`, and a good `.dockerignore`.
- **What is a multi-stage build?** One stage installs build tools and compiles; a final, smaller stage copies only the results. This app needs no compiler, so one stage is enough, and saying why is a good answer.
- **CMD or ENTRYPOINT?** `ENTRYPOINT` sets the fixed program; `CMD` sets default arguments or a default command that `docker run` can override. Here `CMD` alone is fine.
- **Why the exec form `["gunicorn", ...]`?** It runs gunicorn as the main process, so it receives stop signals directly and shuts down cleanly.

## Try it

1. In a Codespace on your repository, save the Dockerfile and `.dockerignore` above.
2. Build and run the image with the commands above, and call `/healthz`.
3. Change the message in `app.py`, rebuild, and watch the `pip install` step report `CACHED`.
4. Clean up: `docker stop portfolio`, then stop the codespace.

## Common mistakes

- **Using `latest` or an unpinned base image**, so builds change without any code change.
- **Copying all the code before installing requirements**, which throws away the layer cache on every edit.
- **Running as root** because it is the default.
- **Shipping the Flask development server** with `flask run` or `app.run()` in production.
- **No `.dockerignore`**, so `.git`, virtual environments or a `.env` file end up in the image.

## Key terms

- **Base image:** the image your Dockerfile starts `FROM`.
- **Layer:** the saved result of one Dockerfile instruction, reused from cache when nothing changed.
- **Build context:** the files sent to Docker when you build.
- **Gunicorn:** a production WSGI server for Python web apps.
- **HEALTHCHECK:** a Dockerfile instruction that runs a command to test whether the container is healthy.
- **Multi-stage build:** a Dockerfile with several `FROM` stages, where only the last one becomes the image.
