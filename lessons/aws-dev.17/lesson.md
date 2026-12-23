# Streaming data for developers: Amazon Kinesis Data Streams and Amazon Data Firehose

A delivery app sends each rider's location every few seconds. The map service needs the points in order per rider, analytics wants the same points, and everything must be kept in Amazon S3. A queue isn't a good fit: once one consumer deletes a message, the others can't read it. A **stream** keeps records in order for a set time, and many consumers can read them independently.

## Streams, shards and records

**Amazon Kinesis Data Streams** stores **records** in **shards**. Each record has:

- a **partition key**, which is hashed to pick the shard;
- a **sequence number**, which orders records within a shard;
- a **data blob** (up to 1 MB), base64-encoded in the API.

Order is guaranteed **within a shard**, so all records with the same partition key (for example the same `riderId`) are read in the order they were written.

## Capacity

Two capacity modes:

- **Provisioned**: you choose the number of shards. Each shard takes up to **1 MB/s or 1,000 records/s in**, and serves up to **2 MB/s out** (shared by standard consumers).
- **On-demand**: Kinesis scales shards automatically with traffic; you pay for data in and out.

A **hot partition** happens when one partition key carries far more traffic than the others (for example using `country` as the key when most traffic is from one country). That shard hits its limit while the others idle. The fix is a higher-cardinality key (`riderId`, `deviceId`), or adding randomness when strict order isn't needed.

## Producing records

```python
import boto3, json
kinesis = boto3.client("kinesis")
resp = kinesis.put_records(StreamName="rider-locations", Records=[
    {"Data": json.dumps(p).encode(), "PartitionKey": p["riderId"]} for p in points
])
if resp["FailedRecordCount"]:
    pass  # retry only the records whose result has an ErrorCode, with backoff
```

`PutRecords` takes up to 500 records per call and can **partially fail**: check `FailedRecordCount`. `ProvisionedThroughputExceededException` means a shard is over its limit: back off, fix the partition key, or add capacity. The **Kinesis Producer Library (KPL)** batches and aggregates records for high-throughput producers.

## Consuming records

- **AWS Lambda** through an **event source mapping**: Lambda polls each shard and invokes your function with batches, in order per shard. Record data arrives base64-encoded in the event. A failing batch blocks its shard until it succeeds or expires, so set maximum retry attempts, maximum record age, bisect batch on error and an on-failure destination.
- The **Kinesis Client Library (KCL)** for consumers on EC2 or containers. It tracks progress (checkpoints) and shard leases in an Amazon DynamoDB table.
- **Enhanced fan-out** gives a consumer its own 2 MB/s per shard, pushed over HTTP/2, instead of sharing the shard's read throughput with other consumers.

Watch **IteratorAge** (Lambda) or `GetRecords.IteratorAgeMilliseconds`: a growing value means consumers are falling behind.

## Retention and replay

Records stay for **24 hours by default**, extendable up to **365 days**. Any consumer can start reading from an earlier position (a sequence number or a timestamp), so you can **replay** data after fixing a bug.

## Amazon Data Firehose

**Amazon Data Firehose** is the simplest way to **deliver** streaming data to storage and analytics: Amazon S3, Amazon Redshift, Amazon OpenSearch Service, HTTP endpoints and partner tools. It **buffers** by size and time, can **transform** records with a Lambda function, convert JSON to Parquet or ORC, and compress. It has no shards to manage and no replay: it's delivery, not a stream you read from. A Firehose stream can read directly from a Kinesis data stream, or receive records with `PutRecord` and `PutRecordBatch`.

## Kinesis or SQS?

| Kinesis Data Streams | Amazon SQS |
|---|---|
| Ordered per shard, many consumers read the same data | Each message processed by one consumer, then deleted |
| Replay within retention | No replay after deletion |
| Real-time analytics, event sourcing, telemetry | Background jobs, decoupling, work distribution |

## Worked example

Rider apps write points to `rider-locations` with `riderId` as the partition key. A Lambda function reads each shard in order and updates the live map. An enhanced fan-out consumer feeds fraud detection. A Firehose stream reads the same stream, buffers for five minutes, converts to Parquet and writes to S3 for Amazon Athena queries.

## Try it

1. Create an on-demand data stream `try-stream`.
2. Put three records with `aws kinesis put-record` (use `--cli-binary-format raw-in-base64-out` with plain text data) and two partition keys.
3. Get a shard iterator and read the records with `aws kinesis get-records`.
4. Clean up: delete the stream.

## Exam tips

- Order per key plus multiple consumers plus replay: **Kinesis Data Streams**.
- `ProvisionedThroughputExceededException`: better partition keys, more shards (or on-demand), and backoff.
- Load streaming data into S3 with buffering and transformation and no code to manage: **Amazon Data Firehose**.
- Several consumers need full read throughput each: **enhanced fan-out**.

## Key terms

- **Shard**: a unit of capacity and ordering in a data stream.
- **Partition key**: the value hashed to choose a shard.
- **Iterator age**: how far behind a consumer is.
- **Enhanced fan-out**: dedicated read throughput per consumer.
