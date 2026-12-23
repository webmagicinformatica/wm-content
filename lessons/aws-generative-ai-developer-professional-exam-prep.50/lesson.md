# Human and user feedback: rating systems, annotation workflows and feedback loops

An insurance assistant answers thousands of questions a day. Automated judges score a sample, and the scores look fine. Then a claims expert reads twenty answers and finds three that give the wrong waiting period for a policy type the judge knew nothing about. People notice things metrics miss: wrong domain details, an unhelpful tone, a correct answer to the wrong question. The goal is to collect that human judgement systematically and feed it back into the system.

## Two sources of human judgement

- **User feedback**: the people using the application tell you, quickly and at scale, whether an answer helped. It is noisy but cheap and continuous.
- **Expert annotation**: trained reviewers grade answers against a **rubric**. It is slower and costs more, but it is consistent and trustworthy.

You need both: users show you where to look, experts tell you what is actually wrong.

## Feedback interfaces

Keep the interface light, or people will not use it:

- **Thumbs up and down** on every answer, the most common and highest-response option.
- **Star or 1-to-5 ratings** for a finer scale, used sparingly.
- **Free-text comments**, offered after a thumbs down ("What was wrong?") with a few quick reasons: incorrect, incomplete, not relevant, unsafe.
- **Implicit signals**: the user copies the answer, rephrases the question, abandons the session or asks for a human.

The most important design rule: store every piece of feedback with the **trace ID** (or request ID) of the answer, plus the **prompt version** and **model ID**. Without that link, a thumbs down is just a number; with it, you can open the exact prompt, retrieved sources and answer.

## Collecting and storing feedback on AWS

A simple, serverless design:

1. The web app sends feedback to an **Amazon API Gateway** endpoint.
2. An **AWS Lambda** function validates it and writes it to **Amazon DynamoDB**, keyed by trace ID, for fast lookups and dashboards.
3. Periodic exports or a stream copy feedback to **Amazon S3** for analysis with Amazon Athena and for building datasets.
4. The function also publishes custom CloudWatch metrics, such as the thumbs-down rate per feature.

```python
import json, os, time
import boto3

table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])

def handler(event, context):
    body = json.loads(event["body"])
    table.put_item(Item={
        "trace_id": body["trace_id"],
        "created_at": int(time.time()),
        "rating": int(body["rating"]),          # 1 = thumbs up, 0 = thumbs down
        "reason": body.get("reason", "none"),
        "comment": body.get("comment", "")[:1000],
        "prompt_version": body.get("prompt_version", "unknown"),
    })
    return {"statusCode": 204, "body": ""}
```

Comments can contain personal data, so apply the same controls as for your logs: encryption, access limits and retention.

## Annotation workflows with experts

For expert review, define a **rubric** first: the criteria (correctness, completeness, tone, safety), what each score means, and examples of good and bad answers. Then route work to reviewers:

- **Amazon Bedrock human evaluation jobs** let your own work team rate model outputs against metrics you define, in a managed review interface. This is the natural choice for structured comparisons of models or prompts.
- **Amazon Augmented AI (A2I)** and **Amazon SageMaker Ground Truth** provide human review loops and labelling workforces. Both have been in **maintenance since July 2026**: existing customers can keep using them, but they are closed to new customers. Recognise them in exam scenarios, and for new builds use Bedrock human evaluation jobs or a simple review queue of your own, for example items in DynamoDB or Amazon SQS shown in an internal review page.

Prioritise what reviewers see: all thumbs-down answers in high-risk categories, a random sample of everything else, and cases where the LLM judge and users disagree.

## Closing the loop

Feedback is only useful when it changes the system:

- **New golden examples**: each confirmed failure becomes a test case with the corrected answer, so it can never silently return.
- **Prompt fixes**: patterns in the reasons ("too long", "missed the exclusions") lead to prompt changes, tested on the golden set before release.
- **Knowledge fixes**: wrong facts often trace to a stale or missing document.
- **Fine-tuning data**: expert-corrected answers can become labelled prompt and completion pairs, when prompt and retrieval changes are not enough.
- **Judge calibration**: expert scores show where the LLM judge is too lenient or too strict.

## Watch for bias and low response rates

Feedback is not a random sample. Unhappy users are more likely to click thumbs down; satisfied users often click nothing. Usually only a small share of answers get any feedback. Report response rates next to feedback scores, compare categories rather than raw counts, combine explicit feedback with implicit signals, and use expert review of random samples as the unbiased check.

## Worked example

The insurance team sees the thumbs-down rate for "waiting period" questions rise. They open three traces by ID: all retrieved an old policy summary. An expert confirms the correct periods, the stale document is removed, the three questions join the golden dataset with expert answers, and the next release must pass them. A month later the thumbs-down rate for that category is back to its baseline.

## Exam tips

- Feedback must be stored with the **trace or request ID** to be actionable.
- A serverless feedback path is **API Gateway, Lambda and DynamoDB**, with S3 for analysis.
- Structured expert ratings of model outputs: **Amazon Bedrock human evaluation jobs**. A2I and Ground Truth are in maintenance for new customers.
- Confirmed failures become **golden dataset** cases; persistent gaps can become **fine-tuning data**.

## Key terms

- **Rubric**: written criteria and score definitions for reviewers.
- **Implicit feedback**: behaviour that signals satisfaction, such as rephrasing or copying an answer.
- **Feedback loop**: the process that turns feedback into tests, fixes and training data.
- **Response bias**: feedback that over-represents some users or outcomes.
