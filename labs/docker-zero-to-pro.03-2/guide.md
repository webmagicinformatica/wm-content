# Lab: Fast rebuilds, ENTRYPOINT and a HEALTHCHECK

**Goal:** measure how slow a rebuild is with the naive Dockerfile, reorder it and add a `.dockerignore` so code changes rebuild in about a second, wrap the start command in an entrypoint script, and add a `HEALTHCHECK` that you can watch go from starting to healthy to unhealthy and back.

**Where and cost:** your `docker-lab` Codespace, continuing in the `03-dockerfile` folder from the previous lab. Nothing to install; it runs within the free monthly Codespaces allowance. About 30 minutes.

## Before you start

- Open your `docker-lab` Codespace and a terminal, and go to the previous lab's folder:

  ```bash
  cd /workspaces/docker-lab/03-dockerfile
  ls
  ```

  You see `Dockerfile`, `app` and `requirements.txt`.

## 1. Time a rebuild with the naive Dockerfile

1. Make sure the current image is built, then change one line of code (the mug's price):

   ```bash
   docker build -q -t shop-api:dev .
   sed -i 's/"price": 8.50/"price": 9.00/' app/main.py
   grep Coffee app/main.py
   ```

   `grep` shows `"price": 9.00`.
2. Rebuild and time it:

   ```bash
   time docker build -t shop-api:dev .
   ```

   Look at the steps: `WORKDIR` is `CACHED`, but `[3/4] COPY . .` runs again because a file changed, and so does `[4/4] RUN pip install ...`, which downloads and installs every package again. Note the `real` time at the end, usually several seconds. Write it down.

## 2. Reorder the Dockerfile and add .dockerignore

3. Replace the Dockerfile with one that installs dependencies before copying the source:

   ```bash
   cat > Dockerfile <<'EOF'
   FROM python:3.13-slim

   WORKDIR /app

   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt

   COPY . .

   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
   EOF
   ```

4. Keep files the image doesn't need out of the build context:

   ```bash
   cat > .dockerignore <<'EOF'
   # Keep the build context small and free of secrets
   Dockerfile
   .dockerignore
   __pycache__/
   *.pyc
   .venv/
   .env
   *.log
   EOF
   ```

   Leaving out `Dockerfile` and `.dockerignore` means editing them no longer changes what `COPY . .` copies. The builder still reads the Dockerfile.
5. Build once to fill the cache, then make the same kind of change and time it again:

   ```bash
   docker build -q -t shop-api:dev .
   sed -i 's/"price": 9.00/"price": 9.50/' app/main.py
   time docker build -t shop-api:dev .
   ```

   Now `[2/5] WORKDIR`, `[3/5] COPY requirements.txt .` and `[4/5] RUN pip install ...` all show `CACHED`, and only `[5/5] COPY . .` runs. The `real` time drops to about a second. Packages are reinstalled only when `requirements.txt` changes.

## 3. Add an entrypoint script

6. Create a wrapper script that prepares and then hands over to the real command:

   ```bash
   cat > docker-entrypoint.sh <<'EOF'
   #!/bin/sh
   set -e

   # Preparation that must happen before the app starts goes here.
   echo "docker-entrypoint: starting: $*"

   # Replace this shell with the command (CMD or docker run arguments), so it becomes PID 1.
   exec "$@"
   EOF
   ```

## 4. Add a health endpoint you can break, and a HEALTHCHECK

7. Replace `app/main.py` so `/health` can be made to fail on purpose:

   ```bash
   cat > app/main.py <<'EOF'
   from pathlib import Path

   from fastapi import FastAPI, Response

   app = FastAPI(title="Product API")

   PRODUCTS = [
       {"id": 1, "name": "Coffee mug", "price": 9.50},
       {"id": 2, "name": "Notebook", "price": 4.25},
       {"id": 3, "name": "Desk lamp", "price": 23.00},
   ]

   # Create this file inside the container to make the health check fail on purpose.
   BREAK_FILE = Path("/tmp/unhealthy")


   @app.get("/health")
   def health(response: Response):
       if BREAK_FILE.exists():
           response.status_code = 503
           return {"status": "failing"}
       return {"status": "ok"}


   @app.get("/products")
   def list_products():
       return PRODUCTS
   EOF
   ```

8. Write the final Dockerfile:

   ```bash
   cat > Dockerfile <<'EOF'
   FROM python:3.13-slim

   WORKDIR /app

   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt

   COPY --chmod=755 docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
   COPY . .

   EXPOSE 8000

   HEALTHCHECK --interval=5s --timeout=3s --start-period=5s --retries=3 \
     CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=2)"]

   ENTRYPOINT ["docker-entrypoint.sh"]
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
   EOF
   docker build -t shop-api:0.3 .
   ```

   `COPY --chmod=755` makes the script executable inside the image. `EXPOSE` documents the port. The health check runs every 5 seconds with Python's own `urllib`, because the slim image has no `curl`; a non-200 answer makes the command fail. The build reuses the cached install layer.
9. See how run arguments replace `CMD` but still go through the entrypoint:

   ```bash
   docker run --rm shop-api:0.3 python --version
   ```

   It prints `docker-entrypoint: starting: python --version`, then `Python 3.13.x`. The script ran, then `exec "$@"` ran your arguments instead of uvicorn.

## 5. Watch the health status

10. Start the API and check its status straight away, then again after ten seconds:

    ```bash
    docker run -d --name api -p 8000:8000 shop-api:0.3
    docker ps --filter name=api
    sleep 10; docker ps --filter name=api
    docker logs api | head -n 1
    ```

    The STATUS goes from `Up Less than a second (health: starting)` to `Up 10 seconds (healthy)`. The log starts with `docker-entrypoint: starting: uvicorn app.main:app --host 0.0.0.0 --port 8000`.
11. Break the endpoint and watch it turn unhealthy:

    ```bash
    docker exec api touch /tmp/unhealthy
    curl -s -w ' %{http_code}\n' localhost:8000/health
    sleep 20; docker ps --filter name=api
    docker inspect --format '{{.State.Health.Status}}, failing streak {{.State.Health.FailingStreak}}' api
    ```

    `curl` prints `{"status":"failing"} 503`. After three failed checks the STATUS shows `(unhealthy)`, and inspect prints `unhealthy, failing streak` with a number of 3 or more. The container keeps running: Docker records health but doesn't restart it.
12. Repair it and see it recover:

    ```bash
    docker exec api rm /tmp/unhealthy
    sleep 7; docker ps --filter name=api
    ```

    The status is `(healthy)` again.
13. Check that the app, not the shell, is PID 1, and that stopping is quick:

    ```bash
    docker exec api cat /proc/1/cmdline | tr '\0' ' '; echo
    time docker stop api
    ```

    PID 1 is `/usr/local/bin/python3.13 /usr/local/bin/uvicorn app.main:app ...`, thanks to `exec`, and the stop takes well under a second.
14. Commit the final Dockerfile and files:

    ```bash
    cd /workspaces/docker-lab
    git add 03-dockerfile
    git commit -m "Docker lab: cache-friendly Dockerfile, entrypoint and healthcheck"
    git push
    ```

## Check your work

- After reordering, a code change rebuilt with `RUN pip install` marked `CACHED`, in about a second instead of several.
- `docker ps` showed `(health: starting)`, then `(healthy)`, then `(unhealthy)` after you created `/tmp/unhealthy`.
- `03-dockerfile` on GitHub has the final `Dockerfile`, `.dockerignore` and `docker-entrypoint.sh`.

## Clean up

- Remove the container and the older image tags:

  ```bash
  docker rm api
  docker rmi shop-api:dev shop-api:0.1 shop-api:0.2
  docker ps -a
  ```

  `docker ps -a` is empty. Keep `shop-api:0.3`: the registry lab pushes it.
- Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
