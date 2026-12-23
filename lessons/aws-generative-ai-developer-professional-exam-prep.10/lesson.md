# Validating data before it reaches a model: AWS Glue Data Quality, Lambda checks and CloudWatch

A knowledge base assistant starts quoting a refund policy that was replaced last year. Another team's fine-tuning job fails after two hours because line 41,207 of the training file is not valid JSON. A third finds customer phone numbers inside documents that were meant to be public. None of these are model problems. They are **data problems**, and the cheapest place to catch them is before the data reaches a prompt, a knowledge base or a training job.

## What can go wrong

| Problem | Effect on the model |
|---|---|
| Empty or near-empty documents | Useless chunks that crowd out good results |
| Duplicate documents | The same text retrieved several times; skewed training |
| Broken encodings (mojibake) | Garbled text the model can't read |
| Stale versions | Confident answers from outdated facts |
| Wrong language | Poor retrieval and mixed-language answers |
| PII where it should not be | Privacy and compliance risk |
| Malformed JSONL | Failed fine-tuning or batch jobs |

A validation step checks each of these and decides: **accept**, **fix** or **quarantine**.

## AWS Glue Data Quality: rules on tables

When your data is tabular and catalogued (for example metadata about documents, product data or training examples stored as tables), **AWS Glue Data Quality** checks it with rules written in DQDL (Data Quality Definition Language):

```
Rules = [
    RowCount > 0,
    IsComplete "doc_id",
    IsUnique "doc_id",
    Completeness "body" > 0.98,
    ColumnValues "language" in ["en", "hi"],
    DataFreshness "updated_at" <= 24 hours
]
```

- **Completeness** checks that required values are present.
- **Uniqueness** catches duplicates.
- **Freshness** catches stale data.

You can run rules against tables in the **AWS Glue Data Catalog** or inside AWS Glue ETL jobs. Each run gives a **data quality score** and a pass or fail result per rule. Results can be sent to Amazon EventBridge and CloudWatch, so a failed run alerts someone or stops the pipeline. Glue Data Quality can also recommend starter rules by profiling your data.

For exploring and preparing data visually before you write rules, **Amazon SageMaker Data Wrangler** (now part of Amazon SageMaker Canvas) shows distributions, missing values and outliers, and applies transformations without code.

## Custom AWS Lambda checks: files on arrival

Documents and JSONL files are not tables, so the usual pattern is an **S3-triggered AWS Lambda function**:

1. Files land in an `incoming/` prefix in **Amazon S3**.
2. An S3 event notification invokes the Lambda function for each new object.
3. The function runs checks:
   - **size**: not empty, not over your limit;
   - **encoding**: decodes as UTF-8;
   - **format**: every JSONL line parses and has the required keys (for example `prompt` and `completion`);
   - **language**: Amazon Comprehend `DetectDominantLanguage`;
   - **PII**: Amazon Comprehend `ContainsPiiEntities`, or a guardrail's sensitive information filter.
4. Files that pass move to `accepted/`; files that fail move to a **quarantine** prefix with a reason, for a person or a repair job to handle.
5. Only `accepted/` is used as the data source for the knowledge base, batch job or training job.

Scope the S3 trigger to `incoming/` only. If the function also fires on the prefixes it writes to, it can invoke itself in a loop.

## Metrics and alarms in Amazon CloudWatch

Validation is only useful if someone notices failures. Publish a custom metric for each run, such as files accepted, files quarantined or the Glue data quality score, with `PutMetricData`. Then create an **Amazon CloudWatch alarm**, for example "more than 5 files quarantined in an hour" or "score below 0.9", that notifies a team through Amazon SNS. A sudden jump in quarantined files usually means an upstream system changed its export format.

## Worked example

A support team syncs help-centre articles into a knowledge base every night. The Lambda check looks like this (shortened):

```python
import json
import urllib.parse
import boto3

s3 = boto3.client("s3")
cloudwatch = boto3.client("cloudwatch")


def handler(event, context):
    record = event["Records"][0]["s3"]
    bucket = record["bucket"]["name"]
    key = urllib.parse.unquote_plus(record["object"]["key"])
    body = s3.get_object(Bucket=bucket, Key=key)["Body"].read()

    problems = []
    if len(body) < 200:
        problems.append("too short")
    try:
        body.decode("utf-8")
    except UnicodeDecodeError:
        problems.append("not UTF-8")

    target = "quarantine/" if problems else "accepted/"
    name = key.split("/")[-1]
    s3.copy_object(Bucket=bucket, Key=target + name, CopySource={"Bucket": bucket, "Key": key})
    s3.delete_object(Bucket=bucket, Key=key)

    cloudwatch.put_metric_data(
        Namespace="GenAI/DataQuality",
        MetricData=[{"MetricName": "QuarantinedFiles", "Value": 1 if problems else 0, "Unit": "Count"}],
    )
    return {"file": name, "problems": problems}
```

The knowledge base reads only `accepted/`. An alarm on `QuarantinedFiles` emails the team when the sum in one hour goes above 5. Meanwhile, a Glue Data Quality ruleset on the article metadata table checks that every article has a unique ID and was updated within its review period.

## Try it

1. Open **AWS Glue** in the console and choose **Data Catalog > Tables**. If you have any table, open it and choose the **Data quality** tab (labels may differ).
2. Choose **Recommend rules** or **Create data quality rules** and read the suggested DQDL. Don't run it if you have no table.
3. Open **Amazon CloudWatch > Alarms > Create alarm** and look at how you would select a custom metric namespace such as `GenAI/DataQuality`. Cancel before creating.
4. Clean up: nothing was created, so there is nothing to delete.

## Exam tips

- "Validate completeness, uniqueness or freshness of catalogued data before it feeds a model" points to **AWS Glue Data Quality** rules.
- "Check each uploaded file's format before ingestion" points to an **S3-triggered Lambda function** with a quarantine prefix.
- Language and PII checks before a prompt or index point to **Amazon Comprehend**.
- "Alert when validation failures spike" points to a custom metric and an **Amazon CloudWatch alarm**.
- Stale answers from a knowledge base are often a **data freshness** problem, not a model problem.

## Key terms

- **DQDL**: Data Quality Definition Language, the rule syntax of AWS Glue Data Quality.
- **Data quality score**: the share of rules that passed in a run.
- **Quarantine prefix**: an S3 location for files that failed validation.
- **Freshness**: how recently data was updated.
- **Custom metric**: a value your code publishes to CloudWatch.
