# Lab: Scaling, profiles, dev overrides and compose watch

**Goal:** run three API replicas behind nginx, add an admin UI that starts only with a profile, build a development setup with an override file (first with a bind mount, then with `docker compose watch`), and compare it with the production view of the same project.

**Where and cost:** your `docker-lab` Codespace (Docker Engine 29, Docker Compose v5). About 35 minutes, within the free monthly Codespaces allowance.

## Before you start

Continue in your `docker-lab` Codespace in the `06-compose` folder from the previous lab, with its `compose.yaml`, `api/` and `web/` files. Start the stack and wait for the API:

```bash
cd /workspaces/docker-lab/06-compose
docker compose up -d --build
until curl -sf localhost:8080/api/health > /dev/null; do sleep 1; done
docker compose ps
```

`ps` shows `shop-web-1`, `shop-api-1`, `shop-db-1 (healthy)` and `shop-cache-1`.

## 1. Three API replicas behind nginx

1. Scale the API to three containers:

   ```bash
   docker compose up -d --scale api=3
   docker compose ps api --format '{{.ID}}  {{.Name}}'
   ```

   You see `shop-api-1`, `shop-api-2` and `shop-api-3`, each with a short container ID. Inside each container, the host name is that ID.
2. Wait a few seconds for the new replicas to start, then call the API through nginx six times:

   ```bash
   sleep 5
   for i in 1 2 3 4 5 6; do curl -s localhost:8080/api/health; echo; done
   ```

   The `host` value changes between calls and matches the three IDs from step 1: Docker's DNS returns all three addresses for `api`, and nginx spreads the requests across them. This works because `api` publishes **no host port**. If it published `"8000:8000"`, the second replica would fail with `port is already allocated`.
3. Note that a plain `docker compose up -d` goes back to the number of replicas in the file, which is one. Keep that in mind for the next steps; you don't need three replicas for them.

## 2. An admin UI behind a profile

4. Replace `compose.yaml` with this version. It adds `adminer`, a small web UI for databases, under the `debug` profile:

   ```bash
   cat > compose.yaml <<'EOF'
   name: shop

   services:
     web:
       image: nginx:1.30
       ports:
         - "8080:80"
       volumes:
         - ./web/index.html:/usr/share/nginx/html/index.html:ro
         - ./web/nginx.conf:/etc/nginx/conf.d/default.conf:ro
       depends_on:
         - api

     api:
       build: ./api
       image: shop-api:06
       environment:
         DATABASE_URL: postgresql://shop:${DB_PASSWORD:-example}@db:5432/shop
         REDIS_URL: redis://cache:6379/0
       depends_on:
         db:
           condition: service_healthy
         cache:
           condition: service_started
       restart: unless-stopped

     db:
       image: postgres:18
       environment:
         POSTGRES_USER: shop
         POSTGRES_PASSWORD: ${DB_PASSWORD:-example}
         POSTGRES_DB: shop
       volumes:
         - db-data:/var/lib/postgresql
       healthcheck:
         test: ["CMD-SHELL", "pg_isready -h localhost -U shop -d shop"]
         interval: 5s
         timeout: 3s
         retries: 5
         start_period: 10s

     cache:
       image: redis:8

     adminer:
       image: adminer:5
       # listen on IPv4, which every Docker network has
       command: ["php", "-S", "0.0.0.0:8080", "-t", "/var/www/html"]
       ports:
         - "8081:8080"
       depends_on:
         - db
       profiles: [debug]

   volumes:
     db-data:
   EOF
   ```

5. Start the stack without and then with the profile:

   ```bash
   docker compose up -d
   docker compose ps --format '{{.Service}}'
   docker compose --profile debug up -d
   docker compose --profile debug ps --format '{{.Service}}  {{.Ports}}'
   ```

   The first list has `web`, `api`, `db` and `cache` only: `adminer` is skipped. After `--profile debug`, it is listed with `0.0.0.0:8081->8080/tcp`.
6. In the **Ports** tab, open port **8080** once, because the API creates the `products` table on the first request for products. Then open port **8081** in the browser. On the Adminer login page choose **System: PostgreSQL**, **Server:** `db`, **Username:** `shop`, **Password:** `example`, **Database:** `shop`, and select **Login**. You see the `products` table. The admin UI found the database by its service name, exactly like the API.
7. Stop the admin UI again:

   ```bash
   docker compose --profile debug stop adminer
   docker compose --profile debug rm -f adminer
   ```

## 3. A development override with a bind mount

8. Create `compose.override.yaml`. Compose merges it on top of `compose.yaml` automatically:

   ```bash
   cat > compose.override.yaml <<'EOF'
   # Development only: merged automatically by "docker compose up".
   services:
     api:
       command: ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
       volumes:
         - ./api/app:/app/app
   EOF
   docker compose up -d
   until curl -sf localhost:8080/api/health > /dev/null; do sleep 1; done
   curl -s localhost:8080/api/health; echo
   ```

   Compose recreates only `api`, now with your source folder mounted and uvicorn's `--reload`. The answer is `{"status":"ok",...}`.
9. Change the code on the host and call the API again:

   ```bash
   sed -i 's/"status": "ok"/"status": "ok, edited live"/' api/app/main.py
   sleep 3
   curl -s localhost:8080/api/health; echo
   docker compose logs api --tail 10
   ```

   The answer now says `ok, edited live`, with no rebuild. The log shows `StatReload detected changes in 'app/main.py'. Reloading...`, then uvicorn starting a new server process.
10. Put the code back:

    ```bash
    sed -i 's/"status": "ok, edited live"/"status": "ok"/' api/app/main.py
    ```

## 4. compose watch instead of a bind mount

11. Replace the override. The bind mount goes, and a `develop.watch` block takes its place: `sync` copies changed files from `api/app` into the container, and `rebuild` builds a new image when `requirements.txt` changes:

    ```bash
    cat > compose.override.yaml <<'EOF'
    # Development only: merged automatically by "docker compose up".
    services:
      api:
        command: ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
        develop:
          watch:
            - action: sync
              path: ./api/app
              target: /app/app
              ignore:
                - __pycache__/
            - action: rebuild
              path: ./api/requirements.txt
    EOF
    docker compose watch
    ```

    Compose builds the image, recreates `api` without the bind mount, starts the stack and prints `Watch enabled`. Leave this terminal running.
12. Open a second terminal: in the terminal panel, select **+** (**New Terminal**). In it, change the code and call the API:

    ```bash
    cd /workspaces/docker-lab/06-compose
    sed -i 's/"status": "ok"/"status": "ok, synced by watch"/' api/app/main.py
    sleep 5
    curl -s localhost:8080/api/health; echo
    ```

    The first terminal prints `Syncing service "api" after 2 changes were detected` (`sed -i` writes a new file and renames it, so the watcher sees two changes; the number varies with how a file is saved), and the answer says `ok, synced by watch` within seconds. You can also edit `api/app/main.py` in the editor and save; the effect is the same.
13. Check that there is no bind mount this time, then put the code back:

    ```bash
    docker compose exec api sh -c 'mount | grep /app/app || echo "no bind mount"'
    sed -i 's/"status": "ok, synced by watch"/"status": "ok"/' api/app/main.py
    ```

    It prints `no bind mount`: watch copied the file into the container's own filesystem. Go back to the first terminal and press **Ctrl+C** to stop watching (the containers keep running).

## 5. The production view

14. Compare the configuration with and without the override:

    ```bash
    diff <(docker compose -f compose.yaml config) <(docker compose config)
    ```

    Only the development settings differ: lines starting with `>` show the `develop` block and the `command` with `--reload`, which exist only when the override is merged. With `-f compose.yaml`, Compose reads that file alone.
15. Run the production view and check the command the API really runs:

    ```bash
    docker compose -f compose.yaml up -d
    docker inspect --format '{{json .Config.Cmd}}' shop-api-1
    ```

    It prints `["uvicorn","app.main:app","--host","0.0.0.0","--port","8000"]`: the image's own command, no `--reload`.
16. Commit your work. While the bind mount was in place, Python wrote `__pycache__` folders into `api/app`, so tell Git to ignore them first:

    ```bash
    cd /workspaces/docker-lab
    echo '__pycache__/' >> 06-compose/.gitignore
    git add 06-compose
    git commit -m "Lab 06: scaling, profiles, override and compose watch"
    git push
    ```

## Check your work

- With `--scale api=3`, the `host` in `/api/health` changed between the three replica IDs.
- `adminer` appeared only with `--profile debug`.
- A code edit showed up within seconds, first through the bind mount and then through `docker compose watch` with no bind mount.
- `docker compose -f compose.yaml config` had no `develop` block and no `--reload`.

## Clean up

```bash
cd /workspaces/docker-lab/06-compose
docker compose --profile debug down -v
docker image rm shop-api:06
docker ps -a
```

`docker ps -a` shows no containers from this lab. Keep the `06-compose` folder in your repository. Stop the Codespace when you take a break (**Code > Codespaces > ... > Stop codespace**); it keeps your files. Delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
