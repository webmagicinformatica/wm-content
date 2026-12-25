# Long-term metrics: remote write, Thanos and Grafana Mimir

Your manager asks how this month's checkout latency compares with the same month last year. Your Prometheus keeps a few weeks of data. You also run three clusters, each with its own Prometheus, and nobody can see all of them in one query. A single Prometheus is a notebook on your desk. For months of history and a global view, you need an archive in the basement where every notebook is filed and indexed: **remote write** into **Grafana Mimir**, or **Thanos**.

## Why one Prometheus is not enough

- **Retention**: Prometheus keeps data on local disk, by default for 15 days. Longer retention needs bigger disks on one machine.
- **One server**: if it is down, its data and queries are unavailable.
- **One view**: each Prometheus sees only its own targets. A question across clusters needs every server.

## Remote write

**Remote write** makes Prometheus stream every sample it ingests to a remote store, as well as keeping it locally:

```yaml
remote_write:
  - url: https://mimir.example.com/api/v1/push
    queue_config:
      max_shards: 50
```

- Samples go through the **write-ahead log (WAL)** and a set of **queues** (shards). If the remote store is slow or down, Prometheus retries from the WAL and adds shards when it falls behind. `queue_config` tunes this; the defaults are a sensible start.
- **Remote-Write 2.0** is a newer version of the protocol that sends metadata, exemplars and native histograms more efficiently. Check that your receiver supports it before you turn it on.
- **Agent mode** (`prometheus --agent`) turns Prometheus into a scrape-and-forward agent: it scrapes and remote-writes, but keeps no long-term local storage and answers no queries. It suits edge clusters that only ship data.

## Thanos

**Thanos** adds long-term storage and a global view to existing Prometheus servers using object storage:

| Component | Role |
|---|---|
| **Sidecar** | Runs next to each Prometheus, uploads its finished TSDB blocks to object storage and answers queries for recent data |
| **Store gateway** | Serves queries for the blocks in object storage |
| **Querier** | One PromQL endpoint over all sidecars and store gateways; **deduplicates** data from HA pairs |
| **Compactor** | Compacts blocks and **downsamples** old data so long-range queries stay fast |
| **Receive** | An alternative to sidecars: accepts remote write |

Thanos suits teams that want to keep their Prometheus servers as they are and add history and a global view around them.

## Grafana Mimir

**Grafana Mimir** is a horizontally scalable, **multi-tenant** remote write target:

- Prometheus servers (or agents, the Collector or Grafana Alloy) remote-write to it;
- it stores data in **object storage**, so retention is limited by budget, not disk size;
- it is **PromQL-compatible**: Grafana queries Mimir as a Prometheus data source;
- **query sharding** splits large queries across many queriers;
- tenants (separated by a header on each request) keep teams' data apart.

Mimir shares its architecture ideas with Grafana Loki and Grafana Tempo: stateless distributors and queriers, and object storage for the data.

## High availability

Run **two identical Prometheus servers** scraping the same targets, with one difference: an external label such as `replica="a"` and `replica="b"`. If one stops, the other still has the data. The long-term store **deduplicates** the pair: the Thanos Querier by the replica label, and Mimir by its HA tracker, which accepts samples from one replica at a time.

## Managed choices

If you would rather not run the storage yourself, the same remote write protocol feeds **Amazon Managed Service for Prometheus**, **Google Cloud Managed Service for Prometheus**, **Azure Monitor managed Prometheus** and **Grafana Cloud**. Check each one's current pricing page; costs usually follow samples ingested, series stored and queries.

## Worked example: three clusters, one endpoint

**Lane 1, Mimir**:

1. Each of three clusters runs Prometheus with `remote_write` to `https://mimir.example.com/api/v1/push` and an external label `cluster="eu-1"`, `"eu-2"` or `"us-1"`.
2. Mimir stores the samples in object storage, keeping a year of data.
3. Grafana has one Prometheus data source pointing at Mimir. `sum by (cluster) (rate(http_requests_total[5m]))` compares all three, and a year-long latency chart works.

**Lane 2, Thanos**: the same three Prometheus servers run Thanos sidecars that upload blocks to object storage; a Querier and Store gateway serve one endpoint, and the Compactor downsamples old data.

## Try it

1. Read the remote write tuning page of the Prometheus documentation and note what `max_shards` and `capacity` do.
2. Read the architecture pages of Thanos and Grafana Mimir and draw each one's write and read paths.
3. Start Prometheus in agent mode to see the difference. Agent mode refuses rule files and alerting settings, so give it a small config: save a file `agent.yml` with a `global:` block (`scrape_interval: 15s`) and one scrape job for `localhost:9090`, then run `docker run --rm -p 9090:9090 -v "$(pwd)/agent.yml:/etc/prometheus/agent.yml" prom/prometheus:v3.17.0 --agent --config.file=/etc/prometheus/agent.yml`. The log says `Starting Prometheus Agent`; open the UI and note that there is no query page.
4. Clean up: stop the container with Ctrl+C.

## Common mistakes

- Expecting a bigger disk to solve the global-view problem.
- HA pairs without a replica label, so the long-term store cannot deduplicate them.
- Remote-writing every high-cardinality series to a paid backend without filtering.
- Querying a year of raw data without downsampling or recording rules.

## Key terms

- **Remote write**: Prometheus streaming samples to a remote store.
- **Agent mode**: Prometheus that only scrapes and forwards.
- **Sidecar**: the Thanos component next to each Prometheus.
- **Deduplication**: merging data from an HA pair into one series.
- **Multi-tenancy**: one Mimir serving separate tenants' data.
