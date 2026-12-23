# Final review: Development with AWS Services and Security (Domains 1 and 2)

Domains 1 and 2 together are **56%** of the scored questions. This review collects the facts and traps that come up again and again. Read it the day before the exam, and for anything that feels unfamiliar, go back to that lesson's notes.

## Lambda

- **Invocation types**: synchronous (the caller handles errors and retries), asynchronous (Lambda retries twice by default, then sends to an **on-failure destination** or a **DLQ**), and **event source mappings** for SQS, Kinesis and DynamoDB Streams (Lambda polls; failures follow the source's rules).
- **Destinations** carry the event plus the result or error, for success and failure; a DLQ only receives failed events.
- **Memory sets CPU**; timeout up to 15 minutes; `/tmp` storage is configurable.
- **Concurrency**: reserved concurrency caps and guarantees; provisioned concurrency removes cold starts.
- **VPC access** reaches private resources; reaching AWS services or the internet then needs **VPC endpoints** or a **NAT gateway**.
- **Packages**: .zip up to 50 MB zipped direct, 250 MB unzipped with layers; container images up to 10 GB.

## API Gateway

- **REST API**: most features (usage plans and API keys, caching, request validation, mapping templates, WAF). **HTTP API**: cheaper, faster, JWT authorizers. **WebSocket API**: two-way messaging.
- **Lambda proxy** response must have `statusCode`, `headers` and a string `body`; a wrong shape gives **502**. Integration timeouts give **504**.
- **Stages** and **stage variables**; **usage plans** throttle and set quotas per API key (keys identify, they don't authenticate).
- **429** means throttling.

## Messaging

- **SQS**: visibility timeout (at least 6 × function timeout for Lambda), **DLQ** with `maxReceiveCount`, long polling, **FIFO** with message group IDs and deduplication.
- **SNS**: fan-out, **filter policies** on message attributes or body.
- **EventBridge**: **event patterns** must match exactly; archives and replay; Scheduler.
- **Step Functions**: Retry and Catch per state; Standard (long, exactly once) vs Express (short, high volume).
- **Kinesis Data Streams**: order per shard; partition keys; **IteratorAge** shows lag.

## DynamoDB

- **Partition key** spreads data; avoid hot keys. **Sort key** orders items within a partition.
- **RCU**: one strongly consistent read per second of up to 4 KB (two eventually consistent). **WCU**: one write per second of up to 1 KB. Round item sizes **up**.
- **Query** over **Scan**; filters don't reduce read cost. **GSI** any time, eventually consistent; **LSI** at creation, strong reads possible.
- **Condition expressions** for optimistic locking; **transactions** for all-or-nothing; **TTL** for expiry; **Streams** for change events; **DAX** for microsecond reads.

## SDKs and patterns

- **Credential provider chain**: environment variables, shared config and credentials files, then container or instance roles. On AWS, use roles.
- **Pagination** with tokens or paginators; **retries with exponential backoff and jitter** for throttling and 5xx errors.
- **Idempotency**: an idempotency key so a retried request doesn't create duplicates.

## Security

- **STS AssumeRole** for temporary credentials across accounts; the role's **trust policy** decides who can assume it.
- **Cognito**: **user pools** for sign-in and JWTs; **identity pools** exchange tokens for AWS credentials.
- **API authorizers**: IAM (SigV4), Cognito user pool, Lambda authorizer (TOKEN or REQUEST, with caching), JWT authorizer on HTTP APIs.
- **Presigned URLs** give time-limited access and can't outlive the signer's credentials.
- **KMS**: `Encrypt` handles up to 4 KB; larger data uses `GenerateDataKey` (envelope encryption). **SSE-S3**, **SSE-KMS** (audit, key policy), **DSSE-KMS**, **SSE-C**. Key policies must allow the caller.
- **Secrets Manager** rotates; **Parameter Store** SecureString is encrypted config. Cache values to avoid throttling.
- **ACM** public certificates for AWS endpoints (CloudFront needs us-east-1); **AWS Private CA** for internal certificates.

## AI security

- Access to **Amazon Bedrock** is controlled with IAM; keep traffic private with **VPC endpoints**.
- Your prompts and outputs aren't used to train the base models.
- **Guardrails** filter harmful content and mask sensitive information.
- Agents: **least-privilege tool permissions**, **human approval** for risky actions, session isolation, and **redacted, access-controlled logs**.

## Worked example

"An async Lambda function sometimes fails; the team needs the failed events and the error details." A DLQ keeps the event only. An **on-failure destination** keeps the event and the error. Answer: on-failure destination.

## Try it

1. For each heading above, say one trap out loud without looking.
2. Mark any you couldn't, and reread that lesson's Exam tips.
3. Nothing to clean up.

## Exam tips

- Round DynamoDB item sizes up before calculating capacity.
- 502 = bad response shape; 504 = timeout; 429 = throttled; 403 = not allowed.
- Roles, not keys; data keys, not 4 KB KMS calls; Secrets Manager when rotation is required.

## Key terms

- **Destination**: where Lambda sends async results.
- **Envelope encryption**: encrypting data with a data key that KMS protects.
- **Trust policy**: who can assume a role.
