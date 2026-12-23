# Service and application logs: S3, CloudFront, ELB, API Gateway and Lambda

A penetration tester reports that your public API accepted thousands of requests with a stolen token. You open CloudWatch to look at the API logs and find nothing: no log group, no errors, no record. Most AWS services do not log requests until you turn logging on, and when you do, each has its own destination and its own permission to get right.

## Amazon S3: server access logs or CloudTrail data events

| | S3 server access logs | CloudTrail data events for S3 |
|---|---|---|
| What | One line per request: requester, operation, key, HTTP status, bytes, referrer | A JSON event per API call with full identity details, such as the role session |
| Delivery | Best effort, often within a few hours | Reliable, usually within minutes |
| Destination | A target bucket in the same Region and account | Your trail's bucket, CloudWatch Logs, EventBridge, or CloudTrail Lake (closed to new customers since 31 May 2026) |
| Cost | No charge for the logs, only storage | Charged per event |

Turn on server access logs on the source bucket and point them at a separate target bucket. The target bucket's policy must allow the **S3 logging service principal** (`logging.s3.amazonaws.com`) to write. Never send a bucket's logs to itself, because each log write creates more logs.

For security investigations and alerting, prefer CloudTrail data events: they are reliable and show exactly which identity made the call. Server access logs are a cheap extra for request detail and billing analysis.

## Amazon CloudFront

- **Standard logs** (access logs) record every viewer request: client IP, URL, status, edge location, TLS details. They are delivered in batches to S3 or, with the newer logging options, to CloudWatch Logs or Amazon Data Firehose. Delivery can take a while.
- **Real-time logs** go to an Amazon Kinesis data stream within seconds. You choose the fields and a **sampling rate** from 1 to 100 percent. A sampling rate below 100 means some requests are not logged.

## Elastic Load Balancing

**Application Load Balancer** access logs are off by default. When on, the load balancer writes compressed files to an S3 bucket in the **same Region**, every few minutes. The bucket policy must allow the Elastic Load Balancing log delivery principal for that Region; the exact principal is in the documentation. **Network Load Balancer** access logs exist only for **TLS listeners**.

## Amazon API Gateway

REST APIs have two kinds of logs, set per stage:

- **Execution logs**: API Gateway's own processing details, such as authorizer results, request validation and integration errors. Set the level to errors only or full information.
- **Access logs**: one line per request in a format you choose with `$context` variables, such as `$context.identity.sourceIp`, `$context.status` and `$context.requestId`.

Before a REST API can write to CloudWatch Logs, you must set a **CloudWatch Logs role ARN** in **API Gateway > Settings** for the Region. The role uses the AWS managed policy `AmazonAPIGatewayPushToCloudWatchLogs`. This is an account-level setting, once per Region. If it is missing, turning on logging in the stage does nothing useful, and this is the most common cause of missing API Gateway logs.

## AWS Lambda

A function writes to the log group `/aws/lambda/<function-name>` by default. Its **execution role** needs `logs:CreateLogGroup`, `logs:CreateLogStream` and `logs:PutLogEvents`; the managed policy `AWSLambdaBasicExecutionRole` grants them. Without them, the function still runs, but its logs disappear. You can also choose the **log format** (plain text or JSON), log levels for JSON, and a custom log group.

## When logs are missing

Check, in order:

1. **Is it turned on?** Most service logs are off by default.
2. **Permissions.** The delivery principal or role: S3 bucket policy, API Gateway account role, Lambda execution role, KMS key policy if the destination is encrypted.
3. **Region.** ELB and S3 access logs need a bucket in the same Region.
4. **Time.** S3 server access logs and CloudFront standard logs can take time to arrive.
5. **Sampling.** CloudFront real-time logs below 100 percent leave gaps by design.

## Worked example

After the stolen-token report, the team fixes their logging:

```bash
# 1. API Gateway account role (once per Region)
aws apigateway update-account --patch-operations \
  op=replace,path=/cloudwatchRoleArn,value=arn:aws:iam::111122223333:role/apigw-cloudwatch-logs

# 2. ALB access logs to a bucket in the same Region
aws elbv2 modify-load-balancer-attributes \
  --load-balancer-arn arn:aws:elasticloadbalancing:us-east-1:111122223333:loadbalancer/app/web/0123456789abcdef \
  --attributes Key=access_logs.s3.enabled,Value=true Key=access_logs.s3.bucket,Value=example-alb-logs

# 3. S3 server access logs to a separate bucket
aws s3api put-bucket-logging --bucket example-data \
  --bucket-logging-status '{"LoggingEnabled":{"TargetBucket":"example-access-logs","TargetPrefix":"example-data/"}}'
```

They then enable stage access logging with `$context.identity.sourceIp` and `$context.authorizer.principalId`, so the next misuse shows which caller sent each request.

## Try it

In CloudShell (us-east-1), check logging on what you already have. These commands only read:

1. `aws apigateway get-account` shows whether `cloudwatchRoleArn` is set.
2. `aws s3api get-bucket-logging --bucket <your-bucket>` returns nothing if server access logging is off.
3. `aws lambda get-function-configuration --function-name <your-function> --query LoggingConfig` shows the log format and log group.

Nothing is created, so there is nothing to clean up.

## Exam tips

- "API Gateway logging is enabled but no logs appear" points to the missing **CloudWatch Logs role ARN in API Gateway account settings**.
- Lambda logs missing: the **execution role** lacks the `logs:` permissions.
- ALB logs not delivered: the **bucket policy** does not allow the ELB delivery principal, or the bucket is in another Region.
- Need reliable, identity-rich records of S3 object access for alerting: **CloudTrail data events**, not server access logs.
- Gaps in CloudFront real-time logs can simply be the **sampling rate**.

## Key terms

- **Server access logs**: S3's best-effort request logs written to a target bucket.
- **Real-time logs**: CloudFront request records streamed to Kinesis Data Streams.
- **Execution logs / access logs**: API Gateway's processing details / one line per request.
- **Log delivery principal**: the service identity that writes logs into your bucket.
