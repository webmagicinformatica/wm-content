# Your Prometheus lab: Docker Compose in a Codespace or on your laptop

Reading about Prometheus only gets you so far. To learn PromQL, relabeling and alerting, you need a real Prometheus server with real targets, and you need to break it and fix it. The lab for every hands-on exercise is one small Docker Compose project that you build up step by step. It starts with three containers: Prometheus, the node exporter and Grafana.

Think of the Compose file as a recipe card: the same card gives you the same kitchen on any computer.

## Two free places to run it

| Option | What you need | Watch out for |
|---|---|---|
| GitHub Codespace | A GitHub account; create a codespace from the **Blank** template, which already has Docker | Free monthly hours are limited: stop the codespace when you finish |
| Your own computer | Docker Desktop (Windows, macOS) or Docker Engine with the Compose plugin (Linux) | Ports 9090, 9100 and 3000 must be free |

Both run the same files and give the same results. A Codespace saves you installing anything; your own computer saves your free hours.

## The lab folder

Everything lives in one folder, `pca-lab/`, which grows lab by lab:

```text
pca-lab/
├── compose.yaml
└── prometheus/
    └── prometheus.yml
```

Later labs add rule files, a targets folder, a small Python app, Alertmanager and a Grafana dashboard to the same folder.

## Pinned images

The Compose file pins each image to a version, so everyone runs the same software:

- `prom/prometheus:v3.17.0`
- `prom/node-exporter:v1.13.1`
- `grafana/grafana:13.0`

Newer patch versions behave the same for these labs. Pinning matters because `latest` can change under you between two lab sessions.

## The Compose file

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
```

A few details are worth noticing:

- The whole `prometheus/` folder is mounted **read-only** (`:ro`) at `/etc/prometheus`. Prometheus only reads its configuration, and later files such as rules sit in the same folder.
- `--web.enable-lifecycle` turns on the HTTP endpoints for reload and shutdown. They are off by default.
- All three services share one Compose network, so Prometheus reaches the node exporter by its service name: `node-exporter:9100`.

## Ports

| Service | Port | What you open there |
|---|---|---|
| Prometheus | 9090 | The web UI: Query, Alerts, Status |
| Node exporter | 9100 | Its `/metrics` page |
| Grafana | 3000 | Dashboards (first login admin / admin) |

On your own computer you open `http://localhost:9090`. In a Codespace, the **Ports** tab lists each forwarded port; select the globe icon to open it in your browser. From the terminal, `localhost` works in both cases.

## Everyday commands

```bash
docker compose up -d              # start everything in the background
docker compose ps                 # list the services and their state
docker compose logs prometheus    # read the Prometheus log
docker compose down               # stop and remove the containers
```

Run them from the `pca-lab` folder. `docker compose ps` should show all three services running. If Prometheus exits straight away, its log usually names the line in `prometheus.yml` it could not parse.

## Reloading without a restart

When you change `prometheus.yml`, you don't need to restart the container. Because the lifecycle endpoint is on, you can ask Prometheus to re-read its files:

```bash
curl -X POST localhost:9090/-/reload
```

If the new file is invalid, Prometheus rejects it and keeps running with the old configuration, and the log says why. Sending the process a SIGHUP signal does the same job. Without `--web.enable-lifecycle`, the `/-/reload` endpoint is not available.

## A worked example: proving the lab works

After `docker compose up -d`, open Prometheus on port 9090 and choose **Status > Target health**. You should see two targets, `prometheus` and `node`, both **UP**. Then run this query on the **Query** page:

```promql
up
```

It returns one series per target, each with the value `1`. The `up` series is written by Prometheus itself for every scrape: `1` means the last scrape succeeded, `0` means it failed.

Finally, open Grafana on port 3000. Sign in with `admin` / `admin` and set a new password when it asks. You connect it to Prometheus later.

## Try it

1. Create a Codespace from the Blank template, or open a terminal where Docker runs.
2. Make `pca-lab/prometheus/`, then write the two files above (the guided lab gives `prometheus.yml`).
3. Run `docker compose up -d` and `docker compose ps`.
4. Open port 9090 and check **Status > Target health**.
5. When you finish, run `docker compose down` and stop the Codespace at github.com/codespaces.

## Exam tips

- Prometheus listens on port **9090** by default, and the node exporter on **9100**.
- `up` is 1 when the last scrape of a target succeeded and 0 when it failed.
- Reload configuration with `POST /-/reload` (needs `--web.enable-lifecycle`) or a SIGHUP; an invalid file is rejected and the old one stays.
- The storage path and the listen address are command-line flags, not settings in `prometheus.yml`. Retention now belongs in `prometheus.yml` (`storage.tsdb.retention`); the old retention flags are deprecated.

## Key terms

- **Docker Compose**: a tool that runs several containers from one YAML file.
- **Codespace**: a cloud development machine from GitHub, with a terminal and an editor in the browser.
- **Target**: an endpoint Prometheus scrapes for metrics.
- **Lifecycle endpoint**: `/-/reload` and `/-/quit`, enabled with `--web.enable-lifecycle`.
