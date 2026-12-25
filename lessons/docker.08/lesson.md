# CMD vs ENTRYPOINT, ARG vs ENV, EXPOSE and HEALTHCHECK

You run an image with an extra word at the end, `docker run my-tool --help`, and instead of help text you get "executable file not found". Another image ignores the port you thought it published. A third shows as running while it returns errors to every request. Each of these comes from a handful of Dockerfile instructions that look alike but do different jobs.

## ENTRYPOINT and CMD

Both say what runs when a container starts, but they play different roles:

- **ENTRYPOINT** is the executable: the program that always runs.
- **CMD** is the default arguments: what is passed to it when you don't say otherwise.

Arguments after the image name in `docker run` **replace CMD**. To replace ENTRYPOINT you need the `--entrypoint` option. Like a kettle and its default water level: the kettle stays, and you can change how much water each time.

| Dockerfile | `docker run img` runs | `docker run img --version` runs |
|---|---|---|
| `CMD ["python", "app.py"]` | `python app.py` | `--version` (fails: not a program) |
| `ENTRYPOINT ["python"]` + `CMD ["app.py"]` | `python app.py` | `python --version` |
| `ENTRYPOINT ["python", "app.py"]` | `python app.py` | `python app.py --version` |

Use **CMD alone** for most application images, so people can easily run something else, such as a shell. Use **ENTRYPOINT plus CMD** when the image is a tool and arguments should go to it. Write both in exec form.

### The wrapper-script pattern

Many images need to prepare something before the main program starts: wait for a dependency, render a config file, run a migration. They use a small entrypoint script that ends with `exec "$@"`:

```bash
#!/bin/sh
set -e
echo "Preparing configuration..."
exec "$@"
```

```dockerfile
COPY docker-entrypoint.sh /usr/local/bin/
ENTRYPOINT ["docker-entrypoint.sh"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

`"$@"` is the CMD (or whatever you passed to `docker run`). `exec` replaces the shell with that program, so it becomes PID 1 and receives signals. `docker run img sh` still works: the script prepares, then execs `sh`.

## ARG and ENV

| | ARG | ENV |
|---|---|---|
| Exists | Only while building | In the image, and in every container |
| Set with | `--build-arg NAME=value` | `ENV NAME=value`, overridable with `docker run -e` |
| Typical use | A version to download, a base tag | Settings the app reads at run time |

```dockerfile
ARG PYTHON_VERSION=3.13
FROM python:${PYTHON_VERSION}-slim
ENV PORT=8000
```

Neither is for **secrets**. ARG values used in a `RUN` show up in `docker history`, and ENV values show in `docker inspect` for anyone who can pull the image. Secrets need build secret mounts or runtime secrets, covered with secrets handling.

## EXPOSE documents, it doesn't publish

`EXPOSE 8000` records that the app listens on port 8000. It is documentation for people and tools. It does **not** make the port reachable: you still need `-p 8000:8000` when you run it. The one thing it changes is `docker run -P`, which publishes every exposed port on a random host port.

## HEALTHCHECK

A container can be "running" while the app inside is stuck. A health check runs a command inside the container at intervals and records the result:

```dockerfile
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=2)"
```

- `--interval`: how often to check (default 30 s).
- `--timeout`: how long one check may take.
- `--start-period`: a grace period at start-up when failures don't count.
- `--retries`: how many failures in a row make it unhealthy.

The status goes **starting**, then **healthy**, or **unhealthy** after the retries fail. `docker ps` shows it next to the uptime, for example `Up 2 minutes (healthy)`. The check uses what is in the image: slim Python images have no `curl`, so the example uses Python itself. A good check tests a cheap endpoint that proves the app can serve.

Docker itself records health but doesn't restart an unhealthy container. Compose can wait for `healthy` before starting dependants, and orchestrators act on it.

## USER and LABEL

- `USER 10001` (or a named user you create) makes the container run as a non-root user. Put it after the steps that need root, such as installing packages.
- `LABEL` adds metadata. The standard keys start with `org.opencontainers.image.`, for example `org.opencontainers.image.source` (where the code lives) and `org.opencontainers.image.version`.

## Worked example

```dockerfile
FROM python:3.13-slim
LABEL org.opencontainers.image.title="inventory-api"
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PORT=8000
EXPOSE 8000
USER 10001
HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=2)"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Run it with `-p 8000:8000`. As long as the app answers on `/health`, `docker ps` shows `(health: starting)` and then `(healthy)`.

## Try it

1. Add `HEALTHCHECK` and `EXPOSE` to an API image and build it.
2. Run it with `-p 8000:8000` and watch `docker ps` move from starting to healthy.
3. Run `docker run --rm <image> python --version`: the argument replaces CMD.
4. Run `docker inspect --format '{{json .Config.Env}}' <image>` and see the ENV values in plain text.
5. Clean up: `docker rm -f` the container and `docker rmi` the image.

## Common mistakes

- Passing secrets with `ARG` or `ENV`.
- Expecting `EXPOSE` to publish a port.
- An entrypoint script without `exec "$@"`, so the real program never gets signals.
- A health check that calls `curl` in an image without curl, so it is always unhealthy.

## Key terms

- **ENTRYPOINT**: the executable a container always runs.
- **CMD**: default arguments, replaced by `docker run` arguments.
- **ARG / ENV**: a build-time variable and a run-time environment variable.
- **HEALTHCHECK**: a command Docker runs to judge whether the app is healthy.
