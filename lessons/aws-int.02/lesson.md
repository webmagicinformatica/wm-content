# Amazon SNS and Amazon EventBridge: pub/sub messaging and event routing

When a customer places an order, billing, the warehouse and analytics all need to know. If the order service calls each of them in turn, one slow or failed service breaks the order, and every new consumer means changing the order service. **Pub/sub** (publish and subscription) messaging turns this around: the order service announces one event, and whoever is interested receives it.

## Amazon SNS

**Amazon Simple Notification Service (SNS)** is built around a **topic**.

- **Publishers** send a message to the topic, without knowing who is listening.
- SNS **pushes** a copy to every endpoint that has a **subscription** at once. Endpoint types include Amazon SQS queues, AWS Lambda functions, HTTP/HTTPS endpoints, email, SMS, mobile push and Amazon Data Firehose.
- A **filter policy** on a subscription delivers only matching messages, for example only orders with `"region": "EU"`. Filtering happens in SNS, so receivers do not have to discard what they do not need.
- **FIFO topics** keep strict order and remove duplicates, delivering to SQS FIFO queues.

SNS does not store messages for later. If an HTTP endpoint is down, SNS retries for a while; for durable buffering, give the topic a queue subscription.

## The fan-out pattern

1. The order service publishes once to an SNS topic, `order-placed`.
2. Three SQS queues have subscriptions to it: billing, shipping and analytics.
3. Each queue gets its own copy, and each consumer reads at its own pace.

If shipping is down, its messages wait in its queue while billing carries on. A new consumer only needs a new queue with a subscription to the topic. Each queue needs an **access policy** that allows the topic to send to it; the SQS console adds this when you create the subscription from there.

## Amazon EventBridge

**Amazon EventBridge** is a serverless event router.

- **Event buses** receive events. The **default bus** in each account receives events from AWS services (for example, an EC2 instance changing state or an object created in an S3 bucket with EventBridge notifications turned on). **Partner event buses** receive events from SaaS providers. **Custom buses** take your applications' own events, sent with `PutEvents`.
- **Rules** match events with an **event pattern**, a JSON pattern on any field of the event, such as `"detail-type": ["order.refunded"]` or an amount greater than a value.
- Each rule sends matching events to **targets**: Lambda, SQS, SNS, Step Functions, Kinesis, API destinations (any HTTP API), another bus, and many more.
- **Archive and replay** keeps events so you can replay them later, for example after fixing a bug.
- A **schema registry** records the structure of events, useful for developers.

Two related features:

- **EventBridge Scheduler** runs one-time or recurring schedules (cron or rate expressions, with time zones) against many AWS targets, replacing a server running cron.
- **EventBridge Pipes** connects one source (such as SQS, Kinesis, DynamoDB Streams or Amazon MSK) to one target, with optional filtering and enrichment by a Lambda function or API in between.

## Choosing SNS or EventBridge

| Requirement | Choose |
|---|---|
| Very high throughput, low-latency push to many receivers | Amazon SNS |
| One message to several SQS queues (fan-out) | Amazon SNS |
| Email, SMS or mobile push to people | Amazon SNS |
| React to AWS service events or SaaS events | Amazon EventBridge |
| Route by any field of the event's content | Amazon EventBridge |
| Archive and replay events, scheduled jobs | Amazon EventBridge |

They also combine: an EventBridge rule can target an SNS topic.

## Amazon MQ

**Amazon MQ** is a managed message broker for **Apache ActiveMQ** and **RabbitMQ**. Use it when an existing application already uses standard messaging protocols and APIs such as **AMQP**, **MQTT**, **STOMP**, OpenWire or **JMS**, and you want to move it to AWS without rewriting its messaging code. AWS manages the broker, but it runs on broker instances you size, so for new applications SQS and SNS are simpler and scale further.

## Worked example

An online shop publishes `order-placed` to an SNS topic with subscriptions for three SQS queues. The analytics queue's subscription has no filter; the billing queue's filter accepts only paid orders. Separately, an EventBridge rule on the default bus matches EC2 instance state changes to `stopped` and sends them to an SNS topic that emails the operations team, and an EventBridge Scheduler schedule starts a report Lambda function at 02:00 every day.

## Try it

1. In the Amazon SNS console, create a standard topic `demo-topic`.
2. In the Amazon SQS console, create two standard queues, `demo-a` and `demo-b`. For each, open the queue, choose the `Subscribe to Amazon SNS topic` button and pick `demo-topic`.
3. In the topic, choose **Publish message**, type a message and publish.
4. Poll each queue: both hold a copy.
5. Clean up: delete the two queues and the topic.

## Exam tips

- "Several systems must each receive every message and process it independently" points to SNS fan-out to SQS queues.
- "React to an AWS service event" or "integrate with a SaaS application's events" points to EventBridge.
- "Run a task on a schedule without managing servers" points to EventBridge Scheduler.
- "An existing application uses JMS, AMQP or MQTT" points to Amazon MQ, not SQS.

## Key terms

- **Topic**: an SNS channel that publishers send to and subscriptions deliver from.
- **Fan-out**: one message delivered to many queues or endpoints.
- **Filter policy**: a JSON rule that limits which messages a subscription delivers.
- **Event bus**: an EventBridge channel that receives events.
- **Event pattern**: a JSON pattern a rule uses to match events.
- **Message broker**: software that routes messages between applications with standard protocols.
