# Lab: Start Prometheus, node exporter and Grafana with Docker Compose

**Goal**: start the lab stack (Prometheus, the node exporter and Grafana) with Docker Compose, check that both scrape targets are UP, read the `up` series, and change the scrape interval with a live reload.

**Where and cost**: a GitHub Codespace from the Blank template (it uses your free monthly Codespaces hours) or your own computer with Docker Desktop or Docker Engine and Docker Compose v2. About 15 minutes. No cost within the free hours.

**Before you start**

- A GitHub account (for a Codespace), or Docker with Compose v2 on your computer. Check with `docker compose version`.
- On your own computer, ports 9090, 9100 and 3000 must be free.

This lab creates the `pca-lab` folder that every later lab builds on, so keep it.

## Step 1: Open a terminal and make the folder

1. Go to **github.com/codespaces** and select **New codespace**, or open **github.com/codespaces/templates**, find **Blank** and select **Use this template**. The codespace opens in a browser editor with a terminal at the bottom.
2. In the terminal, create the folder and its `prometheus` subfolder:

```bash
mkdir -p pca-lab/prometheus
cd pca-lab
```

On your own computer, run the same two commands in any terminal where Docker works.

## Step 2: Write the Prometheus configuration

Create `prometheus/prometheus.yml` (in a Codespace: **File > New File**, or run `code prometheus/prometheus.yml`) with this content:

```yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: prometheus
    static_configs:
      - targets: ["localhost:9090"]

  - job_name: node
    static_configs:
      - targets: ["node-exporter:9100"]
```

- `scrape_interval: 15s` overrides the default of 1 minute for every job.
- The `prometheus` job scrapes Prometheus's own `/metrics` page. Inside its container, Prometheus is `localhost:9090`.
- The `node` job scrapes the node exporter by its Compose service name.

## Step 3: Write the Compose file

Create `compose.yaml` in the `pca-lab` folder:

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

- The whole `prometheus/` folder is mounted read-only at `/etc/prometheus`, so later files (rules and targets) are already inside the container.
- `--web.enable-lifecycle` enables the `/-/reload` endpoint you use in step 5.
- Here the node exporter runs in a container and reports what that container can see. That is fine for learning; the node exporter documentation explains the extra settings needed to monitor a real host from a container.

## Step 4: Start the stack and check the targets

1. Start everything in the background:

```bash
docker compose up -d
```

Docker pulls the three images the first time (this takes a minute), then prints that each container is `Started`.

2. Check the services:

```bash
docker compose ps
```

You should see `prometheus`, `node-exporter` and `grafana`, each with a status that starts with `Up`. If `prometheus` is missing, run `docker compose logs prometheus`; the log names the problem, usually a YAML indentation error.

3. Open the Prometheus UI on port 9090. In a Codespace, open the **Ports** tab next to **Terminal**, find port **9090** and select the globe icon (**Open in Browser**). On your own computer, go to `http://localhost:9090`.
4. In the top menu, choose **Status > Target health**. You should see two jobs, `prometheus` and `node`, each with one endpoint in state **UP**. The page also shows when each target was last scraped.

## Step 5: Query `up` and change the scrape interval

1. Select **Query** in the top menu. Type `up` in the expression box and select **Execute**. The **Table** tab shows two series:

```text
up{instance="localhost:9090", job="prometheus"}        1
up{instance="node-exporter:9100", job="node"}          1
```

Prometheus writes `up` itself for every scrape: `1` means the last scrape succeeded, `0` means it failed. The `job` and `instance` labels come from your configuration.

2. Choose **Status > Configuration**. Near the top, `scrape_interval: 15s` is shown under `global`.
3. Edit `prometheus/prometheus.yml` and change the interval to 10 seconds. The whole file now reads:

```yaml
global:
  scrape_interval: 10s

scrape_configs:
  - job_name: prometheus
    static_configs:
      - targets: ["localhost:9090"]

  - job_name: node
    static_configs:
      - targets: ["node-exporter:9100"]
```

4. Check the file inside the container, then reload:

```bash
docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
curl -X POST localhost:9090/-/reload
```

`promtool` prints `SUCCESS: /etc/prometheus/prometheus.yml is valid prometheus config file syntax`. The reload command prints nothing when it works.

5. Refresh **Status > Configuration**. It now shows `scrape_interval: 10s`.

If you see `Lifecycle API is not enabled`, the `--web.enable-lifecycle` flag is missing from `compose.yaml`; fix it and run `docker compose up -d` again.

## Step 6: Open Grafana

1. Open port **3000** the same way (Ports tab, or `http://localhost:3000`).
2. Sign in with **Email or username**: `admin` and **Password**: `admin`.
3. Grafana asks you to set a new password. Type one you will remember and select **Submit**. You land on the Grafana home page.

Grafana is running but not yet connected to Prometheus; you add the data source in a later lab.

## Check your work

- **Status > Target health** shows both targets, `prometheus` and `node`, as **UP**.
- The query `up` returns two series, both with the value `1`.
- After the reload, **Status > Configuration** shows `scrape_interval: 10s`.
- Grafana opens on port 3000 and accepts your new password.

## Clean up

Keep the `pca-lab` folder: every later lab builds on it. When you finish for the day:

```bash
docker compose down
```

This stops and removes the containers; your files stay. Then stop the Codespace so it doesn't use your free hours: go to **github.com/codespaces**, open the **...** menu next to your codespace and select **Stop codespace**. Next time, open the same codespace, `cd pca-lab` and run `docker compose up -d`.
