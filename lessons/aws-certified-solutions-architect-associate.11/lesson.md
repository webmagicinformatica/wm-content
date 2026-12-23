# Event-driven and microservice patterns on AWS

A checkout page calls the payment service, which calls inventory, which calls shipping. When shipping slows down, every caller waits, checkout times out and customers cannot pay. This is a **cascading failure**, and it comes from **tight coupling**. Event-driven and microservice designs loosen that coupling so a slow or failed service affects only itself.

## Synchronous vs asynchronous

| | Synchronous calls | Asynchronous messages |
|---|---|---|
| How | The caller waits for a response | The caller sends a message or event and carries on |
| Availability | Every service in the chain must be up | The consumer can be down; messages wait |
| Under load | Slowness spreads to the callers | A queue absorbs the burst |
| Following a request | Easy | Needs tracing |

Synchronous calls are still right when the caller needs an immediate answer (for example, checking a password). For work that can finish a moment later, send a message.

## Microservice principles

- **Small services, one business job each**: orders, payments, inventory.
- **Stateless compute**: containers or Lambda functions keep no state, so they scale out and are replaced freely. State goes into a database, cache or S3.
- **Each service owns its data**: the order service's table is read only through the order service's API or events. Teams can change their data model without breaking others.
- **Communicate through APIs and events**, never by sharing a database.

## Patterns

- **Queue-based load levelling**: an SQS queue sits between a bursty producer and a slower consumer. The queue fills during a spike and the consumer works through it, scaling on queue depth if needed.
- **Fan-out**: an SNS topic delivers one message to several SQS queues, so each consumer gets its own copy.
- **Event sourcing**: every change is stored as an event in order, not just the latest state. **DynamoDB Streams** (item-level changes from a table) or **Amazon Kinesis Data Streams** carry the changes to other services, which can replay them to rebuild their own views.
- **Saga**: a long business transaction across services is split into local steps. Each step commits on its own; if a later step fails, **compensating actions** undo earlier ones (refund the payment, release the stock). AWS Step Functions with Catch states is a common way to run a saga.
- **S3 event notifications**: when an object is created or deleted, S3 sends an event to a Lambda function, an SQS queue, an SNS topic or Amazon EventBridge, which starts processing (for example, creating thumbnails for each uploaded image).

## Worked example

1. **Amazon API Gateway** receives `POST /orders` and sends the order to an **SQS** queue (a direct service integration), returning `202 Accepted` at once.
2. The **order service** (Lambda) reads the queue, writes the order to its own DynamoDB table and publishes `OrderPlaced` to **Amazon EventBridge**.
3. Rules send the event to the **payment** and **inventory** services, each with its own database. They publish `PaymentTaken` and `StockReserved`.
4. If payment fails, a `PaymentFailed` event makes inventory release the stock: a choreographed saga.
5. **AWS X-Ray** traces each order across API Gateway, Lambda and DynamoDB.

## Choosing the service from a requirement

| Requirement | Service |
|---|---|
| Buffer work for one group of consumers; absorb bursts | Amazon SQS |
| Strict order or no duplicates in a queue | Amazon SQS FIFO |
| Same message to many consumers at once | Amazon SNS (fan-out to SQS) |
| Route events from AWS services, SaaS and apps by content | Amazon EventBridge |
| Real-time streaming data, several readers, replay in order | Amazon Kinesis Data Streams |
| Multi-step process with branches, retries, human approval | AWS Step Functions |
| Start processing when a file lands in S3 | S3 event notifications (to Lambda, SQS, SNS or EventBridge) |

## Tracing with AWS X-Ray

Asynchronous systems are harder to follow, because one request touches many services. **AWS X-Ray** follows a request across API Gateway, Lambda, ECS, SQS, DynamoDB and more, records the time and any errors at each hop, and draws a **service map**. Use it to find which service is slow or failing.

## Try it

1. In the Amazon S3 console, create a bucket with a unique name.
2. Create a standard SQS queue `upload-events`. In its **Access policy**, allow `s3.amazonaws.com` to send messages from your bucket (the S3 documentation has an example policy).
3. In the bucket, open **Properties > Event notifications > Create event notification**, choose **All object create events**, and the SQS queue as the destination.
4. Upload a file, then poll the queue: an event describes the new object (the first message may be an `s3:TestEvent` sent when you saved the notification).
5. Clean up: delete the notification, empty and delete the bucket, and delete the queue.

## Exam tips

- Scenario questions that say "decouple" or "loosely coupled" usually want SQS, SNS or EventBridge between components.
- "A spike of requests overwhelms the back end" points to queue-based load levelling with SQS.
- "Process files as soon as they are uploaded to S3" points to S3 event notifications with Lambda or SQS.
- "Several services each need the same event" points to SNS fan-out or EventBridge rules.
- "Identify which component adds latency" points to AWS X-Ray.

## Key terms

- **Tight coupling**: components that must be available and fast at the same moment.
- **Cascading failure**: one slow or failed service causing failures in its callers.
- **Queue-based load levelling**: a queue that smooths bursts for a slower consumer.
- **Event sourcing**: storing every change as an ordered event.
- **Saga**: a long transaction made of local steps with compensating actions.
- **Service map**: an X-Ray diagram of the services one request passed through.
