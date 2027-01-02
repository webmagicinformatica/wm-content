# Capstone project: containerize, harden and ship a five-service app

**Goal:** take a small shop application from source code to a hardened, scanned, tested deployment. You write the Dockerfiles and Compose files, run it in development with live sync, build and push every image from GitHub Actions to GHCR, deploy it to a stand-in server through a Docker context, back up the database, roll out a release and roll it back. You finish by scoring your work against a rubric.

**Where and cost:** your `docker-lab` Codespace and the GitHub website. About 120 minutes; take a break between parts if you like (stop the Codespace; your files stay). Nothing here costs money within the free monthly Codespaces and Actions allowances.

**The application.** Five services on one private network:

| Service | What it is | Image |
|---|---|---|
| `web` | nginx: serves the page and passes `/api/` to the API | built from `web/` |
| `api` | FastAPI: products (cached in Redis), orders (stored in PostgreSQL, queued in Redis) | built from `api/` |
| `worker` | Python: takes orders off the Redis queue and marks them processed | built from `worker/` |
| `db` | PostgreSQL 18, data in a named volume | `postgres:18` |
| `cache` | Redis 8, data in a named volume | `redis:8-alpine` |

Only `web` publishes a port. The database password exists in one file, passed to three services as a Compose secret.

## Before you start

- Finish the earlier labs, especially the CI pipeline and deployment labs: this one reuses their patterns.
- Start your `docker-lab` Codespace, open a terminal, and make sure nothing from earlier labs is still running on port 8080: `docker ps --format '{{.Names}} {{.Ports}}'`. Stop anything you find with `docker compose down` in its folder (or `docker rm -fv engine2` for the stand-in server).

## Part 1: the starter code (15 minutes)

1. Create the folders:

   ```bash
   mkdir -p /workspaces/docker-lab/13-capstone && cd /workspaces/docker-lab/13-capstone
   mkdir -p api/app api/tests worker web/html db secrets
   ```

2. Create each file below with exactly this content. In the Codespace you can paste each block into the editor (**File > New File**, then save with the path shown), or run each block as it stands in the terminal.

   **The API.** `api/app/__init__.py` is an empty file that makes `app` a Python package:

   ```bash
   touch api/app/__init__.py
   ```

   `api/app/main.py`:

   ```bash
   cat > api/app/main.py <<'EOF'
   """Shop API: products from PostgreSQL, cached in Redis; orders queued for the worker."""
   import json
   import os
   from pathlib import Path

   import psycopg
   import redis
   from fastapi import FastAPI, HTTPException
   from pydantic import BaseModel

   APP_VERSION = os.getenv("APP_VERSION", "dev")
   QUEUE = "orders"


   def db_password() -> str:
       path = os.getenv("DB_PASSWORD_FILE")
       return Path(path).read_text().strip() if path else os.getenv("DB_PASSWORD", "")


   def db():
       return psycopg.connect(
           host=os.getenv("DB_HOST", "db"),
           dbname=os.getenv("DB_NAME", "shop"),
           user=os.getenv("DB_USER", "shop"),
           password=db_password(),
           connect_timeout=3,
       )


   cache = redis.Redis(host=os.getenv("CACHE_HOST", "cache"), port=6379, socket_timeout=3)
   app = FastAPI(title="Shop API")


   class OrderIn(BaseModel):
       product_id: int
       quantity: int = 1


   @app.get("/health")
   def health():
       try:
           with db() as conn:
               conn.execute("SELECT 1")
           cache.ping()
       except Exception as err:  # noqa: BLE001 - report any dependency failure
           raise HTTPException(status_code=503, detail=f"unhealthy: {err}") from err
       return {"status": "ok"}


   @app.get("/version")
   def version():
       return {"version": APP_VERSION}


   @app.get("/products")
   def products():
       cached = cache.get("products")
       if cached:
           return {"source": "cache", "products": json.loads(cached)}
       with db() as conn:
           rows = conn.execute("SELECT id, name, price FROM products ORDER BY id").fetchall()
       items = [{"id": r[0], "name": r[1], "price": r[2]} for r in rows]
       cache.set("products", json.dumps(items), ex=30)
       return {"source": "database", "products": items}


   @app.post("/orders", status_code=202)
   def create_order(order: OrderIn):
       with db() as conn:
           row = conn.execute(
               "INSERT INTO orders (product_id, quantity) VALUES (%s, %s) RETURNING id",
               (order.product_id, order.quantity),
           ).fetchone()
       cache.lpush(QUEUE, row[0])
       return {"id": row[0], "status": "queued"}


   @app.get("/orders/{order_id}")
   def get_order(order_id: int):
       with db() as conn:
           row = conn.execute(
               "SELECT id, product_id, quantity, status FROM orders WHERE id = %s", (order_id,)
           ).fetchone()
       if row is None:
           raise HTTPException(status_code=404, detail="order not found")
       return {"id": row[0], "product_id": row[1], "quantity": row[2], "status": row[3]}
   EOF
   ```

   `api/tests/test_api.py` holds two tests that need no database:

   ```bash
   cat > api/tests/test_api.py <<'EOF'
   from fastapi.testclient import TestClient

   from app.main import app

   client = TestClient(app)


   def test_version_needs_no_database():
       response = client.get("/version")
       assert response.status_code == 200
       assert "version" in response.json()


   def test_order_needs_a_product_id():
       response = client.post("/orders", json={"quantity": 2})
       assert response.status_code == 422
   EOF
   ```

   The pinned dependencies, for the app and for testing, and a `.dockerignore`:

   ```bash
   cat > api/requirements.txt <<'EOF'
   fastapi==0.168.4
   uvicorn==0.58.0
   psycopg[binary]==3.3.11
   redis==8.2.1
   EOF
   cat > api/requirements-dev.txt <<'EOF'
   pytest==9.2.0
   httpx2==2.18.2
   EOF
   cat > api/.dockerignore <<'EOF'
   __pycache__/
   *.pyc
   .pytest_cache/
   EOF
   ```

   **The worker.** `worker/worker.py` waits on the queue with `BRPOP`, touches a heartbeat file in `/tmp` on every loop (its healthcheck reads it) and reconnects if PostgreSQL or Redis goes away:

   ```bash
   cat > worker/worker.py <<'EOF'
   """Order worker: takes order IDs from the Redis queue and marks them processed in PostgreSQL."""
   import os
   import time
   from pathlib import Path

   import psycopg
   import redis

   QUEUE = "orders"
   HEARTBEAT = Path("/tmp/heartbeat")


   def db_password() -> str:
       path = os.getenv("DB_PASSWORD_FILE")
       return Path(path).read_text().strip() if path else os.getenv("DB_PASSWORD", "")


   def main() -> None:
       cache = redis.Redis(
           host=os.getenv("CACHE_HOST", "cache"), port=6379, socket_timeout=10, socket_connect_timeout=5
       )
       conn = psycopg.connect(
           host=os.getenv("DB_HOST", "db"),
           dbname=os.getenv("DB_NAME", "shop"),
           user=os.getenv("DB_USER", "shop"),
           password=db_password(),
           autocommit=True,
       )
       print("worker started, waiting for orders", flush=True)
       while True:
           HEARTBEAT.touch()
           item = cache.brpop(QUEUE, timeout=5)
           if item is None:
               continue
           order_id = int(item[1])
           conn.execute("UPDATE orders SET status = 'processed' WHERE id = %s", (order_id,))
           print(f"processed order {order_id}", flush=True)


   if __name__ == "__main__":
       while True:
           try:
               main()
           except (psycopg.Error, redis.RedisError) as err:
               print(f"connection problem, retrying in 3 seconds: {err}", flush=True)
               time.sleep(3)
   EOF
   cat > worker/requirements.txt <<'EOF'
   psycopg[binary]==3.3.11
   redis==8.2.1
   EOF
   cat > worker/.dockerignore <<'EOF'
   __pycache__/
   *.pyc
   EOF
   ```

   **The web front end.** A single page that calls the API through nginx:

   ```bash
   cat > web/html/index.html <<'EOF'
   <!doctype html>
   <html lang="en">
   <head>
     <meta charset="utf-8">
     <meta name="viewport" content="width=device-width, initial-scale=1">
     <title>Shop</title>
     <style>
       body { font-family: system-ui, sans-serif; max-width: 40rem; margin: 2rem auto; padding: 0 1rem; }
       li { margin: 0.4rem 0; }
       small { color: #666; }
     </style>
   </head>
   <body>
     <h1>Shop</h1>
     <ul id="products"><li>Loading products...</li></ul>
     <small id="meta"></small>
     <script>
       Promise.all([fetch("/api/products").then(r => r.json()), fetch("/api/version").then(r => r.json())])
         .then(([data, ver]) => {
           document.getElementById("products").innerHTML = data.products
             .map(p => `<li>${p.name}: ${(p.price / 100).toFixed(2)}</li>`).join("");
           document.getElementById("meta").textContent = `API ${ver.version}, served from ${data.source}`;
         })
         .catch(() => { document.getElementById("products").innerHTML = "<li>The API is not reachable.</li>"; });
     </script>
   </body>
   </html>
   EOF
   ```

   `web/nginx.conf`. The first lines move nginx's temporary files to `/tmp`, the only writable place in a read-only container. The `resolver` and `set` lines make nginx look up `api` again every 10 seconds, so it follows the API to its new container after a redeploy:

   ```bash
   cat > web/nginx.conf <<'EOF'
   # Temporary files go to /tmp, the only writable path in the read-only container
   client_body_temp_path /tmp/client_temp;
   proxy_temp_path       /tmp/proxy_temp;
   fastcgi_temp_path     /tmp/fastcgi_temp;
   uwsgi_temp_path       /tmp/uwsgi_temp;
   scgi_temp_path        /tmp/scgi_temp;

   server {
       listen 8080;
       root /usr/share/nginx/html;

       # Look up the api container again every 10 seconds, so a redeployed API is found
       resolver 127.0.0.11 valid=10s;

       location /api/ {
           set $api_upstream http://api:8000;
           rewrite ^/api/(.*)$ /$1 break;
           proxy_pass $api_upstream;
       }

       location = /healthz {
           access_log off;
           return 200 "ok\n";
       }
   }
   EOF
   ```

   **The database schema**, run by PostgreSQL the first time it starts with an empty volume:

   ```bash
   cat > db/01-schema.sql <<'EOF'
   CREATE TABLE products (
     id    serial PRIMARY KEY,
     name  text    NOT NULL,
     price integer NOT NULL
   );

   CREATE TABLE orders (
     id         serial PRIMARY KEY,
     product_id integer NOT NULL REFERENCES products (id),
     quantity   integer NOT NULL CHECK (quantity > 0),
     status     text    NOT NULL DEFAULT 'queued',
     created_at timestamptz NOT NULL DEFAULT now()
   );

   INSERT INTO products (name, price) VALUES
     ('Coffee mug', 24900),
     ('Notebook', 9900),
     ('Desk lamp', 129900),
     ('Water bottle', 39900),
     ('Backpack', 189900);
   EOF
   ```

3. Create the database password and keep it, and database dumps, out of Git:

   ```bash
   openssl rand -hex 16 > secrets/db_password.txt
   printf 'secrets/*.txt\n*.dump\n' > .gitignore
   git -C /workspaces/docker-lab status --short 13-capstone
   ```

   The status lists the new files, but not `secrets/db_password.txt`.

## Part 2: multi-stage Dockerfiles (15 minutes)

4. `api/Dockerfile` has three stages. `build` installs the dependencies into a virtual environment in `/opt/venv`. `test` adds the test tools and tests, and is used only in CI. `runtime` copies just the virtual environment and the app onto a fresh base, removes pip (the scanner flags the libraries pip bundles, and nothing installs packages at runtime), and runs as user `app` (UID 10001):

   ```bash
   cat > api/Dockerfile <<'EOF'
   # Build stage: install dependencies into a virtual environment
   FROM python:3.13-slim AS build
   RUN python -m venv /opt/venv
   ENV PATH="/opt/venv/bin:$PATH"
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt

   # Test stage: the same environment plus test tools and tests
   FROM build AS test
   COPY requirements-dev.txt .
   RUN pip install --no-cache-dir -r requirements-dev.txt
   COPY app ./app
   COPY tests ./tests
   CMD ["python", "-m", "pytest", "-q"]

   # Runtime stage: only the virtual environment and the app, as a non-root user
   FROM python:3.13-slim AS runtime
   COPY --from=build /opt/venv /opt/venv
   RUN /opt/venv/bin/pip uninstall -y pip \
       && pip uninstall -y pip \
       && useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app
   ENV PATH="/opt/venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
   WORKDIR /app
   COPY app ./app
   ARG APP_VERSION=dev
   ENV APP_VERSION=$APP_VERSION
   USER app
   EXPOSE 8000
   HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=3 \
     CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
   EOF
   ```

5. `worker/Dockerfile` follows the same pattern without a test stage. Its healthcheck fails when the heartbeat file is more than 30 seconds old, which catches a stuck loop as well as a crash:

   ```bash
   cat > worker/Dockerfile <<'EOF'
   FROM python:3.13-slim AS build
   RUN python -m venv /opt/venv
   ENV PATH="/opt/venv/bin:$PATH"
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt

   FROM python:3.13-slim AS runtime
   COPY --from=build /opt/venv /opt/venv
   RUN /opt/venv/bin/pip uninstall -y pip \
       && pip uninstall -y pip \
       && useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app
   ENV PATH="/opt/venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
   WORKDIR /app
   COPY worker.py .
   USER app
   HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=3 \
     CMD ["python", "-c", "import os, sys, time; sys.exit(0 if time.time() - os.path.getmtime('/tmp/heartbeat') < 30 else 1)"]
   CMD ["python", "worker.py"]
   EOF
   ```

6. `web/Dockerfile`. The first stage writes `version.json` with the build version; the second starts from the official nginx image, applies the latest Alpine security fixes, lets nginx run without root (pid file in `/tmp`, no `user` line), and switches to the `nginx` user, which listens on port 8080 because ports below 1024 need a capability. The health check uses `127.0.0.1` because nginx listens on IPv4 only here, and `localhost` can mean the IPv6 address first:

   ```bash
   cat > web/Dockerfile <<'EOF'
   # Stage 1: assemble the static site and stamp it with the build version
   FROM alpine:3.22 AS site
   ARG APP_VERSION=dev
   COPY html/ /site/
   RUN echo "{\"web\": \"${APP_VERSION}\"}" > /site/version.json

   # Stage 2: nginx, with the latest Alpine fixes, running as the unprivileged nginx user
   FROM nginx:1.30-alpine AS runtime
   RUN apk upgrade --no-cache \
       && sed -i -e 's,^pid .*,pid /tmp/nginx.pid;,' -e '/^user /d' /etc/nginx/nginx.conf
   COPY nginx.conf /etc/nginx/conf.d/default.conf
   COPY --from=site /site/ /usr/share/nginx/html/
   USER nginx
   EXPOSE 8080
   HEALTHCHECK --interval=10s --timeout=3s --retries=3 CMD ["wget", "-qO-", "http://127.0.0.1:8080/healthz"]
   EOF
   ```

7. Build the API's test stage and run the tests in it:

   ```bash
   docker build --target test -t capstone-api:test api
   docker run --rm capstone-api:test
   ```

   The last line reads `2 passed`.

## Part 3: Compose for production and development (20 minutes)

8. `compose.yaml` describes the production shape: images come from a registry by tag, and nothing is built. The `x-hardened` block is a YAML anchor: every service merges it with `<<: *hardened`, so all five get a read-only root filesystem, no capabilities, `no-new-privileges`, a restart policy and capped logs. Each service also gets resource limits, and `/tmp` as a small in-memory `tmpfs`. Secrets and the schema file use `FILES_DIR`, explained in Part 6:

   ```bash
   cat > compose.yaml <<'EOF'
   # Production shape: images come from the registry by tag; nothing is built here.
   name: shop

   x-hardened: &hardened
     read_only: true
     cap_drop: [ALL]
     security_opt: ["no-new-privileges:true"]
     restart: unless-stopped
     logging:
       driver: json-file
       options:
         max-size: "10m"
         max-file: "3"

   services:
     web:
       <<: *hardened
       image: ${IMAGE_PREFIX:?set IMAGE_PREFIX in .env}/capstone-web:${WEB_TAG:?set WEB_TAG in .env}
       ports:
         - "8080:8080"
       tmpfs: [/tmp]
       depends_on:
         api:
           condition: service_healthy
       deploy:
         resources:
           limits: {cpus: "0.5", memory: 64M, pids: 50}

     api:
       <<: *hardened
       image: ${IMAGE_PREFIX}/capstone-api:${API_TAG:?set API_TAG in .env}
       environment:
         DB_HOST: db
         DB_NAME: shop
         DB_USER: shop
         DB_PASSWORD_FILE: /run/secrets/db_password
         CACHE_HOST: cache
       secrets: [db_password]
       tmpfs: [/tmp]
       depends_on:
         db:
           condition: service_healthy
         cache:
           condition: service_healthy
       deploy:
         resources:
           limits: {cpus: "1.0", memory: 256M, pids: 100}

     worker:
       <<: *hardened
       image: ${IMAGE_PREFIX}/capstone-worker:${WORKER_TAG:?set WORKER_TAG in .env}
       environment:
         DB_HOST: db
         DB_NAME: shop
         DB_USER: shop
         DB_PASSWORD_FILE: /run/secrets/db_password
         CACHE_HOST: cache
       secrets: [db_password]
       tmpfs: [/tmp]
       depends_on:
         db:
           condition: service_healthy
         cache:
           condition: service_healthy
       deploy:
         resources:
           limits: {cpus: "0.5", memory: 128M, pids: 50}

     db:
       <<: *hardened
       image: postgres:18
       user: postgres
       environment:
         POSTGRES_USER: shop
         POSTGRES_DB: shop
         POSTGRES_PASSWORD_FILE: /run/secrets/db_password
       secrets: [db_password]
       configs:
         - source: db_schema
           target: /docker-entrypoint-initdb.d/01-schema.sql
       volumes:
         - db-data:/var/lib/postgresql
       tmpfs: [/tmp, /var/run/postgresql]
       healthcheck:
         test: ["CMD-SHELL", "pg_isready -U shop -d shop"]
         interval: 5s
         timeout: 3s
         retries: 10
       deploy:
         resources:
           limits: {cpus: "1.0", memory: 512M, pids: 200}

     cache:
       <<: *hardened
       image: redis:8-alpine
       user: redis
       command: ["redis-server", "--appendonly", "yes"]
       volumes:
         - cache-data:/data
       healthcheck:
         test: ["CMD", "redis-cli", "ping"]
         interval: 5s
         timeout: 3s
         retries: 10
       deploy:
         resources:
           limits: {cpus: "0.5", memory: 128M, pids: 50}

   volumes:
     db-data:
     cache-data:

   # Secrets and configs are bind-mounted from the machine that runs the engine.
   # In development that is this folder; on a server, FILES_DIR points at the server's copy.
   secrets:
     db_password:
       file: ${FILES_DIR:-.}/secrets/db_password.txt

   configs:
     db_schema:
       file: ${FILES_DIR:-.}/db/01-schema.sql
   EOF
   ```

   Read the `depends_on` blocks: `api` and `worker` wait until `db` and `cache` are **healthy**, and `web` waits until `api` is healthy (its healthcheck is in the image). The API never sees the password in an environment variable, only the path `/run/secrets/db_password`.

9. `compose.override.yaml` is for development only. `docker compose` merges it automatically when you run it in this folder without `-f`. It adds `build:` sections, opens the API on port 8000 for debugging, and sets up `docker compose watch`: page changes are copied straight into the running `web` container, and API or worker changes trigger a rebuild:

   ```bash
   cat > compose.override.yaml <<'EOF'
   # Development only: "docker compose" in this folder merges this file automatically.
   # It builds the images locally, opens the API port, and lets "docker compose watch" sync changes.
   services:
     web:
       build:
         context: ./web
         args: {APP_VERSION: dev}
       read_only: false   # compose watch copies changed files into the container
       develop:
         watch:
           - action: sync
             path: ./web/html
             target: /usr/share/nginx/html

     api:
       build:
         context: ./api
         target: runtime
         args: {APP_VERSION: dev}
       ports:
         - "8000:8000"
       develop:
         watch:
           - action: rebuild
             path: ./api/app
           - action: rebuild
             path: ./api/requirements.txt

     worker:
       build:
         context: ./worker
       develop:
         watch:
           - action: rebuild
             path: ./worker
   EOF
   ```

   `web` turns `read_only` off in development only, because watch copies files into the container. The production file keeps it on.

10. Create `.env` for development (no secrets in it, only names and tags):

    ```bash
    printf 'IMAGE_PREFIX=local\nWEB_TAG=dev\nAPI_TAG=dev\nWORKER_TAG=dev\n' > .env
    docker compose config --quiet && echo "config OK"
    ```

## Part 4: run, test and harden (20 minutes)

11. Build and start the development stack:

    ```bash
    docker compose up -d --build --wait
    docker compose ps --format '{{.Service}}  {{.Status}}'
    ```

    All five services show `(healthy)`. The first build takes a few minutes.

12. Use the app:

    ```bash
    curl -s localhost:8080/api/products; echo
    curl -s localhost:8080/api/products | head -c 60; echo
    curl -s -X POST localhost:8080/api/orders -H 'Content-Type: application/json' -d '{"product_id": 2, "quantity": 3}'; echo
    sleep 2
    curl -s localhost:8080/api/orders/1; echo
    docker compose logs worker
    ```

    The first products call says `"source":"database"`, the second `"source":"cache"`. The order comes back as `{"id":1,"status":"queued"}`, and two seconds later as `"status":"processed"`; the worker log shows `processed order 1`. In the **Ports** tab, open port 8080 in the browser to see the page list the five products.

13. Try live sync. Start watching in a second terminal (**Terminal > New Terminal**):

    ```bash
    cd /workspaces/docker-lab/13-capstone && docker compose watch --no-up
    ```

    Back in the first terminal, change the heading and fetch the page:

    ```bash
    sed -i 's|<h1>Shop</h1>|<h1>Shop (dev)</h1>|' web/html/index.html
    sleep 3; curl -s localhost:8080/ | grep '<h1>'
    ```

    The watch terminal prints `Syncing service "web" after ... changes were detected`, and the page shows `<h1>Shop (dev)</h1>` with no rebuild. Change it back (`sed -i 's|<h1>Shop (dev)</h1>|<h1>Shop</h1>|' web/html/index.html`), then stop watching with **Ctrl+C**.

14. Check the hardening of every service. This loop prints the user, tries to write to the root filesystem, and shows the effective capabilities:

    ```bash
    for s in web api worker db cache; do
      echo "$s: $(docker compose exec $s id -un) | $(docker compose exec $s sh -c 'touch /probe 2>&1') | $(docker compose exec $s grep CapEff /proc/1/status | tr -d '\t')"
    done
    docker compose exec api env | grep -i password
    ```

    Expected: users `nginx`, `app`, `app`, `postgres`, `redis`; every write fails (`Read-only file system`, or `Permission denied` for `web`, which is writable in development but still not root); `CapEff:0000000000000000` for all five. The last command prints only `DB_PASSWORD_FILE=/run/secrets/db_password`.

15. Scan the three images you build, with the same gate as CI (fail on fixable HIGH or CRITICAL findings):

    ```bash
    docker volume create trivy-cache
    for s in web api worker; do
      docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v trivy-cache:/root/.cache \
        ghcr.io/aquasecurity/trivy:0.77.0 image -q --scanners vuln \
        --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 local/capstone-$s:dev > scan-$s.txt
      echo "$s gate exit code: $?"
    done
    ```

    All three print exit code `0`. If one prints `1`, open its `scan-*.txt`, find the package and the **Fixed Version**, and fix the cause (usually a newer base image or `apk upgrade`), then rebuild with `docker compose build` and scan again. A base image that lags behind its own fixes can also fail the gate; that is why the web image starts from the official `nginx` image, runs `apk upgrade`, and drops to the `nginx` user itself.

16. Stop the development stack, keeping its volumes for now, and remove the scan files:

    ```bash
    docker compose down
    rm -f scan-*.txt
    ```

## Part 5: CI for all images (15 minutes, plus waiting)

17. The workflow builds the three images in parallel with a **matrix**, one job per service. It follows the CI pipeline lab: test inside the image (API only), scan with a gate, and push only after both pass, with an SBOM and provenance. Each service gets its own cache `scope`, so the three jobs don't overwrite each other's cache. Releases use tags like `capstone-v1.0.0`, and the `type=match` rule turns that into the image tag `1.0.0`:

    ```bash
    mkdir -p /workspaces/docker-lab/.github/workflows
    cat > /workspaces/docker-lab/.github/workflows/capstone.yml <<'EOF'
    name: capstone images

    on:
      pull_request:
        paths: ["13-capstone/**", ".github/workflows/capstone.yml"]
      push:
        branches: [main]
        paths: ["13-capstone/**", ".github/workflows/capstone.yml"]
        tags: ["capstone-v*"]

    permissions:
      contents: read
      packages: write

    jobs:
      image:
        runs-on: ubuntu-latest
        strategy:
          fail-fast: false
          matrix:
            service: [web, api, worker]
        steps:
          - uses: actions/checkout@v7

          - name: Image name in lowercase
            run: echo "IMAGE=ghcr.io/${GITHUB_REPOSITORY_OWNER,,}/capstone-${{ matrix.service }}" >> "$GITHUB_ENV"

          - uses: docker/setup-buildx-action@v4

          - uses: docker/login-action@v4
            if: github.event_name != 'pull_request'
            with:
              registry: ghcr.io
              username: ${{ github.actor }}
              password: ${{ secrets.GITHUB_TOKEN }}

          - id: meta
            uses: docker/metadata-action@v6
            with:
              images: ${{ env.IMAGE }}
              flavor: latest=false
              tags: |
                type=ref,event=pr
                type=ref,event=branch
                type=sha
                type=match,pattern=capstone-v(.*),group=1

          - name: Build and run the API tests
            if: matrix.service == 'api'
            uses: docker/build-push-action@v7
            with:
              context: 13-capstone/api
              target: test
              load: true
              tags: capstone-api:test
              cache-from: type=gha,scope=${{ matrix.service }}
              cache-to: type=gha,mode=max,scope=${{ matrix.service }}

          - name: Test inside the image
            if: matrix.service == 'api'
            run: docker run --rm capstone-api:test python -m pytest -q

          - name: Build the runtime image for scanning
            uses: docker/build-push-action@v7
            with:
              context: 13-capstone/${{ matrix.service }}
              target: runtime
              load: true
              tags: capstone-${{ matrix.service }}:scan
              build-args: APP_VERSION=${{ steps.meta.outputs.version }}
              cache-from: type=gha,scope=${{ matrix.service }}
              cache-to: type=gha,mode=max,scope=${{ matrix.service }}

          - name: Scan
            run: >
              docker run --rm -v /var/run/docker.sock:/var/run/docker.sock
              ghcr.io/aquasecurity/trivy:0.77.0 image
              --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1
              capstone-${{ matrix.service }}:scan

          - name: Push
            if: github.event_name != 'pull_request'
            uses: docker/build-push-action@v7
            with:
              context: 13-capstone/${{ matrix.service }}
              target: runtime
              push: true
              tags: ${{ steps.meta.outputs.tags }}
              labels: ${{ steps.meta.outputs.labels }}
              build-args: APP_VERSION=${{ steps.meta.outputs.version }}
              cache-from: type=gha,scope=${{ matrix.service }}
              sbom: true
              provenance: mode=max
    EOF
    ```

18. Commit, push and release the first version:

    ```bash
    cd /workspaces/docker-lab
    git add 13-capstone .github/workflows/capstone.yml
    git commit -m "Capstone: shop app with Dockerfiles, Compose and CI"
    git push
    git tag capstone-v1.0.0 && git push origin capstone-v1.0.0
    ```

19. In the browser, open your repository's **Actions** tab, then **capstone images**. There are two runs: one for the push to `main`, one for the tag. Open the tag run: it has three jobs, **image (web)**, **image (api)** and **image (worker)**. Wait until all three show a green check (about 5 minutes the first time).

20. Open your GitHub profile, then **Packages**. There are three new packages: `capstone-web`, `capstone-api` and `capstone-worker`, each with tags `1.0.0`, `main` and `sha-...`. For each one, open it, choose **Package settings**, and under **Danger Zone** choose **Change visibility**, select **Public**, and type the package name to confirm. The stand-in server can then pull the images without logging in. (To keep them private, run `docker login ghcr.io` in the Codespace with a classic personal access token that has the `read:packages` scope, as in the CI pipeline lab.)

## Part 6: deploy to the stand-in server (15 minutes)

21. Start the stand-in server and create a context for it, as in the deployment lab:

    ```bash
    cd /workspaces/docker-lab/13-capstone
    docker run -d --privileged --name engine2 \
      -p 127.0.0.1:2376:2376 -p 127.0.0.1:8080:8080 docker:dind
    until docker exec engine2 test -s /certs/client/ca.pem; do sleep 1; done
    docker cp engine2:/certs/client ./engine2-certs
    echo 'engine2-certs/' >> .gitignore
    docker context create engine2 --docker "host=tcp://127.0.0.1:2376,ca=$PWD/engine2-certs/ca.pem,cert=$PWD/engine2-certs/cert.pem,key=$PWD/engine2-certs/key.pem"
    until docker --context engine2 info > /dev/null 2>&1; do sleep 1; done
    ```

22. Copy the secret and the schema file to the server. A `file:` secret or config is mounted by the engine **from the machine it runs on**, so on a remote engine the path must exist on the server. That is what `FILES_DIR` is for. On a real server you would use `scp`; here `docker cp` copies into the `engine2` container:

    ```bash
    docker exec engine2 mkdir -p /srv/shop
    docker cp secrets engine2:/srv/shop/
    docker cp db engine2:/srv/shop/
    docker exec engine2 ls -R /srv/shop
    ```

23. Create `prod.env` with your GHCR prefix and the release tags:

    ```bash
    OWNER=$(git remote get-url origin | sed -E 's#.*github.com[:/]([^/]+)/.*#\1#' | tr 'A-Z' 'a-z')
    printf 'IMAGE_PREFIX=ghcr.io/%s\nWEB_TAG=1.0.0\nAPI_TAG=1.0.0\nWORKER_TAG=1.0.0\nFILES_DIR=/srv/shop\n' "$OWNER" > prod.env
    cat prod.env
    ```

24. Deploy. `-f compose.yaml` uses the production file only (an explicit `-f` skips the override, so nothing is built), and `--env-file prod.env` replaces `.env`:

    ```bash
    alias prod='docker --context engine2 compose -f compose.yaml --env-file prod.env'
    prod pull
    prod up -d --wait
    prod ps --format '{{.Service}}  {{.Image}}  {{.Status}}'
    curl -s localhost:8080/api/version; echo
    curl -s localhost:8080/version.json; echo
    ```

    The `prod` alias lasts for this terminal only; in a new terminal, run the `alias` line again.

    Compose may warn that a `secret file ... does not exist`. That is expected: it looks for the file in the Codespace, but the path is on the server, where you copied it in step 22.

    All five services are `(healthy)`, three of them running `ghcr.io/<your-user>/capstone-...:1.0.0`. The API reports `{"version":"1.0.0"}` and the web page `{"web": "1.0.0"}`: the versions were stamped in by CI from the Git tag. Place an order as in step 12 to check the worker on the server too.

## Part 7: back up, roll out, roll back (15 minutes)

25. Back up the database with `pg_dump` in custom format, streamed from the server to a file in your Codespace:

    ```bash
    prod exec -T db pg_dump -U shop -d shop -Fc > shop.dump
    ls -l shop.dump
    ```

26. A backup counts only once it restores. Restore it into a throwaway PostgreSQL container on your default engine and count the products:

    ```bash
    docker run -d --name restore-test -e POSTGRES_PASSWORD=example postgres:18
    until docker exec restore-test pg_isready -q; do sleep 1; done; sleep 2
    docker exec restore-test createdb -U postgres shop
    docker exec -i restore-test pg_restore -U postgres -d shop --no-owner < shop.dump
    docker exec restore-test psql -U postgres -d shop -tc "SELECT count(*) FROM products"
    docker rm -fv restore-test
    ```

    The count is `5`. The `-v` in the last line also removes the throwaway container's anonymous data volume.

27. Release a change: edit the page heading, commit, and tag `capstone-v1.1.0`. CI builds all three images as `1.1.0`:

    ```bash
    sed -i 's|<h1>Shop</h1>|<h1>Our shop</h1>|' web/html/index.html
    git add web/html/index.html .gitignore
    git commit -m "Capstone: new heading"
    git push
    git tag capstone-v1.1.0 && git push origin capstone-v1.1.0
    ```

    Wait for the three jobs of the tag run to finish in the **Actions** tab.

28. Roll out 1.1.0 and keep a deploy log:

    ```bash
    sed -i 's/_TAG=1.0.0/_TAG=1.1.0/' prod.env
    prod pull
    prod up -d --wait
    curl -s localhost:8080/api/version; echo
    curl -s localhost:8080/ | grep '<h1>'
    echo "$(date -u +%FT%TZ) deployed 1.1.0" >> deploy.log
    ```

    Compose recreates only `web`, `api` and `worker`; `db` and `cache` keep running with their data. The API reports `1.1.0`, and the page shows `<h1>Our shop</h1>`.

29. Roll back to 1.0.0. The old images are still on the server, so this takes seconds:

    ```bash
    sed -i 's/_TAG=1.1.0/_TAG=1.0.0/' prod.env
    time prod up -d --wait
    curl -s localhost:8080/api/version; echo
    curl -s localhost:8080/ | grep '<h1>'
    curl -s localhost:8080/api/orders/1; echo
    echo "$(date -u +%FT%TZ) rolled back to 1.0.0" >> deploy.log
    cat deploy.log
    ```

    The API is back on `1.0.0`, the heading is `<h1>Shop</h1>` again, and the order you placed on the server is still there, because the database volume was never touched.

## Part 8: score yourself (5 minutes)

30. Score one point for each line you can show with a command or a file. 12 or more out of 14 is a pass; 14 is production-ready for a small team.

    | # | Area | You can show that... |
    |---|---|---|
    | 1 | Images | each of the three Dockerfiles is multi-stage, and the runtime stage holds no build or test tools |
    | 2 | Images | dependencies are pinned, and `.dockerignore` keeps caches out of the build context |
    | 3 | Images | the API tests run inside the test stage and pass |
    | 4 | Compose | data lives in named volumes, and the stack survives `down` and `up` with its data |
    | 5 | Compose | every service has a healthcheck, and `depends_on` waits for `service_healthy` |
    | 6 | Compose | the password is a Compose secret, not an environment variable or a line in any image |
    | 7 | Compose | the development override builds and live-syncs; the production file only pulls tagged images |
    | 8 | Security | every service runs as a non-root user with a read-only filesystem, no capabilities and `no-new-privileges` |
    | 9 | Security | every service has CPU, memory and process limits, and capped logs |
    | 10 | Security | the three images pass the scan gate (no fixable HIGH or CRITICAL findings) |
    | 11 | CI | one push builds, tests, scans and pushes all three images to GHCR with caching, an SBOM and provenance |
    | 12 | Deploy | the stack runs healthy on the stand-in server from GHCR images pinned to a release tag |
    | 13 | Operate | a database backup restores into a fresh PostgreSQL |
    | 14 | Operate | a rollout and a rollback each take one command and leave the data in place |

## Check your work

- `prod ps` showed all five services `(healthy)` on `engine2`, with `capstone-web`, `capstone-api` and `capstone-worker` images from GHCR.
- The restored backup had 5 products.
- After the rollout `/api/version` returned `1.1.0`; after the rollback, `1.0.0`, with your order still there.
- Your rubric score is 12 or more.

## Clean up

Remove the deployment, the stand-in server and the context, then the development volumes and the scan cache:

```bash
prod down -v
unalias prod
docker context rm engine2
docker rm -fv engine2
rm -rf engine2-certs shop.dump
docker compose down -v
docker volume rm trivy-cache
docker image rm local/capstone-web:dev local/capstone-api:dev local/capstone-worker:dev capstone-api:test
```

The packages in GHCR cost nothing for public images. If you don't need them, delete each one from its **Package settings** page (**Danger Zone > Delete this package**). This is the last lab: stop the Codespace now, and delete it from **github.com/codespaces** (the **...** menu next to it, then **Delete**) once you have pushed everything you want to keep. Nothing here costs money within the free monthly Codespaces allowance.
