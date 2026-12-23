# ML inference on Amazon SageMaker AI: real-time, serverless, asynchronous and batch

A fraud model must answer in milliseconds while a customer waits at checkout. A document model takes several minutes to read a 500-page contract. A churn model scores every customer once a night. An internal tool gets a handful of requests a day. All four run on Amazon SageMaker AI, but each one needs a different way to serve predictions. Picking the wrong one either wastes money on idle instances or makes users wait.

## The four inference options

| Option | Traffic and latency | Payload and duration | Cost model |
|---|---|---|---|
| Real-time endpoint | Steady traffic, low latency | Small payloads, short requests | Instances run all the time |
| Serverless inference | Spiky or low traffic, can tolerate cold starts | Small payloads, short requests | Pay per use, scales to zero |
| Asynchronous inference | Requests queued, results later | Payloads up to 1 GB, processing up to about an hour | Can scale to zero when the queue is empty |
| Batch transform | Offline, a whole dataset | Large datasets in Amazon S3 | Instances only while the job runs |

Check the current documentation for exact payload and timeout limits, which differ by option.

## Real-time endpoints

A **real-time endpoint** keeps one or more instances running behind an HTTPS endpoint. It suits steady, latency-sensitive traffic.

- **Auto scaling**: a target tracking policy on the `SageMakerVariantInvocationsPerInstance` metric adds or removes instances as traffic changes.
- **Multi-model endpoints** host many models that share one container type on the same instances. Models load from S3 when first called, which suits many small, rarely used models, for example one per customer.
- **Multi-container endpoints** host several different containers on one endpoint, called directly or in a serial pipeline.
- **Inference components** let you place several models on one endpoint, give each its own CPU, GPU and memory allocation, and scale each one on its own.

## Serverless inference

**Serverless inference** runs your model without instances to manage. You choose a memory size and a maximum concurrency. It scales to zero when idle and you pay for the compute time used. The trade-off is the **cold start**: the first request after an idle period takes longer. Serverless inference does not support GPUs, so it suits small models with spiky or low traffic.

## Asynchronous inference

**Asynchronous inference** puts requests in an internal queue. The client uploads the input to S3, calls the endpoint with its location, and gets an output location back straight away. When processing finishes, SageMaker AI writes the result to S3 and can send an **Amazon SNS** notification for success or failure. It handles **large payloads (up to 1 GB)** and **long processing**, and you can set the minimum instance count to zero so it costs nothing while the queue is empty.

## Batch transform

**Batch transform** scores a whole dataset stored in S3. SageMaker AI starts instances, processes the files, writes the results to S3 and shuts the instances down. No endpoint is left running. Use it for nightly scoring, backfills and any job where nobody waits for an individual answer.

## Deploying safely

Updating a model on a live endpoint is risky. **Deployment guardrails** use **blue/green** deployment: SageMaker AI creates a new fleet (green) beside the old one (blue) and shifts traffic in one of three ways:

- **All at once**, after a baking period.
- **Canary**: a small portion of traffic first, then the rest.
- **Linear**: traffic in equal steps.

You attach **Amazon CloudWatch alarms**, such as on latency or errors. If an alarm fires during the shift or the baking period, SageMaker AI **rolls back automatically** to the old fleet.

A **shadow test** goes further: a shadow variant receives a copy of live requests, but only the production variant's responses go back to users. You compare latency and errors before you promote the new model.

## Monitoring

- **Amazon SageMaker Model Monitor** compares live data with a baseline and detects **data quality** drift, **model quality** drift (when you supply ground-truth labels), and bias and feature attribution drift. Drift happens because the world changes: a model trained on older data can slowly become less accurate without any change to your code.
- **Amazon CloudWatch** metrics such as `ModelLatency` and `Invocation5XXErrors` drive alarms and scaling.

## Worked example

Map the four models from the opening:

1. **Fraud model**: real-time endpoint with auto scaling on invocations per instance, deployed with a canary shift and alarms on `ModelLatency`.
2. **Contract model**: asynchronous inference with inputs in S3, an SNS topic for results, and a minimum of zero instances at night.
3. **Churn model**: a nightly batch transform job; no endpoint.
4. **Internal tool**: serverless inference with a small memory size; a cold start now and then is acceptable.

## Try it

This is a read-only exploration, so nothing is created and nothing costs money.

1. Open the Amazon SageMaker AI console and go to **Inference > Endpoint configurations > Create endpoint configuration**.
2. Look at the **Type of endpoint** choices (provisioned or serverless) and the **Async invocation config** section, and note which fields each option asks for.
3. In AWS CloudShell, run `aws sagemaker list-endpoints` to see any endpoints in the Region, and check that none are running unexpectedly.
4. Cancel the form. Nothing to clean up.

## Exam tips

- Payloads up to 1 GB or processing that takes minutes point to **asynchronous inference**.
- Intermittent traffic and no wish to pay for idle instances point to **serverless inference**, if cold starts are acceptable.
- Scoring a whole dataset on a schedule points to **batch transform**.
- Safe model updates with automatic rollback point to **blue/green with canary or linear shifting and CloudWatch alarms**.

## Key terms

- **Cold start:** extra latency when serverless capacity starts after being idle.
- **Multi-model endpoint:** many models sharing one container type on one endpoint.
- **Inference component:** a model deployment on an endpoint with its own resources and scaling.
- **Baking period:** the time SageMaker AI watches alarms before finishing a traffic shift.
- **Shadow test:** sending a copy of live traffic to a new variant without returning its responses.
