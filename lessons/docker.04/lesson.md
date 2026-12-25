# Looking inside a container: logs, exec, inspect, top and stats

A container you started an hour ago now returns errors. It is still listed as running, nothing obvious is wrong, and you can't open it like a folder on your laptop. Docker gives you a small set of commands for exactly this moment: one to read what the program said, one to step inside, one to read its full configuration and state, and a few to watch what it is doing right now.

## docker logs: what the program said

Docker captures everything the container's main process writes to **standard output (stdout)** and **standard error (stderr)**. `docker logs` replays it:

```bash
docker logs web               # everything so far
docker logs --tail 50 web     # only the last 50 lines
docker logs -f web            # follow new lines as they arrive (Ctrl+C to stop)
docker logs --since 10m web   # the last ten minutes
docker logs -t web            # add a timestamp to each line
```

Logs work after a container has exited, too, which is why they are the first place to look after a crash. If an app writes its logs to a file inside the container instead of stdout and stderr, `docker logs` shows nothing useful. Official images such as nginx link their log files to stdout and stderr for this reason.

## docker exec: step inside

`docker exec` starts a **second process** inside a running container, in the same namespaces as the main one:

```bash
docker exec -it web sh        # an interactive shell
docker exec web cat /etc/nginx/conf.d/default.conf
docker exec web env           # the environment the container really got
```

Two limits to remember. `exec` only works on a **running** container: an exited one has no namespaces left to join. And it needs the tool to exist in the image: a minimal image may have no `sh` or `bash`, and you'll see an error that the executable was not found.

Anything you change through `exec` lives in the container's writable layer. It disappears when the container is replaced, so use `exec` to investigate, not to fix.

## docker inspect: the full record

`docker inspect` prints the container's complete configuration and state as JSON: the image, command, environment, mounts, networks, restart policy and the `State` block. The output is long, so pick fields with `--format` and a Go template:

```bash
docker inspect --format '{{.State.Status}} {{.State.ExitCode}}' web
docker inspect --format '{{.State.OOMKilled}}' web
docker inspect --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' web
docker inspect --format '{{json .Mounts}}' web
docker inspect --format '{{json .Config.Env}}' web
```

`State` answers most "why did it stop" questions: `Status`, `ExitCode`, `Error`, `OOMKilled` (true when the kernel killed it for using too much memory), `StartedAt` and `FinishedAt`. Remember that `inspect` also shows environment variables in plain text, which is one reason secrets don't belong in them.

## top, stats and diff: what it is doing

| Command | Shows |
|---|---|
| `docker top web` | The processes inside the container, as the host sees them (with host PIDs) |
| `docker stats` | A live table of CPU %, memory usage and limit, network I/O, block I/O and PIDs for each running container |
| `docker stats --no-stream web` | One snapshot instead of a live view |
| `docker diff web` | Files added (`A`), changed (`C`) or deleted (`D`) compared with the image |

`stats` is the quick answer to "is it busy or stuck?". `diff` tells you whether the app is writing files where it shouldn't, such as data that should be in a volume.

## docker cp: files in and out

```bash
docker cp web:/etc/nginx/nginx.conf ./nginx.conf    # container to host
docker cp ./index.html web:/usr/share/nginx/html/   # host to container
```

`docker cp` works on running and stopped containers, and needs no shell in the image. It is handy for pulling out a config file or a crash dump.

## A triage routine

When a container misbehaves, go in the same order every time:

1. `docker ps -a`: is it running, restarting or exited, and with which code?
2. `docker logs --tail 100 name`: what did the program say last?
3. `docker inspect --format '{{json .State}}' name`: exit code, error, OOMKilled, timestamps.
4. `docker exec -it name sh` (if it is running and has a shell): check files, environment and connectivity from inside.
5. `docker stats` and `docker top` if the problem is slowness rather than failure.

## Worked example

An nginx container named `web` returns 404 for a page you expected. `docker logs --tail 5 web` shows the request with status 404 and the path it asked for. `docker exec web ls /usr/share/nginx/html` shows the file is missing. `docker inspect --format '{{json .Mounts}}' web` shows no mount, so the page was never put in the container. The fix belongs in how you run or build the container, not in a quick copy through `exec`.

## Try it

1. Start a server: `docker run -d --name web -p 8080:80 nginx:1.30`, then open `http://localhost:8080` once.
2. Run `docker logs -t --tail 3 web` and find your request.
3. Run `docker exec web nginx -v` and `docker top web`.
4. Run `docker inspect --format '{{.State.Status}} {{.State.OOMKilled}}' web`.
5. Run `docker stats --no-stream web` and `docker diff web`.
6. Clean up: `docker rm -f web`.

## Common mistakes

- Looking for logs in files inside the container instead of making the app log to stdout and stderr.
- Trying `exec` on an exited container: read `logs` and `inspect` instead.
- Fixing a problem by hand through `exec` and losing the fix when the container is recreated.
- Reading the whole `inspect` JSON by eye instead of asking for the field you need with `--format`.

## Key terms

- **stdout / stderr**: the two output streams Docker captures as logs.
- **docker exec**: runs an extra process inside a running container.
- **Go template**: the `{{.Field}}` syntax `--format` uses to pick fields.
- **OOMKilled**: a state flag that is true when the out-of-memory killer ended the container.
