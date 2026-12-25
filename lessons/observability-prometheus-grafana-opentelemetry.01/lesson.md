# Your observability lab: Docker Compose in a Codespace or on your laptop

Reading about Prometheus and Grafana only goes so far. To learn observability you need a system that produces real metrics, logs and traces, and that sometimes misbehaves. The labs give you exactly that: a small shop application and the open source stack around it, all started with one Docker Compose command. The Compose file is a recipe card: the same card gives you the same kitchen on any computer.

## Two free ways to run the labs

| | GitHub Codespace | Your own computer |
|---|---|---|
| What you need | A GitHub account | Docker Desktop, or Docker Engine with the Compose plugin |
| How to start | Go to github.com/codespaces and create a Codespace from the **Blank** template | Open a terminal in an empty folder |
| Docker | Already installed | You install it |
| Ports | Forwarded for you: open them from the **Ports** tab | `http://localhost:<port>` |
| Cost | Free monthly hours on personal accounts | Free |

A Codespace uses your free hours while it runs, so **stop it when you finish** (from github.com/codespaces, or the Codespaces menu in the editor). Check GitHub's current documentation for how many free hours your account includes.

## The lab folder

Everything lives in one folder, `obs-lab/`, which grows lab by lab:

```text
obs-lab/
  compose.yaml          every service, started together
  app/                  the shop and inventory services (one app.py)
  prometheus/           prometheus.yml and, later, rules
  alertmanager/         added with alerting
  webhook/              a small receiver that prints notifications
  grafana/              data sources, dashboards and their provisioning files
  otel/                 the OpenTelemetry Collector configuration
  tempo/  loki/  alloy/ traces, logs and log shipping
  k8s/                  the Kubernetes version, for the kind labs
```

Each lab gives you the full content of every file it changes, or the exact lines to change in a small edit, so you can always rebuild the folder from scratch.

## The shop app

The application is deliberately small: one Python Flask program, `app.py`, run twice with a different `ROLE`.

- **shop** (`ROLE=shop`, port 8080) serves `/` and `/checkout`. A checkout calls the second service.
- **inventory** (`ROLE=inventory`) answers `/reserve`.
- Both expose **`/metrics`** using the Prometheus Python client, with a counter `shop_requests_total` (labels `service`, `route` and `code`) and a histogram `shop_request_duration_seconds`.
- Both write one **JSON log line** per request.
- A **load generator** (`loadgen`, a small curl container) calls the shop twice a second so there is always traffic.

The app **fails and slows down on purpose**. The environment variable `ERROR_RATE` (default `0.02`) makes about 2% of requests fail, and `SLOW_RATE` (default `0.05`) makes about 5% slow. That gives your dashboards, alerts and traces something real to find.

## The first stack

```yaml
services:
  prometheus:
    image: prom/prometheus:v3.17.0
    command:
      - --config.file=/etc/prometheus/prometheus.yml
      - --web.enable-lifecycle
    volumes:
      - ./prometheus:/etc/prometheus:ro
    ports:
      - "9090:9090"
  node-exporter:
    image: prom/node-exporter:v1.13.1
    ports:
      - "9100:9100"
  grafana:
    image: grafana/grafana:13.4.1
    ports:
      - "3000:3000"
  shop:
    build: ./app
    environment:
      ROLE: shop
    ports:
      - "8080:8080"
  inventory:
    build: ./app
    environment:
      ROLE: inventory
```

The `loadgen` service completes the file in the lab. Services on one Compose network reach each other by name, so Prometheus scrapes `shop:8080`, and the shop calls `inventory`.

**Pinned images** keep the labs repeatable: `prom/prometheus:v3.17.0`, `prom/node-exporter:v1.13.1` and `grafana/grafana:13.4.1` now, and later `otel/opentelemetry-collector-contrib:0.167.0`, `grafana/loki:3.7.11`, `grafana/tempo:3.1.2` and `grafana/alloy:v1.23.0`. A pinned tag never changes under you, unlike `latest`.

## Ports

| Service | Port | What you open |
|---|---|---|
| Prometheus | 9090 | Query page and **Status > Target health** |
| Grafana | 3000 | Sign in with `admin` / `admin`, then set a new password |
| shop | 8080 | `/`, `/checkout` and `/metrics` |
| node exporter | 9100 | `/metrics` for the host |

## The four commands

```bash
docker compose up -d --build   # build the app image and start everything in the background
docker compose ps              # list services and their state
docker compose logs shop       # read one service's logs
docker compose down            # stop and remove the containers
```

Add `-v` to `down` only when you want to delete stored data as well.

The two Kubernetes labs use **kind** (Kubernetes in Docker), which runs a small Kubernetes cluster inside containers in the same Codespace or on the same computer.

## Worked example: the first start

1. Create the Codespace, make `obs-lab/`, and add the files from the lab.
2. Run `docker compose up -d --build`. The first run downloads images and builds the app, which takes a minute or two.
3. `docker compose ps` lists six running services.
4. Open port 9090: **Status > Target health** shows the Prometheus, node exporter, shop and inventory targets all **UP**.
5. Open port 3000 and sign in to Grafana. It is empty for now; you connect it to Prometheus in a later lab.

## Try it

1. Create a Codespace from the Blank template, or open a terminal with Docker.
2. Run `docker run --rm hello-world` to check that Docker works.
3. Run `docker compose version` to check the Compose plugin.
4. Clean up: nothing was created except the test image; stop the Codespace if you are done for the day.

## Common mistakes

- Leaving a Codespace running overnight and using up free hours.
- Opening `localhost` in your browser while working in a Codespace instead of using the Ports tab.
- Running `docker compose down -v` and losing data you wanted to keep.
- Using `latest` image tags, so the lab behaves differently next month.

## Key terms

- **Docker Compose**: a tool that starts several containers from one YAML file.
- **Codespace**: a cloud development environment from GitHub, with Docker installed.
- **Pinned image**: an image referenced by an exact version tag.
- **Port forwarding**: making a port inside the Codespace reachable from your browser.
- **kind**: Kubernetes in Docker, a local cluster for testing.
