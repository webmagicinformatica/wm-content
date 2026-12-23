# Loose coupling on AWS: synchronous vs asynchronous and event-driven patterns

A shop's checkout calls the payment service, then the email service, then the stock service, one after another, and waits for each. On a busy evening the email service slows down, and suddenly nobody can pay. Nothing is wrong with payments: the services are simply **tightly coupled**. This lesson shows how to spot coupling and which AWS service removes it.

## Tight and loose coupling

Two components are **tightly coupled** when one can't work unless the other is up, fast and unchanged right now. Signs:

- a request waits on several downstream calls in a row;
- one slow or failed service fails the whole request;
- adding a new consumer means changing the producer's code.

**Loosely coupled** components talk through something in between (a queue, a topic, an event bus) or through a stable, versioned API. Each side can fail, scale or change on its own.

## Synchronous request-response

Sometimes the caller really needs the answer now: "is this coupon valid?", "show me my order". That's a **synchronous** call. On AWS a common shape is **Amazon API Gateway** invoking **AWS Lambda**: the client waits, the function answers, the client gets a status code and a body.

Keep synchronous paths short and fast, and give every call a timeout.

## Asynchronous with a queue

When the caller only needs to know the work **will** happen, put it on a queue. **Amazon SQS** stores messages until a consumer processes them:

- it absorbs spikes: a burst of 10,000 orders waits in the queue instead of overwhelming the database;
- consumers scale on queue depth and retry failed messages;
- the producer returns as soon as the message is stored.

## Publish-subscribe

When several systems care about the same message, **Amazon SNS** publishes it once and delivers a copy to every subscriber: SQS queues, Lambda functions, HTTPS endpoints, email. Adding a subscriber doesn't change the publisher.

## Event-driven

An **event** is a record that something happened: `OrderPlaced`, `ObjectCreated`. In event-driven designs, producers emit events and don't know who reacts.

- **Amazon EventBridge** receives events on an event bus and routes them by **pattern** (for example, only orders over 100) to targets such as Lambda, SQS or Step Functions. AWS services emit events to the default bus automatically.
- **Amazon S3 Event Notifications** start processing when an object is created or removed, for example resizing an uploaded image.

## Orchestration vs choreography

- **Orchestration**: one coordinator runs the steps in order and handles errors. **AWS Step Functions** is the AWS service for this. You can see the whole flow in one place.
- **Choreography**: each service reacts to events on its own. More independent, but the overall flow is spread across services.

Use orchestration when steps must happen in a set order with compensation on failure (charge, then reserve stock, refund if stock fails). Use choreography when reactions are independent (send an email, update analytics).

## Choosing

| Need | Pattern | AWS service |
|---|---|---|
| Answer now | Synchronous | API Gateway + Lambda |
| Buffer work, retry, smooth spikes | Queue | Amazon SQS |
| Same message to many consumers | Pub/sub fan-out | Amazon SNS (often to SQS) |
| Route by content, many sources | Event bus | Amazon EventBridge |
| React to new files | Storage events | S3 Event Notifications |
| Ordered steps with error handling | Orchestration | AWS Step Functions |
| Ordered, replayable stream | Stream | Amazon Kinesis Data Streams |

## Worked example

The checkout becomes: API Gateway and Lambda take the payment synchronously (the customer needs the result). The function then publishes `OrderPlaced` to EventBridge and returns. One rule sends the event to an SQS queue for the email service; another starts a Step Functions workflow for stock and shipping. If the email service is slow, messages wait in the queue and checkout is unaffected.

## Try it

1. Draw your own app's main request as boxes and arrows.
2. Mark each arrow "needs the answer now" or "can happen later".
3. For each "later" arrow, pick a queue, a topic or an event bus from the table above.

## Exam tips

- "Decouple", "absorb spikes", "process later" point to **Amazon SQS**.
- "Many subscribers get the same message" points to **SNS fan-out**; "route by content from many sources" points to **EventBridge**.
- "Coordinate steps, retries and compensation" points to **Step Functions**.
- A synchronous chain that fails when one service is slow is the tight-coupling trap; the fix is usually asynchronous messaging.

## Key terms

- **Tight coupling**: one component depends on another being available and fast right now.
- **Asynchronous**: the caller doesn't wait for the work to finish.
- **Fan-out**: one message delivered to many subscribers.
- **Orchestration / choreography**: central coordination vs independent reactions to events.
