# Limits and clean-up: memory, CPU, disk usage and prune

One container on a shared server has a memory leak. By the afternoon it has used all the host's memory, the kernel starts killing processes, and three unrelated services go down with it. A week later the same server's disk is full of old images nobody remembers pulling. Both problems have simple fixes: put limits on containers, and clean up deliberately.

## No limits by default

A container is an ordinary process in a control group (cgroup). Unless you set limits, that cgroup may use **all** the host's memory and CPU. One busy or leaking container can starve everything else on the machine. Limits are the fuse box of a building: one tenant can trip their own fuse, but they can't black out the whole block.

## Memory limits

```bash
docker run -d --name api --memory 256m my-api
```

- `--memory` (or `-m`) is a hard ceiling on the container's memory.
- `--memory-swap` sets memory **plus** swap. Setting it equal to `--memory` means no swap at all.

When a process tries to go over the limit, the kernel's **out-of-memory (OOM) killer** ends it. The container exits with code **137** (128 + 9, SIGKILL), and `docker inspect --format '{{.State.OOMKilled}}' api` prints `true`. That flag is how you tell an OOM kill apart from someone running `docker kill`, which also gives 137.

A memory limit doesn't make the app use less memory. It makes a leak fail fast in one container instead of slowly in the whole host. The app still has to fit its limit.

## CPU limits

| Option | What it does |
|---|---|
| `--cpus=1.5` | A **hard quota**: at most one and a half CPUs' worth of time. Over it, the container is throttled (slowed down), not killed |
| `--cpu-shares=512` | A **relative weight** (default 1024). It only matters when CPUs are busy: a container with 512 gets about half the time of one with 1024. On an idle host it can use everything |
| `--pids-limit=100` | At most 100 processes, which stops a fork bomb from filling the host's process table |

Use `--cpus` when you need a firm ceiling, and shares when you only want priorities under contention.

## Changing limits on a running container

`docker update` changes many limits without a restart:

```bash
docker update --memory 512m --memory-swap 512m --cpus 1 api
```

Check the result with `docker inspect --format '{{.HostConfig.Memory}} {{.HostConfig.NanoCpus}}' api` (memory in bytes, CPUs in billionths of a CPU) or watch `docker stats`, whose MEM USAGE / LIMIT column shows the new ceiling.

## Disk: what is using the space

Docker keeps images, stopped containers, volumes and build cache until you remove them. `docker system df` gives the totals:

```
TYPE            TOTAL     ACTIVE    SIZE      RECLAIMABLE
Images          9         2         1.81GB    1.63GB (90%)
Containers      2         2         12kB      0B
Local Volumes   3         1         2.04GB    1.2GB (58%)
Build Cache     8         0         43MB      43MB
```

**Reclaimable** is space you could free because nothing running uses it. `docker system df -v` lists each item. **Dangling images** are untagged images, usually older builds whose tag moved to a newer image. The default `docker images` list hides them, but they still take space until a prune removes them.

## Prune commands: what each deletes

| Command | Deletes |
|---|---|
| `docker container prune` | All stopped containers |
| `docker image prune` | Dangling images only |
| `docker image prune -a` | Every image not used by a container |
| `docker volume prune` | Unused anonymous volumes (add `-a` for unused named volumes too) |
| `docker builder prune` | Build cache |
| `docker system prune` | Stopped containers, unused networks, dangling images and build cache |
| `docker system prune -a --volumes` | All of that, plus every unused image and unused anonymous volumes |

Every prune asks for confirmation unless you add `-f`. Be most careful with **volumes**. Images can be pulled or rebuilt, but a volume may hold the only copy of a database. A database started without a named volume keeps its data in an anonymous volume; once its container is removed, `--volumes` deletes that data. `docker volume prune -a` goes further and removes unused named volumes as well. On a shared host, prefer removing things by name or with a `--filter`, for example `docker image prune -a --filter until=168h` for images older than a week.

## Worked example

```bash
docker run --name hog --memory 64m alpine sh -c 'x=a; while true; do x="$x$x"; done'
echo $?                                                      # 137
docker inspect --format '{{.State.ExitCode}} {{.State.OOMKilled}}' hog   # 137 true
docker rm hog
```

The shell doubles a string until it needs more than 64 MB. The OOM killer ends it within a second, and the container records both the exit code and the flag.

## Try it

1. Run the worked example and check both values.
2. Start `docker run -d --name limited --memory 128m --cpus 0.5 nginx:1.30` and read its limit in `docker stats --no-stream limited`.
3. Raise it with `docker update --memory 256m --memory-swap 256m limited` and check again.
4. Run `docker system df` and note what is reclaimable.
5. Clean up: `docker rm -f limited`, then `docker image prune` to remove dangling images only.

## Common mistakes

- Running production containers with no memory limit on a shared host.
- Reading 137 as an app bug without checking `OOMKilled`.
- Expecting `--cpu-shares` to cap a container on an idle host.
- Running `docker system prune -a --volumes` on a server with database volumes.

## Key terms

- **cgroup**: the kernel feature that limits and accounts for a process group's resources.
- **OOM killer**: the kernel mechanism that ends a process when memory runs out.
- **Throttling**: slowing a container that has used its CPU quota.
- **Dangling image**: an untagged image left behind when a tag moved.
- **Prune**: a command that deletes unused Docker objects.
