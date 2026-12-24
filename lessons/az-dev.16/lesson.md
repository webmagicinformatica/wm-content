# Sizing PostgreSQL flexible server for vector workloads: compute, memory and storage

A team moves its vector search from a test server to production. On the first day, queries take a few milliseconds. As the table grows, latency suddenly jumps, and disk reads climb at the same moment. The index has stopped fitting in memory. Sizing a server for vector search mostly means keeping the hot index in memory, with enough compute for queries and builds and enough storage throughput for everything else.

## Estimate the index size

A vector index is fast when its pages are in memory. When it is larger than the memory available for caching, each query reads pages from disk, and latency rises sharply.

Start with a rough estimate:

- **Raw vectors**: rows × dimensions × bytes per value. A `vector` uses 4 bytes per dimension; a `halfvec` uses 2.
- **Graph overhead**: an HNSW index also stores links between neighbours, so it is larger than the raw vectors. Higher `m` means more links.

For example, 1,000,000 chunks × 1,536 dimensions × 4 bytes is about 6 GB of raw vectors before overhead. The same data as `halfvec` is about 3 GB. These figures are illustrative; measure the real size once the index exists:

```sql
SELECT pg_size_pretty(pg_relation_size('chunks_embedding_hnsw'));
SELECT pg_size_pretty(pg_total_relation_size('chunks'));
```

Leave room for the table, other indexes, connections and growth.

## Compute tiers

| Tier | Good for | Notes |
|---|---|---|
| **Burstable** | Development, tests, light use | CPU builds up credits; sustained load uses them up. Some features, such as high availability, are not offered |
| **General Purpose** | Most production workloads | Balanced vCores and memory |
| **Memory Optimized** | Large indexes and working sets | More memory per vCore |

Choose the tier by memory first for vector work: the index should fit. Then choose the number of vCores for query concurrency and index builds. **Changing compute requires a server restart**, which means a short interruption, so plan it for a quiet time. Check the current documentation for the sizes available in your region.

## Server parameters that matter

| Parameter | What it does for vector work |
|---|---|
| `shared_buffers` | PostgreSQL's own page cache. Azure sets a value based on the server's memory |
| `work_mem` | Memory per sort or hash step in a query; too low and sorts spill to disk |
| `maintenance_work_mem` | Memory for index builds. If an HNSW graph fits, the build is much faster |
| `max_parallel_maintenance_workers` | Workers that build an index in parallel |
| `max_connections` | Each connection reserves memory; more is not always better |

You can raise `maintenance_work_mem` for one session just before a build, instead of server-wide:

```sql
SET maintenance_work_mem = '8GB';
SET max_parallel_maintenance_workers = 4;
CREATE INDEX CONCURRENTLY chunks_embedding_hnsw
    ON chunks USING hnsw (embedding vector_cosine_ops);
```

Keep the value below the server's free memory. After a restart, the cache is cold; the `pg_prewarm` extension, if allow-listed, can load an index back into memory: `SELECT pg_prewarm('chunks_embedding_hnsw');`.

## Storage

- **Premium SSD**: IOPS grow with the provisioned size. A small disk may have too few IOPS for a large load, even if it has enough space.
- **Storage autogrow**: grows the disk before it fills up, so the server doesn't stop accepting writes.
- **Premium SSD v2**: you set IOPS and throughput separately from size, so you pay for performance without buying unused space. Check the documentation for its region and feature support.
- Storage can **grow but not shrink**. Start sensible and grow when needed.

Once the index is in memory, storage matters most for loading data, building indexes, writing the log and reading the table rows that queries return.

## Scale out and stay up

- **Read replicas** are read-only copies kept up to date asynchronously. Send search queries to a replica to keep the primary free for writes. Replicas can lag slightly behind, so new chunks may appear a little later.
- **High availability** keeps a standby server, in another availability zone when you choose zone-redundant, and fails over automatically. The standby is not used for reads.

## Watch it

In Azure Monitor, watch these metrics on the server:

- **CPU percent**: steady high values mean too few vCores or too many exact scans.
- **Memory percent** and **read IOPS**: rising reads with flat traffic usually mean the index no longer fits.
- **Storage IOPS** and **disk queue depth**: show when the disk is the limit.
- **Active connections**: compare with `max_connections`.

Inside the database, **Query Store** records query run times and waits over time, and `pg_stat_statements` lists the most expensive statements:

```sql
SELECT query, calls, mean_exec_time
FROM pg_stat_statements ORDER BY total_exec_time DESC LIMIT 10;
```

## Try it

1. On a test server, load a sample of embeddings and build an HNSW index.
2. Check the index size with `pg_relation_size` and compare it with your estimate.
3. Open the server's **Metrics** page and chart CPU percent, memory percent and read IOPS while you run queries.
4. Look at the server's **Compute + storage** page to see the tiers and storage options, without saving a change.
5. Clean up: delete the test server or resource group.

## Exam tips

- Vector indexes should fit in memory; choose **Memory Optimized** for large indexes.
- Burstable suits development, not sustained production load.
- `maintenance_work_mem` speeds index builds; compute changes need a restart.
- Storage can grow, not shrink; Premium SSD v2 sets IOPS and throughput separately.
- Read replicas offload search queries; the HA standby does not serve reads.

## Key terms

- **Working set**: the data a workload touches often and wants in memory.
- **IOPS**: input/output operations per second that storage can serve.
- **Read replica**: an asynchronous, read-only copy of the server.
