# Fast builds: layer cache, instruction order and .dockerignore

You change one line of Python, rebuild the image, and wait while every package downloads and installs again. Then you do it again ten minutes later. The builder is not slow; the Dockerfile is asking it to redo work. Two habits fix most slow builds: ordering instructions so the cache can help, and keeping the build context small.

## How the layer cache decides

The builder keeps the result of every instruction it runs. On the next build, for each instruction it asks: **is this instruction the same, and are its inputs the same?**

- For `RUN`, the input is the command text and the layer it starts from.
- For `COPY` and `ADD`, the inputs also include a checksum of the files being copied.

If the answer is yes, the builder reuses the saved layer and prints **CACHED**. If the answer is no, it rebuilds that layer, and **every instruction after it** as well, because each later layer starts from a changed one. This second part is the rule to remember: one change invalidates everything below it.

## Order: what changes least goes first

A first Dockerfile often looks like this:

```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Any edit to any file changes `COPY . .`, so `pip install` runs again every time. Copy the dependency file on its own first:

```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Now a code change only touches the last `COPY`. The install layer stays **CACHED** and a rebuild takes seconds. Packages are reinstalled only when `requirements.txt` itself changes. The same pattern works for other languages: `package.json` and the lock file before `npm ci`, `go.mod` and `go.sum` before `go mod download`.

Think of packing a suitcase: what never changes goes at the bottom, so you only repack the top.

## The build context and .dockerignore

When you run `docker build .`, the folder `.` is the **build context**. The builder reads files from it for `COPY`. Anything in the folder can end up in the image through a broad `COPY . .`, and large folders slow down every build.

A `.dockerignore` file in the context root lists what to leave out, with the same kind of patterns as `.gitignore`:

```
.git
.venv
__pycache__/
*.pyc
node_modules
.env
*.log
Dockerfile
.dockerignore
```

This keeps out:

- **`.git`**: the whole repository history, often the largest folder.
- **Virtual environments and `node_modules`**: built for your laptop, not for the image, and rebuilt inside anyway.
- **Secrets** such as `.env` files and keys: a file copied into a layer stays in the image's history.
- **Logs and caches**: they change constantly and would break the cache of `COPY . .` for no reason.

The build output's first steps show how much context was transferred, so you can see the difference.

## apt-get in one RUN

For Debian or Ubuntu packages, update and install in the **same** `RUN`, and clean up in it too:

```dockerfile
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl \
 && rm -rf /var/lib/apt/lists/*
```

If `apt-get update` were its own `RUN`, its layer would stay cached for months. A later change to the install line would then use an old package list, and installs can fail or get old versions. `--no-install-recommends` skips optional packages, and removing `/var/lib/apt/lists` keeps the package index out of the image. Files deleted in a later `RUN` would still sit in the earlier layer, so the clean-up must happen in the same instruction.

## Forcing fresh layers

- `docker build --no-cache .` ignores the cache and runs every instruction.
- `docker build --pull .` checks the registry for a newer base image before building.

Use them when you want the latest security patches from the base image and package repositories, for example in a scheduled rebuild.

## Worked example

With the reordered Dockerfile and a `.dockerignore`:

```bash
docker build -t inventory-api:dev .        # first build: installs packages
echo "# comment" >> app/main.py
time docker build -t inventory-api:dev .   # second build
```

The second build output shows `CACHED` for `WORKDIR`, `COPY requirements.txt` and `RUN pip install`, and only the final `COPY . .` runs. The time drops from the length of a package install to a few seconds.

## Try it

1. Build an image with the naive order, change one line of code and time the rebuild.
2. Reorder the Dockerfile so the dependency file is copied and installed first.
3. Add a `.dockerignore` like the one above.
4. Make the same one-line change and time the rebuild again; look for `CACHED` lines.
5. Clean up: `docker rmi inventory-api:dev` and `docker builder prune` if you want to clear the build cache.

## Common mistakes

- `COPY . .` before installing dependencies, so every edit reinstalls everything.
- No `.dockerignore`, so `.git`, `.env` and local virtual environments go into the context.
- `apt-get update` in its own `RUN`, leading to stale package lists.
- Deleting files in a later `RUN` and expecting the image to shrink.

## Key terms

- **Layer cache**: saved results of earlier instructions that the builder can reuse.
- **Cache invalidation**: a changed instruction or input forces that layer and all later ones to rebuild.
- **Build context**: the files available to the build.
- **.dockerignore**: the list of paths left out of the build context.
