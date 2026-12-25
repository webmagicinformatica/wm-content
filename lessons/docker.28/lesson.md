# Logging, health and restarts in production: log drivers, rotation and real health checks

A small server has run the same containers for months. One morning every service fails at once with "no space left on device". The culprit is a single log file under `/var/lib/docker/containers/` that has grown to tens of gigabytes. Nothing was wrong with the application; nobody had told Docker when to throw old logs away. Logs, health checks and restart policies are three small settings that decide whether a single host runs quietly or wakes you at night.

## Log drivers

Docker captures whatever a container writes to **stdout** and **stderr** and hands it to a **log driver**.

| Driver | Where logs go | Notes |
|---|---|---|
| `json-file` | A JSON file per container on the host | The default. **No rotation unless you configure it.** |
| `local` | A compact, compressed file per container | Rotates by default; a good choice for a single host |
| `journald` | The systemd journal | Read with `journalctl` |
| `syslog`, `fluentd`, `gelf` | A log server or collector | For central logging |
| `awslogs`, `gcplogs` | Amazon CloudWatch Logs, Google Cloud Logging | Straight to a cloud service |

`docker logs` reads directly from `json-file`, `local` and `journald`. With other drivers, Docker Engine keeps a small local copy (**dual logging**) so `docker logs` still works.

## Rotation

Set rotation once for the whole host in `/etc/docker/daemon.json`, then restart the daemon:

```json
{
  "log-driver": "local",
  "log-opts": { "max-size": "10m", "max-file": "3" }
}
```

Each container then keeps at most three files of 10 MB. The settings apply to **containers created after the change**; existing containers keep their old configuration until you recreate them. You can also set them per service in Compose:

```yaml
services:
  api:
    image: registry.example.com/shop-api:1.4.2
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"
```

## Log to stdout and stderr

Inside the container, the application should write logs to **stdout and stderr**, not to files. Files inside the container fill its writable layer, disappear with it and are invisible to `docker logs` and to every log driver. Use a **structured format** such as one JSON object per line, with a timestamp, level and message, so a central system can search and filter. Official images such as nginx already link their log files to stdout and stderr for this reason.

Shipping logs off the host is the next step: a driver such as `fluentd` or `awslogs`, or an agent (Fluent Bit, Vector, the Grafana Alloy agent and others) that reads the container log files and forwards them. Either way, logs survive the host.

## Health checks that mean something

A `HEALTHCHECK` (or `healthcheck:` in Compose) runs a command inside the container on a schedule. Docker marks the container `starting`, `healthy` or `unhealthy`.

A good health check:

- tests what the service really needs, for example an HTTP endpoint that also checks the database connection pool;
- is **cheap**: it runs every few seconds, so it must not run a heavy query or call external paid APIs;
- has sensible `interval`, `timeout`, `retries` and `start_period` values, so a slow start does not count as a failure.

It helps to think in two questions that orchestrators separate. **Liveness**: is the process stuck and in need of a restart? **Readiness**: can it serve traffic right now? A database outage makes the API not ready, but restarting the API will not fix the database.

## Restart policies and health

Restart policies (`no`, `on-failure`, `always`, `unless-stopped`) act when the **main process exits**. Docker Engine on its own does **not** restart a container because it is unhealthy. The health status is shown in `docker ps`, used by Compose's `depends_on: condition: service_healthy`, and visible in `docker events`, but the container keeps running.

Docker Swarm and Kubernetes do act on health: they replace unhealthy tasks or pods. On a single host, either make the application exit when it is truly broken, so the restart policy brings it back, or use a small watcher that restarts unhealthy containers, and alert on health events.

## A single-host checklist

- Log rotation set in `daemon.json` (or a log driver that ships logs away).
- Applications log to stdout and stderr, in a structured format.
- Every service has a cheap, meaningful health check.
- `restart: unless-stopped` (or `always`) for long-running services.
- Resource limits on every container.
- Disk space, container health and restarts monitored, with alerts.
- Images pinned to version tags or digests.

## Try it

1. Run a chatty container with tight rotation:
   ```bash
   docker run -d --name chatty --log-opt max-size=1m --log-opt max-file=2 alpine sh -c 'while true; do echo "$(date) a fairly long log line to fill the file quickly"; done'
   ```
2. After a few seconds, check the size: `sudo du -sh /var/lib/docker/containers/$(docker inspect -f '{{.Id}}' chatty)`. It stays at about 2 MB however long it runs.
3. Check the restart behaviour: `docker inspect -f '{{.HostConfig.RestartPolicy.Name}}' chatty` prints `no`.
4. Clean up: `docker rm -f chatty`.

## Common mistakes

- Leaving `json-file` without `max-size` on a long-running host.
- Changing `daemon.json` and expecting running containers to pick up the new log options.
- Health checks that call a slow endpoint every second, or that check nothing beyond "the process exists".
- Expecting `restart: always` to restart an unhealthy container on plain Docker Engine.

## Key terms

- **Log driver**: the plug-in that decides where container output goes.
- **Log rotation**: keeping a fixed number of log files of a fixed size, deleting the oldest.
- **Dual logging**: a local copy that keeps `docker logs` working with remote log drivers.
- **Health check**: a command Docker runs to mark a container healthy or unhealthy.
- **Restart policy**: when Docker restarts a container whose main process has exited.
