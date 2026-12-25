# Serverless deploys with AWS Lambda and Google Cloud Run

Your assistant gets a burst of questions at 10 in the morning and almost none at night. Paying for servers that sit idle most of the day feels wasteful. Serverless platforms run your code only when requests arrive and bill you for that use.

## What serverless means

- **No servers to manage**: the platform patches, scales and replaces machines.
- **Pay per use**: you pay for requests and the compute time they use, not for idle hours.
- **Scale to zero**: with no traffic, nothing runs, and apart from small items such as stored images, little is billed.

That suits spiky traffic: internal tools, early products, and background jobs. The trade-offs are cold starts and the limits each platform puts on a single request.

## AWS Lambda

**AWS Lambda** runs **functions**: your handler code, packaged as a zip or a container image.

- Call it through a **function URL** or **Amazon API Gateway**, or trigger it from queues and events.
- A single invocation has a **maximum run time** (15 minutes) and limits on request and response size; check the current quotas page.
- **Response streaming** is supported, so a function can send tokens as they arrive.
- Good for short model calls, webhooks, and background jobs such as summarising a document after upload.

A FastAPI app can run on Lambda with an adapter, but Lambda is at its best with small, focused handlers.

## Google Cloud Run

**Cloud Run** runs **any container** that listens on a port, so the image you already built runs unchanged.

- **Scales to zero** and back up automatically.
- Serves normal HTTP and **streaming responses**, including server-sent events.
- **Request timeouts up to an hour**, much longer than a typical function.
- **GPUs are available** on Cloud Run, which makes it an option for serving a self-hosted open model too.
- Deploy from an image, or **from source**: Cloud Build builds the image for you.

## Comparing the options

| | AWS Lambda | Google Cloud Run | ECS Express Mode |
|---|---|---|---|
| Unit | Function | Container | Container |
| Longest request | 15 minutes | Up to an hour | Set by the load balancer and your app |
| Streaming | Yes (response streaming) | Yes | Yes |
| Scale to zero | Yes | Yes | No: at least one task runs |
| Cold starts | Yes | Yes (unless minimum instances) | Rare: tasks stay running |

## Cold starts

When a platform has scaled to zero, the first request must start a new instance: pull the image, start Python, import your libraries, open connections. That **cold start** adds latency to the first request, from well under a second to several seconds for a large image.

- Keep images small and imports light; load big objects once at start-up, not per request.
- Set a **minimum of one warm instance** (Cloud Run `--min-instances 1`, or Lambda provisioned concurrency) for user-facing endpoints. This costs money even when idle, so use it where latency matters.

## Secrets and identities

Use **AWS Secrets Manager** or Google **Secret Manager** for keys, exposed to the function or container as environment variables or files. Better still, give the service an **IAM identity** (a Lambda execution role, a Cloud Run service account) and grant it access to cloud resources and cloud AI platforms directly, so there is no long-lived key to leak.

## Long agent tasks don't belong in one request

An agent that researches, calls ten tools and writes a report may run for minutes. Holding one HTTP request open that long is fragile: phones lose connections, proxies time out, retries start the work twice.

Instead, **accept the job, return a job id at once, and process it in the background**: put a message on a queue (Amazon SQS, Pub/Sub), let a worker run the task, store the result, and let the client poll or get notified. A Lambda function triggered by the queue, or a Cloud Run job, makes a good worker.

## Worked example: deploy from source to Cloud Run

```bash
gcloud run deploy copilot-api \
  --source . \
  --region asia-south1 \
  --port 8000 \
  --max-instances 2 \
  --set-secrets LLM_API_KEY=llm-api-key:latest,APP_API_KEY=app-api-key:latest \
  --allow-unauthenticated
```

`--source .` builds your Dockerfile with Cloud Build and deploys it. `--max-instances 2` is the cost ceiling. The secrets come from Secret Manager (the service account needs the Secret Manager Secret Accessor role on them). `--allow-unauthenticated` makes the URL public; your own `X-API-Key` check still protects the API. The command prints the service URL when it finishes.

## Try it

1. In your own Google Cloud project, set a budget alert first (Billing > Budgets & alerts).
2. Run the command above on a small container project, without the secrets flag if you have none yet.
3. Call the URL twice after a few idle minutes and compare the first and second response times.
4. Clean up: `gcloud run services delete copilot-api --region asia-south1`, then delete the image in Artifact Registry.

## Common mistakes

- Running a long agent task inside one HTTP request.
- Large images full of unused libraries, which make every cold start slower.
- Keys pasted as plain environment variables instead of secret references or identities.
- No maximum instance count.

## Key terms

- **Function**: a small piece of code the platform runs per event or request.
- **Cold start**: the delay while a new instance starts.
- **Minimum instances / provisioned concurrency**: instances kept warm to avoid cold starts.
- **Queue and worker**: a pattern for long jobs that run outside the request.
