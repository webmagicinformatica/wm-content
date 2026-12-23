# Event-driven GenAI: EventBridge, webhooks and document processing for business systems

A finance team wants every uploaded invoice summarised and checked, and the support team wants every new CRM ticket triaged with a suggested reply. The tempting design is to edit the CRM and the upload portal so each one calls the model directly. That couples two business systems to your GenAI code, and every model change becomes a change to them. An event-driven design lets each system announce what happened and lets GenAI processing react, without either side knowing about the other.

## Why events

In a **loosely coupled** design, the producer of an event does not know who consumes it.

- New consumers (a GenAI summariser, an audit log, an analytics feed) can be added without touching the producer.
- A slow or failing model does not slow the business system: the event waits or is retried.
- Each part can be deployed, scaled and replaced on its own.

## Amazon EventBridge as the router

**Amazon EventBridge** receives events on an **event bus** and uses **rules** to send matching events to **targets**.

- Sources: AWS services (Amazon S3 can send "Object Created" events to EventBridge when you turn that on for the bucket), your own applications with `PutEvents`, and supported SaaS partners.
- A rule has an **event pattern** that matches fields such as `source`, `detail-type` and values inside `detail`.
- Targets include AWS Lambda, AWS Step Functions, Amazon SQS and **API destinations** (HTTP endpoints such as a SaaS API), with retries and a dead-letter queue.

```json
{
  "source": ["aws.s3"],
  "detail-type": ["Object Created"],
  "detail": { "bucket": { "name": ["example-invoices"] } }
}
```

This pattern sends every new object in the `example-invoices` bucket to the rule's target, for example a Step Functions workflow.

## Webhooks from SaaS systems

Many CRMs and ticketing tools call a **webhook**: an HTTPS URL you provide. Build it with **Amazon API Gateway** and **AWS Lambda**:

1. Verify the request, usually a signature the SaaS system adds with a shared secret (keep the secret in AWS Secrets Manager).
2. Put a small event on the bus with `PutEvents`, for example `detail-type: TicketCreated` with the ticket ID.
3. Return success quickly. Webhook senders often time out or retry if you are slow, so never call the model inside the webhook handler.

## Document processing with AWS Step Functions

**AWS Step Functions** runs the steps as a workflow you can see, retry and audit:

1. **Extract**: read text and fields, for example with **Amazon Bedrock Data Automation**, which turns documents, images, audio and video into structured output using standard output or custom blueprints.
2. **Classify**: a model call decides the document type or ticket category.
3. **Summarise**: a model call writes the summary or reply draft. Step Functions can call Amazon Bedrock directly as a task, without a Lambda function in between.
4. **Store**: save results in Amazon S3 or Amazon DynamoDB.
5. **Notify** and **write back**: update the ticket or CRM field through its API, and send an **Amazon SNS** notification to the team.

Each step has its own retry policy and error handling, and a failed run shows exactly which step failed.

## Legacy and contact-centre systems

- **Legacy systems**: integrate through their APIs or through data synchronisation (exports, change data capture into a store you own). Don't give GenAI code direct access to a production database: it bypasses business rules and makes the old system fragile.
- **Amazon Connect** runs cloud contact centres, and **Amazon Lex** builds voice and chat bots. Both can hand conversations to GenAI back ends, for example a Lex bot that calls a Lambda function using Amazon Bedrock, and contact summaries written back to the CRM.

## Worked example

1. A CRM sends a webhook for a new ticket. Lambda verifies it and puts `TicketCreated` on the bus.
2. An invoice upload to Amazon S3 raises `Object Created` on the same bus.
3. Two rules route the events to two Step Functions workflows.
4. The ticket workflow classifies the ticket, drafts a reply and writes both back to the CRM through an API destination.
5. The invoice workflow extracts fields with Bedrock Data Automation, summarises the invoice and notifies finance through Amazon SNS.

Neither the CRM nor the upload portal knows a model exists.

## Try it

1. In the EventBridge console in us-east-1, open **Rules** on the default bus and choose **Create rule**.
2. Name it `demo-s3-rule`, choose **Rule with an event pattern**, and paste the pattern above with a bucket name of your own.
3. Choose a target such as a CloudWatch log group, and create the rule.
4. Turn on **Amazon EventBridge** notifications in the bucket's **Properties** tab, upload a small file, and look for the event in the log group.
5. Clean up: delete the rule, the log group and the test file.

## Exam tips

- "Add GenAI to an existing system without changing it much" points to **EventBridge** events and rules, not direct calls from the old system.
- "SaaS system notifies you" points to a **webhook on API Gateway and Lambda** that returns quickly and hands work off.
- "Multi-step document pipeline with retries and audit" points to **AWS Step Functions**.
- "Extract structure from many document types" points to **Amazon Bedrock Data Automation**.
- Avoid direct access to legacy databases. Use APIs or synchronised copies.

## Key terms

- **Event bus**: where EventBridge receives events.
- **Event pattern**: the JSON that a rule matches.
- **API destination**: an HTTP endpoint used as an EventBridge target.
- **Webhook**: an HTTPS callback a SaaS system calls when something happens.
- **Loose coupling**: producers and consumers that do not depend on each other.
