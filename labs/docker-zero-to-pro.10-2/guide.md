# Lab: Harden a Compose service and prove it

**Goal:** run the product API as a non-root user with a read-only filesystem, no Linux capabilities and no privilege escalation, prove each setting from inside the container, and see for yourself why mounting the Docker socket is dangerous.

**Where and cost:** your `docker-lab` Codespace (Docker Engine 29 and Docker Compose v5 through Docker-in-Docker). About 35 minutes. Nothing here costs money within the free monthly Codespaces allowance.

## Before you start

- Start your `docker-lab` Codespace and open a terminal.
- This lab builds its own copy of the API, so it does not depend on files from earlier labs.

## 1. Build the API as a non-root user

1. Create the folder, the app and its requirements:

   ```bash
   mkdir -p /workspaces/docker-lab/10-harden/app && cd /workspaces/docker-lab/10-harden
   cat > app/main.py <<'EOF'
   import os

   from fastapi import FastAPI

   app = FastAPI(title="Product API")

   PRODUCTS = [
       {"id": 1, "name": "Coffee mug", "price": 249},
       {"id": 2, "name": "Notebook", "price": 99},
       {"id": 3, "name": "Desk lamp", "price": 1299},
   ]


   @app.get("/health")
   def health():
       return {"status": "ok"}


   @app.get("/products")
   def products():
       return PRODUCTS


   @app.get("/version")
   def version():
       return {"version": os.getenv("APP_VERSION", "dev")}
   EOF
   printf 'fastapi==0.168.4\nuvicorn==0.58.0\n' > requirements.txt
   ```

2. See the default first. Official images run as root unless told otherwise:

   ```bash
   docker run --rm python:3.13-slim id
   ```

   It prints `uid=0(root) gid=0(root) groups=0(root)`.

3. Create a `Dockerfile` that adds an ordinary user and switches to it. The app files stay owned by root, so the app can read them but not change them:

   ```bash
   cat > Dockerfile <<'EOF'
   FROM python:3.13-slim
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt && pip uninstall -y pip
   COPY app ./app
   RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app
   USER app
   EXPOSE 8000
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
   EOF
   ```

4. Create a first, plain `compose.yaml`, start it and check the user:

   ```bash
   cat > compose.yaml <<'EOF'
   name: harden-lab

   services:
     api:
       build: .
       image: shop-api:hardened
       ports:
         - "8000:8000"
   EOF
   docker compose up -d --build
   sleep 2 && docker compose exec api id
   ```

   It prints `uid=10001(app) gid=10001(app) groups=10001(app)`. The API runs as a non-root user.

5. Look at what the container is still allowed to do:

   ```bash
   docker compose exec api grep -E 'CapEff|CapBnd|NoNewPrivs' /proc/1/status
   docker compose exec api touch /app/hacked && echo "write worked"
   ```

   `CapEff` (the capabilities the process uses now) is already all zeros, because a non-root user starts with none. But `CapBnd` (the bounding set, what the process could still gain) is `00000000a80425fb`, a default set of Linux capabilities, and `NoNewPrivs` is `0`, so a program with the setuid bit could raise its privileges. The `touch` fails with `Permission denied` because `/app` belongs to root, but other places in the filesystem may still be writable.

## 2. Harden the service

6. Replace `compose.yaml` with the hardened version. It also adds a `dashboard` service with the Docker socket mounted, which you will use in the next part to see the risk:

   ```bash
   cat > compose.yaml <<'EOF'
   name: harden-lab

   services:
     api:
       build: .
       image: shop-api:hardened
       ports:
         - "8000:8000"
       read_only: true
       tmpfs:
         - /tmp
       cap_drop:
         - ALL
       security_opt:
         - no-new-privileges:true

     dashboard:
       image: docker:cli
       command: ["sleep", "infinity"]
       volumes:
         - /var/run/docker.sock:/var/run/docker.sock
   EOF
   docker compose up -d
   ```

   Compose recreates `api` with the new settings and starts `dashboard`. What each setting does:

   - `read_only: true` mounts the container's root filesystem read-only.
   - `tmpfs: [/tmp]` gives the app one small writable folder in memory, for temporary files.
   - `cap_drop: [ALL]` removes every Linux capability, even from the bounding set.
   - `no-new-privileges:true` stops any process from gaining privileges through setuid programs.

## 3. Prove every setting

7. The API still serves requests:

   ```bash
   until curl -sf localhost:8000/health; do sleep 1; done
   ```

   It prints `{"status":"ok"}`.

8. Writing to the filesystem fails, writing to `/tmp` works:

   ```bash
   docker compose exec api touch /hacked
   docker compose exec api touch /app/hacked
   docker compose exec api sh -c 'touch /tmp/ok && ls -l /tmp/ok'
   ```

   The first two print `touch: cannot touch ...: Read-only file system`. The third lists `/tmp/ok`.

9. The container has no capabilities and cannot gain privileges:

   ```bash
   docker compose exec api grep -E 'Cap(Inh|Prm|Eff|Bnd|Amb)|NoNewPrivs' /proc/1/status
   ```

   All five `Cap...` lines are `0000000000000000`, and `NoNewPrivs` is `1`. (Tools such as `capsh --print` show the same thing in words, but they are not in the slim image; `/proc/1/status` is always there.)

## 4. See why the socket mount is dangerous

10. The `dashboard` container only has the Docker client and the socket. Ask it what is running:

    ```bash
    docker compose exec dashboard docker ps --format '{{.Names}}'
    ```

    It lists every container on the engine, including `harden-lab-api-1` and itself.

11. Now ask it to start a container. It is not limited to its own:

    ```bash
    docker compose exec dashboard docker run --rm alpine echo "hello from a container the dashboard started"
    docker compose exec dashboard docker run --rm -v /:/host:ro alpine cat /host/etc/hostname
    ```

    The first prints the message: the dashboard started a new container through the host's daemon. The second mounts the engine host's root filesystem (read-only here, on purpose) and prints its host name. Nothing stopped either request. An attacker who breaks into a container with the socket could just as easily start a privileged container with write access to `/` and take over the host. This is why the socket is treated like a root password.

## 5. Remove the socket and commit

12. Remove the `dashboard` service and its socket mount, and apply the change:

    ```bash
    cat > compose.yaml <<'EOF'
    name: harden-lab

    services:
      api:
        build: .
        image: shop-api:hardened
        ports:
          - "8000:8000"
        read_only: true
        tmpfs:
          - /tmp
        cap_drop:
          - ALL
        security_opt:
          - no-new-privileges:true
    EOF
    docker compose up -d --remove-orphans
    docker compose ps
    ```

    `--remove-orphans` removes the `dashboard` container, which is no longer in the file. `docker compose ps` lists only `api`.

13. Commit the hardened files:

    ```bash
    git add . && git commit -m "Lab 10: harden the API service" && git push
    ```

## Check your work

- `curl -s localhost:8000/health` returns `{"status":"ok"}` from the hardened API.
- `touch /hacked` inside `api` fails with `Read-only file system`.
- `/proc/1/status` in `api` shows all capability sets as zeros and `NoNewPrivs: 1`.
- You saw a container with the socket mounted list containers and start new ones, and the final `compose.yaml` has no socket mount.

## Clean up

```bash
docker compose down
docker image rm shop-api:hardened docker:cli
```

Keep the `10-harden` folder in your repository. Stop the Codespace when you take a break; it keeps your files. Delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
