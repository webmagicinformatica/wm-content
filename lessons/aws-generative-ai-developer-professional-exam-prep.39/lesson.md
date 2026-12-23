# AI governance and compliance: model cards, data lineage and audit logs

Six months after launch, a regulator asks your bank a simple question about one answer your assistant gave a customer: "Why did it say that?" To answer, you need to know which model and prompt version were live, which documents were retrieved, which guardrail checked the output, who approved that configuration, and whether the source documents were allowed to be used. If any link is missing, the honest answer is "we don't know". Governance is the work of making sure you always can answer.

## Document the model: model cards

A **model card** records what a model is for and what it is not for:

- intended use and out-of-scope uses;
- training data or, for a foundation model, the provider and version;
- evaluation results and known limits, such as weak languages or hallucination rates;
- risks, mitigations (guardrails, human review) and owners.

**Amazon SageMaker AI model cards** store this as a versioned record, with an approval status and an export to PDF for reviewers. You can also describe models that are not trained in SageMaker AI, such as a Bedrock model your application calls; check the current documentation for the fields. For Amazon foundation models, AWS also publishes **AI Service Cards** describing intended uses and limits.

## Data lineage and source attribution

**Lineage** answers "where did this data come from, and what touched it?"

- Register sources in the **AWS Glue Data Catalog**: the S3 locations and tables that feed knowledge bases and training sets, with owner, classification and licence as table properties or tags.
- Keep **metadata on every document** (source system, owner, version, date) and carry it into the knowledge base metadata, so each chunk knows where it came from.
- When a source turns out to be outdated or not licensed for the use, lineage lets you find every knowledge base and answer that used it.
- Return **citations** with answers: Amazon Bedrock Knowledge Bases return the source location of each retrieved chunk, so generated content can be attributed to its source.

## Audit trails and decision logs

Three layers of logs work together:

| Log | Answers | Notes |
|---|---|---|
| **AWS CloudTrail** | Who changed or called what, when, from where | Guardrail edits, prompt versions, model calls |
| **Model invocation logs** | What exactly was sent and returned | Off by default; to Amazon S3 or CloudWatch Logs |
| **Application decision log** | How this answer was produced | Your own record, written per request |

A decision log record ties everything to one request ID:

```json
{
  "request_id": "7f3c2a10-example",
  "user_id": "u-1042",
  "model_id": "<inference-profile-id>",
  "prompt_arn": "arn:aws:bedrock:us-east-1:111122223333:prompt/<prompt-id>:3",
  "guardrail": {"id": "<guardrail-id>", "version": "2", "action": "NONE"},
  "sources": ["s3://example-policies/leave-policy-v4.pdf"],
  "timestamp": "2026-11-02T10:15:00Z"
}
```

Write it to CloudWatch Logs or Amazon S3 from your application. Keep the full prompt text out of it: that stays in the invocation logs under tighter access, and the request ID links the two. Store audit evidence with **S3 Object Lock** if records must not be changed or deleted during the retention period, and encrypt logs with a KMS key.

## Organisational governance

Tools don't replace decisions. A working governance model has:

- **policies** aligned with the regulations you are subject to and with responsible AI principles;
- **owners** for each AI application and each model;
- a **review board** that approves new use cases, model changes and high-risk features;
- **risk tiers**: a low-risk internal summariser needs less review than a customer-facing advice bot.

## Continuous monitoring and remediation

Compliance is checked continuously, not once a year:

- **Amazon EventBridge** rules on CloudTrail events, for example a guardrail being deleted or invocation logging being turned off, trigger an alert or an AWS Lambda remediation.
- **CloudWatch** alarms watch guardrail intervention rates, unusual usage and quality scores to spot misuse and **drift**.
- **AWS Config** records the configuration history of supported resources and checks it against rules, so evidence is collected continuously. You may also see **AWS Audit Manager**, which collects evidence against compliance frameworks: it is closed to new customers, and existing customers can keep using it.

## Regulatory readiness

Before an auditor asks, make sure you can:

1. Show **retention** rules for prompts, responses and evidence.
2. **Collect evidence** automatically, not by screenshots.
3. **Explain one answer** end to end: request, prompt version, model, sources, guardrail result and the approvals behind that configuration.

## Exam tips

- "Document intended use, limits and evaluation results of a model" points to **SageMaker AI model cards**.
- "Track where training or knowledge base data came from" points to **data lineage with the AWS Glue Data Catalog** and source metadata.
- "Who changed the guardrail?" is **CloudTrail**; "what did the model say?" is **invocation logging**.
- "Alert when someone disables logging" points to an **EventBridge rule on CloudTrail events**.

## Key terms

- **Model card**: a document of a model's purpose, limits, evaluations and risks.
- **Data lineage**: the record of where data came from and how it changed.
- **Decision log**: an application record linking one answer to everything that produced it.
- **Source attribution**: linking generated content to the documents it used.
