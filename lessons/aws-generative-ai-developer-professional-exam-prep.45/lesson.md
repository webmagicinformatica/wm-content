# Responsive GenAI apps: streaming, parallel calls, pre-computation and benchmarks

A user asks a travel assistant to compare three hotels. The app retrieves reviews, summarises each hotel one after another, writes a comparison, and only then shows anything. The user stares at a spinner for several seconds and reloads the page. The total work can't always shrink much, but the time the user **feels** can. Responsive GenAI apps show progress early, do independent work at the same time, prepare predictable work in advance, and prove their speed with measurements.

## Two latencies that matter

- **Time to first token (TTFT)**: from sending the request until the first text arrives. This is what makes an app feel fast or slow.
- **Total latency**: until the last token. It grows with the number of output tokens, so shorter answers finish sooner.

With a non-streaming call, the user waits for the total latency before seeing anything. With **streaming** (ConverseStream, InvokeModelWithResponseStream), text appears as it is generated, so the wait the user feels is close to TTFT. To deliver streamed text to a browser, use AWS Lambda response streaming, API Gateway WebSocket APIs or server-sent events.

## Parallel requests for independent steps

If steps don't depend on each other, run them at the same time. Summarising three hotels takes about as long as the slowest one, not the sum of all three. Boto3 calls block while they wait for the model, so a thread pool works well: each thread spends most of its time waiting, not computing.

```python
from concurrent.futures import ThreadPoolExecutor
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")

def summarise(reviews):
    r = client.converse(
        modelId="<inference-profile-id>",
        messages=[{"role": "user", "content": [{"text": "Summarise these hotel reviews in two sentences:\n" + reviews}]}],
        inferenceConfig={"maxTokens": 120},
    )
    return r["output"]["message"]["content"][0]["text"]

with ThreadPoolExecutor(max_workers=3) as pool:
    summaries = list(pool.map(summarise, [reviews_a, reviews_b, reviews_c]))
```

In workflows, **AWS Step Functions** does the same with a **Parallel** state (fixed branches, such as retrieval and a policy check at once) and a **Map** state (the same steps for each item in a list, with a concurrency limit). Keep the total parallel calls within your tokens-per-minute quota.

## Pre-computation

The fastest model call is one you made yesterday. For predictable needs:

- pre-compute **summaries** of documents when they are uploaded, not when a user asks;
- pre-compute **embeddings** at ingestion, and cache embeddings of frequent queries;
- generate answers to the most common questions in a nightly batch, and serve them from a cache.

## Faster retrieval

Retrieval often sits before the first token, so it adds directly to TTFT:

- **index tuning**: the right approximate nearest neighbour settings for your recall and latency target;
- **fewer chunks**: fewer, better chunks mean a shorter prompt and a faster first token;
- **query preprocessing**: clean and shorten the query, and apply metadata filters to narrow the search;
- **hybrid search with custom scoring** where exact terms matter, so the right chunks rank first without extra rounds.

## Efficient service communication

- Keep the application, the vector store and the model in the **same Region** where data rules allow it.
- **Reuse connections**: create the boto3 client once, outside the Lambda handler, so keep-alive connections are reused across invocations.
- Send **smaller payloads**: no unused tool definitions, history or metadata.

## Benchmarks and profiling

Measure before and after each change, with realistic prompts:

```python
import time

start = time.perf_counter()
first = None
response = client.converse_stream(
    modelId="<inference-profile-id>",
    messages=[{"role": "user", "content": [{"text": "Compare two hotels in three bullets."}]}],
)
for event in response["stream"]:
    if "contentBlockDelta" in event and first is None:
        first = time.perf_counter() - start
    if "metadata" in event:
        total = time.perf_counter() - start
        print(f"TTFT {first:.2f} s, total {total:.2f} s, usage {event['metadata']['usage']}")
```

Run each scenario many times and report **p50 and p95**, not one lucky run. Profile **prompt and completion sizes** per API call, because they explain most latency differences. In production, the CloudWatch `InvocationLatency` metric and traces from AWS X-Ray or OpenTelemetry show where the time goes.

## Worked example

The travel assistant before: retrieval, then three summaries in sequence, then a comparison, all without streaming. After: retrieval narrowed with filters, the three summaries in parallel, review summaries pre-computed at upload for popular hotels, and the comparison streamed. The total work is similar, but the user sees the first words of the answer far sooner, and the p95 total latency drops because the slow sequential steps are gone.

## Exam tips

- "Users wait too long before seeing anything" points to **streaming** (better time to first token).
- "Independent steps run one after another" points to **parallel calls**, or a Step Functions **Parallel** or **Map** state.
- "The same documents are summarised on every request" points to **pre-computation**.
- Benchmark with **p95** latency and realistic prompts, not single runs.

## Key terms

- **Time to first token (TTFT)**: the delay before the first output token arrives.
- **Parallel state**: a Step Functions state that runs fixed branches at the same time.
- **Map state**: a Step Functions state that runs the same steps for each item of a list.
- **p95 latency**: the latency that 95 percent of requests are faster than.
