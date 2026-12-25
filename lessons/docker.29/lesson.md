# Resource limits in production: CPU throttling, OOM kills, PIDs and docker stats

An API is fast on a quiet afternoon and slow every evening, yet the server shows plenty of idle CPU. Another service restarts every few hours with exit code 137 and nothing useful in its logs. Both are resource limit stories: the first is a container hitting its CPU quota, the second is a container running out of memory. Knowing how limits behave turns these from mysteries into a five-minute diagnosis.

## Memory: limits and reservations

```bash
docker run -d --name api --memory 256m --memory-reservation 128m my-api:1.0
```

- `--memory` (`-m`) is a **hard limit**. If the container's processes need more, the kernel's **OOM killer** (out of memory) ends a process, usually the main one. The container exits with code **137** and `docker inspect` shows `"OOMKilled": true`.
- `--memory-reservation` is a **soft limit**: when the host runs short of memory, Docker pushes the container back towards this amount.

The application must fit inside its limit. Runtimes do not always see the container limit the way you expect: give the JVM a heap setting such as `-XX:MaxRAMPercentage=75`, give Node.js `--max-old-space-size`, and size Python with the number of worker processes, because each worker is a full copy of the app.

## CPU: quotas and throttling

```bash
docker run -d --name api --cpus 0.5 my-api:1.0
```

`--cpus 0.5` lets the container use half of one CPU's time in each scheduling period. It never crashes because of this limit; it just cannot go faster. Under load, requests wait, and latency rises while the host still looks idle. Think of a speed limiter on a hire van: it never breaks down, it just can't go faster.

The kernel counts every period in which the container wanted more time than its quota. Read it from inside the container:

```bash
docker exec api sh -c 'cat /sys/fs/cgroup/cpu.stat'
```

`nr_periods` is the number of periods, `nr_throttled` how many of them were throttled, and `throttled_usec` the total time spent waiting. If `nr_throttled` climbs quickly during slow periods, the quota is too small for the load. (On hosts that still use cgroup v1, the file is `/sys/fs/cgroup/cpu/cpu.stat`.)

`--cpu-shares` is different: it only sets relative weight when CPUs are busy, not a cap.

## PIDs limits

```bash
docker run -d --pids-limit 100 my-api:1.0
```

A **PIDs limit** caps how many processes and threads a container can create. It stops a fork bomb, or a bug that starts threads in a loop, from exhausting the host's process table and taking down every other container. Pick a value well above normal use; `docker stats` shows the current count.

## Reading docker stats

```
CONTAINER ID   NAME   CPU %    MEM USAGE / LIMIT   MEM %    NET I/O         BLOCK I/O     PIDS
3f2a1b9c8d7e   api    49.87%   201.3MiB / 256MiB   78.63%   1.2MB / 3.4MB   0B / 8.19kB   7
```

| Column | What it tells you |
|---|---|
| CPU % | Share of one CPU; stuck near the `--cpus` value means throttling |
| MEM USAGE / LIMIT | Current memory and the hard limit (the host's memory if none is set) |
| MEM % | Usage as a share of the limit; a steady climb towards 100% is a warning |
| NET I/O | Bytes received and sent |
| BLOCK I/O | Bytes read from and written to disk |
| PIDS | Processes and threads in the container |

`docker stats --no-stream` prints one snapshot, which is handy in scripts.

## Spotting a memory leak

A **memory leak** looks the same every time: MEM USAGE climbs steadily under constant load and never falls back, until the container exits with 137. Confirm it with:

```bash
docker inspect -f '{{.State.OOMKilled}} {{.State.ExitCode}}' api
docker events --filter container=api
```

`docker events` shows an `oom` event followed by `die` with `exitCode=137`. Raising the limit only delays the next kill; fix the code, then set the limit from measured use plus headroom.

## Limits in Compose

```yaml
services:
  api:
    image: my-api:1.0
    deploy:
      resources:
        limits:
          cpus: "0.5"
          memory: 256M
          pids: 100
        reservations:
          memory: 128M
```

`docker compose up` applies the `deploy.resources` section on a single host as well as in Swarm.

## Try it

1. Start a container capped at half a CPU that burns CPU: `docker run -d --name busy --cpus 0.5 alpine sh -c 'while :; do :; done'`.
2. Run `docker stats --no-stream busy`. CPU % sits close to 50%.
3. Check throttling twice, a few seconds apart: `docker exec busy sh -c 'cat /sys/fs/cgroup/cpu.stat 2>/dev/null || cat /sys/fs/cgroup/cpu/cpu.stat'`. `nr_throttled` grows each time.
4. Clean up: `docker rm -f busy`.

## Common mistakes

- Setting a memory limit smaller than the runtime's default heap, and getting OOM kills under the first real load.
- Reading a slow, throttled service as "the server needs more CPU" when the host is idle and only the quota is too small.
- Raising the memory limit to hide a leak.
- Running without a PIDs limit, so one buggy container can starve the whole host.

## Key terms

- **Memory limit**: the hard cap; going over it means an OOM kill and exit code 137.
- **OOM killer**: the kernel feature that ends processes when a memory limit is exceeded.
- **CPU quota**: the share of CPU time a container may use per period; over it, the container is throttled.
- **Throttling**: waiting for the next period because the quota is used up; counted in `nr_throttled`.
- **PIDs limit**: the maximum number of processes and threads in a container.
