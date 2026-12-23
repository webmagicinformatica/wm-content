# AWS Lambda: handlers, events, context and the execution environment

Your function answers most requests in 20 milliseconds, but now and then one takes over a second. Nothing in your code changed. The difference is whether AWS Lambda had to build a fresh **execution environment** first. Once you know what runs when, you can write handlers that are fast, cheap and predictable.

## A function is code plus configuration

An AWS Lambda function is your code (a .zip archive or a container image) plus configuration: runtime, memory, timeout, environment variables and an **execution role**. Lambda runs the code only when something invokes it, and you pay for the requests and the compute time used.

The **handler** is the entry point. For Python it is written `file.function`: a handler of `app.handler` means "call the function `handler` in `app.py`". Lambda calls it once per invocation with two arguments:

- **event**: the input, as a dictionary;
- **context**: information about this invocation and the environment.

## The event object depends on the source

Lambda doesn't reshape events into one format. Each source sends its own structure:

| Source | What the event holds |
|---|---|
| Amazon API Gateway (proxy) | `httpMethod`, `path`, `headers`, `queryStringParameters`, `body` (a string) |
| Amazon SQS | `Records`, each with a `messageId` and a `body` |
| Amazon S3 | `Records`, each with `s3.bucket.name` and `s3.object.key` |
| Amazon EventBridge | `source`, `detail-type` and `detail` |

So a handler written for an API won't work unchanged behind a queue. Test each source with a sample event; the Lambda console's test events and `sam local generate-event` give you realistic ones.

## The context object

The context object tells the code about the current call. In Python the useful parts are:

- `context.aws_request_id`: a unique ID for this invocation; put it in every log line;
- `context.get_remaining_time_in_millis()`: how long before the timeout, so you can stop cleanly;
- `context.invoked_function_arn`: the ARN used to call the function, including an alias if there is one;
- `context.function_name` and `context.memory_limit_in_mb`.

## The execution environment lifecycle

Lambda runs your code in an **execution environment**: an isolated, secure micro virtual machine with the runtime, your code and a little disk. Each environment handles **one request at a time** (Lambda Managed Instances are the exception; check their documentation), and it goes through three phases:

1. **Init**: Lambda downloads your code, starts the runtime and runs everything **outside the handler** once (imports, SDK clients, reading configuration). Extensions start here too.
2. **Invoke**: Lambda calls the handler with the event. When it returns, the environment stays alive and **frozen**, ready for the next event.
3. **Shutdown**: after a period of no use, or when Lambda recycles it, the environment is stopped and removed.

A **cold start** is an invocation that has to wait for the init phase. A **warm start** reuses an environment that already exists, so only the handler runs. Under more load, Lambda creates more environments, and each new one has its own cold start.

Think of it as a kitchen. Init is setting up the kitchen once in the morning: lighting the stove, laying out the knives. Each invocation is cooking one order in the kitchen that's already set up.

### What to put outside the handler

Put anything expensive and reusable in the init code:

- SDK clients (they hold HTTP connections that warm invocations reuse);
- database connections and configuration you read once;
- large imports.

Never keep per-request data in global variables: the next request in the same environment would see it. And don't assume reuse either: an environment can disappear at any time.

## Runtimes

A **managed runtime** comes with the language: Node.js, Python, Java, .NET and Ruby. Go, Rust and other compiled or custom code use an **OS-only runtime** (an Amazon Linux base) with a `bootstrap` executable. AWS deprecates runtime versions on a published schedule, so pick a supported one and check the Lambda runtimes page for the current list.

## Limits worth knowing

- **Timeout**: up to 15 minutes per invocation.
- **/tmp**: ephemeral disk of 512 MB by default, configurable up to 10,240 MB (10 GB). It survives between warm invocations of the same environment, but treat it as a cache, never as storage.

For work longer than 15 minutes or with many steps, use orchestration. **Lambda durable functions** let you write a long, multi-step workflow as ordinary code that checkpoints its progress and can pause and resume (check the current documentation for supported runtimes and limits). **AWS Step Functions** is still the better fit when you want a visual workflow, direct integrations with many AWS services, or a workflow that coordinates several teams' functions.

## Worked example

```python
import json, os
import boto3

s3 = boto3.client("s3")              # init: runs once per environment
BUCKET = os.environ.get("BUCKET", "")

def handler(event, context):         # invoke: runs for every event
    print(json.dumps({"requestId": context.aws_request_id,
                      "remainingMs": context.get_remaining_time_in_millis()}))
    names = [r["s3"]["object"]["key"] for r in event.get("Records", [])]
    return {"processed": len(names)}
```

The client is created once, at init. Each invocation logs its request ID and remaining time, then reads object keys from an Amazon S3 event.

## Try it

1. In the Lambda console, create a Python function named `dev-hello` with the default settings.
2. Replace the code with a handler that prints `context.aws_request_id` and returns `event`; choose **Deploy**.
3. Create a test event from the **S3 Put** template and choose **Test** twice. Compare the two log reports: the first shows an `Init Duration`, the second doesn't.
4. Clean up: delete the function, then delete its log group `/aws/lambda/dev-hello` in CloudWatch.

## Exam tips

- Code outside the handler runs once per execution environment, at init; create SDK clients and connections there.
- A cold start happens when a new environment must be initialised; warm invocations reuse it, one request at a time per environment.
- The maximum timeout is 15 minutes; longer or multi-step work belongs in Step Functions or Lambda durable functions.
- `/tmp` is 512 MB by default and can be raised to 10,240 MB; it is not durable storage.
- The context object gives the request ID and remaining time; the event's shape depends on the source.

## Key terms

- **Handler**: the function Lambda calls for each event, named `file.function`.
- **Execution environment**: the isolated runtime that hosts your function, reused across invocations.
- **Cold start**: an invocation that waits for a new environment's init phase.
- **Context object**: invocation details such as the request ID and remaining time.
