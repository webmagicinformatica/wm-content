# Lab: An API and PostgreSQL that find each other by name and keep their data

**Goal:** connect a small FastAPI product API to PostgreSQL by the name `db` on a user-defined network, prove that the products survive a database container replacement when they live in a named volume, watch them disappear without one, and try a bind mount and a tmpfs mount.

**Where and cost:** your `docker-lab` Codespace (Docker Engine 29, Docker Compose v5). About 35 minutes, within the free monthly Codespaces allowance.

## Before you start

- Open your `docker-lab` repository on GitHub and start its Codespace from **Code > Codespaces** (pick the existing one, or **Create codespace on main** if you deleted it).
- In the terminal, check that Docker answers: `docker ps` prints a header line and no error.
- Make sure nothing from an earlier lab is still using port 8000 or 8080: `docker ps` should list no containers.

## 1. Create the API

1. Make the lab folder and the API's files:

   ```bash
   mkdir -p /workspaces/docker-lab/05-network-storage/api/app
   cd /workspaces/docker-lab/05-network-storage
   ```

   ```bash
   cat > api/requirements.txt <<'EOF'
   fastapi==0.168.4
   uvicorn==0.58.0
   psycopg[binary]==3.3.11
   redis==8.2.1
   EOF
   touch api/app/__init__.py
   ```

2. Create `api/app/main.py`. With `DATABASE_URL` set it stores products in PostgreSQL (and creates the table on first use); without it, it keeps a small list in memory:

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

3. Add the Dockerfile and a `.dockerignore`, then build the image:

   ```bash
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
   docker build -t shop-api:05 api
   ```

   Near the end, the build output shows `naming to docker.io/library/shop-api:05 done`.

## 2. The default bridge has no names

4. Start two small containers on the default bridge network and try to reach one from the other by name:

   ```bash
   docker run -d --name box-a alpine sleep 600
   docker run -d --name box-b alpine sleep 600
   docker exec box-a ping -c 1 box-b
   ```

   You get `ping: bad address 'box-b'`: the default bridge has no name resolution between containers.
5. Try the address instead:

   ```bash
   B_IP=$(docker inspect --format '{{.NetworkSettings.Networks.bridge.IPAddress}}' box-b)
   echo "$B_IP"
   docker exec box-a ping -c 1 "$B_IP"
   docker rm -f box-a box-b
   ```

   An address such as `172.17.0.3` works, and `64 bytes from ...` comes back. Addresses work; names don't, and addresses change when containers are replaced.

## 3. A user-defined network, PostgreSQL and a named volume

6. Create the network and the volume, and start PostgreSQL on them as `db`:

   ```bash
   docker network create shopnet
   docker volume create pgdata
   docker run -d --name db --network shopnet \
     -v pgdata:/var/lib/postgresql \
     -e POSTGRES_USER=shop -e POSTGRES_PASSWORD=example -e POSTGRES_DB=shop \
     postgres:18
   until docker exec db pg_isready -h localhost -U shop -d shop; do sleep 1; done
   ```

   The loop prints `no response` a few times, then `localhost:5432 - accepting connections`. The password `example` is only for this lab.
7. Start the API on the same network. It finds the database by the name `db`:

   ```bash
   docker run -d --name api --network shopnet -p 8000:8000 \
     -e DATABASE_URL=postgresql://shop:example@db:5432/shop \
     shop-api:05
   until curl -s localhost:8000/health; do sleep 1; done; echo
   ```

   After a second or two the loop prints `{"status":"ok","host":"..."}`: the API is up. Note the port in `DATABASE_URL`: 5432, PostgreSQL's port **inside** its container. The database has no published port at all, because only the API needs it.

## 4. Look at the DNS from inside

8. Ask the API container what `db` means and who answers the question:

   ```bash
   docker exec api getent hosts db
   docker exec api cat /etc/resolv.conf
   ```

   The first prints an address such as `172.18.0.2      db`. The second contains `nameserver 127.0.0.11`: Docker's embedded DNS server, which only containers on user-defined networks use.

## 5. Add products and replace the database

9. Add two products and list them:

   ```bash
   curl -s -X POST localhost:8000/products -H 'Content-Type: application/json' -d '{"name": "Coffee mug", "price": 8.5}'
   curl -s -X POST localhost:8000/products -H 'Content-Type: application/json' -d '{"name": "Notebook", "price": 4}'
   curl -s localhost:8000/products; echo
   ```

   The list shows `[{"id":1,"name":"Coffee mug","price":8.5},{"id":2,"name":"Notebook","price":4.0}]`. You can also open port 8000 from the **Ports** tab and add `/products` to the address in the browser.
10. Remove the database container completely and start a new one with the same volume:

    ```bash
    docker rm -f db
    docker run -d --name db --network shopnet \
      -v pgdata:/var/lib/postgresql \
      -e POSTGRES_USER=shop -e POSTGRES_PASSWORD=example -e POSTGRES_DB=shop \
      postgres:18
    until docker exec db pg_isready -h localhost -U shop -d shop; do sleep 1; done
    curl -s localhost:8000/products; echo
    ```

    Both products are still there. The container is new, but the data lived in `pgdata`. The API didn't need a restart either: `db` now points to the new container's address.

## 6. The same without a volume

11. Replace the database again, this time with no `-v`:

    ```bash
    docker rm -f db
    docker run -d --name db --network shopnet \
      -e POSTGRES_USER=shop -e POSTGRES_PASSWORD=example -e POSTGRES_DB=shop \
      postgres:18
    until docker exec db pg_isready -h localhost -U shop -d shop; do sleep 1; done
    curl -s -X POST localhost:8000/products -H 'Content-Type: application/json' -d '{"name": "Desk lamp", "price": 19.99}'
    curl -s localhost:8000/products; echo
    ```

    The list holds only the `Desk lamp`: a fresh, empty database. (`pgdata` still holds the old products; nothing uses it now.)
12. See where this container's data went, then replace it once more:

    ```bash
    docker inspect --format '{{range .Mounts}}{{.Type}} {{.Name}}{{end}}' db
    docker rm -f -v db
    docker run -d --name db --network shopnet \
      -e POSTGRES_USER=shop -e POSTGRES_PASSWORD=example -e POSTGRES_DB=shop \
      postgres:18
    until docker exec db pg_isready -h localhost -U shop -d shop; do sleep 1; done
    curl -s localhost:8000/products; echo
    ```

    `inspect` shows `volume` and a long random name: the postgres image declares a volume, so Docker made an **anonymous volume**. `docker rm -v` deleted it with the container, and the list is now `[]`. The `Desk lamp` is gone for good.

## 7. A bind mount and a tmpfs mount

13. Serve a page from a host folder with a read-only bind mount, then change it on the host:

    ```bash
    mkdir -p site
    echo '<h1>Shop is open</h1>' > site/index.html
    docker run -d --name site -p 8080:80 -v "$PWD/site":/usr/share/nginx/html:ro nginx:1.30
    sleep 2
    curl -s localhost:8080
    echo '<h1>Shop is closed for lunch</h1>' > site/index.html
    curl -s localhost:8080
    docker exec site touch /usr/share/nginx/html/test
    ```

    The second `curl` shows the new text at once: the container reads your folder directly. The `touch` fails with `Read-only file system` because of `:ro`.
14. Write to a tmpfs mount, which lives only in memory:

    ```bash
    docker run --rm --mount type=tmpfs,dst=/scratch,tmpfs-size=16m alpine \
      sh -c 'echo temp-token > /scratch/token; df -h /scratch; cat /scratch/token'
    docker run --rm --mount type=tmpfs,dst=/scratch alpine ls /scratch
    ```

    `df` shows a `tmpfs` filesystem of `16.0M`, and the file is readable. The second container's `/scratch` is empty: tmpfs is never shared and never written to disk.
15. Commit your files:

    ```bash
    cd /workspaces/docker-lab
    git add 05-network-storage
    git commit -m "Lab 05: networks and volumes"
    git push
    ```

## Check your work

- `docker exec api getent hosts db` printed an address, and `/etc/resolv.conf` showed `nameserver 127.0.0.11`: the API reaches PostgreSQL by the name `db`.
- After `docker rm -f db` and a new container with `-v pgdata:/var/lib/postgresql`, the products were still listed.
- Without the named volume, the products were lost when the container was replaced.
- The bind-mounted page changed when you edited `site/index.html`, and the tmpfs file existed only in its own container.

## Clean up

Remove everything this lab created (the next lab starts its own stack with Docker Compose):

```bash
docker rm -f -v api db site
docker network rm shopnet
docker volume rm pgdata
docker image rm shop-api:05
docker ps -a
```

`docker ps -a` should show no containers from this lab. Keep the `05-network-storage` folder in your repository. Stop the Codespace when you take a break (**Code > Codespaces > ... > Stop codespace**); it keeps your files. Delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
