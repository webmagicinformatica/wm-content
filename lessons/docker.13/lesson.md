# Why containers forget: the writable layer

You run a database in a container, add a few rows, and everything works. A week later you pull a newer image, remove the old container and start a new one. The rows are gone. Nothing crashed and no error was printed. The data lived in the one place that is thrown away when a container is removed: its writable layer.

## Read-only layers and one thin writable layer

An image is a stack of **read-only layers**, one for each instruction that changed files when it was built. Many containers can share the same image, so those layers can never change.

When Docker creates a container, it adds one thin **writable layer** on top of the image's layers. The container sees all of them merged into one filesystem. Every file the process creates, changes or deletes is recorded in that top layer only.

Changing a file that came from the image uses **copy-on-write**: the first time the container writes to it, the storage driver copies the whole file up into the writable layer, and the container works on the copy from then on. The image's original stays untouched. Deleting an image file doesn't remove it from the image either; the writable layer just records that it is hidden.

Think of the writable layer as a whiteboard in a meeting room. You can write on it all day, but when the room is handed back, it is wiped.

## When changes survive and when they don't

| Action | Writable layer |
|---|---|
| `docker stop`, then `docker start` | Kept: the same container keeps its changes |
| `docker restart`, or a restart policy | Kept |
| `docker rm` (or `--rm` on exit) | **Deleted** with the container |
| A new container from the same image | Starts with an **empty** writable layer |

So stopping is safe, and removing is not. Every upgrade that replaces a container, whether by hand, with Docker Compose or with an orchestrator, starts again from the image.

## See it with docker diff

`docker diff` lists the changes in a container's writable layer compared with its image:

```bash
docker run -d --name scratchpad alpine sleep 600
docker exec scratchpad sh -c 'echo hi > /notes.txt; rm /etc/motd'
docker diff scratchpad
```

```text
C /etc
D /etc/motd
A /notes.txt
```

`A` means added, `C` changed, `D` deleted. Now replace the container:

```bash
docker rm -f scratchpad
docker run -d --name scratchpad alpine sleep 600
docker exec scratchpad cat /notes.txt
```

```text
cat: can't open '/notes.txt': No such file or directory
```

The new container starts from the image again.

## Why keeping data in the container is the wrong design

- **It is lost on replace.** Containers are meant to be replaced for upgrades, fixes and scaling. Anything that must outlive one container can't live inside it.
- **It is slower.** Copy-on-write adds work, especially for large files that change often, such as database files and logs.
- **It is tied to one container.** Other containers can't share it, and backing it up means reaching into the container.
- **It bloats images if you save it.** Committing a container with its data turns that data into a permanent image layer.

## docker commit is not a build process

`docker commit` saves a container's writable layer as a new image layer. It exists, and it can help you capture a broken container to study later. But an image made that way has no recipe: nobody can see how it was made, rebuild it, or review the changes. A **Dockerfile** is the build process. It is written down, version-controlled and repeatable.

## The fix: keep state outside the container

Treat containers as **disposable** and put anything that must survive somewhere else:

- **Volumes** for database files and app data that Docker manages on the host.
- **Bind mounts** for files you want to share from the host, such as source code in development.
- **External services**, such as a managed database or object storage, for data that needs its own backups and scaling.

Then replacing a container changes the code that runs, not the data it works on. Logs belong on standard output and standard error, where Docker's logging collects them, not in files in the writable layer.

## Try it

1. `docker run -d --name forgetful alpine sleep 600`
2. `docker exec forgetful sh -c 'echo saved > /data.txt'`, then `docker diff forgetful` shows `A /data.txt`.
3. `docker stop forgetful` and `docker start forgetful`, then `docker exec forgetful cat /data.txt` still prints `saved`.
4. `docker rm -f forgetful`, start it again with the same `docker run` command, and `cat /data.txt` fails.
5. Clean up: `docker rm -f forgetful`.

## Common mistakes

- Running a database without a volume and losing the data on the first upgrade.
- Believing `docker stop` deletes data, or that `docker restart` loses it. Only removal does.
- Fixing a container by hand with `docker exec` and expecting the fix to be in the next one. Change the Dockerfile.
- Using `docker commit` to make images for production.
- Writing logs to files inside the container, where they grow the writable layer and disappear with it.

## Key terms

- **Image layer**: a read-only set of file changes; an image is a stack of them.
- **Writable layer**: the thin layer each container adds on top of its image; deleted with the container.
- **Copy-on-write**: copying a file from an image layer up into the writable layer the first time it is changed.
- **docker diff**: lists added (A), changed (C) and deleted (D) paths in a container's writable layer.
- **docker commit**: saves a container's changes as a new image; not a substitute for a Dockerfile.
