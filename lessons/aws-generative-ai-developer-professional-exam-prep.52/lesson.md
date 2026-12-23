# Quality gates for releases: regression tests, A/B and canary testing, synthetic users

A developer shortens the system prompt to save tokens. The unit tests pass, the code review looks fine, and the change goes live on Friday afternoon. By Monday, answers to billing questions have lost their caveats and complaints are up. Nothing in the pipeline looked at answer quality. In generative AI applications, a prompt, a model ID, a chunking setting or a document set is as much a release as code, and each needs the same protection: **automated quality gates**, **staged rollouts** and **checks after deployment**.

## Continuous evaluation in the pipeline

Treat prompts, model configuration and retrieval settings as versioned artefacts in source control. Then every change triggers an evaluation stage in the pipeline, for example in AWS CodePipeline with AWS CodeBuild, or in GitHub Actions:

1. Deploy the candidate to a test environment.
2. Run the **golden dataset** through it.
3. Score the answers: an Amazon Bedrock evaluation job, or your own LLM judge and reference-based checks.
4. Compare with the current production version's scores, the **baseline**.
5. **Gate**: if any metric falls below its threshold or drops more than an agreed margin, fail the stage and block the deploy.

```python
import json, sys

scores = json.load(open("eval_results.json"))      # written by the evaluation step
baseline = json.load(open("baseline_scores.json"))
GATES = {"correctness": 0.85, "faithfulness": 0.90, "refusal_ok": 0.95}

failed = {m: scores[m] for m, floor in GATES.items()
          if scores[m] < floor or scores[m] < baseline[m] - 0.02}
if failed:
    print("Quality gate failed:", failed)
    sys.exit(1)                                     # a non-zero exit stops the pipeline
print("Quality gate passed")
```

This is **regression testing of outputs**: it does not ask "is the output identical?", which free text never is, but "is it at least as good on every criterion we care about?". Add hard checks that need no judge too: valid JSON against the schema, required disclaimers present, no blocked terms, latency and tokens within budget.

## A/B testing and canary releases

Passing offline tests is necessary but not sufficient; real traffic is more varied. Release gradually:

- **Canary**: send a small share of traffic, such as 5 or 10 percent, to the new version, watch it, then increase.
- **A/B test**: split users between two versions for long enough to compare **business outcomes**, such as resolution rate or conversions, with statistical confidence.

Ways to split traffic on AWS:

- **AWS AppConfig** feature flags or configuration that holds the prompt version and model ID, with a gradual **deployment strategy** and automatic **rollback** when a CloudWatch alarm fires.
- **AWS Lambda aliases** with weighted routing between two function versions:

```bash
aws lambda update-alias --function-name assistant --name live \
  --function-version 7 --routing-config '{"AdditionalVersionWeights": {"8": 0.1}}'
```

- Weighted routing in your own code, or in an API layer, keyed by user so each user sees one version consistently.

Compare the canary with the baseline on four kinds of metric: **quality** (judge scores on sampled answers, thumbs-down rate), **latency**, **cost** (tokens per conversation) and **business outcomes** (escalations, resolution rate). Tag every request with its version so dashboards can split by it.

## Deployment validation with synthetic users

After each deployment, and continuously, **Amazon CloudWatch Synthetics** canaries run scripted user journeys on a schedule: open the chat, ask a known question, check the answer contains the expected key facts and a source, and measure the time. A failing canary raises an alarm before real users notice. Add scheduled checks for **hallucination rate** (judge scores of faithfulness on a sample) and **semantic drift** (embedding distance of answers to fixed questions from their baseline).

## Multi-model evaluation before switching

When a new model appears, or a model reaches its legacy stage, do not switch on reputation. Run the golden set through the candidates, compare quality, latency and cost per task, and calculate the **cost-performance** trade-off for your real traffic volume. Sometimes the right answer is to route simple requests to a small model and hard ones to a larger model.

## Rollback criteria agreed before release

Decide **before** the release what will trigger a rollback, and automate it where possible: for example, faithfulness on sampled answers below 0.9 for one hour, thumbs-down rate 20 percent above baseline, p90 latency above the agreed budget, or a cost per conversation above an agreed limit. Rollback should be a configuration change (point the alias or the AppConfig value back), not a rebuild.

## Worked example

Version 2 of the prompt fails the pipeline gate: faithfulness 0.86 against a floor of 0.90, because the shorter prompt dropped the instruction to answer only from sources. The developer restores that instruction; version 3 passes. It goes to a 10 percent canary through AppConfig. After a day, quality, latency and escalations match the baseline and cost per conversation is 12 percent lower, so the rollout continues to 100 percent.

## Exam tips

- A prompt or model change must pass an **automated evaluation gate** in the pipeline, against the golden set and a baseline.
- Gradual rollout of prompts or model IDs with automatic rollback: **AWS AppConfig** deployment strategies or **Lambda alias** weights, watched by CloudWatch alarms.
- Proactive checks of user journeys after deployment: **CloudWatch Synthetics** canaries.
- Compare versions on **quality, latency, cost and business outcomes**, and agree rollback criteria in advance.

## Key terms

- **Quality gate**: an automated check that blocks a release when scores fall below thresholds.
- **Canary release**: sending a small share of traffic to a new version before a full rollout.
- **A/B test**: a controlled comparison of two versions on real users.
- **Synthetic monitoring**: scripted journeys that test an application on a schedule.
