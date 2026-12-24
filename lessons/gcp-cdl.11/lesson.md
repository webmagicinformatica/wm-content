# The data supply chain: from data genesis to data activation

A customer browses running shoes on a sports retailer's app, adds a pair to the basket, then leaves. An hour later
they get a message with a small discount on those shoes, and they buy. Behind that simple moment is a chain of steps:
the click had to be recorded, collected, cleaned, stored, analysed and finally turned into an action. That chain is the
**data supply chain**. Like a supply chain for physical goods, it moves raw material through stages until it becomes
something of value.

## The six stages

### 1. Data genesis

Data is **created**: a customer taps a button, a sensor takes a reading, a payment is made, an employee updates a
record. Every system and device in an organisation is a source.

### 2. Data collection (ingestion)

Data is **gathered** from its sources into the organisation's platform. It can arrive in **batches** (a file every
night) or as a **stream** (each event as it happens). On Google Cloud, **Pub/Sub** takes in streams of events from
many sources reliably.

### 3. Data processing

Raw data is **cleaned, joined and transformed** into a usable form: duplicates removed, formats fixed, records from
different systems matched. **Dataflow** processes both streams and batches without servers to manage, and **Managed
Service for Apache Spark** (formerly Dataproc) runs Spark jobs for teams that use Spark.

### 4. Data storage

Processed data **lands in the right home**: **Cloud Storage** for raw files and a data lake, **BigQuery** for analysis,
or an operational database for applications.

### 5. Data analysis

People and models **find patterns and meaning**: analysts query BigQuery and build dashboards in **Looker**; data
scientists train models that predict what customers will do.

### 6. Data activation

Insight **turns into action**: a personalised offer is sent, a stock alert goes to a store manager, a fraud check
blocks a payment, a dashboard changes a decision. Activation is where the value appears. A dashboard nobody acts on is
cost, not value.

## Why think of it as a chain

- **Weak links break everything**: brilliant analysis on badly collected data gives wrong answers.
- **Speed is end to end**: if collection runs nightly, the offer can't be real time, however fast the analysis is.
- **Ownership**: each stage needs an owner, and governance (who may see what) applies along the whole chain.

## A worked example

| Stage | The sports retailer | Google Cloud |
|---|---|---|
| Genesis | The customer adds shoes to the basket and leaves | The app |
| Collection | The event is sent as it happens | Pub/Sub |
| Processing | The event is matched to the customer and cleaned | Dataflow |
| Storage | Events and orders are kept for analysis | BigQuery |
| Analysis | A model scores who is likely to buy with a nudge | BigQuery, Looker |
| Activation | A discount message is sent within the hour | The marketing system |

## Try it

1. Pick one decision your organisation makes regularly, such as reordering stock or contacting a customer.
2. Trace the data it needs back through the six stages.
3. Find the weakest link: the stage that is slowest, least reliable or has no clear owner.

## Exam tips

- Know the order: **genesis, collection, processing, storage, analysis, activation**.
- **Activation** means turning insight into action; questions about "acting on insights" point to it.
- **Pub/Sub** fits collection of event streams; **Dataflow** fits processing; **BigQuery** fits storage and analysis.

## Key terms

- **Data genesis**: the moment data is created.
- **Ingestion**: collecting data from sources into a platform.
- **Batch**: processing data collected over a period, all at once.
- **Stream**: processing each event as it happens.
- **Data activation**: using insight to trigger an action or decision.
