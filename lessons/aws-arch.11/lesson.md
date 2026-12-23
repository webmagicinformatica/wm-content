# Cross-account and cross-Region event routing with Amazon EventBridge

A company runs forty workload accounts. The security team wants every GuardDuty finding and every failed deployment event in one place, and the platform team wants order events to keep flowing even if a whole Region has trouble. Building one connection per account would never end. **Amazon EventBridge** solves both with event buses that send events to other accounts and other Regions.

## Buses, rules and targets

This lesson describes the **custom event bus – classic**, which uses rules and targets. Since September 2026 EventBridge also offers an **enhanced custom event bus**, where subscribers replace rules and add ordering per event group, deduplication, built-in retention and sharing through AWS RAM; check the current documentation when you design a new bus.

- An **event bus** receives events. Every account has a **default bus** for AWS service events, and you can create **custom buses** for your own applications.
- A **rule** on a bus matches events with an **event pattern** and sends them to up to five **targets**, such as AWS Lambda, Amazon SQS, AWS Step Functions or another event bus.
- A target can be an **event bus in another account or another Region**. That is the building block for central processing.

## Cross-account routing

Two sides must agree:

1. **The receiving bus** needs a **resource-based policy** that allows `events:PutEvents` from the sender. In an organization, allow the whole organization with the `aws:PrincipalOrgID` condition instead of listing account IDs.
2. **The sending rule** targets the receiving bus's ARN and uses an **IAM role** that allows `events:PutEvents` on that bus.

```json
{
  "Effect": "Allow",
  "Principal": "*",
  "Action": "events:PutEvents",
  "Resource": "arn:aws:events:us-east-1:111111111111:event-bus/central",
  "Condition": {"StringEquals": {"aws:PrincipalOrgID": "o-exampleorgid"}}
}
```

EventBridge can also deliver directly to some targets in another account, such as an SQS queue or a Lambda function, when the target's own resource policy allows it.

## Cross-Region routing

A rule can target an event bus in another Region, again with an IAM role. Common patterns:

- **Central event bus** in a shared services account, receiving events from every workload account.
- **Fan-in of security events**: GuardDuty, Security Hub and AWS Config events from all accounts and Regions into one security bus.
- **Forwarding to a disaster recovery Region**, so the standby environment sees the same events.

## Global endpoints

A **global endpoint** protects event **ingestion** from a Regional problem:

- You pair a **primary** and a **secondary** Region, each with a bus of the same name.
- An **Amazon Route 53 health check** decides which Region is healthy. When the primary fails the check, publishers' events go to the secondary automatically.
- **Event replication** (recommended) copies events from the primary to the secondary asynchronously, so consumers in the secondary are ready and nothing is lost when traffic fails back.
- Publishers call `PutEvents` with the **endpoint ID** instead of a bus name; the SDK signs these requests with SigV4a.

## Keeping events safe

- **Archives** store events from a bus that match a pattern, for a retention period you choose. **Replay** sends them back to the bus, useful after a bug fix or to rebuild a store.
- A **dead-letter queue** (an SQS queue) on each target catches events that still fail after the **retry policy** (up to 24 hours and 185 attempts by default).
- The **schema registry** with discovery records the structure of events, so consumers can generate code bindings.

## A worked example

Three workload accounts each have a rule that sends `OrderPlaced` events to a `central` bus in a shared services account, allowed by `aws:PrincipalOrgID`. Publishers use a global endpoint with us-east-1 as primary and us-west-2 as secondary, with replication on. The central bus archives order events for 30 days, and every target has a dead-letter queue with an alarm on its depth.

## Try it

1. In the EventBridge console, create a custom bus named `central` and add a resource policy that allows `events:PutEvents` from your own account ID.
2. Add a rule on `central` with the pattern `{"source": ["demo.orders"]}` and a CloudWatch Logs log group as the target.
3. Choose **Send events**, pick `central`, set the source to `demo.orders`, and send a detail of `{"id": 1}`.
4. Check the log group for the event.
5. Clean up: delete the rule, the bus and the log group (there is no charge for a few custom events beyond fractions of a cent).

## Exam tips

- Many accounts, one place to process events: **a central bus with a resource policy using `aws:PrincipalOrgID`**.
- Cross-account and cross-Region bus targets need an **IAM role** on the sending rule.
- Event ingestion must survive a Regional outage: **global endpoint with a Route 53 health check and replication**.
- Reprocess past events after a fix: **archive and replay**.
- Events that fail delivery must not be lost: **dead-letter queue on the target**.

## Key terms

- **Event bus:** the router that receives events and applies rules.
- **Resource-based policy:** a policy on the bus that says who may put events on it.
- **Global endpoint:** a pair of Regional buses with health-check failover for ingestion.
- **Archive and replay:** stored events that can be sent back to a bus later.
