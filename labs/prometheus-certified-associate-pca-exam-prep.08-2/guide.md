# Lab: Probe websites with the blackbox exporter and push a batch result

**Goal:** add the blackbox exporter and probe two endpoints with the multi-target pattern, then add the Pushgateway, push the result of a pretend backup job and query how old it is.

**Where and cost:** a GitHub Codespace (free monthly hours) or your own computer with Docker and Docker Compose v2. About 20 minutes. Everything runs in containers at no cost beyond your Codespace hours.

**Before you start:** continue in your `pca-lab` folder from the previous lab, with the stack and the `demo` app running (`docker compose ps`). Open a terminal in `pca-lab`.

## Add the two new services

1. Replace `compose.yaml` with this file. The `blackbox-exporter` and `pushgateway` services at the end are new; keep any extra lines your file already has, such as a Grafana volume.

   ```yaml
   services:
     prometheus:
       image: prom/prometheus:v3.17.0
       command:
         - --config.file=/etc/prometheus/prometheus.yml
         - --storage.tsdb.path=/prometheus
         - --web.enable-lifecycle
       ports:
         - "9090:9090"
       volumes:
         - ./prometheus:/etc/prometheus:ro

     node-exporter:
       image: prom/node-exporter:v1.13.1
       ports:
         - "9100:9100"

     grafana:
       image: grafana/grafana:13.0
       ports:
         - "3000:3000"

     node-exporter-2:
       image: prom/node-exporter:v1.13.1

     demo:
       build: ./app
       ports:
         - "8000:8000"

     blackbox-exporter:
       image: prom/blackbox-exporter:v0.30.0
       ports:
         - "9115:9115"

     pushgateway:
       image: prom/pushgateway:v1.11.5
       ports:
         - "9091:9091"
   ```

   The blackbox exporter runs with the configuration file built into the image, which already defines the `http_2xx` module (an HTTP GET that succeeds on any 2xx status).

2. Start the new containers:

   ```bash
   docker compose up -d
   docker compose ps
   ```

   `blackbox-exporter` and `pushgateway` now show a status starting with `Up`. Test a probe by hand before Prometheus uses it:

   ```bash
   curl -s "localhost:9115/probe?target=http://demo:8000/&module=http_2xx" | grep -E "^probe_(success|http_status_code)"
   ```

   You get `probe_http_status_code 200` and `probe_success 1`. The exporter runs inside the Compose network, so it reaches the app as `demo:8000`.

## Add the scrape jobs

3. Replace `prometheus/prometheus.yml` with this file. The `blackbox` and `pushgateway` jobs at the end are new:

   ```yaml
   global:
     scrape_interval: 10s

   rule_files: ["/etc/prometheus/rules/*.yml"]

   scrape_configs:
     - job_name: prometheus
       static_configs:
         - targets: ["localhost:9090"]

     - job_name: node
       file_sd_configs:
         - files: ["/etc/prometheus/targets/*.json"]
       relabel_configs:
         - source_labels: [team]
           target_label: owner
       metric_relabel_configs:
         - source_labels: [__name__]
           regex: node_scrape_collector_.*
           action: drop

     - job_name: demo
       static_configs:
         - targets: ["demo:8000"]

     - job_name: blackbox
       metrics_path: /probe
       params:
         module: [http_2xx]
       static_configs:
         - targets:
             - https://prometheus.io
             - http://demo:8000/
       relabel_configs:
         - source_labels: [__address__]
           target_label: __param_target
         - source_labels: [__param_target]
           target_label: instance
         - target_label: __address__
           replacement: blackbox-exporter:9115

     - job_name: pushgateway
       honor_labels: true
       static_configs:
         - targets: ["pushgateway:9091"]
   ```

   The three relabel rules are the multi-target pattern: the site moves into `__param_target` (sent as `?target=`), is copied into `instance` so your series are labelled with the site, and `__address__` is pointed at the exporter. `honor_labels: true` keeps the `job` label a batch job pushes, instead of renaming it to `exported_job`.

4. Check and reload:

   ```bash
   docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
   curl -X POST localhost:9090/-/reload
   ```

   `promtool` prints `SUCCESS`; the reload prints nothing.

5. In the **Ports** tab, open port **9090** (on your own computer, `http://localhost:9090`) and go to **Status > Target health**. The `blackbox` job lists two targets named after the sites, each with an endpoint like `http://blackbox-exporter:9115/probe?module=http_2xx&target=...`, and both are **UP**. The `pushgateway` job has one target, **UP**.

## Query the probes

6. In **Query**, run each expression and select **Execute**:

   ```promql
   probe_success
   ```

   Two series, `instance="https://prometheus.io"` and `instance="http://demo:8000/"`, both with the value `1`.

   ```promql
   probe_http_status_code
   ```

   Both show `200`.

   ```promql
   (probe_ssl_earliest_cert_expiry - time()) / 86400
   ```

   One series, for `https://prometheus.io` only (the demo app has no TLS), showing the days until its certificate expires. Your number depends on the day you run it.

   If a probe shows `0`, run it by hand with `debug=true`, for example `curl -s "localhost:9115/probe?target=https://prometheus.io&module=http_2xx&debug=true" | head -20`, and read which step failed. The exporter's own page on port **9115** also lists **Recent Probes** with their logs.

## Push a batch result

7. Push a fixed timestamp, as a backup job would at the end of its run:

   ```bash
   echo 'backup_last_success_timestamp_seconds 1767000000' | curl --data-binary @- localhost:9091/metrics/job/backup
   ```

   Open port **9091** from the **Ports** tab: the Pushgateway page shows a group `job="backup"` with your metric and the `push_time_seconds` it added.

8. After the next scrape (about 10 seconds), query the age of the last backup in minutes:

   ```promql
   (time() - backup_last_success_timestamp_seconds) / 60
   ```

   You get one series with `job="backup"` (not `job="pushgateway"`, thanks to `honor_labels`) and a large number of minutes, because 1767000000 is a date in the past.

9. Push again with the real time:

   ```bash
   echo "backup_last_success_timestamp_seconds $(date +%s)" | curl --data-binary @- localhost:9091/metrics/job/backup
   ```

   Run the age query again after 10 to 20 seconds. It now shows a value below 1 minute, and it keeps growing until the next push: the Pushgateway keeps the last value however long ago it was pushed.

10. Delete the group:

    ```bash
    curl -X DELETE localhost:9091/metrics/job/backup
    ```

    The group disappears from the Pushgateway page, and within a few scrapes the age query returns no data.

## Check your work

- `probe_success` is `1` for both `https://prometheus.io` and `http://demo:8000/`.
- `(probe_ssl_earliest_cert_expiry - time()) / 86400` shows the days until the prometheus.io certificate expires.
- The backup age query returned a value with `job="backup"` before you deleted the group.

## Clean up

- Keep the blackbox exporter and the Pushgateway running for the next labs, or run `docker compose down` if you finish for the day.
- Stop the Codespace at github.com/codespaces so it doesn't use your free monthly hours.
