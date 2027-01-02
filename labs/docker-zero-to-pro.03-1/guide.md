# Lab: Containerize a Python API with your first Dockerfile

**Goal:** write a small FastAPI product API, package it with a Dockerfile using `FROM`, `WORKDIR`, `COPY`, `RUN` and `CMD`, build and run it with a published port, read its layers with `docker history`, then break the port binding on purpose and fix it.

**Where and cost:** your `docker-lab` Codespace (Docker Engine 29 in the browser). Nothing to install and no card needed; it runs within the free monthly Codespaces allowance. About 30 minutes.

## Before you start

- Open your `docker-lab` Codespace and a terminal (**Terminal > New Terminal**).
- Create this lab's folder:

  ```bash
  mkdir -p /workspaces/docker-lab/03-dockerfile/app && cd /workspaces/docker-lab/03-dockerfile
  ```

## 1. Write the API

1. Create the application, a tiny product catalogue with two endpoints:

   ```bash
   cat > app/main.py <<'EOF'
   from fastapi import FastAPI

   app = FastAPI(title="Product API")

   PRODUCTS = [
       {"id": 1, "name": "Coffee mug", "price": 8.50},
       {"id": 2, "name": "Notebook", "price": 4.25},
       {"id": 3, "name": "Desk lamp", "price": 23.00},
   ]


   @app.get("/health")
   def health():
       return {"status": "ok"}


   @app.get("/products")
   def list_products():
       return PRODUCTS
   EOF
   ```

2. List the two packages it needs with exact versions, so every build installs the same FastAPI and uvicorn:

   ```bash
   cat > requirements.txt <<'EOF'
   fastapi==0.168.4
   uvicorn==0.58.0
   EOF
   ```

   FastAPI is the web framework; uvicorn is the server that runs it. You don't need Python installed in the Codespace: everything runs inside the image.

## 2. Write the Dockerfile, build and run

3. Create the Dockerfile:

   ```bash
   cat > Dockerfile <<'EOF'
   FROM python:3.13-slim

   WORKDIR /app

   COPY . .

   RUN pip install --no-cache-dir -r requirements.txt

   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
   EOF
   ```

   `FROM` starts from a small Debian image with Python 3.13. `WORKDIR` makes `/app` the working folder. `COPY . .` copies this folder (the build context) into it. `RUN` installs the packages at build time. `CMD`, in exec form, starts uvicorn on all interfaces (`0.0.0.0`) and port 8000 every time a container starts.
4. Build the image with two tags:

   ```bash
   docker build -t shop-api:0.1 -t shop-api:dev .
   ```

   The output lists steps such as `[1/4] FROM docker.io/library/python:3.13-slim`, `[2/4] WORKDIR /app`, `[3/4] COPY . .` and `[4/4] RUN pip install ...`, then `naming to docker.io/library/shop-api:0.1` and `shop-api:dev`. The first build takes a little while because it downloads the base image and the packages.
5. Check the image:

   ```bash
   docker images shop-api
   ```

   Both tags are listed with the same image ID.
6. Run it in the background, publishing port 8000:

   ```bash
   docker run -d --name api -p 8000:8000 shop-api:0.1
   until docker logs api 2>&1 | grep -q 'Uvicorn running'; do sleep 1; done
   docker logs api
   ```

   The logs end with `Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)`.

## 3. Call the API

7. From the terminal:

   ```bash
   curl -s localhost:8000/health
   curl -s localhost:8000/products
   ```

   The first prints `{"status":"ok"}`. The second prints the JSON list: `[{"id":1,"name":"Coffee mug","price":8.5},{"id":2,"name":"Notebook","price":4.25},{"id":3,"name":"Desk lamp","price":23.0}]`.
8. From the browser: open the **Ports** tab in the bottom panel, find port **8000** (select **Forward a Port** and type `8000` if it isn't listed), hover over the **Forwarded Address** and select the globe icon (**Open in Browser**). Add `/products` to the end of the address in the new tab: the same JSON list appears. Try `/docs` too: FastAPI's interactive documentation lists both endpoints.

## 4. Read the layers

9. Show the image's history:

   ```bash
   docker history shop-api:0.1
   ```

   The newest layers are at the top. Match them to your instructions:

   | `CREATED BY` starts with | Instruction | `SIZE` |
   |---|---|---|
   | `CMD ["uvicorn" "app.main:app" ...` | `CMD` | `0B`: metadata only |
   | `RUN /bin/sh -c pip install --no-cache-dir...` | `RUN` | About 29 MB: the installed packages |
   | `COPY . . # buildkit` | `COPY` | A few kB: your files |
   | `WORKDIR /app` | `WORKDIR` | A few kB: the new folder |

   Every line below those belongs to `python:3.13-slim` itself, down to its own `CMD ["python3"]` and the Debian base. Notice that `RUN` lines show the shell form `/bin/sh -c`, because `RUN` with a plain string runs in a shell.

## 5. Break it, then fix it

10. Change the server to listen on `127.0.0.1` only, rebuild as a new tag and run it on another port:

    ```bash
    sed -i 's/0\.0\.0\.0/127.0.0.1/' Dockerfile
    grep CMD Dockerfile
    docker build -t shop-api:0.2-broken .
    docker run -d --name api-broken -p 8001:8000 shop-api:0.2-broken
    sleep 2
    curl -sS localhost:8001/products
    ```

    `grep` shows `"--host", "127.0.0.1"`. The build reinstalls the packages, because `COPY . .` copies the Dockerfile too, so its change invalidated that layer and every layer after it (you'll fix that in the next lab). Then `curl` fails with `Recv failure: Connection reset by peer`.
11. Find out why. The container is running, and the app works from inside:

    ```bash
    docker ps --filter name=api-broken
    docker logs api-broken
    docker exec api-broken python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/health').read())"
    ```

    The status is `Up`, the log says `Uvicorn running on http://127.0.0.1:8000`, and the request from inside prints `b'{"status":"ok"}'`. Traffic from the published port arrives on the container's network interface, not on its loopback address, so a server bound to `127.0.0.1` never sees it.
12. Fix the Dockerfile and rebuild:

    ```bash
    docker rm -f api-broken
    sed -i 's/127\.0\.0\.1/0.0.0.0/' Dockerfile
    docker build -t shop-api:0.2 .
    docker run -d --name api-fixed -p 8001:8000 shop-api:0.2
    sleep 2
    curl -s localhost:8001/products
    ```

    The JSON list comes back on port 8001.
13. Commit the lab:

    ```bash
    cd /workspaces/docker-lab
    git add 03-dockerfile
    git commit -m "Docker lab: first Dockerfile for the product API"
    git push
    ```

## Check your work

- `curl localhost:8000/products` returns the JSON list from your `api` container.
- You can name the instruction behind each of the top four layers in `docker history shop-api:0.1`.
- You saw `Connection reset by peer` with `127.0.0.1` and the list again after switching back to `0.0.0.0`.

## Clean up

- Remove this lab's containers and the broken image:

  ```bash
  docker rm -f api api-fixed
  docker rmi shop-api:0.2-broken
  docker ps -a
  ```

  `docker ps -a` is empty. Keep the `03-dockerfile` folder and the `shop-api` images: the next lab speeds up this same Dockerfile.
- Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
