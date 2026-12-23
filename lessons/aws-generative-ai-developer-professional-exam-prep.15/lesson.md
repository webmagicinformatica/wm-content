# Scaling vector search: indexes, shards, quantization and multiple indexes

Your semantic search answered in 40 milliseconds with 100,000 vectors. At 50 million, the p99 latency is two seconds, the cluster's memory is full and the bill has tripled. Nothing is broken: you have reached the point where index design matters. This is a favourite exam theme, because every fix trades something: recall, latency, memory or cost.

## Exact search versus approximate search

Exact (brute-force) k-NN compares the query with every vector. It finds the true nearest neighbours, but its cost grows with every vector you add. At scale, vector stores use **approximate nearest neighbour (ANN)** indexes that check only a small part of the data and accept that they might miss a true neighbour now and then.

| Algorithm | How it searches | Strengths | Costs |
|---|---|---|---|
| **HNSW** (hierarchical navigable small world) | Walks a layered graph from a coarse top layer down to close neighbours | Very fast, high recall, no training step | Memory hungry: the graph and vectors stay in memory |
| **IVF** (inverted file) | Groups vectors into clusters, then searches only the clusters closest to the query | Less memory, works well with compression | Needs a training step on sample data; recall depends on how many clusters you probe |

## Tuning HNSW: recall against speed

HNSW has three main knobs:

- **m**: how many links each node keeps. More links give better recall and use more memory.
- **ef_construction**: how hard the index works when it inserts a vector. Higher values build a better graph, but indexing is slower.
- **ef_search**: how many candidates the search keeps while it walks the graph. Higher values raise recall and raise latency.

`ef_search` is the one you can change at query time, so it is the first lever when recall is too low or latency too high. Change one knob, then measure.

## Shards and replicas in OpenSearch

In Amazon OpenSearch Service, an index is split into **primary shards**, and each primary can have **replicas** on other nodes.

- **More primary shards** spread a large index across nodes, so the work runs in parallel.
- **Replicas** add read throughput (any copy can answer a search) and survive the loss of a node.
- **Too many small shards** hurt: each shard has its own overhead, and every query must visit every shard and merge the results. Size shards using the current OpenSearch guidance, and don't create one per tiny tenant.

OpenSearch Serverless manages shards and replicas for you; you scale through its capacity settings instead.

## Quantization and disk-based search

A 1,024-dimension vector of 32-bit floats takes about 4 KB. Fifty million of them need about 200 GB of memory before the graph is counted. **Quantization** stores each number in fewer bits:

- **Byte vectors**: 8-bit integers instead of 32-bit floats, about a quarter of the memory.
- **Binary vectors**: one bit per dimension, the smallest size, with a larger recall loss.
- **Disk-based vector search**: OpenSearch keeps compressed vectors in memory for the first pass, then rescores the best candidates with full-precision vectors read from disk. Memory and cost drop a lot, latency rises a little.

Fewer dimensions from the embedding model (for example 256 instead of 1,024) cut memory in the same direction, and the two can be combined.

## Index layout: one index or many

| Design | Good for | Watch out for |
|---|---|---|
| **One index per tenant or domain** | Strict isolation, deleting a tenant, different settings per domain | Many small indexes and shards; queries across domains need several calls |
| **One large index with metadata filters** | Many small tenants, simpler operations | Every query must carry the right filter; heavy filters can lower recall |
| **Hierarchical indexing** | Large documents | Two lookups: first search document **summaries** to find the right documents, then search **chunks** inside them |

Hierarchical indexing narrows a search over millions of chunks to a few documents first, which improves both speed and relevance.

## Measuring: recall@k and p99 latency

- **recall@k**: of the true k nearest neighbours (found by exact search on a sample), how many did the ANN index return? Aim for the recall your answers need, not 100%.
- **p99 latency**: the time within which 99% of queries finish. Averages hide the slow tail your users feel.

Run the same query set before and after every change, and track both numbers together.

## Worked example

An OpenSearch index for normalised 256-dimension embeddings, with two shards, one replica and an HNSW graph:

```json
PUT /support-chunks
{
  "settings": {
    "index": {
      "knn": true,
      "knn.algo_param.ef_search": 100,
      "number_of_shards": 2,
      "number_of_replicas": 1
    }
  },
  "mappings": {
    "properties": {
      "embedding": {
        "type": "knn_vector",
        "dimension": 256,
        "method": {
          "name": "hnsw",
          "engine": "faiss",
          "space_type": "innerproduct",
          "parameters": { "m": 16, "ef_construction": 128 }
        }
      },
      "tenant": { "type": "keyword" }
    }
  }
}
```

Inner product suits normalised vectors, where it equals cosine similarity. If recall@10 is too low, raise `ef_search` first; if memory is the problem, consider byte vectors, disk-based mode or fewer dimensions.

## Try it

This is a design exercise; nothing is created.

1. Take a workload of 20 million chunks at 1,024 dimensions. Work out the raw vector memory at 4 bytes per number.
2. Repeat for 256 dimensions, then for byte vectors at 256 dimensions.
3. Decide between one index per tenant and one index with a `tenant` filter for 5,000 small tenants, and write down why.
4. Nothing to clean up.

## Exam tips

- "Recall too low" with HNSW: raise `ef_search` (or `m`), and accept more latency or memory.
- "Vector memory is the cost driver": quantization (byte or binary), disk-based search or fewer dimensions.
- Replicas add read throughput and resilience; too many small shards slow every query.
- Many small tenants usually fit one index with metadata filters; strict isolation fits separate indexes.
- Judge changes with recall@k and p99 latency, not averages.

## Key terms

- **ANN**: approximate nearest neighbour search.
- **HNSW / IVF**: graph-based and cluster-based ANN index algorithms.
- **Shard / replica**: a partition of an index and a copy of it.
- **Quantization**: storing vector values in fewer bits.
- **recall@k**: the share of the true top-k neighbours that a search returns.
