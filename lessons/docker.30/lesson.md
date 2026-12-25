# Debugging containers like a pro: docker debug, netshoot, nsenter and events

The API cannot reach the database. You type `docker exec -it api sh` to look around and get `exec: "sh": executable file not found`. The image is distroless or minimal: no shell, no `curl`, no `ping`, on purpose. That is good for security and bad for a 2 a.m. investigation. The answer is not to put tools back into production images. It is to bring the tools to the container from the outside.

## docker debug (Docker Desktop)

`docker debug` is part of Docker Desktop. It attaches a **toolbox shell** to any container, or even to an image that is not running, without changing it:

```bash
docker debug api
```

The shell sees the container's filesystem, processes and network, and brings its own tools (and an `install` command to add more). Nothing is added to the image, and the toolbox disappears when you exit. It works on distroless and `scratch` images. Because it is a Docker Desktop feature, on a plain Docker Engine server, in a Codespace or on a CI runner you use the next two techniques instead.

## The netshoot sidecar

A container can **join another container's namespaces**. Start a toolbox container that shares the target's network and process namespaces:

```bash
docker run --rm -it --network container:api --pid container:api nicolaka/netshoot
```

`nicolaka/netshoot` is a popular community image full of network tools. With `--network container:api` it has the same network interfaces, IP address and `localhost` as `api`; with `--pid container:api` it sees `api`'s processes. It is a mechanic sliding under the car without taking it off the road: the patient keeps running, unchanged, and the tools leave when you exit.

## nsenter on the host

On a Linux host where you have root, `nsenter` enters a container's namespaces directly with the host's own tools. Find the container's main process ID first:

```bash
PID=$(docker inspect -f '{{.State.Pid}}' api)
sudo nsenter -t "$PID" -n ip addr
sudo nsenter -t "$PID" -n ss -lntp
```

`-n` enters only the network namespace, so `ip` and `ss` run from the host but see the container's network. Add `-m` for the mount namespace or `-p` for processes. This needs root on the host, which makes it a tool for the server's operators, not for every developer.

## Network checks, in order

Inside netshoot (or with nsenter), work from names to packets:

| Question | Command | What to look for |
|---|---|---|
| Does the name resolve? | `dig db` or `nslookup db` | An address from Docker's DNS at `127.0.0.11`; `NXDOMAIN` means a wrong name or network |
| Is anything listening? | `ss -lntp` | The port, and whether it is bound to `0.0.0.0` or only `127.0.0.1` |
| Does HTTP answer? | `curl -sv http://api:8000/health` | Status code, headers, timing |
| What is on the wire? | `tcpdump -i eth0 port 5432` | Whether packets leave and replies come back |

Many "network" problems are one of three things: a name on the wrong Compose network, an app listening on `127.0.0.1` inside its container, or a typo in a hostname variable.

## docker events

`docker events` streams what the daemon does, live: creates, starts, stops, deaths, OOM kills, health status changes and more.

```bash
docker events --filter container=api
docker events --filter event=oom --filter event=die --since 30m
```

An `oom` followed by `die` with `exitCode=137` is a memory kill. A `health_status: unhealthy` event tells you exactly when a check began failing. `--since` and `--until` replay recent history, so you can look back at something that already happened.

## A debugging flow

1. **Reproduce** the problem, with a clear request that fails.
2. **Logs**: `docker logs --since 10m api`.
3. **Inspect state**: `docker inspect` for exit code, `OOMKilled`, health log, mounts, networks and environment.
4. **Events**: what the daemon saw, and when.
5. **Enter the namespaces**: docker debug, the netshoot sidecar or nsenter.
6. **Fix**, then **prove** the fix with the same request that failed.

Following the same order every time stops you from guessing, and each step narrows the next.

## Try it

1. Start a minimal target: `docker run -d --name web nginx:alpine`.
2. Attach netshoot to it: `docker run --rm -it --network container:web --pid container:web nicolaka/netshoot`.
3. Inside, run `ss -lntp` (nginx listens on port 80), `ps` (you see nginx's processes) and `curl -sI localhost` (`HTTP/1.1 200 OK`). Type `exit`.
4. In a second terminal, run `docker events --filter container=web`, then in the first run `docker restart web` and watch the `kill`, `stop`, `die`, `start` and `restart` events appear. Press Ctrl+C.
5. Clean up: `docker rm -f web && docker image rm nicolaka/netshoot`.

## Common mistakes

- Installing debugging tools into the production image "just in case", which grows the image and its attack surface.
- Checking a network problem from the host instead of from the container's own network namespace.
- Restarting a failing container before reading its logs, `inspect` output and events, losing the evidence.
- Forgetting that `docker debug` needs Docker Desktop; on servers use a sidecar or nsenter.

## Key terms

- **docker debug**: a Docker Desktop command that attaches a toolbox shell to any container or image.
- **Sidecar debugging**: running a tool container in another container's namespaces with `--network container:<name>`.
- **netshoot**: a community image packed with network troubleshooting tools.
- **nsenter**: a Linux tool that runs a command inside another process's namespaces.
- **docker events**: a live stream of the daemon's actions on containers, images, networks and volumes.
