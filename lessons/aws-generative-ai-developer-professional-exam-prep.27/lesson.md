# Synchronous, asynchronous and streaming FM APIs with API Gateway, SQS and Lambda

A support portal adds three GenAI features in one sprint. A chat box must show words as soon as the model writes them. A "summarise this case" button must answer in a few seconds. A nightly job must summarise ten thousand closed tickets. If you build all three as one synchronous API call, the chat feels slow, the button times out on long cases, and the nightly job hammers your model quota. Each feature needs a different request path.

## Three request paths

| Path | Use it when | Typical AWS building blocks |
|---|---|---|
| Synchronous | The caller waits, and the answer is short and fast | Amazon API Gateway -> AWS Lambda -> Converse |
| Asynchronous | The job is long, bursty or does not need an instant answer | Amazon SQS queue -> worker Lambda -> results in Amazon S3 or Amazon DynamoDB -> notify |
| Streaming | A person is reading the answer as it is written | ConverseStream -> WebSocket API, Lambda response streaming or server-sent events |

## Synchronous calls

Your code calls Amazon Bedrock with an AWS SDK from AWS Lambda, a container on Amazon ECS or Amazon EKS, or an Amazon EC2 instance, and waits for the full response.

- **Amazon API Gateway** in front gives you authentication, throttling and **request validation**: a request validator checks the body against a JSON schema model, so a malformed request is rejected before it costs a model call.
- **Timeouts** are the main trap. API Gateway has an integration timeout (29 seconds by default for REST APIs; check the current documentation for how to raise it), and Lambda has its own function timeout. A long generation can outlive both. Set the SDK read timeout, the Lambda timeout and the API timeout so they fit together, and keep synchronous paths for short answers.

## Asynchronous processing

For long or bursty work, the API accepts the request, puts a message on an **Amazon SQS** queue and returns a job ID straight away (HTTP 202).

1. A worker Lambda function reads messages from the queue in batches and calls the model.
2. It stores the result in Amazon S3 or Amazon DynamoDB under the job ID.
3. It notifies the caller: an Amazon SNS message, an event, or a status endpoint the client polls.

The queue absorbs bursts, so you stay under your model quota by limiting how many workers run at once (Lambda **maximum concurrency** on the event source). Set the queue's **visibility timeout** longer than the worker's processing time, and add a **dead-letter queue** for messages that keep failing.

## Streaming to users

**ConverseStream** returns the answer as a stream of events: `contentBlockDelta` events carry text pieces, `messageStop` carries the stopReason, and `metadata` carries token usage. To get those pieces to a browser:

- **API Gateway WebSocket APIs** keep a two-way connection open. A Lambda function sends each piece to the client's connection ID.
- **AWS Lambda response streaming** (with a function URL) sends bytes as they are produced, for example as **server-sent events** (SSE), a simple one-way HTTP stream the browser reads with `EventSource`.
- **REST API response streaming** in API Gateway is available for some setups; check the current documentation for support and limits.

Streaming does not make the model faster. It cuts the time to the first visible word, which is what users notice.

## Managing tokens before the call

- **Estimate input size** before you send it: count characters or use a tokenizer for the model family, and trim history or retrieved text that would push you past the context window.
- **Cap the output** with `maxTokens` in `inferenceConfig`. Check `stopReason`: `max_tokens` means the answer was cut off.
- Both protect cost, latency and your tokens-per-minute quota.

## Retries and idempotency

Model calls can time out or be throttled, and a retry can run the same work twice. SQS standard queues also deliver a message at least once. Give each request an **idempotency key** (for example the job ID), record it with a conditional write in DynamoDB, and skip work whose key is already done. Powertools for AWS Lambda includes an idempotency utility that does this for you.

## API-first design with OpenAPI

Describe the API in an **OpenAPI specification** first: paths, request and response schemas, and errors. API Gateway can import it, request validators use its schemas, and client teams can build against it before the back end exists. The same spec style describes tools for agents later.

## Worked example: streaming in Python

```python
import boto3
from botocore.config import Config

client = boto3.client("bedrock-runtime", region_name="us-east-1",
                      config=Config(read_timeout=120))

response = client.converse_stream(
    modelId="<inference-profile-id>",
    messages=[{"role": "user", "content": [{"text": "Summarise our refund policy in three bullets."}]}],
    inferenceConfig={"maxTokens": 400},
)

for event in response["stream"]:
    if "contentBlockDelta" in event:
        print(event["contentBlockDelta"]["delta"].get("text", ""), end="", flush=True)
    elif "messageStop" in event:
        print("\nstopReason:", event["messageStop"]["stopReason"])
    elif "metadata" in event:
        print("usage:", event["metadata"]["usage"])
```

In a WebSocket back end, you would send each text piece to the connection instead of printing it. Copy the model or inference profile ID from the Amazon Bedrock model catalog.

## Try it

1. Open AWS CloudShell in us-east-1 and save the script above as `stream.py`, with a real inference profile ID.
2. Run `python3 stream.py` and watch the text arrive in pieces, then the stopReason and usage.
3. Set `maxTokens` to 20 and run it again. The stopReason becomes `max_tokens`.
4. Clean up: delete `stream.py`. Nothing else was created.

## Exam tips

- "Long-running or bursty FM jobs" and "must not lose requests" point to **SQS with worker Lambdas** and a dead-letter queue, not a longer API timeout.
- "Show tokens to users as they are generated" points to **ConverseStream** with **WebSocket APIs** or **Lambda response streaming**.
- "Reject bad requests before they reach the model" points to **API Gateway request validation**.
- Retries plus at-least-once delivery need **idempotency keys**.
- "Cut off answers" means check `maxTokens` and `stopReason` `max_tokens`.

## Key terms

- **ConverseStream**: the streaming form of the Converse API.
- **Visibility timeout**: how long SQS hides a message while a worker processes it.
- **Dead-letter queue**: a queue for messages that failed too many times.
- **Server-sent events (SSE)**: a one-way HTTP stream from server to browser.
- **Idempotency key**: an ID that lets you run a request once even if it arrives twice.
