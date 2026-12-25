# Your first Dockerfile: FROM, WORKDIR, COPY, RUN and CMD

You have a small Python web API that runs fine on your laptop. A colleague tries it and hits a different Python version, a missing package and a port that won't open. Writing down every setup step in a README helps a little. Writing them in a **Dockerfile** solves it: the steps become an image that runs the same way for everyone.

## What a Dockerfile is

A Dockerfile is a plain text recipe. Each line is an **instruction** that the builder runs in order, starting from a base image. `docker build` reads the recipe, cooks it once, and stores the result as an image that anyone can run.

```bash
docker build -t inventory-api:0.1 .
```

- `-t` names and tags the image (`name:tag`). You can give several: `-t inventory-api:0.1 -t inventory-api:latest`.
- The final `.` is the **build context**: the folder whose files the builder may use. `COPY` can only reach files inside it.

## The five instructions you need first

| Instruction | What it does | When it runs |
|---|---|---|
| `FROM` | Picks the base image to start from | Build time |
| `WORKDIR` | Sets (and creates) the working folder for later instructions and for the container | Build time, and the default folder at run time |
| `COPY` | Copies files from the build context into the image | Build time |
| `RUN` | Runs a command and saves the result in the image | Build time |
| `CMD` | Sets the default command the container runs | Run time |

The key difference is **RUN versus CMD**. `RUN pip install ...` happens once, while building, and its result is saved in the image. `CMD` is only recorded; it runs every time a container starts.

## A complete example

A FastAPI app in `app/main.py`:

```python
from fastapi import FastAPI

app = FastAPI()

ITEMS = [{"id": 1, "name": "Coffee mug"}, {"id": 2, "name": "Notebook"}]


@app.get("/items")
def list_items():
    return ITEMS
```

Its dependencies in `requirements.txt`:

```
fastapi==0.168.4
uvicorn==0.58.0
```

And the Dockerfile next to them:

```dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir -r requirements.txt

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Line by line:

- `FROM python:3.13-slim` starts from a small Debian-based image with Python 3.13 installed.
- `WORKDIR /app` makes `/app` the current folder.
- `COPY . .` copies the build context into `/app`.
- `RUN pip install --no-cache-dir ...` installs the packages. `--no-cache-dir` stops pip from keeping its download cache in the image, which would only add size.
- `CMD [...]` starts the uvicorn web server when a container starts.

Build and run it:

```bash
docker build -t inventory-api:0.1 .
docker run -d --name api -p 8000:8000 inventory-api:0.1
curl localhost:8000/items
```

## Exec form and shell form

`CMD` can be written two ways:

- **Exec form**, a JSON array: `CMD ["uvicorn", "app.main:app", ...]`. Docker starts uvicorn directly, so it is the container's PID 1 and receives the SIGTERM that `docker stop` sends.
- **Shell form**, a plain string: `CMD uvicorn app.main:app ...`. Docker wraps it in `/bin/sh -c`, so the shell is PID 1 and may not pass signals on. Stops can then take the full ten-second timeout.

Use exec form for `CMD` unless you need shell features such as variable expansion.

## Why 0.0.0.0 and not 127.0.0.1

Inside a container, `127.0.0.1` means "this container only". Traffic from a published port arrives on the container's network interface, not on its loopback. A server bound to `127.0.0.1` never sees it, so `curl` from the host gets a reset or empty reply even though the container is running. Binding to **`0.0.0.0`** means "all interfaces" and makes the published port work. Many frameworks default to `127.0.0.1` for safety on laptops, so set the host explicitly in a container.

## Reading the build output and the layers

`docker build` prints each step as it runs, for example `[3/4] COPY . .`. A step that was reused from an earlier build is marked **CACHED**. At the end you see the image ID and the name it was given.

Each instruction adds a **layer** or a piece of metadata. `docker history` lists them, newest first:

```bash
docker history inventory-api:0.1
```

The `RUN pip install` line shows tens of megabytes, `COPY` shows the size of your files, and `WORKDIR` and `CMD` are tiny or `0B` because they change little or only metadata. Below them are the base image's own layers.

## Try it

1. Create `app/main.py`, `requirements.txt` and the `Dockerfile` above in an empty folder.
2. Run `docker build -t inventory-api:0.1 .` and watch the steps.
3. Run `docker run -d --name api -p 8000:8000 inventory-api:0.1`, then `curl localhost:8000/items`.
4. Run `docker history inventory-api:0.1` and match each line to an instruction.
5. Clean up: `docker rm -f api` and `docker rmi inventory-api:0.1`.

## Common mistakes

- Binding the server to `127.0.0.1` inside the container, so the published port never answers.
- Using `RUN` where `CMD` was meant, so the server runs during the build and the build never finishes.
- Shell-form `CMD`, so every `docker stop` waits ten seconds.
- Forgetting the `.` at the end of `docker build`.

## Key terms

- **Dockerfile**: a text file of build instructions.
- **Build context**: the folder sent to the builder; `COPY` can only read from it.
- **Layer**: the saved result of an instruction that changes files.
- **Exec form**: an instruction written as a JSON array, run without a shell.
