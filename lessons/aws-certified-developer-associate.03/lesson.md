# Picking the right AWS service: the DVA-C03 service-matching drill

Many exam questions come down to one decision: which service or feature fits this scenario? Often two answers would work, and one word in the question, such as "ordered", "real time" or "least operational overhead", decides between them. This drill pairs the most common scenarios with their answers and the distractors that catch people.

## Decoupling and integration

| Scenario | Answer | Common distractor |
|---|---|---|
| Buffer work so a slow consumer can catch up | **SQS** | SNS (no buffering for later) |
| Strict order and no duplicates per customer | **SQS FIFO** with a message group ID | Standard queue |
| One event to many subscribers | **SNS** (fan-out to SQS queues) | Several direct calls |
| Route events by content, from AWS services or SaaS | **EventBridge** rules | SNS filter policies for complex routing |
| Multi-step workflow with retries, waits, human approval | **Step Functions** | Lambda calling Lambda |
| Replayable stream with ordered records per shard | **Kinesis Data Streams** | SQS |
| Load streaming data into S3 with no code | **Amazon Data Firehose** | Kinesis Data Streams plus Lambda |

## Compute and deployment

| Scenario | Answer |
|---|---|
| Event-driven code, short runs, no servers | **Lambda** |
| Long-running container, no servers | **ECS on Fargate** |
| Classic web app with managed EC2, minimal infrastructure work | **Elastic Beanstalk** |
| Front end with a URL per Git branch | **Amplify Hosting** |
| Short YAML for serverless, local testing | **SAM** |
| Infrastructure in a programming language, unit tested | **CDK** |
| Gradual Lambda rollout with alarm rollback | **CodeDeploy** canary or linear |

## Data

| Scenario | Answer |
|---|---|
| Key-value at any scale, single-digit millisecond | **DynamoDB** |
| Relational, joins, transactions across tables | **RDS or Aurora** |
| Files, images, large objects | **S3** |
| Microsecond reads for DynamoDB, same API | **DAX** |
| General cache, session store | **ElastiCache** |
| New access pattern on an existing table | **GSI** (an LSI needs table creation) |
| Slow, costly reads with a filter | Replace **Scan** with **Query** |

## Security

| Scenario | Answer |
|---|---|
| App on AWS calls AWS | **IAM role**, never access keys |
| Sign-in for app users | **Cognito user pool**; AWS credentials for them: **identity pool** |
| Temporary upload or download without credentials | **S3 presigned URL** |
| Rotating database password | **Secrets Manager** |
| Plain or encrypted config, no rotation | **Parameter Store** |
| Encrypt data larger than 4 KB | **KMS data key** (envelope encryption) |
| Public TLS certificate for a load balancer | **ACM**; internal certificates: **AWS Private CA** |

## AI

| Scenario | Answer |
|---|---|
| Call different foundation models with one API | Bedrock **Converse** API |
| Block harmful content or mask PII in prompts and answers | **Bedrock Guardrails** |
| Keep model traffic off the internet | **VPC interface endpoint** (PrivateLink) |
| Spec-driven, AI-assisted development in the IDE | **Kiro** |

## Operations

| Scenario | Answer |
|---|---|
| Search and aggregate logs | **CloudWatch Logs Insights** |
| Custom metrics without API calls from Lambda | **Embedded metric format** |
| Find the slow service in a chain | **Tracing** (X-Ray service, OpenTelemetry) |
| Automatic rollback when errors rise | **Alarms** on CodeDeploy or AppConfig |

## Reading the question

- **Least operational overhead**: the managed, serverless or built-in feature.
- **Most cost-effective**: no idle capacity; pay per use; avoid extra services.
- **Real time / near real time**: streams and events, not batch jobs; Firehose is near real time.
- **Ordered / exactly once processing**: FIFO.
- **Without changing code**: configuration features (Lambda destinations, API Gateway caching, DAX with its client is a small change).

Eliminate first: cross out answers that use a service for the wrong job, that add servers when "serverless" is asked, or that store secrets in code.

## Worked example

"A company must process orders in the order they're placed for each customer, with no duplicates, and with the least operational overhead." Kinesis keeps order per shard but needs consumers and shard management. SNS doesn't keep order for SQS standard. **SQS FIFO with the customer ID as the message group ID** keeps order per customer and deduplicates. It's the answer.

## Try it

1. Cover the answer column of one table and say the answer for each row.
2. For each mistake, write the keyword you missed.
3. Nothing to clean up.

## Exam tips

- Underline the requirement words before reading the options.
- Two answers often work; the qualifier decides.
- Distractors often name a real service used for the wrong job.

## Key terms

- **Distractor**: a plausible but wrong answer.
- **Qualifier**: the requirement word that decides between valid answers.
- **Fan-out**: one message delivered to many receivers.
