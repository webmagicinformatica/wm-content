# Lab: Watch targets come and go with DNS service discovery

**Goal:** see pull-based monitoring with service discovery at work: run a scalable group of exporters, let Prometheus find them through DNS, scale the group up and down without touching the configuration, and see what happens to the series of a target that disappears.

**Where and cost:** your `pca-lab` Codespace (or your own computer with Docker and Docker Compose v2). No cost beyond your Codespace hours. About 15 minutes.

**Before you start:** continue in your `pca-lab` folder with the stack running (`docker compose ps`). Watch the lessons "Push vs pull: how metrics reach the monitoring system" and "Service discovery: monitoring targets that come and go" first.

## 1. A group of workers

1. Add a `worker` service at the end of `compose.yaml`, under `services:`. It runs the node exporter with no published port, so you can run several copies:

   ```yaml
     worker:
       image: prom/node-exporter:v1.13.1
   ```

2. Start three copies:

   ```bash
   docker compose up -d --scale worker=3
   docker compose ps worker
   ```

   You see `pca-lab-worker-1`, `-2` and `-3`, each `Up`. Docker Compose's internal DNS answers the name `worker` with the IP address of every copy.

## 2. Discover them through DNS

3. Add this job at the end of `scrape_configs` in `prometheus/prometheus.yml` (indented like the other jobs). Prometheus looks up the A records for `worker` every 10 seconds and scrapes port 9100 on each address:

   ```yaml
     - job_name: workers
       dns_sd_configs:
         - names: ["worker"]
           type: A
           port: 9100
           refresh_interval: 10s
   ```

4. Check and reload:

   ```bash
   docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
   curl -X POST localhost:9090/-/reload
   ```

5. In the Prometheus UI (port 9090), open **Status > Target health**. After up to 20 seconds the `workers` job shows three endpoints, named by IP address and port, all **UP**. Open **Status > Service discovery** and expand `workers`: each target's discovered labels include `__meta_dns_name="worker"` and an `__address__`. You never listed an address: discovery did.

## 3. Scale up and down

6. In **Query**, run:

   ```promql
   count(up{job="workers"})
   ```

   It returns `3`. Scale to five, wait 30 seconds and run the query again:

   ```bash
   docker compose up -d --scale worker=5
   ```

   It returns `5`. Scale down to two:

   ```bash
   docker compose up -d --scale worker=2
   ```

   After about 30 seconds the query returns `2`, and the Target health page lists two endpoints.
7. A removed target doesn't leave a target that is down (`up == 0`): it is simply gone. When Prometheus stops scraping a target, it writes a **staleness marker** into each of its series, so they end within a couple of scrape intervals instead of lingering for the five-minute lookback window. Compare:

   ```promql
   count(up{job="workers"})
   ```

   ```promql
   count(count_over_time(up{job="workers"}[10m]))
   ```

   The first returns `2` (now). The second counts every worker seen in the last ten minutes: `5`. This is why `up == 0` alerts catch targets that are still configured but failing, while a target that vanishes from discovery needs a different check, such as `absent()` or a count that drops.

## 4. Pull versus push

8. Every target here was **pulled**: Prometheus decided when to scrape, and `up` tells you whether each scrape worked. With **push**, the target would send data when it chose, and silence could mean "healthy and idle" or "dead". That's why Prometheus pulls by default and keeps push (the Pushgateway, in a later lab) for short batch jobs that end before they can be scraped.

## Check your work

- The `workers` job showed three targets without any address in the configuration.
- `count(up{job="workers"})` followed the scale: 3, 5, 2.
- The 10-minute count showed 5 after scaling down.

## Clean up

Later labs replace `prometheus.yml` and `compose.yaml`, so remove what you added:

```bash
docker compose rm -sf worker
```

Then delete the `worker` service from `compose.yaml` and the `workers` job from `prometheus/prometheus.yml`, check the configuration with `promtool` and reload. When you finish for the day, run `docker compose down` and stop the Codespace at github.com/codespaces.

## Troubleshooting

- **The `workers` job shows no targets.** Check the job is under `scrape_configs` with the same indentation as the others, and that `docker compose ps worker` shows running copies. The DNS name is the Compose service name, `worker`.
- **`docker compose up --scale` fails with a port conflict.** You gave `worker` a `ports:` entry. Scaled services can't share a published host port; remove it.
- **Old worker targets stay on the Target health page.** Wait for the next refresh (10 seconds) plus two scrape intervals.
