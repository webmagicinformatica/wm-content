# prometheus.yml: global settings, scrape configs and rule files

You add a new server to a scrape job, reload Prometheus, and nothing changes. The new target never appears. The log shows a YAML indentation error, and Prometheus has quietly kept its old configuration. Knowing how the file is laid out, and checking it before every reload, saves you from this kind of surprise.

## Flags and the configuration file

Prometheus takes its settings from two places.

- **Command-line flags** set system parameters that stay fixed while the process runs: where the database lives (`--storage.tsdb.path`, default `data/`), the address the web server listens on (`--web.listen-address`, default `0.0.0.0:9090`), which file to load (`--config.file`) and whether the HTTP reload endpoint is on (`--web.enable-lifecycle`).
- **The configuration file**, usually called `prometheus.yml`, says what to scrape and how, which rule files to load, where to send alerts and where to send data for remote storage.

Changing a flag means restarting the process. Changing the file only needs a reload, which is why most day-to-day work happens in the file.

Retention is the setting that moved. It used to be set with the flags `--storage.tsdb.retention.time` and `--storage.tsdb.retention.size`. Current Prometheus 3 releases set it in the configuration file instead, under `storage.tsdb.retention` with `time` and `size`, and mark the two flags as deprecated. The flags still work, and many existing servers and older guides use them, so recognise both.

## The main blocks

| Block | What it holds |
|---|---|
| `global` | defaults for every job: `scrape_interval` (default 1m), `scrape_timeout` (default 10s), `evaluation_interval` (default 1m), `external_labels` |
| `rule_files` | a list of file paths or globs that hold recording and alerting rules |
| `alerting` | the `alertmanagers` that receive alerts |
| `scrape_configs` | one entry per job: what to scrape and how |
| `remote_write`, `remote_read` | endpoints of long-term storage systems |
| `storage` | local storage settings such as `tsdb.retention` (`time`, `size`) |

`evaluation_interval` is how often Prometheus evaluates recording and alerting rules. `external_labels` are added to series and alerts whenever Prometheus talks to an external system, such as Alertmanager, a federating server or remote storage. A typical use is a `region` or `cluster` label, so you can tell several servers apart later.

## A scrape config

Each entry in `scrape_configs` describes one job.

- `job_name`: becomes the `job` label on every series from this job. It must be unique.
- `static_configs`: a list of `targets`, each written as `host:port`, with optional extra `labels` for those targets.
- `scrape_interval` and `scrape_timeout`: override the global values for this job only. The timeout cannot be greater than the interval.
- `metrics_path`: the HTTP path to scrape. The default is `/metrics`.
- `scheme`: `http` (the default) or `https`.

Static targets are the simplest kind. Service discovery and relabeling add more keys to the same job entry, but the shape stays the same.

## Worked example

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s
  external_labels:
    region: eu-west

rule_files:
  - "rules/*.yml"

alerting:
  alertmanagers:
    - static_configs:
        - targets: ["alertmanager:9093"]

scrape_configs:
  - job_name: prometheus
    static_configs:
      - targets: ["localhost:9090"]

  - job_name: api
    scrape_interval: 30s
    metrics_path: /internal/metrics
    static_configs:
      - targets: ["api-1.example.com:8080", "api-2.example.com:8080"]
        labels:
          env: prod
```

Read it from the top. Every job is scraped every 15 seconds and rules run every 15 seconds, except the `api` job, which overrides its interval to 30 seconds and scrapes a non-default path. Both API servers get an extra `env="prod"` label. Anything sent to Alertmanager or remote storage carries `region="eu-west"`. Rules are read from every `.yml` file in the `rules` folder; a relative path is resolved from the folder that holds the configuration file.

## Check before you reload

`promtool` ships with Prometheus and checks a configuration file without starting a server:

```bash
promtool check config prometheus.yml
```

A good file prints `SUCCESS: prometheus.yml is valid prometheus config file syntax`. The command also checks the rule files the configuration lists. A bad file prints `FAILED:` with the reason, such as an unknown field or a bad duration, and exits with a non-zero code, so the same command works as a step in a CI pipeline.

If Prometheus runs in a container, run the same command inside it, for example with `docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml`, pointing at the path where the file is mounted.

Then reload without a restart, in one of two ways:

- send the process a `SIGHUP` signal, for example `kill -HUP <pid>`;
- send an HTTP POST to `/-/reload`, which works only when Prometheus was started with `--web.enable-lifecycle`.

```bash
curl -X POST http://localhost:9090/-/reload
```

If the new file is invalid, Prometheus rejects it, logs the error and keeps running with the old configuration. The metric `prometheus_config_last_reload_successful` drops to 0 after a failed reload, which makes it a good thing to alert on.

Finally, open **Status > Configuration** in the web UI. It shows the configuration Prometheus actually loaded, with every default filled in. This is the quickest way to confirm a reload worked, and to see default values you never wrote down.

## Try it

1. On a test Prometheus started with `--web.enable-lifecycle`, open **Status > Configuration** and find `scrape_timeout` in the `global` block.
2. In `prometheus.yml`, set the global `scrape_interval` to `10s`.
3. Run `promtool check config prometheus.yml` and read the SUCCESS line.
4. Reload with `curl -X POST http://localhost:9090/-/reload` and refresh **Status > Configuration** to see the new value.
5. Misspell `scrape_configs` as `scrape_config`, run `promtool check config` again and read the FAILED line. Try a reload and check the server keeps its old configuration.
6. Clean up: put the original spelling and interval back, check the file, and reload.

## Exam tips

- Defaults to know: `scrape_interval` 1m, `scrape_timeout` 10s, `evaluation_interval` 1m, `metrics_path` `/metrics`, `scheme` `http`.
- The storage path and the listen address are command-line flags, not configuration file settings. Retention is set under `storage.tsdb.retention` in the file in current Prometheus 3 releases; the `--storage.tsdb.retention.*` flags are deprecated but still work.
- Reload with `SIGHUP` or `POST /-/reload`; the HTTP endpoint needs `--web.enable-lifecycle`. An invalid file is rejected and the old configuration stays.
- `scrape_timeout` cannot be greater than `scrape_interval`.
- `external_labels` are attached when Prometheus talks to external systems, not to every query result inside the server.

## Key terms

- **Job**: a named group of targets scraped the same way; its name becomes the `job` label.
- **Target**: one endpoint that Prometheus scrapes, written as `host:port`.
- **External labels**: labels added when data or alerts leave this Prometheus server.
- **promtool**: the command-line tool that checks configuration and rule files.
- **Lifecycle API**: the `/-/reload` and `/-/quit` endpoints, turned on with `--web.enable-lifecycle`.
