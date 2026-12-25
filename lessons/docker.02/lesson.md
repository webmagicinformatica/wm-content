# docker run in depth: images, tags, detached mode, ports, names and environment

A teammate sends you one line: `docker run -d --name web -p 8080:80 nginx:1.30`. It works, a web server appears at `localhost:8080`, and you have no idea what half of it means. Every container you start goes through `docker run`, so it pays to read each part of that command with confidence.

## What docker run does

`docker run` is three steps in one:

1. **Pull** the image if it isn't on your machine yet.
2. **Create** a container from it: a writable layer, a network setup and a configuration.
3. **Start** the container's main process.

You can do the steps separately with `docker pull`, `docker create` and `docker start`, but `run` is what you use day to day.

## Reading an image reference

The last thing before any command is the image reference:

```
registry/namespace/name:tag
ghcr.io/my-org/octo-app:1.4.2
```

Parts you leave out get defaults:

- No registry means **Docker Hub** (`docker.io`).
- No namespace on Docker Hub means **`library/`**, the official images. So `nginx` is really `docker.io/library/nginx`.
- No tag means **`latest`**. That is only a default name, not a promise of the newest version, so name a tag you have chosen.

## Foreground, detached and throwaway

By default a container runs in the **foreground**: its output fills your terminal, and `Ctrl+C` stops it.

- `-d` (detached) starts it in the background and prints the container ID. Use it for servers.
- `-it` gives you an interactive terminal: `-i` keeps input open and `-t` allocates a terminal. Use it for shells: `docker run -it ubuntu bash`.
- `--rm` deletes the container when it exits. Use it for one-off commands so stopped containers don't pile up.

## Publishing ports

A container has its own network namespace. A server listening on port 80 inside it is not reachable from outside until you **publish** the port:

| Option | Meaning |
|---|---|
| `-p 8080:80` | Host port 8080 forwards to container port 80 (host first, container second) |
| `-p 127.0.0.1:8080:80` | The same, but only reachable from this machine |
| `-P` | Publish every port the image declares with `EXPOSE`, on random high host ports |

`docker port <name>` shows the mappings. Remember the order with "outside:inside". By default `-p 8080:80` listens on all of the host's addresses, so add `127.0.0.1:` when only local access is needed.

## Names and hostnames

Without `--name`, Docker invents a name from an adjective and a scientist's surname, such as `quirky_turing`. Give servers a name you choose with `--name web`; names must be unique on the host. `--hostname` sets the name the container sees for itself, which is separate from the container name.

## Environment and the command

Most images read configuration from environment variables:

```bash
docker run -e APP_MODE=dev -e LOG_LEVEL=debug my-image
docker run --env-file ./dev.env my-image
```

`-e KEY=value` sets one variable; `--env-file` reads `KEY=value` lines from a file. Anything **after** the image name replaces the image's default command:

```bash
docker run --rm alpine echo "hello"       # runs echo instead of the default shell
```

## Useful extras

- `-w /app` sets the working directory.
- `--user 1000:1000` runs the process as that user and group instead of the image's default.
- `--platform linux/arm64` asks for a specific CPU architecture.
- `--pull always` checks the registry for a newer copy of the tag before starting.

## Seeing what is running

- `docker ps` lists running containers; `docker ps -a` adds stopped ones.
- `docker images` lists images on your machine.
- IDs are long, but the first few characters are enough if they are unique: `docker stop 4f2a`.

The `docker ps` columns are the container ID, the image, the command, when it was created, its status, its port mappings and its name.

## Worked example

```bash
docker run -d --name web -p 127.0.0.1:8080:80 -e TZ=UTC nginx:1.30
docker ps
docker port web
curl -s localhost:8080 | head -n 4
```

This pulls `nginx:1.30` from Docker Hub if needed, starts it in the background as `web`, forwards local port 8080 to port 80 inside, and sets one environment variable. `docker ps` shows `127.0.0.1:8080->80/tcp` in the PORTS column, and `curl` prints the start of the nginx welcome page.

## Try it

1. Run `docker run -d --name web -p 8080:80 nginx:1.30` and open `http://localhost:8080`.
2. Run `docker ps` and read each column.
3. Run `docker run --rm -e GREETING=hello alpine sh -c 'echo $GREETING'` and see the variable printed.
4. Run `docker run --rm alpine cat /etc/os-release` to override the command.
5. Clean up: `docker rm -f web`.

## Common mistakes

- Swapping the port order: `-p 80:8080` publishes host port 80 to container port 8080.
- Relying on `latest` and getting a different image next month.
- Forgetting `-d` for a server, then closing the terminal.
- Putting options **after** the image name: they become arguments to the container's command, not options for Docker.

## Key terms

- **Image reference**: registry, namespace, name and tag that identify an image.
- **Detached mode**: running a container in the background with `-d`.
- **Publishing a port**: forwarding a host port to a container port with `-p`.
- **Environment variable**: a named setting passed into the container with `-e` or `--env-file`.
