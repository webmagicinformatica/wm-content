# Volumes, bind mounts and tmpfs: which one when

A container's own files disappear when it is removed, so a database needs its data somewhere else. Your source code, on the other hand, already lives on your machine, and you want the container to see every edit straight away. And some files, such as a temporary token, should never touch a disk at all. Docker has one kind of mount for each of these needs: **named volumes**, **bind mounts** and **tmpfs mounts**.

Think of them like this: a volume is a locker that Docker looks after, a bind mount is your own desk drawer lent to the container, and tmpfs is a sticky note that is gone when you leave.

## Named volumes: storage Docker manages

A **named volume** is storage that Docker creates and manages. On Linux, its files live under Docker's own data folder, but you never need to go there. You refer to it by name.

```bash
docker volume create pgdata
docker run -d --name db -e POSTGRES_PASSWORD=example \
  -v pgdata:/var/lib/postgresql postgres:18
```

```bash
docker volume ls
docker volume inspect pgdata
```

The volume lives independently of any container. Remove `db`, start a new container with the same `-v pgdata:...`, and the data is still there. That makes named volumes the right choice for **databases and application data**. They also work the same way on Linux, macOS and Windows, and they are usually faster than bind mounts on Docker Desktop.

A useful detail: when a **new, empty** named volume is mounted over a folder that already has files in the image, Docker first copies the image's files into the volume. For example, mounting an empty volume at `/usr/share/nginx/html` in the nginx image gives you a volume that already holds `index.html` and `50x.html`. This happens only when the volume is empty; an existing volume's contents are never overwritten.

## Bind mounts: a host folder inside the container

A **bind mount** maps an exact path on the host into the container:

```bash
docker run -d --name web -p 8080:80 \
  -v "$PWD/site":/usr/share/nginx/html nginx
```

Edit a file in `site/` on the host and the container sees the change at once. That is ideal for **source code in development**, and for handing a container a configuration file.

Things to watch:

- The host path must exist and must be absolute (`$PWD` helps). The container depends on that host's folder layout, so bind mounts make poor production storage.
- **Permissions are the host's.** If the container runs as a user that can't read or write the host folder, you get "permission denied".
- **A bind mount hides the image's files.** Mount an empty host folder at `/usr/share/nginx/html` and the container sees an empty folder; nothing is copied in.
- The container can change host files. Mount read-only when it only needs to read.

## tmpfs mounts: memory only

A **tmpfs mount** lives in the host's memory and is never written to disk. It vanishes when the container stops.

```bash
docker run --rm --mount type=tmpfs,dst=/scratch,tmpfs-size=64m alpine df -h /scratch
```

Use it for **scratch space and sensitive temporary files**, and for writable folders such as `/tmp` when the rest of the container's filesystem is read-only. It is Linux only, and it uses memory, so give it a size.

## -v or --mount

There are two ways to write a mount:

```bash
-v pgdata:/var/lib/postgresql
--mount type=volume,src=pgdata,dst=/var/lib/postgresql
```

`-v` is short. `--mount` is longer but explicit: every part has a name, it supports all options, and it **fails** if a bind-mount source path doesn't exist, where `-v` silently creates an empty folder owned by root. Add `readonly` (or `:ro` with `-v`) to stop the container writing:

```bash
--mount type=bind,src="$PWD/nginx.conf",dst=/etc/nginx/nginx.conf,readonly
```

## Which one when

| Need | Use |
|---|---|
| Database files, uploads, app data | Named volume |
| Source code you edit during development | Bind mount |
| A config file from the host | Bind mount, read-only |
| Temporary or sensitive files, writable `/tmp` | tmpfs |

## Cleaning up volumes

Volumes outlive containers on purpose, so they pile up.

- `docker volume rm pgdata` removes one volume (not while a container uses it).
- An **anonymous volume** is one with a random name, created by `-v /path` without a name or by a `VOLUME` line in an image. `docker run --rm` removes the container's anonymous volumes when it exits.
- `docker volume prune` removes unused anonymous volumes; with `--all`, it removes **every unused volume**, named ones included. Read the list before you confirm: a deleted volume is gone for good.

## Try it

1. `docker volume create notes`
2. `docker run --rm -v notes:/data alpine sh -c 'echo kept > /data/a.txt'`
3. `docker run --rm -v notes:/data alpine cat /data/a.txt` prints `kept`: a second container sees the same data.
4. `docker run --rm --mount type=volume,src=notes,dst=/data,readonly alpine touch /data/b` fails with "Read-only file system".
5. Clean up: `docker volume rm notes`.

## Common mistakes

- Running a database with no volume, or with a bind mount to a folder whose permissions don't match.
- Mounting a bind mount over a folder and wondering where the image's files went.
- Mistyping a host path with `-v` and getting a new empty folder instead of an error.
- Running `docker volume prune --all` or `docker system prune --volumes` on a machine with data you need.

## Key terms

- **Named volume**: Docker-managed storage referred to by name; outlives containers.
- **Anonymous volume**: a volume with a random name; removed with the container when you use `--rm`.
- **Bind mount**: a host file or folder mapped into a container at a path.
- **tmpfs mount**: an in-memory mount that is never written to disk.
- **Read-only mount**: a mount the container can read but not change.
