# Lab: The whole shop stack in one compose.yaml

**Goal:** describe an nginx web front end, a FastAPI product API, PostgreSQL and Redis in one `compose.yaml`, start them in the right order with a healthcheck, use `exec` and `run --rm`, and prove that the data survives `down` and `up` but not `down -v`.

**Where and cost:** your `docker-lab` Codespace (Docker Engine 29, Docker Compose v5). About 40 minutes, within the free monthly Codespaces allowance.

## Before you start

- Open your `docker-lab` Codespace (**Code > Codespaces** on the repository page).
- Check that nothing is left from earlier labs: `docker ps` shows no containers. If some are running, remove them with the clean-up commands of their lab.
- Check Compose: `docker compose version` prints `Docker Compose version v5.8.x`.

## 1. The API

1. Create the folders:

   ```bash
   mkdir -p /workspaces/docker-lab/06-compose/api/app /workspaces/docker-lab/06-compose/web
   cd /workspaces/docker-lab/06-compose
   ```

2. Create the API's packages, Dockerfile and `.dockerignore`:

   ```bash
   cat > api/requirements.txt <<'EOF'
   fastapi==0.168.4
   uvicorn==0.58.0
   psycopg[binary]==3.3.11
   redis==8.2.1
   EOF
   touch api/app/__init__.py
   cat > api/Dockerfile <<'EOF'
   FROM python:3.13-slim
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   COPY app/ app/
   EXPOSE 8000
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
   EOF
   printf '__pycache__/\n*.pyc\n.venv/\n.env\n' > api/.dockerignore
   ```

3. Create `api/app/main.py`. It stores products in PostgreSQL when `DATABASE_URL` is set, counts visits in Redis when `REDIS_URL` is set, and reports which container answered:

   ```bash
   cat > api/app/main.py <<'EOF'
   import os
   import socket

   import psycopg
   import redis
   from fastapi import FastAPI
   from pydantic import BaseModel

   app = FastAPI(title="Shop API")

   DATABASE_URL = os.getenv("DATABASE_URL", "")
   REDIS_URL = os.getenv("REDIS_URL", "")

   # Used when no DATABASE_URL is set, so the API also runs on its own.
   MEMORY = [
       {"id": 1, "name": "Coffee mug", "price": 8.5},
       {"id": 2, "name": "Notebook", "price": 4.0},
   ]


   class Product(BaseModel):
       name: str
       price: float


   def db():
       conn = psycopg.connect(DATABASE_URL, autocommit=True)
       conn.execute(
           "CREATE TABLE IF NOT EXISTS products ("
           "id SERIAL PRIMARY KEY, name TEXT NOT NULL, price NUMERIC(10,2) NOT NULL)"
       )
       return conn


   @app.get("/health")
   def health():
       return {"status": "ok", "host": socket.gethostname()}


   @app.get("/products")
   def list_products():
       if not DATABASE_URL:
           return MEMORY
       with db() as conn:
           rows = conn.execute("SELECT id, name, price FROM products ORDER BY id").fetchall()
       return [{"id": r[0], "name": r[1], "price": float(r[2])} for r in rows]


   @app.post("/products", status_code=201)
   def add_product(p: Product):
       if not DATABASE_URL:
           item = {"id": len(MEMORY) + 1, "name": p.name, "price": p.price}
           MEMORY.append(item)
           return item
       with db() as conn:
           row = conn.execute(
               "INSERT INTO products (name, price) VALUES (%s, %s) RETURNING id",
               (p.name, p.price),
           ).fetchone()
       return {"id": row[0], "name": p.name, "price": p.price}


   @app.get("/visits")
   def visits():
       if not REDIS_URL:
           return {"visits": None}
       count = redis.Redis.from_url(REDIS_URL).incr("visits")
       return {"visits": count, "host": socket.gethostname()}
   EOF
   ```

## 2. The web front end

4. Create the nginx configuration. It serves the page and passes every request under `/api/` to the `api` service. The `resolver` line makes nginx ask Docker's DNS for `api` again every few seconds, so it notices when API containers are replaced:

   ```bash
   cat > web/nginx.conf <<'EOF'
   server {
       listen 80;

       # Docker's embedded DNS: look up "api" again every few seconds,
       # so new or replaced API containers are found.
       resolver 127.0.0.11 valid=5s;
       set $api_upstream http://api:8000;

       location / {
           root /usr/share/nginx/html;
           index index.html;
       }

       location /api/ {
           rewrite ^/api/(.*)$ /$1 break;
           proxy_pass $api_upstream;
       }
   }
   EOF
   ```

5. Create the page. It loads the products and the visit count from the API:

   ```bash
   cat > web/index.html <<'EOF'
   <!doctype html>
   <html lang="en">
   <head>
     <meta charset="utf-8">
     <meta name="viewport" content="width=device-width, initial-scale=1">
     <title>Shop</title>
     <style>
       body { font-family: system-ui, sans-serif; max-width: 40rem; margin: 2rem auto; padding: 0 1rem; }
       li { margin: 0.3rem 0; }
       .muted { color: #666; font-size: 0.9rem; }
     </style>
   </head>
   <body>
     <h1>Shop</h1>
     <ul id="products"><li>Loading...</li></ul>
     <p class="muted" id="visits"></p>
     <script>
       fetch("/api/products").then(r => r.json()).then(items => {
         const list = document.getElementById("products");
         list.innerHTML = items.length ? "" : "<li>No products yet.</li>";
         for (const p of items) {
           const li = document.createElement("li");
           li.textContent = p.name + ": " + p.price.toFixed(2);
           list.appendChild(li);
         }
       });
       fetch("/api/visits").then(r => r.json()).then(v => {
         document.getElementById("visits").textContent =
           "Visits: " + v.visits + " (served by " + v.host + ")";
       });
     </script>
   </body>
   </html>
   EOF
   ```

## 3. compose.yaml

6. Create the Compose file:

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

   volumes:
     db-data:
   EOF
   ```

   What to notice: only `web` publishes a port; the others are reached by service name on the project's network. `db-data` is a named volume for the database. The API waits for `db` to be **healthy**, not just started. `${DB_PASSWORD:-example}` uses `example` unless you set `DB_PASSWORD` (fine for a lab, never for production).
7. Check the file before running anything:

   ```bash
   docker compose config
   ```

   It prints the final configuration with the password filled in as `example` in both places. A typo or a bad indent would show an error here instead.

## 4. Start the stack and look at it

8. Build and start everything in the background:

   ```bash
   docker compose up -d --build
   ```

   Watch the order in the output: `shop-db-1` and `shop-cache-1` start, then `shop-db-1 Waiting` and `shop-db-1 Healthy`, and only then `shop-api-1 Started` and `shop-web-1 Started`.
9. Check the containers and the API's logs:

   ```bash
   until docker compose logs api 2>/dev/null | grep -q 'Uvicorn running'; do sleep 1; done
   docker compose ps
   docker compose logs api
   ```

   `ps` shows four containers `Up`, with `(healthy)` for `shop-db-1` and `0.0.0.0:8080->80/tcp` only for `shop-web-1`. The log ends with `Uvicorn running on http://0.0.0.0:8000`.
10. Wait until the API answers through nginx, then add products through the front end's `/api/` path and read them back:

    ```bash
    until curl -sf localhost:8080/api/health > /dev/null; do sleep 1; done
    curl -s -X POST localhost:8080/api/products -H 'Content-Type: application/json' -d '{"name": "Coffee mug", "price": 8.5}'
    curl -s -X POST localhost:8080/api/products -H 'Content-Type: application/json' -d '{"name": "Notebook", "price": 4}'
    curl -s localhost:8080/api/products; echo
    ```

    The loop waits while uvicorn starts (nginx answers `502 Bad Gateway` until then). The list shows both products. The request went from nginx to the API by the name `api`, and from the API to PostgreSQL by the name `db`.
11. Open the site: in the **Ports** tab, find port **8080** and click the globe icon (**Open in Browser**). The page lists the two products and `Visits: 1 (served by ...)`. Refresh it and the counter goes up: Redis is counting.

## 5. exec and run --rm

12. Open a database client inside the running database container with `exec`:

    ```bash
    docker compose exec db psql -U shop -d shop -c 'SELECT id, name, price FROM products;'
    ```

    It prints a table with `Coffee mug` and `Notebook` and `(2 rows)`.
13. Run one-off commands in **new** containers with `run --rm`:

    ```bash
    docker compose run --rm api python -c 'import os; print(os.environ["DATABASE_URL"])'
    docker compose run --rm cache redis-cli -h cache get visits
    docker compose ps -a
    ```

    The first prints `postgresql://shop:example@db:5432/shop`: the one-off container got the service's environment. The second prints the visit count from the running Redis (an empty line if you skipped the browser step). `ps -a` still lists only the four service containers, because `--rm` removed the one-off ones.

## 6. down, up and down -v

14. Stop and remove the stack, but keep the volume:

    ```bash
    docker compose down
    docker volume ls
    ```

    `down` removes the containers and the network `shop_default`. `docker volume ls` still lists `shop_db-data`.
15. Start it again and check the products:

    ```bash
    docker compose up -d
    until curl -sf localhost:8080/api/health > /dev/null; do sleep 1; done
    curl -s localhost:8080/api/products; echo
    ```

    Both products are back, because the new database container mounted the same volume. (The visit count started again from 1: Redis had no volume.)
16. Now remove everything, including the volume, and start once more:

    ```bash
    docker compose down -v
    docker compose up -d
    until curl -sf localhost:8080/api/health > /dev/null; do sleep 1; done
    curl -s localhost:8080/api/products; echo
    ```

    `down -v` prints `Volume shop_db-data Removed`. After the new `up`, the list is `[]`: the products are gone for good.
17. Commit your work. The next lab continues in this folder:

    ```bash
    cd /workspaces/docker-lab
    git add 06-compose
    git commit -m "Lab 06: shop stack in compose.yaml"
    git push
    ```

## Check your work

- The page on port 8080 showed products that the API read from PostgreSQL, and a visit count from Redis.
- `docker compose up` waited for `shop-db-1 Healthy` before starting the API.
- After `down` and `up`, the products were still there; after `down -v`, they were gone.

## Clean up

Stop the stack but keep the files, because the next lab builds on `06-compose`:

```bash
cd /workspaces/docker-lab/06-compose
docker compose down -v
docker compose ps -a
```

`ps -a` shows no containers. Keep the `shop-api:06` image and the folder. Stop the Codespace when you take a break (**Code > Codespaces > ... > Stop codespace**); it keeps your files. Delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
