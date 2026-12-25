# Lab: Expose custom metrics with the node exporter's textfile collector and lint them with promtool

**Goal:** publish metrics from a script without writing an exporter: write a file in the exposition format, let the node exporter's textfile collector serve it, update it safely, catch a broken file, and lint metric names and types with `promtool check metrics`.

**Where and cost:** your `pca-lab` Codespace (or your own computer with Docker and Docker Compose v2). No cost beyond your Codespace hours. About 20 minutes.

**Before you start:** continue in your `pca-lab` folder from the lab "Probe websites with the blackbox exporter and push a batch result", with the stack running (`docker compose ps`). Watch the lessons "Naming metrics and labels" and "Exporters: node exporter and the exporter ecosystem" first.

## 1. Turn on the textfile collector

1. Make a folder for the files:

   ```bash
   mkdir -p textfile
   ```

2. In `compose.yaml`, give the `node-exporter` service a `command` and a `volumes` entry (keep its `image` and `ports` lines). The service now reads:

   ```yaml
     node-exporter:
       image: prom/node-exporter:v1.13.1
       command:
         - --collector.textfile.directory=/textfile
       volumes:
         - ./textfile:/textfile:ro
       ports:
         - "9100:9100"
   ```

   The textfile collector reads every file ending in `.prom` in that folder at each scrape.
3. Recreate the exporter:

   ```bash
   docker compose up -d node-exporter
   curl -s localhost:9100/metrics | grep node_textfile_scrape_error
   ```

   You see `node_textfile_scrape_error 0`.

## 2. Publish a metric from a "backup script"

4. Write the file the way a script should: to a temporary name, then rename it, so the exporter never reads a half-written file. This "backup" reports when it finished and how big it was:

   ```bash
   cat > textfile/backup.prom.tmp <<EOF
   # HELP backup_last_success_timestamp_seconds Unix time the last backup finished successfully.
   # TYPE backup_last_success_timestamp_seconds gauge
   backup_last_success_timestamp_seconds $(date +%s)
   # HELP backup_size_bytes Size of the last backup.
   # TYPE backup_size_bytes gauge
   backup_size_bytes{database="orders"} 52428800
   EOF
   mv textfile/backup.prom.tmp textfile/backup.prom
   curl -s localhost:9100/metrics | grep -E '^backup_|node_textfile_mtime'
   ```

   You see both `backup_` metrics and `node_textfile_mtime_seconds{file="/textfile/backup.prom"}`. Files ending in `.tmp` are ignored, which is why the rename works.
5. In the Prometheus UI (port 9090), run:

   ```promql
   (time() - backup_last_success_timestamp_seconds) / 60
   ```

   The minutes since the last backup, one series per node exporter that reads the folder (only `node-exporter:9100` here). An alert on `> 1500` (25 hours) would catch a daily backup that stopped running. Compare with the Pushgateway in the previous lab: the textfile collector suits jobs that run on a machine that already has a node exporter; the Pushgateway suits jobs with no machine of their own.

## 3. A broken file

6. Write a file that isn't valid exposition format:

   ```bash
   echo 'this is not a metric' > textfile/broken.prom
   curl -s localhost:9100/metrics | grep node_textfile_scrape_error
   docker compose logs node-exporter --tail 2
   ```

   `node_textfile_scrape_error` is now `1`, and the log names `broken.prom` with a `text format parsing error`. The other files' metrics are still served; only the broken file is skipped. Alert on `node_textfile_scrape_error == 1` so a bad file doesn't go unnoticed.
7. Remove it:

   ```bash
   rm textfile/broken.prom
   ```

## 4. Lint metrics with promtool

8. `promtool check metrics` reads exposition text on standard input and reports naming and type problems. Check your file:

   ```bash
   cat textfile/backup.prom | docker compose exec -T prometheus promtool check metrics
   ```

   It prints nothing and returns success: the names are `snake_case`, have base units (`_seconds`, `_bytes`) and have HELP text.
9. Check some badly named metrics:

   ```bash
   printf '# TYPE jobs_done counter\njobs_done 3\nBackupSize 5\n' | docker compose exec -T prometheus promtool check metrics
   ```

   It reports that `BackupSize` should be `snake_case` and has no help text, and that the counter `jobs_done` should have the `_total` suffix and has no help text. These are the naming rules the exam tests.

## Check your work

- `backup_last_success_timestamp_seconds` is in Prometheus and the "minutes since" query returns a small number.
- `node_textfile_scrape_error` went to `1` with the broken file and back to `0` after you removed it.
- `promtool check metrics` passed your file and flagged the bad names.

## Clean up

Keep the textfile collector and `backup.prom`; they do no harm. When you finish for the day, run `docker compose down` and stop the Codespace at github.com/codespaces. In the next lab, when you replace `compose.yaml`, keep the `command` and `volumes` lines of `node-exporter` (or the backup metrics disappear, which is also fine).

## Troubleshooting

- **No `node_textfile_*` metrics.** The exporter wasn't recreated with the new command. Run `docker compose up -d node-exporter` and check `docker compose ps node-exporter`.
- **`backup_` metrics missing but no error.** The file name must end in `.prom`. Check `ls textfile`.
- **`promtool check metrics` hangs or checks nothing.** Add `-T` to `docker compose exec`; without it, the piped input isn't passed to the container properly.
