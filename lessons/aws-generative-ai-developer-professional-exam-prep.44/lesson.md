# Throughput and capacity: batching, concurrency, provisioned throughput and auto scaling

A retailer launches a shopping assistant before a festival sale. Traffic at 10 a.m. is five times the daily average, and within minutes the logs fill with `ThrottlingException`. The model was fine; the plan was missing. Generative AI capacity is measured in **tokens per minute**, not just requests, and a plan has to cover peaks, background jobs and the limits you can't see in a demo.

## Capacity planning in tokens

Amazon Bedrock on-demand quotas are set per model and Region, mainly as **requests per minute** and **tokens per minute**, and there are also account-wide **tokens per day** quotas. Check your values in **Service Quotas** and request increases there.

Work out your peak need:

**tokens per minute = requests per minute x (input tokens + output tokens per request)**

Illustrative example: at peak, 600 requests per minute x (2,000 input + 400 output) = **1,440,000 tokens per minute**. Compare that with your quota. If it is higher, you can:

- request a quota increase in advance;
- use a **cross-Region inference profile** to spread load across Regions;
- cut tokens per request (shorter context, caching);
- **queue** non-urgent work so it doesn't compete with live traffic;
- buy dedicated capacity with **Provisioned Throughput**.

Some models count output tokens more heavily against the quota than input tokens; check the current quota documentation for your model.

## Batching strategies

- **Amazon Bedrock batch inference**: put requests in JSONL files in Amazon S3, start a batch job, and collect results in S3. It costs about half of on-demand for supported models, and runs outside your interactive quota pressure. Use it for nightly summaries, classification of backlogs and evaluation runs.
- **Grouping small requests**: classify 20 short reviews in one prompt that returns a JSON array, instead of 20 calls. Fewer calls, and the instructions are sent once. Keep groups small enough that one bad item doesn't spoil the whole response.
- **Embeddings in batches**: some embedding models accept several texts per call; otherwise use batch inference or controlled concurrency for large re-indexing jobs.

## Managing concurrent invocations

Too many parallel calls cause throttling, retries and even more load. Control concurrency on purpose:

- **Amazon SQS** in front of workers absorbs bursts; the queue holds work until capacity is free.
- **AWS Lambda reserved concurrency** caps how many copies of a function run at once, and the **maximum concurrency** setting on an SQS event source limits how many the queue can start. Set it so the total stays under your tokens-per-minute quota.
- In code, limit parallel calls with a semaphore or a worker pool, and use the SDK's retry modes with backoff.

## Provisioned Throughput sizing

**Provisioned Throughput** buys dedicated **model units** for a model, with a no-commitment option or a term commitment. Each model unit delivers a model-specific throughput; check the current documentation for your model.

- Size for your **peak tokens per minute**, with headroom.
- It is required for some custom models; many teams use it for steady, high, predictable traffic.
- **Monitor utilisation**: invocations, token counts and throttles for the provisioned model in CloudWatch. Low utilisation means you are paying for idle capacity; frequent throttles mean you need more units or overflow to on-demand.

## Auto scaling on SageMaker AI

For models on **Amazon SageMaker AI** endpoints, capacity is instances, and **Application Auto Scaling** adds or removes them:

```bash
aws application-autoscaling register-scalable-target \
  --service-namespace sagemaker \
  --resource-id endpoint/my-llm-endpoint/variant/AllTraffic \
  --scalable-dimension sagemaker:variant:DesiredInstanceCount \
  --min-capacity 1 --max-capacity 4

aws application-autoscaling put-scaling-policy \
  --policy-name llm-invocations-target \
  --service-namespace sagemaker \
  --resource-id endpoint/my-llm-endpoint/variant/AllTraffic \
  --scalable-dimension sagemaker:variant:DesiredInstanceCount \
  --policy-type TargetTrackingScaling \
  --target-tracking-scaling-policy-configuration \
  '{"TargetValue": 20.0, "PredefinedMetricSpecification": {"PredefinedMetricType": "SageMakerVariantInvocationsPerInstance"}}'
```

For LLMs, requests vary a lot in length, so **concurrent requests** per instance or per model copy is often a better scaling signal than invocations; SageMaker AI offers concurrency-based metrics for this (check the current documentation). With **inference components**, each model scales its own copies on a shared endpoint. Remember that new GPU instances take minutes to start and load weights, so scale out early and keep a minimum for peak hours.

## Utilisation monitoring

Watch prompt and completion patterns, not just request counts: average and p95 input and output tokens per request, by feature. A feature whose average prompt doubles after a release changes your capacity plan as much as a traffic spike. Alarm on **InvocationThrottles** and on token counts approaching your quota.

## Exam tips

- "Plan for peak load" means **requests per minute x tokens per request**, compared with tokens-per-minute quotas.
- "Thousands of documents overnight, lower cost" points to **batch inference**.
- "Protect the model quota from a burst of Lambda invocations" points to **SQS** plus **reserved or maximum concurrency**.
- "Steady, high, predictable traffic or a custom model that needs it" points to **Provisioned Throughput**, sized for peak and monitored for utilisation.
- SageMaker AI endpoints scale with **Application Auto Scaling** target tracking.

## Key terms

- **Tokens per minute (TPM)**: a throughput quota counting input and output tokens.
- **Model unit**: the unit of Provisioned Throughput capacity.
- **Reserved concurrency**: a cap on concurrent executions of one Lambda function.
- **Target tracking**: an auto scaling policy that keeps a metric near a target value.
