# Streaming analytics and data pipelines: Pub/Sub, Dataflow and Managed Service for Apache Spark

A card is used in one city, and two minutes later in another country. If the bank finds out tomorrow morning in a
nightly report, the money is already gone. If it finds out within seconds, it can block the second payment and call
the customer. The difference is **streaming analytics**: processing events as they happen instead of in batches.
This lesson explains why real time matters and what **Pub/Sub**, **Dataflow** and **Managed Service for Apache
Spark** each do in a modern data pipeline.

## Batch and streaming

- **Batch processing** works on data collected over a period, such as all of yesterday's sales, processed together.
  It is simple and efficient when the answer can wait.
- **Streaming processing** handles each event as it arrives: a payment, a click, a sensor reading. Results are
  available within seconds.

Many organisations use both: streaming for what needs action now, batch for reports and heavy processing.

## Why real time matters

- **Fraud detection**: block a suspicious payment before it completes.
- **Live inventory**: show accurate stock and avoid selling what you don't have.
- **Personalised offers**: respond to what a customer is doing on the website right now.
- **Monitoring**: spot a failing machine or a slow application before customers notice.

The value of many events falls quickly with time. Acting in seconds can be worth far more than acting tomorrow.

## Pub/Sub: taking in events

**Pub/Sub** is a global **messaging service**. Applications and devices (**publishers**) send events to a **topic**;
other systems (**subscribers**) receive them. It handles very large volumes, absorbs bursts, and decouples the systems
that create events from the systems that use them, so each can change or scale independently.

## Dataflow: processing the stream

**Dataflow** is a **serverless data processing** service for both **streaming and batch** pipelines. Pipelines are
written with **Apache Beam**, an open-source programming model. Dataflow transforms data on its way: it cleans,
filters, enriches, joins and aggregates, and writes results to BigQuery, Cloud Storage or other destinations. Google
manages the workers and scales them with the volume of data. Templates cover common pipelines without code.

## Managed Service for Apache Spark: existing Spark and Hadoop work

**Apache Spark** and **Hadoop** are popular open-source frameworks for large-scale data processing. Many companies
already have Spark jobs. **Managed Service for Apache Spark** (formerly **Dataproc**) runs those jobs on Google Cloud
without managing clusters by hand: clusters start in minutes, scale, and can shut down when work finishes, or jobs can
run serverless. It is a good choice for **moving existing Spark and Hadoop work** with few changes.

| Need | Good fit |
|---|---|
| Take in and deliver events at scale | Pub/Sub |
| New streaming or batch pipeline, serverless | Dataflow |
| Existing Spark or Hadoop jobs | Managed Service for Apache Spark |
| Analyse the results | BigQuery |
| Show the results | Looker |

## A typical pipeline

1. Card payments are published as events to **Pub/Sub**.
2. A **Dataflow** pipeline reads each event, compares it with the customer's recent activity, and flags suspicious
   ones.
3. Flagged events trigger an alert; all events are written to **BigQuery**.
4. A **Looker** dashboard shows payments and alerts as they happen.

## Try it

1. Pick a business process you know, such as orders, deliveries or support tickets.
2. List three events it creates and decide which need action within seconds and which can wait for a nightly batch.
3. Sketch the pipeline: where events enter, where they are processed, where they are stored and shown.

## Exam tips

- **Events in, delivered to many subscribers** = **Pub/Sub**.
- **Serverless streaming and batch processing** (Apache Beam) = **Dataflow**.
- **Existing Spark or Hadoop jobs** = **Managed Service for Apache Spark** (formerly Dataproc).
- Streaming matters when the value of data **falls quickly with time**, such as fraud or live inventory.

## Key terms

- **Event**: a record that something happened, such as a payment or a click.
- **Streaming**: processing events continuously as they arrive.
- **Batch**: processing data collected over a period, all at once.
- **Topic**: a named channel in Pub/Sub that publishers send to and subscribers read from.
- **Pipeline**: a series of steps that moves and transforms data from sources to destinations.
