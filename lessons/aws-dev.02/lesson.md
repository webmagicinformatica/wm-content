# Calling AWS APIs well: pagination, waiters, errors, retries with backoff and serialization

A report script counts the objects in a bucket and always says 1,000. A batch job hammers Amazon DynamoDB, gets throttled, retries instantly and makes it worse. Neither is a bug in AWS. Both come from calling AWS APIs the naive way. This lesson covers the habits that make SDK code correct under real conditions.

## Pagination

List and query operations return results in **pages**. Amazon S3 `ListObjectsV2` returns at most 1,000 keys per call, and DynamoDB `Query` and `Scan` stop at 1 MB per page. The response carries a marker for the next page: `NextToken`, `ContinuationToken` or `LastEvaluatedKey`, depending on the service. If your code ignores it, it silently misses data.

SDK **paginators** follow the markers for you:

```python
import boto3
s3 = boto3.client("s3")
paginator = s3.get_paginator("list_objects_v2")
count = 0
for page in paginator.paginate(Bucket="example-orders"):
    count += len(page.get("Contents", []))
print(count)
```

## Waiters

Some changes take time: a table becomes `ACTIVE`, a stack finishes, an object appears. A **waiter** polls a describe call until the resource reaches the state you need, or gives up after a set number of attempts:

```python
s3.get_waiter("bucket_exists").wait(Bucket="example-orders")
```

Waiters replace hand-written `while` loops with `sleep`, and they have sensible delays built in.

## Errors: which ones to retry

AWS errors fall into two groups.

| Kind | Examples | Retry? |
|---|---|---|
| Client errors (4xx) | `AccessDenied`, `ValidationException`, `ResourceNotFoundException`, `ConditionalCheckFailedException` | No: fix the request or permissions |
| Throttling and server errors (429, 5xx) | `ThrottlingException`, `ProvisionedThroughputExceededException`, `ServiceUnavailable`, `InternalError` | Yes, with backoff |

In boto3, service errors arrive as `botocore.exceptions.ClientError`; read `e.response["Error"]["Code"]` to decide what to do.

## Retries with exponential backoff and jitter

The SDKs already retry throttling and transient errors. You choose a **retry mode**:

- **legacy**: the old default in some SDKs;
- **standard**: consistent retry rules across SDKs, with exponential backoff and jitter;
- **adaptive**: standard plus client-side rate limiting when the service throttles you.

```python
from botocore.config import Config
cfg = Config(retries={"mode": "standard", "max_attempts": 5},
             connect_timeout=2, read_timeout=5)
ddb = boto3.client("dynamodb", config=cfg)
```

**Exponential backoff** doubles the wait after each failure (for example about 100 ms, 200 ms, 400 ms), up to a cap. **Jitter** adds randomness to each wait, so thousands of clients that failed at the same moment don't all retry at the same moment. Without jitter, retries arrive in waves and keep the service overloaded.

## Idempotency and graceful degradation

A retry is only safe if repeating the request doesn't repeat a side effect. Make writes **idempotent**: use client tokens where an API offers them (`ClientToken`, `ClientRequestToken`), conditional writes, or your own idempotency key stored with the result.

Set **timeouts** so a slow dependency can't hold your code forever, and plan a **fallback**: serve a cached value, queue the work for later, or return a clear "try again" message. This is graceful degradation: part of the app keeps working when one dependency doesn't.

## Serializing and deserializing

Your code and AWS exchange data as text, so you convert in both directions:

- **JSON** bodies for most APIs and event payloads (`json.dumps`, `json.loads`). Write dates as ISO 8601 strings, for example `2026-12-23T10:00:00Z`.
- **Base64** for binary data inside JSON. Kinesis record data, for example, arrives base64-encoded in a Lambda event.
- **DynamoDB attribute values** are typed in the low-level API: `{"total": {"N": "42.5"}}`. The boto3 `TypeSerializer` and `TypeDeserializer`, or the higher-level `Table` resource, convert to and from plain Python values. Numbers come back as `Decimal`, not `float`.

## Worked example

A nightly job copies orders from a queue into DynamoDB. It uses the `standard` retry mode with five attempts, writes each order with a condition so a retried write can't create a duplicate, and treats `ConditionalCheckFailedException` as "already done" rather than an error.

## Try it

1. In AWS CloudShell, create a bucket and upload a few objects.
2. List them with `list_objects_v2` and with the paginator, and compare the counts.
3. Call `head_object` on a missing key and print the error code from the `ClientError`.
4. Clean up: `aws s3 rb s3://<your-bucket> --force`.

## Exam tips

- Retry throttling and 5xx errors with **exponential backoff and jitter**; don't retry `AccessDenied` or validation errors.
- `ProvisionedThroughputExceededException` from DynamoDB or Kinesis calls for backoff (and possibly more capacity), not an immediate retry loop.
- A result that stops at exactly 1,000 items or 1 MB means you forgot **pagination**.
- Binary data in JSON is **base64**; DynamoDB low-level calls need **typed** attribute values.

## Key terms

- **Paginator**: an SDK helper that follows next-page markers.
- **Waiter**: an SDK helper that polls until a resource reaches a state.
- **Exponential backoff with jitter**: growing, randomised waits between retries.
- **Idempotent**: safe to repeat; the second call changes nothing.
