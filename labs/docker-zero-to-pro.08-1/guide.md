# Lab: Shrink an image from over a gigabyte to under 150 MB

**Goal:** build the same small API five ways (full Python image, slim multi-stage, multi-stage with a pip cache mount, Alpine and distroless), measure size and build time each time, run the Dockerfile checks, and record the results in a README table. The final image must be under 150 MB and still serve the API.

**Where and cost:** your `docker-lab` Codespace (Docker Engine 29, Docker Compose v5). About 40 minutes, within the free monthly Codespaces allowance. The full Python image is a large download, so the first build takes a little longer.

## Before you start

- Open your `docker-lab` Codespace (**Code > Codespaces** on the repository page).
- Check that port 8000 is free: `docker ps` should list no containers from earlier labs.
- A note on sizes: with Docker Engine 29's containerd image store, `docker images` shows **DISK USAGE** (the space the image takes here, including unpacked layers) and **CONTENT SIZE** (the compressed size you push and pull). This lab compares DISK USAGE throughout. Your numbers will differ a little from the ones below as base images are updated.

## 1. The app

1. Create the folder and a small product API:

   ```bash
   mkdir -p /workspaces/docker-lab/08-small-images/app
   cd /workspaces/docker-lab/08-small-images
   cat > app/main.py <<'EOF'
   import socket

   from fastapi import FastAPI

   app = FastAPI(title="Shop API")

   PRODUCTS = [
       {"id": 1, "name": "Coffee mug", "price": 8.5},
       {"id": 2, "name": "Notebook", "price": 4.0},
   ]


   @app.get("/health")
   def health():
       return {"status": "ok", "host": socket.gethostname()}


   @app.get("/products")
   def list_products():
       return PRODUCTS
   EOF
   touch app/__init__.py
   printf 'fastapi==0.168.4\nuvicorn==0.58.0\n' > requirements.txt
   printf '__pycache__/\n*.pyc\n.venv/\n*.md\nDockerfile*\n' > .dockerignore
   ```

## 2. The starting point: the full Python image

2. Write a naive Dockerfile on the full `python:3.13` image:

   ```bash
   cat > Dockerfile.full <<'EOF'
   FROM python:3.13
   WORKDIR /app
   COPY . .
   RUN pip install -r requirements.txt
   CMD uvicorn app.main:app --host 0.0.0.0 --port 8000
   EOF
   time docker build --no-cache -f Dockerfile.full -t shop-api:full .
   docker images shop-api
   ```

   Note the `real` time that `time` prints. The build output also ends with `1 warning found`: keep it in mind for the Dockerfile checks later. `docker images` shows `shop-api:full` at about **1.66GB** DISK USAGE: Debian with compilers, headers and tools, plus pip's download cache.

## 3. Slim and multi-stage

3. Build the dependencies into a virtual environment in a builder stage, and copy only that into a slim runtime:

   ```bash
   cat > Dockerfile.multi <<'EOF'
   # syntax=docker/dockerfile:1
   FROM python:3.13-slim AS builder
   RUN python -m venv /venv
   COPY requirements.txt .
   RUN /venv/bin/pip install --no-cache-dir -r requirements.txt

   FROM python:3.13-slim
   WORKDIR /app
   COPY --from=builder /venv /venv
   COPY app/ app/
   ENV PATH="/venv/bin:$PATH"
   USER 1000
   EXPOSE 8000
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
   EOF
   time docker build --no-cache -f Dockerfile.multi -t shop-api:multi .
   docker images shop-api
   docker history shop-api:multi
   ```

   `shop-api:multi` is about **218MB**, a fraction of the full image. In `docker history`, the `COPY /venv /venv` layer holds all the installed packages; the builder's pip and build steps are not in the final image at all.

## 4. A pip cache mount

4. Same build, but pip keeps its download cache on the builder between builds, never in a layer:

   ```bash
   cat > Dockerfile.cache <<'EOF'
   # syntax=docker/dockerfile:1
   FROM python:3.13-slim AS builder
   RUN python -m venv /venv
   COPY requirements.txt .
   RUN --mount=type=cache,target=/root/.cache/pip \
       /venv/bin/pip install -r requirements.txt

   FROM python:3.13-slim
   WORKDIR /app
   COPY --from=builder /venv /venv
   COPY app/ app/
   ENV PATH="/venv/bin:$PATH"
   USER 1000
   EXPOSE 8000
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
   EOF
   docker build -f Dockerfile.cache -t shop-api:cache .
   ```

   This first build fills the cache.
5. Add a dependency, then rebuild both versions and compare what pip does:

   ```bash
   echo 'httpx==0.29.0' >> requirements.txt
   time docker build --progress=plain -f Dockerfile.multi -t shop-api:multi . 2>&1 | grep -E 'Downloading (fastapi|uvicorn|httpx)-|Using cached (fastapi|uvicorn|httpx)-'
   time docker build --progress=plain -f Dockerfile.cache -t shop-api:cache . 2>&1 | grep -E 'Downloading (fastapi|uvicorn|httpx)-|Using cached (fastapi|uvicorn|httpx)-'
   ```

   Both rebuild the dependency layer, because `requirements.txt` changed. Without the cache mount, every package is `Downloading` again. With it, `fastapi` and `uvicorn` say `Using cached`, and only `httpx` is downloaded (each package can appear twice, once for its metadata and once for the wheel). With a small list like this the time saved is a few seconds; with large dependency lists it grows to minutes. Note both `real` times.

## 5. An Alpine runtime

6. Use Alpine in **both** stages. The virtual environment must be built against the same Python and the same C library (musl) it runs on:

   ```bash
   sed 's/python:3.13-slim/python:3.13-alpine/g' Dockerfile.cache > Dockerfile.alpine
   time docker build -f Dockerfile.alpine -t shop-api:alpine .
   docker images shop-api
   ```

   `shop-api:alpine` is about **115MB**: under the 150 MB target. Every package here has a prebuilt musl wheel; if one didn't, pip would compile it from source, and this build would need compilers and take much longer.
7. Prove that it works, and that you can still get a shell for debugging:

   ```bash
   docker run -d --name small -p 8000:8000 shop-api:alpine
   sleep 3
   curl -s localhost:8000/products; echo
   docker exec small sh -c 'id; python --version'
   docker rm -f small
   ```

   The product list comes back. `id` shows `uid=1000`, from the `USER 1000` line, and Python 3.13 answers.

## 6. A distroless runtime

8. Try a runtime with no shell and no package manager. Google's distroless Python image for Debian 13 has Python 3.13 at `/usr/bin/python3`, so here the builder installs the packages into a plain folder and the runtime finds them through `PYTHONPATH`:

   ```bash
   cat > Dockerfile.distroless <<'EOF'
   # syntax=docker/dockerfile:1
   FROM python:3.13-slim AS builder
   COPY requirements.txt .
   RUN --mount=type=cache,target=/root/.cache/pip \
       pip install --target /packages -r requirements.txt

   FROM gcr.io/distroless/python3-debian13
   WORKDIR /app
   COPY --from=builder /packages /packages
   COPY app/ app/
   ENV PYTHONPATH=/packages
   USER nonroot
   EXPOSE 8000
   CMD ["-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
   EOF
   time docker build -f Dockerfile.distroless -t shop-api:distroless .
   docker images shop-api
   ```

   The image's entrypoint is the Python interpreter itself, so `CMD` passes `-m uvicorn ...` to it. `shop-api:distroless` is about **120MB**, also under the target.
9. Run it, then try to debug it the usual way:

   ```bash
   docker run -d --name small -p 8000:8000 shop-api:distroless
   sleep 3
   curl -s localhost:8000/products; echo
   docker exec small sh -c 'echo hello'
   docker rm -f small
   ```

   The API answers, but `exec` fails with `exec: "sh": executable file not found in $PATH`. That is the trade-off: almost nothing for an attacker to use, and nothing for you either. You would debug it with a sidecar container that brings its own tools, or with `docker debug` on Docker Desktop.

   **Optional, hardened images:** Docker Hardened Images (DHI Community, free under Apache 2.0) offer minimal Python runtimes too. They are pulled from `dhi.io` after a free sign-in with your Docker account (`docker login dhi.io`). If you have an account, find the Python repository in the DHI catalog, read which tag is the runtime for Python 3.13 and which variant includes a shell, and repeat step 8 with it as the runtime stage.

## 7. Dockerfile checks

10. Run the build checks on every Dockerfile, without building:

    ```bash
    for f in Dockerfile.*; do echo "== $f"; docker build --check -f "$f" . 2>&1 | grep -E 'WARNING|Check complete'; done
    ```

    `Dockerfile.full` reports `WARNING: JSONArgsRecommended`: its `CMD` is in shell form, so uvicorn would not receive stop signals directly. The others report no warnings.
11. Fix it and check again:

    ```bash
    sed -i 's|^CMD uvicorn app.main:app --host 0.0.0.0 --port 8000$|CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]|' Dockerfile.full
    docker build --check -f Dockerfile.full .
    ```

    It now ends with `Check complete, no warnings found.`

## 8. Record the results

12. Write the sizes into a README table. The first command fills in the sizes from `docker images`; add your build times by hand in the editor afterwards:

    ```bash
    {
      echo "# Image size results"
      echo
      echo "| Image | DISK USAGE | Build time (s) | Notes |"
      echo "|---|---|---|---|"
      for t in full multi cache alpine distroless; do
        echo "| shop-api:$t | $(docker image ls shop-api:$t --format '{{.Size}}') |  |  |"
      done
    } > README.md
    cat README.md
    ```

    Open `08-small-images/README.md` in the editor and fill in the **Build time** column from your `time` results, with a short note per row (for example "has a shell", "no shell", "musl").
13. Commit your work:

    ```bash
    cd /workspaces/docker-lab
    git add 08-small-images
    git commit -m "Lab 08: shrink the image"
    git push
    ```

## Check your work

- `docker images shop-api` shows `shop-api:full` over a gigabyte and `shop-api:alpine` (and `shop-api:distroless`) under 150 MB.
- The small images served `/products` on port 8000.
- The second build with the cache mount said `Using cached` for the packages it already had.
- `docker build --check` reports no warnings for any Dockerfile, and `README.md` has a row for each image with its size and build time.

## Clean up

```bash
docker rm -f small 2>/dev/null
docker image rm shop-api:full shop-api:multi shop-api:cache shop-api:alpine shop-api:distroless
docker builder prune -f
docker ps -a
```

`docker builder prune -f` clears the build cache, including the pip cache mount, to give the disk space back. `docker ps -a` shows no containers from this lab. Keep the `08-small-images` folder. Stop the Codespace when you take a break (**Code > Codespaces > ... > Stop codespace**); it keeps your files. Delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
