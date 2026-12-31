# Lab: Container lifecycle and three broken containers to fix

**Goal:** move containers through their lifecycle and record real exit codes, see how `--init` changes `docker stop`, then diagnose and fix three broken containers: a crash loop, a wrong port and an out-of-memory kill. You finish by checking disk usage and cleaning up.

**Where and cost:** your `docker-lab` Codespace from the first lab (Docker Engine 29 in the browser). Nothing to install and no card needed; it runs within the free monthly Codespaces allowance. About 35 minutes.

## Before you start

- Open your `docker-lab` Codespace (**Code > Codespaces**, then the Codespace's name) and open a terminal with **Terminal > New Terminal**.
- Create this lab's folder, where you'll keep notes:

  ```bash
  mkdir -p /workspaces/docker-lab/02-lifecycle && cd /workspaces/docker-lab/02-lifecycle
  ```

## 1. Record exit codes 0, 137 and 143

1. A container whose program succeeds:

   ```bash
   docker run --name done-ok alpine:3.25 true
   docker inspect --format '{{.State.Status}} {{.State.ExitCode}}' done-ok
   ```

   It prints `exited 0`: `true` finished successfully.
2. A container you kill:

   ```bash
   docker run -d --name killed alpine:3.25 sleep 600
   docker kill killed
   docker inspect --format '{{.State.Status}} {{.State.ExitCode}}' killed
   ```

   It prints `exited 137`: 128 + 9, ended by SIGKILL.
3. Start, stop and restart a container, timing the stop:

   ```bash
   docker run -d --name sleeper alpine:3.25 sh -c 'sleep 600'
   time docker stop sleeper
   docker inspect --format '{{.State.ExitCode}}' sleeper
   docker start sleeper
   docker ps --filter name=sleeper
   ```

   The stop takes about **10 seconds** (`real 0m10...`) and the code is `137`. `sleep` runs as PID 1 and has no SIGTERM handler, so it ignored the polite signal; after the 10-second timeout Docker sent SIGKILL. `docker start` brings the same container back: `docker ps` shows it `Up`.
4. Now the same with `--init`:

   ```bash
   docker run -d --init --name sleeper-init alpine:3.25 sh -c 'sleep 600'
   time docker stop sleeper-init
   docker inspect --format '{{.State.ExitCode}}' sleeper-init
   ```

   The stop takes well under a second and the code is `143`: 128 + 15, ended by SIGTERM. With `--init`, a tiny init process (tini) is PID 1 and passes the signal on.
5. Write the results down:

   ```bash
   cat > exit-codes.md <<'EOF'
   # Exit codes from my runs

   | Container | How it ended | Exit code |
   |---|---|---|
   | done-ok | `true` succeeded | 0 |
   | killed | `docker kill` (SIGKILL) | 137 |
   | sleeper | `docker stop` without --init: 10 s, then SIGKILL | 137 |
   | sleeper-init | `docker stop` with --init: SIGTERM | 143 |
   EOF
   docker rm -f done-ok killed sleeper sleeper-init
   ```

## 2. Broken container 1: a crash loop

6. Start the first broken container. It needs an environment variable that nobody set:

   ```bash
   docker run -d --name broken1 --restart always alpine:3.25 \
     sh -c 'if [ -z "$GREETING" ]; then echo "ERROR: GREETING is not set" >&2; exit 1; fi; while true; do echo "$GREETING"; sleep 5; done'
   ```

7. Wait five seconds, then look at it:

   ```bash
   docker ps --filter name=broken1
   docker inspect --format '{{.RestartCount}} restarts, policy {{.HostConfig.RestartPolicy.Name}}, last exit {{.State.ExitCode}}' broken1
   docker logs --tail 3 broken1
   ```

   The STATUS column flips between `Restarting (1)` and `Up Less than a second`. The restart count keeps growing, the last exit code is `1`, and the logs repeat `ERROR: GREETING is not set`. The restart policy only repeats the failure.
8. Fix the cause: recreate the container with the variable set.

   ```bash
   docker rm -f broken1
   docker run -d --name broken1 --restart always -e GREETING="hello from broken1" alpine:3.25 \
     sh -c 'if [ -z "$GREETING" ]; then echo "ERROR: GREETING is not set" >&2; exit 1; fi; while true; do echo "$GREETING"; sleep 5; done'
   sleep 6; docker ps --filter name=broken1; docker logs broken1
   ```

   Now the status is `Up` with a growing uptime, and the logs print `hello from broken1`.

## 3. Broken container 2: the wrong port

9. Start a web server published to the wrong container port:

   ```bash
   docker run -d --name broken2 -p 8081:8080 nginx:1.30
   curl -sS localhost:8081
   ```

   `curl` fails with `Connection reset by peer`, although `docker ps` shows the container `Up`.
10. Find out which port is published and which one nginx uses:

    ```bash
    docker port broken2
    docker image inspect --format '{{json .Config.ExposedPorts}}' nginx:1.30
    docker exec broken2 grep -m1 listen /etc/nginx/conf.d/default.conf
    ```

    `docker port` shows `8080/tcp -> 0.0.0.0:8081`: traffic goes to container port 8080. The image declares `{"80/tcp":{}}`, and the first `listen` line of its config says `listen       80;`. Nothing listens on 8080.
11. Fix it by publishing to port 80:

    ```bash
    docker rm -f broken2
    docker run -d --name broken2 -p 8081:80 nginx:1.30
    until curl -sf -o /dev/null localhost:8081; do sleep 1; done
    curl -s -o /dev/null -w '%{http_code}\n' localhost:8081
    ```

    It prints `200`. You can also open port 8081 from the **Ports** tab to see the welcome page.

## 4. Broken container 3: out of memory

12. Start a program that needs about 100 MB, with a 64 MB limit:

    ```bash
    docker run -d --name broken3 --memory 64m python:3.13-slim \
      python -c "import time; data = bytearray(100 * 1024 * 1024); print('allocated 100 MB', flush=True); time.sleep(3600)"
    sleep 3
    docker ps -a --filter name=broken3
    docker inspect --format 'exit {{.State.ExitCode}}, OOMKilled {{.State.OOMKilled}}' broken3
    docker logs broken3
    ```

    The status is `Exited (137)`, inspect prints `exit 137, OOMKilled true`, and the logs are empty: the kernel's OOM killer ended the program before it printed anything. `OOMKilled true` is what tells this apart from a `docker kill`.
13. Fix it with a limit that fits the program:

    ```bash
    docker rm broken3
    docker run -d --name broken3 --memory 256m python:3.13-slim \
      python -c "import time; data = bytearray(100 * 1024 * 1024); print('allocated 100 MB', flush=True); time.sleep(3600)"
    sleep 3
    docker logs broken3
    docker stats --no-stream broken3
    ```

    The logs show `allocated 100 MB`, and `docker stats` shows MEM USAGE / LIMIT around `105MiB / 256MiB`.

## 5. Disk usage, clean-up and commit

14. See what Docker is storing:

    ```bash
    docker system df
    ```

    The table lists Images, Containers, Local Volumes and Build Cache, with a RECLAIMABLE column for space nothing running uses.
15. Stop the three fixed containers and prune what's left. In your own Codespace it's safe to prune stopped containers:

    ```bash
    docker stop broken1 broken2 broken3
    docker container prune -f
    docker ps -a
    docker system df
    ```

    `docker container prune` lists the IDs it deleted and the space reclaimed; `docker ps -a` is empty.
16. Commit your notes:

    ```bash
    cd /workspaces/docker-lab
    git add 02-lifecycle
    git commit -m "Docker lab: lifecycle and exit codes"
    git push
    ```

## Check your work

- `broken1` ran with `hello from broken1` in its logs, `broken2` answered `200` on port 8081, and `broken3` printed `allocated 100 MB` with a 256 MB limit.
- `02-lifecycle/exit-codes.md` records the exit codes 0, 137 and 143 from your own runs.
- `docker ps -a` is empty.

## Clean up

- The containers were removed in step 15. Keep the `alpine`, `nginx` and `python:3.13-slim` images; later labs use the Python image.
- Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
