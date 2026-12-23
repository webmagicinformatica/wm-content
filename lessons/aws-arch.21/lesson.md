# Modernizing legacy integration: Amazon MQ, API façades and the strangler fig pattern

An insurance company has a fifteen-year-old policy system. It is one large application with one database, and twenty other systems talk to it through a message broker and a set of SOAP and REST calls. A team once tried to rewrite it all at once. Two years later the new system still couldn't do everything the old one did, the old one had kept changing, and the project was cancelled. There is a safer way.

## Why big-bang rewrites fail

- The old system keeps changing while you rebuild it, so the target moves.
- Nothing reaches production until everything is finished, so you get no feedback and no value for a long time.
- The cutover is one large, risky event.

**Incremental modernization** replaces the system piece by piece. Each piece reaches production, proves itself and delivers value, and the old system shrinks as you go.

## The strangler fig pattern

A strangler fig grows around an old tree until the tree can be removed. The new system grows around the old one the same way.

1. **Put a façade in front** of the legacy system: **Amazon API Gateway** or an **Application Load Balancer** with path-based rules. At first it sends every request to the old system, so callers notice nothing.
2. **Move one route at a time.** Build the new service for one feature, for example `/quotes`, and change the façade so that route goes to the new service.
3. **Retire the old code** for that feature once the new service is proven.
4. Repeat until nothing is left behind the façade.

Callers keep one stable address throughout, and you can move a route back if the new service has a problem.

## The anti-corruption layer

The old system's data model is often awkward: cryptic field names, fixed-width records, codes that mean different things in different places. If the new services adopt that model, the old design spreads into the new system.

An **anti-corruption layer** is a small translation component, often an **AWS Lambda** function or a small service, between the old and the new. It converts old formats into the new domain model and back. The new services only ever see the clean model, and the old system's quirks stay in one place, easy to remove when it is retired.

## Amazon MQ: keep old messaging working

Many legacy applications use a message broker with standard protocols. **Amazon MQ** is a managed broker service for **Apache ActiveMQ** and **RabbitMQ**:

| Engine | Protocols |
|---|---|
| ActiveMQ | JMS (through OpenWire), AMQP 1.0, MQTT, OpenWire, STOMP, WebSocket |
| RabbitMQ | AMQP 0-9-1 |

Because Amazon MQ speaks the same protocols, you can **move the broker without rewriting the clients**: you change the connection endpoint and credentials, not the code. AWS manages the broker software, patching and, with an active/standby deployment, failover.

Then you **bridge** to cloud-native services:

- An **AWS Lambda** event source mapping can read messages from an Amazon MQ queue.
- **Amazon EventBridge Pipes** can take messages from Amazon MQ and deliver them to targets such as an **Amazon SQS** queue or an **Amazon EventBridge** event bus.

New services consume from SQS or EventBridge, while old applications keep using the broker.

**Amazon MQ vs Amazon SQS and Amazon SNS:** for new applications, SQS and SNS are simpler and scale without a broker to size. Choose Amazon MQ when existing applications already use JMS, AMQP, MQTT, OpenWire or STOMP and you don't want to rewrite them.

## Decomposing into microservices

Split by **business capability** (quotes, policies, claims, billing), not by technical layer. Each service owns its own data. Services tell each other about changes with **events**, for example `PolicyIssued` on an EventBridge bus, instead of calling into each other's databases.

## Replatforming as you go

Each piece you move can land on a managed service to cut operational work:

- Databases on **Amazon RDS** or **Amazon Aurora**.
- Containers on **Amazon ECS** (for example with AWS Fargate).
- Event-driven functions on **AWS Lambda**.

## Worked example

The insurer:

1. Puts **API Gateway** in front of the policy system; all routes still go to it.
2. Moves the broker to **Amazon MQ for ActiveMQ**; the twenty clients only change their endpoint.
3. Builds a new **quotes** service on Amazon ECS with Aurora. API Gateway now sends `/quotes` to it.
4. A **Lambda** anti-corruption layer converts old fixed-width policy records into the new JSON model.
5. **EventBridge Pipes** copies policy messages from Amazon MQ to an EventBridge bus, where the new services subscribe.
6. The old quotes code is retired. Claims and billing follow, one route at a time.

## Try it

1. In the AWS Lambda console, create a function `quotes-new` (Python, default code).
2. In the API Gateway console, create an **HTTP API**. Add an HTTP integration to `https://example.com` (standing in for the legacy system) on the `$default` route.
3. Add a route `GET /quotes` with the Lambda function as its integration.
4. In AWS CloudShell, call `curl <api-url>/anything` and `curl <api-url>/quotes`, and see two different backends behind one address.
5. Clean up: delete the HTTP API, the Lambda function, its execution role (starts with `quotes-new-role-`) and the log group `/aws/lambda/quotes-new`.

## Exam tips

- "Modernize gradually with minimal risk while the old system keeps running" points to the **strangler fig pattern** behind API Gateway or an ALB.
- "Existing applications use JMS, AMQP, MQTT or STOMP; migrate without code changes" points to **Amazon MQ**, not SQS.
- Translating a legacy data model for new services points to an **anti-corruption layer**.
- Reducing operational overhead points to **managed services** such as RDS, Aurora, ECS on Fargate and Lambda.

## Key terms

- **Strangler fig pattern:** replacing a system feature by feature behind a stable façade.
- **Façade:** the single entry point that routes each request to the old or new system.
- **Anti-corruption layer:** a translator that keeps the old data model out of the new services.
- **Amazon MQ:** a managed message broker for ActiveMQ and RabbitMQ.
