# Amazon Bedrock inference options: on-demand, cross-Region, batch, provisioned throughput and service tiers

A support chatbot answers customers all day. Every night, the same team summarises fifty thousand support tickets for a report that nobody reads before nine in the morning. A third team runs a fine-tuned model behind a busy internal tool. All three call Amazon Bedrock, but they should not run inference the same way. Choosing an inference option is a trade-off between price, latency and how predictable your traffic is.

## On-demand: the default

With **on-demand** inference you call `Converse` or `InvokeModel` and pay per input and output token. There is nothing to reserve and nothing to switch off. Capacity is shared, so your account has **quotas**: requests per minute and tokens per minute for each model in each Region, and some token quotas apply across the whole account. When you go over a quota, calls are throttled with a `ThrottlingException`, and your code should retry with exponential backoff.

On-demand suits interactive work and traffic that is spiky or unknown. Check your limits in Service Quotas; many can be raised on request.

## Inference profiles

An **inference profile** is a resource you pass as the `modelId` instead of a plain model ID. There are two kinds.

**System cross-Region inference profiles** are defined by AWS. They spread requests across several Regions for more throughput and fewer throttles at peaks:

- **Geographic profiles** (IDs that start with a prefix such as `us.`, `eu.` or `apac.`) keep processing inside one geography, which matters for data residency rules.
- **Global profiles** (prefix `global.`) can route to any supported commercial Region. They give the most capacity and are usually a little cheaper than the geographic ones; check the current pricing page.

Your IAM policy must allow the inference profile **and** the model in every destination Region the profile can use. A policy that names only one Region is a common cause of `AccessDeniedException`.

**Application inference profiles** are profiles you create yourself, copied from a model or a system profile. You add tags such as `team` or `app`, call the model through the profile ARN, and the tags appear in your cost allocation reports. This is how you track Bedrock spend per team or per application.

## Batch inference

**Batch inference** is for work that can wait. You write your requests to a JSONL file in **Amazon S3**, one record per line, start a batch job, and Bedrock writes the results back to S3. Jobs run asynchronously, so plan for hours rather than seconds. Supported models cost about half the on-demand price, and the Converse request format is accepted. Batch suits nightly summaries, classifying an archive or bulk embeddings.

## Service tiers

For on-demand calls you can choose a **service tier** on each request:

| Tier | Price | Behaviour | Typical use |
|---|---|---|---|
| Priority | Higher than Standard | Requests are served first when capacity is tight | Customer-facing, latency-sensitive calls |
| Standard | Normal on-demand price | The default when you set nothing | Everyday workloads |
| Flex | Discounted | Tolerates more latency and may wait longer | Agent background steps, evaluations, non-urgent jobs |

Because the tier is set per request, one application can send its chat replies at Priority and its background summarisation at Flex. Check the current documentation for which models support each tier and for the exact request field. AWS also offers reserved capacity for steady, predictable loads; check the current terms.

## Provisioned Throughput

**Provisioned Throughput** buys dedicated capacity in **model units**, each giving a set throughput for one model. You pay by the hour for as long as it exists, with a commitment term or with no commitment; check the current pricing page. Use it when:

- traffic is steady and high enough that dedicated capacity costs less than on-demand, or you need guaranteed throughput;
- a **customized model** requires it. Many custom models can now use on-demand custom model deployment instead, so check which applies to your model.

It keeps billing while idle, so it is a poor fit for spiky or experimental traffic.

## Worked example: a decision guide

| Workload | Best fit | Why |
|---|---|---|
| Interactive chat for customers | On-demand, Priority tier if latency matters, through a cross-Region profile | Low latency, no reservation, more capacity at peaks |
| Nightly summaries of 50,000 tickets | Batch inference | Can wait, about half the price |
| Spiky internal assistant | On-demand Standard, or Flex for background steps | Pay only for what you use |
| Fine-tuned model behind a busy tool | On-demand custom model deployment if supported, else Provisioned Throughput | Custom models may need dedicated capacity |

The batch job for the nightly summaries starts with one call. Each JSONL line holds a `recordId` and a `modelInput` in the model's request format.

```python
import boto3

bedrock = boto3.client("bedrock", region_name="us-east-1")

job = bedrock.create_model_invocation_job(
    jobName="nightly-ticket-summaries",
    modelId="<inference-profile-id>",
    roleArn="arn:aws:iam::111122223333:role/BedrockBatchRole",
    inputDataConfig={"s3InputDataConfig": {"s3Uri": "s3://amzn-s3-demo-bucket/batch/input/"}},
    outputDataConfig={"s3OutputDataConfig": {"s3Uri": "s3://amzn-s3-demo-bucket/batch/output/"}},
)
print(job["jobArn"])
```

The service role needs read access to the input prefix and write access to the output prefix. Check progress with `get_model_invocation_job`.

## Try it

1. Open **Amazon Bedrock** in the console in US East (N. Virginia) and find **Cross-Region inference** (the label may differ). Note the geographic and global profile IDs for a low-cost model such as Amazon Nova 2 Lite.
2. Open **Service Quotas**, choose **Amazon Bedrock** and search for the model's requests-per-minute and tokens-per-minute quotas.
3. Open the batch inference page and read the input format and supported models. Don't start a job.
4. Clean up: nothing was created, so there is nothing to delete.

Console labels change; check the current Amazon Bedrock documentation if yours differ.

## Exam tips

- "Results can wait", "overnight" or "large archive" at the lowest cost points to **batch inference**, not to on-demand.
- `ThrottlingException` at peak hours points to retries with backoff, a **cross-Region inference profile** or a quota increase before Provisioned Throughput.
- "Track model cost per team or application" points to **application inference profiles** with tags.
- "Data must stay in the EU" rules out a **global** profile; use a geographic `eu.` profile.
- Mixed urgency in one app points to per-request **service tiers**: Priority for users, Flex for background work.

## Key terms

- **On-demand inference**: pay per token on shared capacity, limited by quotas.
- **Cross-Region inference profile**: an AWS-defined profile that routes requests across Regions in one geography or globally.
- **Application inference profile**: a profile you create and tag to track cost.
- **Batch inference**: asynchronous jobs from JSONL in Amazon S3 at a lower price.
- **Service tier**: Priority, Standard or Flex, chosen per request.
- **Provisioned Throughput**: dedicated capacity bought in model units.
