# Trace backends: Grafana Tempo and Jaeger

Your services now produce spans and a Collector forwards them. Somewhere they have to be stored, put back together into traces and found again when a customer says "my order failed at 14:05". That is the job of a **trace backend**. The two common open source choices are **Grafana Tempo** and **Jaeger**. Both accept OTLP, so you can try either without changing your applications.

## What a trace backend does

1. **Receive** spans, usually over OTLP from a Collector.
2. **Assemble** traces: spans of one trace arrive from many services at different times and are grouped by trace id.
3. **Store** them cheaply, because traces are large and numerous.
4. **Find** them again, by trace id (fast and exact) or by search (service, duration, status, attributes).

## Grafana Tempo

Tempo was designed to make storing traces cheap:

- **Object storage only**: Amazon S3, Google Cloud Storage, Azure Blob Storage, or local disk for labs. There is no separate database to run.
- Traces are written in **Parquet** blocks, a columnar format that makes searching attributes efficient. Tempo 3 requires the vParquet4 block format or newer.
- You query with **TraceQL**, Tempo's query language, usually from **Grafana Explore**.

Tempo is like a warehouse that keeps every parcel on cheap shelving and finds it by tracking number; the columnar blocks act as the catalogue for searches.

### Tempo 3 architecture

Tempo runs in two modes:

- **Monolithic mode**: one process does everything. It needs no queue and suits labs and small setups.
- **Microservices mode**: for large scale, writes and reads are split. Distributors write incoming spans to a **Kafka-compatible queue**. **Block-builders** read from the queue and write blocks to object storage, and **live-stores** keep recent data available for queries. These replace the ingesters and the compactor of earlier versions, and the queue means a busy read path cannot slow down writes.

### The metrics-generator and TraceQL metrics

- The optional **metrics-generator** turns spans into **span metrics** (request rate, errors and duration per service and operation) and **service graphs** (which service calls which), and writes them to Prometheus with remote write.
- **TraceQL metrics**, which compute rates and percentiles directly from stored traces, are generally available in Tempo 3 and no longer need the metrics-generator.

## Jaeger

**Jaeger** is a CNCF graduated tracing project with its own web UI.

- **Jaeger v2** is rebuilt on the **OpenTelemetry Collector**: it is configured like a Collector, with receivers, processors and exporters, and it accepts OTLP directly.
- Storage is pluggable: **Elasticsearch**, **OpenSearch**, **Cassandra** and **ClickHouse**, plus in-memory and local options for testing.
- **Jaeger v1 is retired**. Old guides with separate `jaeger-agent` and `jaeger-collector` binaries describe v1; follow the v2 documentation instead.

Grafana also has a Jaeger data source, so you can use Grafana as the UI for Jaeger as well.

## How much to keep

Trace volume grows with traffic and with the number of spans per request. Three levers control cost:

- **Retention**: how long blocks or indices are kept; shorter retention for traces is common, because metrics keep the long-term picture.
- **Sampling**: keep errors and slow requests, and a small share of the rest.
- **Storage price**: object storage is usually cheaper per GB than a search cluster with indexes. Check your provider's current pricing page.

## Choosing

| | Grafana Tempo | Jaeger v2 |
|---|---|---|
| Storage | Object storage | Elasticsearch, OpenSearch, Cassandra, ClickHouse |
| Query | TraceQL, in Grafana | Jaeger UI search; Grafana data source |
| Strength | Cheap storage, links to Loki and Prometheus in Grafana | Its own UI; uses a search cluster you may already run |
| Ingest | OTLP | OTLP |

Choose **Tempo** when you use Grafana and want cheap object storage. Choose **Jaeger** when you want its UI or already operate one of its storage backends. Because both speak OTLP, switching later is a Collector configuration change.

## Worked example: following spans into Tempo

1. A Collector exports traces with the `otlp_grpc` exporter to `tempo:4317`.
2. Tempo, in monolithic mode with local storage, groups spans by trace id and writes them as Parquet blocks.
3. In Grafana Explore, you choose the Tempo data source, search for service `checkout` with status error in the last hour, and open one trace's waterfall.
4. In a second lane, the same Collector also exports to a Jaeger v2 instance; in the Jaeger UI you pick service `checkout` and find the same trace by its id.

## Try it

1. Read the "Deploy" or "Getting started" page of the Grafana Tempo documentation and note what monolithic mode needs.
2. Read the Jaeger v2 "Getting started" page and run its all-in-one image if you want to see the UI; it accepts OTLP.
3. Compare the storage each needs for a service you know, and write down which you would choose and why.
4. Clean up: stop and remove any container you started.

## Common mistakes

- Following Jaeger v1 instructions with separate agent and collector binaries.
- Keeping traces as long as metrics, which makes trace storage the biggest bill.
- Expecting to search every attribute instantly in any backend; start searches with service and time range.
- Running the metrics-generator only to get TraceQL metrics in Tempo 3, where it is no longer needed for that.

## Key terms

- **Trace backend**: a system that receives, assembles, stores and finds traces.
- **Object storage**: cheap storage for files, such as S3, GCS or Azure Blob.
- **TraceQL**: Tempo's language for searching traces and computing metrics from them.
- **metrics-generator**: the Tempo component that writes span metrics and service graphs to Prometheus.
- **Jaeger v2**: the current Jaeger, built on the OpenTelemetry Collector.
