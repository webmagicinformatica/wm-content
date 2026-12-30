# Lab: Send samples to a central Prometheus with remote write, and pull with federation

**Goal:** work around the limits of one local Prometheus: run a second, "central" Prometheus that accepts remote write, send it a filtered set of series, check the sender's queue metrics, pull series over the federation endpoint, and look at where a Prometheus keeps its data.

**Where and cost:** your `pca-lab` Codespace (or your own computer with Docker and Docker Compose v2). No cost beyond your Codespace hours. About 20 minutes.

**Before you start:** continue in your `pca-lab` folder from the lab "Add targets with file-based discovery and relabeling", with the stack running (`docker compose ps`). Watch the lessons "Storage: the local TSDB, retention and the WAL" and "Prometheus limitations: long-term storage, HA, federation and remote write" first.

## 1. A central Prometheus that accepts remote write

1. Add this service at the end of `compose.yaml`, under `services:`. It uses the image's built-in configuration (which scrapes only itself), turns on the remote-write receiver, and keeps data for two days. Its UI is published on port 9092:

   ```yaml
     prometheus-central:
       image: prom/prometheus:v3.17.0
       command:
         - --config.file=/etc/prometheus/prometheus.yml
         - --storage.tsdb.path=/prometheus
         - --storage.tsdb.retention.time=2d
         - --web.enable-remote-write-receiver
       ports:
         - "9092:9090"
   ```

2. Start it:

   ```bash
   docker compose up -d prometheus-central
   ```

   In a real setup the receiver would be a long-term store such as Thanos, Cortex, Mimir or a managed service; a second Prometheus shows the same protocol.

## 2. Send a filtered set of series

3. Add a `remote_write` block to `prometheus/prometheus.yml`, at the top level (for example just before `scrape_configs:`). The `write_relabel_configs` keep only two metric names, so the central server gets a small slice instead of everything:

   ```yaml
   remote_write:
     - url: http://prometheus-central:9090/api/v1/write
       write_relabel_configs:
         - source_labels: [__name__]
           regex: "up|node_load1"
           action: keep
   ```

4. Check and reload:

   ```bash
   docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
   curl -X POST localhost:9090/-/reload
   ```

5. Open the central server on port 9092 and run:

   ```promql
   count by (__name__, job, app) ({__name__=~"up|node_load1"})
   ```

   After about 30 seconds you see `up` and `node_load1` for the jobs of your lab Prometheus (`prometheus` and `node`), plus the central server's own `up` series, which has the extra label `app="prometheus"` from the image's built-in configuration. No other metric of your lab arrives.
6. Back on your lab Prometheus (port 9090), check the sender's side:

   ```promql
   prometheus_remote_storage_samples_total
   ```

   A counter that grows with each batch sent, labelled with the `url`. Other `prometheus_remote_storage_*` metrics show failures, retries and how far behind the queue is; alert on them in production. Remote write reads from the WAL, so a short outage of the receiver doesn't lose samples.

## 3. Federation: pull instead of push

7. A Prometheus also serves selected series on `/federate` for another Prometheus to scrape:

   ```bash
   curl -sG localhost:9090/federate --data-urlencode 'match[]={job="node"}' | grep -E '^node_load1\{'
   ```

   You see `node_load1` lines for each node exporter target, with their labels and a timestamp. A global Prometheus would scrape this endpoint with `honor_labels: true`. Federation suits a few aggregated series (for example from recording rules), not copying everything; remote write is the usual choice for long-term storage.

## 4. Where the data lives

8. List the data folder of your lab Prometheus and check its retention:

   ```bash
   docker compose exec prometheus ls /prometheus /prometheus/wal
   ```

   You see `wal` (the write-ahead log, which protects recent samples from a crash), `chunks_head` (the in-memory head block's chunks) and, after a few hours, block folders with long names (each a two-hour block of compacted data). In the UI, **Status > Runtime & Build Information** shows the storage retention: `15d` here (the default), and `2d` on the central server on port 9092.

## Check your work

- The central server has `up` and `node_load1` from your lab, and no other lab metric.
- `prometheus_remote_storage_samples_total` is growing on the lab Prometheus.
- `/federate` returned `node_load1` lines.

## Clean up

Remove the `remote_write` block from `prometheus/prometheus.yml`, check and reload. Then remove the central server and its service from `compose.yaml`:

```bash
docker compose rm -sf prometheus-central
```

Keep the rest; later labs build on it. When you finish for the day, run `docker compose down` and stop the Codespace at github.com/codespaces.

## Troubleshooting

- **Nothing arrives on the central server.** Check it was started with `--web.enable-remote-write-receiver`, and read `docker compose logs prometheus --tail 10` on the sender for `remote_write` errors such as `404` (receiver off) or `connection refused` (wrong name or port).
- **Every metric arrives.** The `write_relabel_configs` are not under the `remote_write` entry. Check the indentation.
- **Port 9092 is already used.** Publish another host port, for example `"9095:9090"`, and open that one.
