# Streaming data: Kinesis Data Streams, Amazon Data Firehose and Amazon MSK

Clickstreams, application logs, IoT readings and payment events arrive continuously. Some consumers must react within a second (fraud detection); others just need the data stored for analysis. AWS offers several streaming services, and the right one depends on latency, replay, code and the tools your team already uses.

## Amazon Kinesis Data Streams

- Producers write **records** with a **partition key**. The key decides the **shard**; records with the same key go to the same shard, so they stay **in order per partition key**.
- **Capacity modes**: **provisioned** (you choose the number of shards; each shard has fixed write capacity of 1 MB per second or 1,000 records per second, and 2 MB per second of read capacity) or **on-demand** (shards scale automatically with traffic).
- **Retention**: 24 hours by default, extendable up to 365 days (extended retention costs extra).
- **Many consumers** read the same records independently; **enhanced fan-out** gives each consumer its own read throughput.
- **Replay**: a consumer can re-read older records within the retention period.
- You write the consumers: AWS Lambda, the Kinesis Client Library on EC2 or containers, or Managed Service for Apache Flink.

## Amazon Data Firehose (formerly Kinesis Data Firehose)

- Fully managed **delivery**: no shards and no consumer code.
- **Destinations** include Amazon S3, Amazon Redshift (through S3), Amazon OpenSearch Service, HTTP endpoints and several third-party services; check the documentation for the current list.
- **Buffering** by size or time before each write, so delivery is **near real time** (seconds to minutes).
- **Transformation** with an AWS Lambda function; **format conversion** from JSON to Apache **Parquet** or ORC using a schema in the AWS Glue Data Catalog; compression; dynamic partitioning of S3 prefixes.
- Sources include direct PUTs, a Kinesis data stream and Amazon MSK.
- **No replay**: once delivered, the data is in the destination, not in Firehose.

## Amazon MSK

- **Amazon Managed Streaming for Apache Kafka** runs Kafka clusters: same Kafka APIs, clients and tools, so existing Kafka applications move with little change.
- **MSK provisioned**: you choose broker types and storage. **MSK Serverless**: no brokers to size; capacity follows the workload.
- **MSK Connect** runs Kafka Connect connectors to move data in and out.

## Other streaming services

- **Amazon Managed Service for Apache Flink**: runs Apache Flink applications for continuous processing (windows, joins, aggregations, anomaly detection) on Kinesis or Kafka streams, with no servers to manage.
- **Amazon Kinesis Video Streams**: ingests and stores video from cameras and devices for playback and analysis.

## Choosing

| Requirement | Choose |
|---|---|
| Real-time (sub-second) processing with your own code, many consumers, replay | Kinesis Data Streams |
| Load streaming data into S3, Redshift or OpenSearch with no code, near real time | Amazon Data Firehose |
| Existing Kafka applications or Kafka ecosystem tools | Amazon MSK (or MSK Serverless) |
| Continuous SQL or Java stream processing | Managed Service for Apache Flink |
| Video from devices | Kinesis Video Streams |

## Kinesis Data Streams vs Amazon SQS

| | Kinesis Data Streams | Amazon SQS |
|---|---|---|
| Consumers | Many consumers read every record | Each message is processed by one consumer |
| Ordering | Per partition key (shard) | Standard: best effort; FIFO: strict order per message group |
| After processing | Records stay until retention ends; replay possible | Message deleted after processing |
| Typical use | Streams for analytics and several consumers | Decoupling tasks between components |

## Worked example

Click events go to a Kinesis data stream (on-demand mode, partition key = user ID). A Lambda consumer scores each event for fraud within a second. A Firehose stream reads from the same data stream, converts JSON to Parquet, buffers for a few minutes and writes to `s3://example-clicks/` partitioned by date, ready for Athena.

## Try it

1. Open **Amazon Kinesis > Data streams > Create data stream** and look at the **On-demand** and **Provisioned** capacity modes. Cancel.
2. Open **Amazon Data Firehose > Create Firehose stream**, choose **Direct PUT** and **Amazon S3**, and look at the transform, format conversion and buffer settings. Cancel.
3. Nothing is created, so there is nothing to clean up. (A data stream is charged while it exists.)

## Exam tips

- Scenario questions about "real-time processing", "multiple consumers" or "replay" point to Kinesis Data Streams.
- "Load streaming data into S3, Redshift or OpenSearch with minimal operational overhead" points to Amazon Data Firehose.
- "Convert to Parquet or ORC before storing in S3" points to Firehose format conversion.
- "Existing Apache Kafka" points to Amazon MSK; "no capacity to manage" adds MSK Serverless.
- "Ordering per customer" in Kinesis means using the customer ID as the partition key.

## Key terms

- **Shard**: a unit of capacity and ordering in a Kinesis data stream.
- **Partition key**: the value that decides a record's shard.
- **Enhanced fan-out**: dedicated read throughput for each consumer.
- **Buffering**: collecting records by size or time before delivery.
- **Parquet**: a compressed, columnar file format for analytics.
