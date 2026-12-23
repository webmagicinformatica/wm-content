# Troubleshooting AWS applications: errors, throttling, timeouts, permissions and failed deployments

It's late, the API returns errors, and three people are guessing: "maybe it's the database", "maybe it's the new release". Guessing is slow. Most AWS problems fall into a few families, and each has a first place to look. A short **method** and a map from **symptom to cause** turn an hour of guessing into ten minutes.

## A method

1. **Reproduce** it, or find a failing request.
2. Read the **exact error** and its **request ID**; don't paraphrase it.
3. Check **metrics** (errors, throttles, duration, queue age) to see when it started and how wide it is.
4. Read the **logs** for that request ID.
5. Open the **trace** to see which service failed or was slow.
6. Ask **what changed**: deployments, configuration, and **AWS CloudTrail** for who changed which resource and when.

## Permissions: 403 and AccessDenied

- The error names the **action** and often the **principal** and **resource**. Check the right role: a Lambda **execution role**, an ECS **task role**, a CodeBuild **service role**.
- Some services return an **encoded authorization message**; decode it with `aws sts decode-authorization-message` to see which statement denied it.
- Remember **resource policies** (S3 bucket, SQS queue, Lambda function, KMS key). For KMS, the **key policy** must also allow the caller, or encryption and decryption fail with AccessDenied.
- An explicit **Deny** (from an SCP, a permissions boundary or a policy) always wins.

## Throttling: 429 and ThrottlingException

- **API Gateway** returns 429 when stage, method or usage plan limits are hit.
- **Lambda** throttles when concurrency is exhausted (account or reserved).
- **DynamoDB** returns `ProvisionedThroughputExceededException` on hot partitions or too little capacity.
- **KMS**, **Parameter Store** and other APIs have request quotas.

Fixes: **retries with exponential backoff and jitter** (the SDKs do this), **caching** (data keys, parameters), smoothing bursts with a **queue**, better partition keys, and a quota increase through **Service Quotas** when the load is real.

## Timeouts: "Task timed out" and 504

- `Task timed out after 3.00 seconds`: the function's timeout is too short, or a downstream call is slow. Check the trace.
- **API Gateway 504**: the integration didn't answer within the integration timeout.
- A function in a **VPC** calling AWS services or the internet hangs until timeout if there's **no NAT gateway or VPC endpoint**.
- Always set **SDK and HTTP client timeouts** shorter than the function timeout, so you fail with a clear error.

## Integration errors

- **502 from API Gateway with Lambda proxy**: the function returned a response in the wrong shape (missing `statusCode`, or a `body` that isn't a string), or it crashed.
- **SQS messages processed twice**: the **visibility timeout** is shorter than processing time; set it to at least six times the function timeout for Lambda.
- A **poison message** that always fails: a **dead-letter queue** with a `maxReceiveCount`, and partial batch responses.
- **EventBridge rule never fires**: the **event pattern** doesn't match the event exactly; test it with sample events.

## Failed deployments

- **CloudFormation**: the first failed event's **status reason**.
- **CodeBuild**: the failed **phase** and exit code in the build log.
- **CodeDeploy**: the failed **lifecycle hook** and the agent's script logs.
- **ECS**: the **stopped reason** of a task: `CannotPullContainerError` (image tag or execution role), failed **health checks**, or essential container exited.

## Worked example

Checkout returns 502s after a release. Metrics show the errors began at the deployment. The logs for one request ID show the function succeeded, but returned `{"status": 200, "body": {...}}`. CloudTrail confirms only the function changed. The new code renamed `statusCode` and returned the body as an object. Fixing the response shape ends the 502s; a test with a saved API Gateway event now checks the shape.

## Try it

1. Create a Lambda function with a 3-second timeout that sleeps 5 seconds, and invoke it. Read the "Task timed out" line in its logs.
2. Remove `logs:PutLogEvents` from a test role's policy and see what's missing; then restore it.
3. Clean up: delete the function, its log group and any test role you created.

## Exam tips

- 403 / AccessDenied: check the **role in use**, resource policies, KMS key policies, and decode the message.
- 429 / throttling: **backoff with jitter**, caching, queues, then quotas.
- 502 from Lambda proxy: **malformed response**. 504: **integration timeout**.
- Duplicate SQS processing: **visibility timeout** too short.

## Key terms

- **Request ID**: the identifier that links an error to its logs and traces.
- **Encoded authorization message**: a denied request's details, decoded with STS.
- **Exponential backoff with jitter**: retrying with growing, randomised waits.
- **Stopped reason**: why an ECS task stopped.
