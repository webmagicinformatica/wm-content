# Storage: the local TSDB, retention and the WAL

The disk on your Prometheus server is 90% full, and someone asks how long you keep data and whether it would survive if the server crashed tonight. To answer, you need a picture of how Prometheus stores samples: what lives in memory, what is on disk, and what decides when old data goes.

## The head block and the WAL

Prometheus stores data in its own local time-series database, the **TSDB**, under the folder set by `--storage.tsdb.path` (default `data/`).

New samples first go into the **head block**, which holds the most recent data in memory. Memory alone would be lost in a crash, so every incoming sample is also written to the **write-ahead log (WAL)** in the `wal` folder, in segments of 128 MB. After a crash or restart, Prometheus replays the WAL to rebuild the head. Prometheus keeps at least three WAL files, and busy servers keep more, so that at least two hours of raw data are covered. Replaying a large WAL takes time, which is why a restart of a big server is not instant.

## Blocks and compaction

Samples are grouped into **two-hour blocks**. When the head holds enough data, its oldest two hours are written to disk as a block, a folder with:

- a `chunks` subfolder with the compressed samples;
- an `index` that maps metric names and labels to series;
- a `meta.json` file with the block's time range and statistics;
- `tombstones` that record deletions made through the API, without rewriting the block at once.

In the background, **compaction** merges smaller blocks into larger ones, up to 10% of the retention time or 31 days, whichever is smaller. Fewer, larger blocks make queries over long ranges cheaper.

## Retention

Two settings control how much history is kept. In current Prometheus 3 releases they live in the configuration file, under `storage.tsdb.retention`:

```yaml
storage:
  tsdb:
    retention:
      time: 30d
      size: 50GB
```

- `time`: how long to keep data. If neither retention setting is set, the default is **15d**.
- `size`: the maximum bytes of blocks to keep, such as `50GB`. Off by default.

If you set both, whichever limit is reached first wins. Data is removed a whole block at a time, and removing expired blocks can take up to two hours. Only blocks are deleted to meet the size limit, but the WAL and the head chunks on disk count toward the total, so the disk needs room for them at their peak.

Older releases set the same limits with the command-line flags `--storage.tsdb.retention.time` and `--storage.tsdb.retention.size`. Those flags still work but are deprecated, and many existing servers and older guides still use them, so recognise both forms.

## What local storage is not

Local storage is **not clustered or replicated**. If the disk fails, the data on it is gone. Treat it as a fast cache of recent data. For backups, take a snapshot through the admin API, which must be turned on with `--web.enable-admin-api`. For durable long-term storage, send data elsewhere with remote write, covered with Prometheus's limitations. Use a local filesystem: network filesystems such as NFS are not supported.

## Sizing

Prometheus compresses samples to about 1 to 2 bytes each on average. The documentation gives a simple formula:

```text
needed_disk_space = retention_time_seconds * ingested_samples_per_second * bytes_per_sample
```

Memory grows mainly with the number of **active series** in the head, which is one more reason to keep label cardinality under control.

## Worked example

A server has 100,000 active series, all scraped every 15 seconds, so it ingests about 6,700 samples per second. With the default 15 days of retention (1,296,000 seconds) and 2 bytes per sample:

```text
6,700 * 1,296,000 * 2 ≈ 17 GB
```

Doubling retention to 30 days doubles the disk to about 35 GB. Doubling the number of series doubles both disk and memory.

## Watching the TSDB

- **Status > TSDB status** in the web UI shows the head's series count and time range, and the metric names and labels with the most series.
- The `prometheus_tsdb_*` metrics on Prometheus's own `/metrics` page, for example `prometheus_tsdb_head_series` (active series), `prometheus_tsdb_head_samples_appended_total` (ingestion rate), `prometheus_tsdb_storage_blocks_bytes` (size of blocks on disk) and `prometheus_tsdb_compactions_total`.

## Try it

1. Open **Status > TSDB status** on a Prometheus server and note the number of head series.
2. Run `rate(prometheus_tsdb_head_samples_appended_total[5m])` to see samples per second.
3. Put that rate into the sizing formula for 15 days and for 30 days.
4. Open **Status > Configuration** and look for a `storage` block, then **Status > Command-line flags** and find `storage.tsdb.path`.

## Exam tips

- Default retention is 15 days. Set a time or size limit under `storage.tsdb.retention` in the configuration file (the older `--storage.tsdb.retention.time` and `.size` flags are deprecated); whichever limit triggers first wins.
- The head block is in memory and protected by the WAL; blocks on disk cover two hours before compaction.
- Local storage is not clustered or replicated; use remote write for durable long-term storage.
- A block holds chunks, an index, metadata and tombstones.
- Plan for roughly 1 to 2 bytes per sample on disk.

## Key terms

- **TSDB**: Prometheus's local time-series database.
- **Head block**: the in-memory block that receives new samples.
- **WAL**: the write-ahead log that lets Prometheus rebuild the head after a crash.
- **Block**: a folder holding two hours or more of compressed samples with its index.
- **Compaction**: merging smaller blocks into larger ones in the background.
- **Retention**: how long, or how much, data Prometheus keeps.
