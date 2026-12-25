# Grafana Loki: streams, labels, chunks and structured metadata

A team moves its logs to Grafana Loki and, to make searching easy, adds the user id and the request path as labels. Within a day Loki is slow, ingestion errors appear and the bill for storage operations is climbing. Nothing is broken: Loki is doing exactly what it was designed to do with labels. Understanding how it stores logs tells you which fields should be labels and which should not.

## Loki indexes labels, not text

Full-text search engines index every word of every log line. **Loki** does not. It indexes only a small set of **labels** for each log stream and stores the log text compressed.

- A **stream** is every log line with one unique set of labels, for example `{service_name="checkout", environment="production", level="error"}`.
- Lines in a stream are packed into compressed **chunks** and written to **object storage** (S3, GCS, Azure Blob, or local disk for labs).
- A small **index** maps label sets to the chunks that hold them.

Loki is like a library that only catalogues each shelf's label. To find a sentence, you go to the right shelf and read through the books there. A query first uses labels to pick streams, then scans the text of their chunks.

## Good labels and bad labels

Every new combination of label values creates a new stream, with its own chunks. Many tiny streams mean many tiny chunks, a big index and slow queries.

| Good labels | Bad labels |
|---|---|
| `service_name` | user id |
| `namespace` | trace id |
| `environment` | request path |
| `level` | order id, IP address |
| `cluster` | timestamp-like values |

Good labels are **few**, have **low cardinality** (a small, fixed set of values) and are **known up front**, so people can select on them. Everything else belongs in the log line or in structured metadata.

## Structured metadata

**Structured metadata** is a set of key-value pairs attached to each log line that Loki **stores but does not index**. It is the right place for high-cardinality fields you still want to filter on or link from, such as `trace_id`, `span_id` or a pod name. Queries can filter on it after the stream selector, without creating new streams.

When logs arrive over **OTLP**, Loki maps a small set of well-known **resource attributes** (such as `service.name`, which becomes `service_name`, and Kubernetes namespace and pod-owner attributes) to index labels. Other resource attributes and the log record's attributes go to structured metadata. The Loki documentation lists the default mapping, and you can change it in the limits configuration.

## The write and read paths

- **Write path**: a client pushes logs to a **distributor**, which checks limits and sends each stream to **ingesters**. Ingesters build chunks in memory and flush them to object storage, along with the index.
- **Read path**: a **querier** (behind a query frontend that splits and caches queries) finds chunks through the index, reads recent data from ingesters and older data from object storage, and runs the query.

For small setups and labs, **monolithic mode** runs every component in one process. At scale, components run separately and scale independently.

## Limits you will meet

- **Out-of-order errors**: Loki accepts lines that arrive a little out of order within a stream, but rejects lines that are much older than the newest line it has for that stream.
- **Too many streams**: a per-tenant limit on active streams protects Loki. Hitting it almost always means a bad label.
- **Retention**: logs are kept until the compactor deletes them, which needs retention turned on and a retention period set in the limits configuration.
- **Schema config**: describes how index and chunks are stored. Current setups use the **`tsdb`** index and schema **`v13`**, which structured metadata needs.

```yaml
schema_config:
  configs:
    - from: 2024-04-01
      store: tsdb
      object_store: s3
      schema: v13
      index:
        prefix: index_
        period: 24h
```

## Loki compared with a full-text search engine

- **Cheaper to run**: small index, compressed chunks in object storage.
- **Faster to write**: no per-word indexing.
- **Searches scan chunks**, so the trade-off is at query time. Filter by labels first to keep the amount scanned small.

## Worked example: three services, three labels

Three services (`frontend`, `checkout`, `inventory`) in one environment log at three levels. With labels `service_name`, `environment` and `level`, that is at most 9 streams. Each stream fills chunks steadily, and the index stays tiny.

Now add `user_id` as a label with 50,000 active users: up to 450,000 streams, most holding a few lines each. Move `user_id` into the log line or structured metadata and you are back to 9 streams, while `| user_id="u-1234"` still finds one user's lines.

## Try it

1. Run Loki in monolithic mode: `docker run -d --name loki-test -p 3100:3100 grafana/loki:3.7.11`.
2. Check it is ready: `curl http://localhost:3100/ready` (it can take a few seconds to say `ready`).
3. Read the label and stream pages of the Loki documentation, and list the labels you would use for a service you know.
4. Clean up: `docker rm -f loki-test`.

## Common mistakes

- Using ids, paths or trace ids as labels.
- Expecting Loki to search fast without a label selector.
- Forgetting to enable retention, so logs are never deleted.
- Old schema configs without `tsdb` and `v13`, which block structured metadata.

## Key terms

- **Stream**: all log lines with one unique label set.
- **Chunk**: a compressed block of a stream's lines in object storage.
- **Label**: an indexed key-value pair that selects streams.
- **Structured metadata**: per-line key-values that are stored but not indexed.
- **Cardinality**: the number of distinct values a label can take.
