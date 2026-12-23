# A GenAI gateway and CI/CD for GenAI components

Six teams in one company each built their own GenAI feature. Each one has its own credentials, its own favourite model, no shared guardrail, and no way for finance to see who spent what. When security asks "which applications send customer data to which models?", nobody can answer. Then a prompt change ships on a Friday and breaks answers for a whole region of customers, with no quick way back. A central **GenAI gateway** fixes the first problem, and a **CI/CD pipeline** for GenAI components fixes the second.

## The gateway pattern

A GenAI gateway is one entry point that every team uses to reach foundation models. It centralises:

| Concern | What the gateway does |
|---|---|
| Authentication | Checks who is calling (IAM, Amazon Cognito tokens, API keys) |
| Model allow-list | Only approved models and versions can be called |
| Quotas | Per-team rate limits and budgets so one team can't use everyone's capacity |
| Cost attribution | Each team's calls are tagged and reported separately |
| Guardrails | A standard Amazon Bedrock guardrail on every request and response |
| Logging | Prompts, responses, tokens and caller for audit and debugging |
| Caching | Repeated questions answered from a cache instead of the model |

Teams still choose prompts and features. The gateway makes the safe, governed path the easy one.

## Building it on AWS

- **Amazon API Gateway** is the front door: authorisers, usage plans with per-team API keys and throttling, request validation.
- **AWS Lambda** holds the routing logic: it maps a team and a request to an allowed model, adds the guardrail, and records usage.
- **Application inference profiles** are profiles you create for a model, with your own tags such as `team=claims`. Calls through a team's profile carry its tags, so AWS Cost Explorer and cost allocation reports split spend by team.
- **Amazon Bedrock Guardrails** are applied on every call. You can make them mandatory with the `bedrock:GuardrailIdentifier` IAM condition key, so a call without the approved guardrail is denied.
- **Model invocation logging** to Amazon S3 or CloudWatch Logs, plus a cache in Amazon DynamoDB or Amazon ElastiCache for repeated answers.

Only the gateway's role has permission to call Amazon Bedrock. Teams call the gateway, not the models.

## CI/CD for GenAI components

Prompts, model settings, retrieval settings and Lambda code are all code. Ship them the same way, with **AWS CodePipeline** orchestrating stages and **AWS CodeBuild** running the work:

1. **Source**: a commit to the repository.
2. **Build and unit tests**: normal code tests, plus checks that prompt templates have the variables they need.
3. **Prompt and evaluation tests**: run a fixed test set (a "golden" dataset) against the new prompt or model, score the answers, for example with an Amazon Bedrock evaluation job or your own LLM-as-a-judge script, and fail the stage if quality drops below a threshold.
4. **Security scans**: dependency and code scanning, and a scan of the infrastructure templates.
5. **Infrastructure as code**: AWS CDK or AWS CloudFormation creates the gateway, guardrails, roles and profiles the same way in every environment.
6. **Deploy** to test, then production, with an approval step where needed.

```yaml
version: 0.2
phases:
  install:
    runtime-versions:
      python: 3.12
    commands:
      - pip install -r requirements.txt
  build:
    commands:
      - pytest tests/unit
      - python eval/run_eval.py --dataset eval/golden.jsonl --min-score 0.85
      - npx cdk synth
```

`eval/run_eval.py` stands for your team's own evaluation script. It exits with an error when the average score is below `--min-score`, which fails the build.

## Deploying with a way back

- **AWS CodeDeploy** shifts traffic between Lambda versions behind an alias: **canary** (a small share first), **linear** (steady steps) or all at once. A CloudWatch alarm on errors or latency triggers an automatic **rollback**.
- **AWS AppConfig** holds prompt versions, model IDs and feature flags as configuration. It rolls changes out gradually and rolls back on an alarm, without redeploying code. Changing the model a feature uses becomes a configuration change with a safety net.

## Observability and control

Give each team a CloudWatch dashboard: invocations, latency, errors, throttles, token counts and cost by application inference profile. Add alarms on error rates and spend, and AWS Budgets alerts per team.

## Try it

1. In the Amazon Bedrock console in us-east-1, find how to create an application inference profile in the current documentation (it is done through the API, for example `aws bedrock create-inference-profile`).
2. Create one for a low-cost model with the tag `team=demo`, using the model's ARN as the source (for a model reached only through a cross-Region profile, copy from that system-defined profile's ARN instead).
3. Call it with Converse, using the profile's ARN as the model ID.
4. Clean up: delete the profile with `aws bedrock delete-inference-profile`.

## Exam tips

- "Central, governed access to FMs for many teams" points to a **GenAI gateway** on API Gateway and Lambda.
- "Track FM cost per team or application" points to **application inference profiles** with cost allocation tags.
- "Every call must use the approved guardrail" points to the **`bedrock:GuardrailIdentifier`** condition key.
- "Block a prompt change that lowers quality" points to **evaluation tests in the pipeline** with a threshold.
- "Change prompts or models safely with rollback" points to **AWS AppConfig** or **CodeDeploy traffic shifting**.

## Key terms

- **GenAI gateway**: one governed entry point to foundation models.
- **Application inference profile**: your own tagged profile for cost tracking.
- **Golden dataset**: a fixed set of test prompts with expected answers.
- **Canary deployment**: a small share of traffic gets the new version first.
