# Lab: Find a slow container and a memory leak

**Goal:** run a deliberately faulty API under load, catch CPU throttling in `docker stats` and `cpu.stat`, watch a memory leak end in an OOM kill (exit code 137) in `docker events` and `docker inspect`, diagnose a DNS mistake with a netshoot sidecar, then fix the code and the configuration and prove the service stays steady.

**Where and cost:** your `docker-lab` Codespace (Docker Engine 29 and Docker Compose v5 through Docker-in-Docker). About 40 minutes. Nothing here costs money within the free monthly Codespaces allowance.

## Before you start

- Start your `docker-lab` Codespace. You will use **two terminals**: open the second one with the **+** button in the terminal panel (or **Terminal > New Terminal**).
- `docker version` shows Engine 29.x.

## 1. Build the faulty stack

1. Create the folder and the API. It has three bugs on purpose: `/report` is CPU-heavy, it keeps about 4 MB in memory on every call, and the cache host name in the configuration is misspelled.

   ```bash
   mkdir -p /workspaces/docker-lab/11-debug/app && cd /workspaces/docker-lab/11-debug
   cat > app/main.py <<'EOF'
   import hashlib
   import os
   import socket

   from fastapi import FastAPI

   app = FastAPI(title="Product API")

   PRODUCTS = [
       {"id": 1, "name": "Coffee mug", "price": 249},
       {"id": 2, "name": "Notebook", "price": 99},
       {"id": 3, "name": "Desk lamp", "price": 1299},
   ]

   # Deliberate bug for the lab: every report is kept in memory and never released.
   _report_history = []


   @app.get("/health")
   def health():
       return {"status": "ok"}


   @app.get("/products")
   def products():
       return PRODUCTS


   @app.get("/report")
   def report():
       # CPU work: hash a block of data many times (stands in for a heavy query).
       digest = b"shop"
       for _ in range(100_000):
           digest = hashlib.sha256(digest).digest()
       # The leak: about 4 MB kept per request.
       _report_history.append(b"x" * (4 * 1024 * 1024))
       return {"products": len(PRODUCTS), "digest": digest.hex()[:12]}


   @app.get("/cache-check")
   def cache_check():
       host = os.getenv("CACHE_HOST", "cache")
       try:
           with socket.create_connection((host, 6379), timeout=2):
               return {"cache": host, "reachable": True}
       except OSError as err:
           return {"cache": host, "reachable": False, "error": str(err)}
   EOF
   printf 'fastapi==0.168.4\nuvicorn==0.58.0\n' > requirements.txt
   ```

2. Create the `Dockerfile` (non-root, as in the hardening lab):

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

3. Create `compose.yaml` with tight limits: a quarter of a CPU and 128 MB of memory, then start the stack:

   ```bash
   cat > compose.yaml <<'EOF'
   name: debug-lab

   services:
     api:
       build: .
       image: shop-api:debug
       ports:
         - "8000:8000"
       environment:
         CACHE_HOST: cahce
       deploy:
         resources:
           limits:
             cpus: "0.25"
             memory: 128M
             pids: 100

     cache:
       image: redis:8-alpine
   EOF
   docker compose up -d --build
   ```

4. Wait for the API, then check it answers:

   ```bash
   until curl -sf localhost:8000/health >/dev/null; do sleep 1; done
   curl -s localhost:8000/report
   ```

   With only a quarter of a CPU the API takes a few seconds to start. It prints `{"products":3,"digest":"..."}`.

## 2. Find the slow container

5. In the **second terminal**, start a live view:

   ```bash
   docker stats debug-lab-api-1
   ```

6. In the **first terminal**, read the throttling counters, send ten requests at once, and read them again:

   ```bash
   cd /workspaces/docker-lab/11-debug
   docker compose exec api sh -c 'cat /sys/fs/cgroup/cpu.stat 2>/dev/null || cat /sys/fs/cgroup/cpu/cpu.stat'
   for i in $(seq 1 10); do curl -s -o /dev/null -w "%{time_total}s\n" localhost:8000/report & done; wait
   docker compose exec api sh -c 'cat /sys/fs/cgroup/cpu.stat 2>/dev/null || cat /sys/fs/cgroup/cpu/cpu.stat'
   ```

   Each request takes a few seconds instead of a fraction of one. In the second terminal, `CPU %` sits near `25%` and goes no higher, even though the Codespace has CPU to spare. In `cpu.stat`, `nr_throttled` has jumped by about as much as `nr_periods`: in almost every period the container wanted more than its quota and had to wait. That is throttling, and it explains the slowness. (The first command reads the cgroup v2 file; the fallback after `||` is for hosts that still use cgroup v1.)

## 3. Catch the memory leak

7. Stop `docker stats` with Ctrl+C in the second terminal and replace it with an event stream for the API container:

   ```bash
   docker events --filter container=debug-lab-api-1 --format '{{.Action}} exitCode={{.Actor.Attributes.exitCode}}'
   ```

8. In the first terminal, send requests one after another:

   ```bash
   for i in $(seq 1 40); do curl -s -o /dev/null -w "%{http_code} " localhost:8000/report; done; echo
   ```

   The first dozen or so print `200` (the requests in step 6 already filled part of the memory). Then the output changes to `000`: the API has stopped answering. In the second terminal, two events appear: `oom exitCode=<no value>` and then `die exitCode=137`.

9. Confirm the cause:

   ```bash
   docker inspect -f 'status={{.State.Status}} oomkilled={{.State.OOMKilled}} exit={{.State.ExitCode}}' debug-lab-api-1
   ```

   It prints `status=exited oomkilled=true exit=137`. Had you watched `docker stats` during the loop, `MEM USAGE` would have climbed by about 4 MB per request towards `128MiB` and never come down: the signature of a leak. Stop `docker events` with Ctrl+C.

## 4. Diagnose the DNS mistake with netshoot

10. Start the API again and ask it to reach the cache:

    ```bash
    docker compose up -d
    until curl -sf localhost:8000/health >/dev/null; do sleep 1; done
    curl -s localhost:8000/cache-check; echo
    ```

    It returns `"reachable":false` with `Name or service not known`.

11. The image has no network tools, so attach a netshoot sidecar to the API's network namespace:

    ```bash
    docker run --rm -it --network container:debug-lab-api-1 nicolaka/netshoot
    ```

    Inside the netshoot shell, run:

    ```bash
    grep nameserver /etc/resolv.conf
    dig cahce | grep status
    dig +short cache
    nc -zv -w 2 cache 6379
    exit
    ```

    The resolver is Docker's embedded DNS at `127.0.0.11`. `cahce` returns `status: NXDOMAIN` (the name does not exist; some networks report `SERVFAIL`). `cache` resolves to an address, and `nc` reports `Connection to cache ... 6379 port [tcp/redis] succeeded`. The network is fine: the configuration has a typo.

## 5. Fix it and prove it

12. Remove the leak. Replace `app/main.py` with the fixed version, which no longer keeps a history:

    ```bash
    cat > app/main.py <<'EOF'
    import hashlib
    import os
    import socket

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


    @app.get("/report")
    def report():
        # CPU work: hash a block of data many times (stands in for a heavy query).
        digest = b"shop"
        for _ in range(100_000):
            digest = hashlib.sha256(digest).digest()
        return {"products": len(PRODUCTS), "digest": digest.hex()[:12]}


    @app.get("/cache-check")
    def cache_check():
        host = os.getenv("CACHE_HOST", "cache")
        try:
            with socket.create_connection((host, 6379), timeout=2):
                return {"cache": host, "reachable": True}
        except OSError as err:
            return {"cache": host, "reachable": False, "error": str(err)}
    EOF
    ```

13. Fix the configuration: the right host name, a full CPU, 256 MB with a 64 MB reservation, a restart policy and log rotation for both services:

    ```bash
    cat > compose.yaml <<'EOF'
    name: debug-lab

    services:
      api:
        build: .
        image: shop-api:debug
        ports:
          - "8000:8000"
        environment:
          CACHE_HOST: cache
        restart: unless-stopped
        deploy:
          resources:
            limits:
              cpus: "1.0"
              memory: 256M
              pids: 100
            reservations:
              memory: 64M
        logging:
          driver: json-file
          options:
            max-size: "10m"
            max-file: "3"

      cache:
        image: redis:8-alpine
        restart: unless-stopped
        logging:
          driver: json-file
          options:
            max-size: "10m"
            max-file: "3"
    EOF
    docker compose up -d --build
    ```

14. Prove it. Check the cache, then run two batches of 100 requests and compare memory after each:

    ```bash
    sleep 2 && curl -s localhost:8000/cache-check; echo
    for round in 1 2; do
      for i in $(seq 1 100); do curl -s -o /dev/null localhost:8000/report; done
      docker stats --no-stream --format '{{.Name}}  CPU {{.CPUPerc}}  MEM {{.MemUsage}}' debug-lab-api-1
    done
    docker inspect -f 'status={{.State.Status}} restarts={{.RestartCount}} logs={{.HostConfig.LogConfig.Config}}' debug-lab-api-1
    ```

    `cache-check` returns `"reachable":true`. Memory is about the same after 200 requests as after 100 (a few tens of MiB, far from the limit). `inspect` shows `status=running restarts=0` and the log options `map[max-file:3 max-size:10m]`. Each request now takes well under a second.

15. Commit your work:

    ```bash
    git add . && git commit -m "Lab 11: find and fix throttling, a leak and a DNS typo" && git push
    ```

## Check your work

- You saw `nr_throttled` grow in `cpu.stat` and `CPU %` capped near 25% while requests slowed down.
- `docker events` showed `oom` and `die exitCode=137`, and `docker inspect` showed `oomkilled=true exit=137`.
- netshoot showed `cahce` failing to resolve and `cache` reachable on port 6379.
- After the fixes, memory stays flat over 200 requests, `cache-check` is reachable and the container has not restarted.

## Clean up

```bash
docker compose down
docker image rm shop-api:debug nicolaka/netshoot redis:8-alpine
```

Keep the `11-debug` folder in your repository. Stop the Codespace when you take a break; it keeps your files. Delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
