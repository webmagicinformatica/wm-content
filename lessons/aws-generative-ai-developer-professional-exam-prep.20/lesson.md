# Governing prompts: approval workflows, template repositories, audit and regression tests

On Monday a developer improves the wording of a claims-triage prompt. On Tuesday the share of claims sent to manual review doubles. Compliance asks three questions: who changed the prompt, what exactly was live on Monday, and why nobody noticed before customers did. If prompts live in code strings and chat threads, you cannot answer any of them. Governed prompts can answer all three, because they are handled like code: reviewed, versioned, audited and tested before release.

## Versions as immutable releases

Amazon Bedrock Prompt Management gives each prompt an editable **draft** and numbered **versions**. A version is an immutable snapshot of the template, model and inference settings. That makes a version a **release**:

- Production calls a **specific version ARN**, never the draft.
- You **promote** a version by changing the setting that holds the ARN, for example a value in AWS AppConfig or AWS Systems Manager Parameter Store, after the version has passed review and tests.
- **Rollback** is the same move in reverse: point the setting back at the previous version. Nothing has to be rebuilt.

## Template repositories and approval workflows

Many teams keep the source of each prompt in a **template repository** as well:

- **Git** (for example a GitHub repository): every change is a pull request with a diff, a reviewer and a comment trail.
- **Amazon S3** with versioning turned on: every upload keeps the earlier object versions, which suits teams that manage templates as files.

The repository is where change review happens. An **approval step** then decides whether the change may become a Prompt Management version that production uses:

- **AWS Step Functions** can pause a workflow for a human decision with a task token (the `.waitForTaskToken` pattern): the workflow sends a request to an approver, waits, and continues only when the approver's answer comes back.
- A **CI/CD pipeline** (for example AWS CodePipeline with a manual approval action) does the same inside a deployment pipeline.

Use IAM to make the rule real: only the pipeline's role may call `CreatePromptVersion` on production prompts, so nobody can skip the review.

## Audit: who changed it, and what was said

Two different records answer two different questions, and the exam likes to mix them up.

| Question | Where the answer is |
|---|---|
| Who created, updated, versioned or deleted a prompt, when and from where | **AWS CloudTrail**: API calls such as `CreatePrompt`, `UpdatePrompt` and `CreatePromptVersion`, with the IAM identity |
| Which identity called the model or prompt | **AWS CloudTrail** runtime events (check the current documentation for which Bedrock calls are management events and which are data events you turn on) |
| What text went in and came out | **Model invocation logging** to Amazon CloudWatch Logs or Amazon S3 (off by default) |
| Which prompt version each request used | Your own **application logs** in CloudWatch Logs, with the version ARN on every line |

CloudTrail never holds the prompt text or the answer. If an auditor needs the words, you need invocation logging turned on before the incident.

## Prompt regression tests

A **golden set** is a fixed list of inputs with the expected result for each: the right category, required fields, phrases that must or must not appear. Store it with the template, for example in Amazon S3 or the Git repository.

An AWS Lambda function or a pipeline step runs every case against the **candidate version** and checks the output:

- exact match for labels and categories;
- schema validation for JSON answers;
- contains or does-not-contain rules for required wording and banned content;
- an LLM-as-a-judge score for open-ended answers.

The function publishes the pass rate as a **custom CloudWatch metric**, so you can graph quality per version and alarm when it drops.

```python
import json
import boto3

runtime = boto3.client("bedrock-runtime")
s3 = boto3.client("s3")
cloudwatch = boto3.client("cloudwatch")


def handler(event, context):
    arn = event["promptVersionArn"]
    body = s3.get_object(Bucket=event["bucket"], Key="golden/claims-triage.json")["Body"].read()
    cases = json.loads(body)
    passed = 0
    for case in cases:
        response = runtime.converse(modelId=arn, promptVariables={"claim": {"text": case["input"]}})
        answer = response["output"]["message"]["content"][0]["text"].strip()
        passed += answer == case["expected"]
    rate = 100 * passed / len(cases)
    cloudwatch.put_metric_data(
        Namespace="PromptTests",
        MetricData=[{"MetricName": "PassRate", "Value": rate, "Unit": "Percent",
                     "Dimensions": [{"Name": "Prompt", "Value": "claims-triage"}]}],
    )
    return {"passRate": rate, "release": rate >= 95}
```

The golden file is a JSON list of objects with `input` and `expected`. The function returns the pass rate and a release decision; the 95 per cent threshold is an example, so set your own.

## Edge cases and the release gate

Golden sets cover typical inputs. **Edge-case tests** cover the strange ones: empty input, very long input, another language, a prompt injection attempt, a claim with missing fields. AWS Step Functions fits well here:

- a **Map** state runs each edge case in parallel through the candidate version;
- a **Choice** state compares the scores with your thresholds;
- a failing score ends the execution in a **Fail** state, and the pipeline **blocks the release**. The version exists, but production keeps calling the old one.

## Worked example

The claims team's process after the Tuesday incident:

1. A developer opens a pull request that changes the template in Git. A second person reviews it.
2. On merge, the pipeline updates the draft and creates **version 7**.
3. Step Functions runs the golden set and the edge cases against version 7. The pass rate is published to CloudWatch.
4. The pass rate is below the threshold, so the release gate turns red. Production stays on **version 6**.
5. CloudTrail shows who created version 7; the application logs show that no customer request ever used it.

## Exam tips

- "Who changed the prompt" points to **AWS CloudTrail**; "what the model was sent and returned" points to **model invocation logging**.
- Production should call an **immutable version ARN**; promotion and rollback change only the pointer.
- "Human approval before release" points to **AWS Step Functions** with a task token, or a pipeline manual approval.
- "Detect a quality drop before users do" points to a **golden-set regression test** with CloudWatch metrics and a release gate.

## Key terms

- **Golden set**: a fixed list of test inputs with expected results.
- **Regression test**: re-running the same tests after a change to catch anything that got worse.
- **Release gate**: an automated check that stops a release when a score is below a threshold.
- **Task token**: the Step Functions value a workflow waits for before it continues, used for human approval.
- **Template repository**: the source store of prompt templates (Git or Amazon S3) where changes are reviewed.
