# Continuous evaluation pipelines for tool execution

An agent that passed every evaluation last week can break today. Someone edits the system instruction, swaps a model version or renames a tool argument, and the agent quietly stops calling the ticket lookup tool. A continuous evaluation pipeline catches that change before it ships, and keeps watching after it does.

## What it is and why it matters

Continuous evaluation means your agent evaluations run automatically every time something changes, instead of once before launch. For agents, the most fragile part is usually tool execution. Did the agent call the right tool, with the right arguments? Did the call succeed, and how long did it take?

A continuous evaluation pipeline has two loops:

- **The CI loop.** CI, or continuous integration, is the set of automated checks that run on every pull request. Here you run your ADK evalset and block the merge if a case regresses.
- **The production loop.** You sample real traffic, track tool metrics and alert when they drop below your success criteria.

Both loops measure against the same success criteria you agreed before testing. A pass means the same thing in development and in production.

## How the CI loop works

1. A developer opens a pull request that changes a prompt, a tool or the model version.
2. The pipeline runs your evalset against the changed agent. Each case checks the tool trajectory (which tools were called, in what order, with which arguments) and the final response against thresholds.
3. If every case passes, the change can merge and move on to deploy.
4. If a case fails, the check fails and the merge is blocked. That failure is a **regression**: something that used to work and now doesn't.

Treat the evalset like unit tests. Make it a required check on your main branch, so nobody can skip it on a busy day. When a case fails, fix the agent, not the test. Lowering a threshold or deleting a case to make the check pass only hides the regression.

These runs call a real model, so they cost a little and results can vary slightly between runs. Keep the CI set focused on the cases that matter most.

## How the production loop works

You score a sample of real production conversations, not all of them, to keep cost and effort under control. For every tool, track three numbers:

| Metric | What it tells you | Where it comes from |
|---|---|---|
| Tool success rate | How often a call completes without an error | Tool results in logs and traces |
| Wrong-argument rate | How often the agent calls the right tool with bad inputs, such as a ticket id in the wrong format | Validation errors in the tool, or scoring of sampled conversations |
| Latency per tool | How long each tool call takes | Tool spans in Cloud Trace |

Track latency per tool, not only per request, so one slow tool can't hide inside an average. Sampled conversations can also go through the Gen AI evaluation service, to score responses with the same rubric you use in development.

## Alerting against success criteria

Numbers on a dashboard only help if someone looks at them. Set alerts against your success criteria, not against a guess. For example, if your criteria say 95% of ticket lookups must succeed, alert when the sampled success rate stays below that for a sustained period, rather than on a single failed call. In Google Cloud you can turn logs into metrics and attach alerting policies; check the current Google Cloud Observability documentation for the exact steps.

## Closing the loop

When a production failure is confirmed, anonymise the conversation and turn it into a new case in your evalset. Remove names, email addresses and other personal data first. The case joins the evalset, so the next pull request is tested against that failure, and the same bug can't come back unnoticed. Over time, your test set grows from real failures, not only from the cases you imagined.

## Worked example: an evalset gate in GitHub Actions

A pytest file runs the evalset with ADK's `AgentEvaluator`. If any case misses its threshold, the test fails.

```python
import pytest
from google.adk.evaluation.agent_evaluator import AgentEvaluator

@pytest.mark.asyncio
async def test_support_desk_tools():
    await AgentEvaluator.evaluate(
        agent_module="support_desk",
        eval_dataset_file_path_or_dir="tests/eval/support_desk.evalset.json",
    )
```

A criteria file sets the thresholds. A tool trajectory score of 1.0 means the tool calls must match exactly. The ADK documentation uses a file named `test_config.json` next to the evalset; check the current ADK evaluation docs for your version.

```json
{
  "criteria": {
    "tool_trajectory_avg_score": 1.0,
    "response_match_score": 0.8
  }
}
```

The workflow runs on every pull request to `main`. It signs in to Google Cloud with Workload Identity Federation, so no key file is stored in the repository. Set the four repository variables under Settings > Secrets and variables > Actions > Variables.

```yaml
name: agent-eval
on:
  pull_request:
    branches: [main]
permissions:
  contents: read
  id-token: write
jobs:
  eval:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: google-github-actions/auth@v3
        with:
          workload_identity_provider: ${{ vars.WIF_PROVIDER }}
          service_account: ${{ vars.EVAL_SA }}
      - uses: actions/setup-python@v6
        with:
          python-version: "3.12"
      - run: pip install google-adk pytest pytest-asyncio
      - run: python -m pytest tests/eval
        env:
          GOOGLE_GENAI_USE_VERTEXAI: "TRUE"
          GOOGLE_CLOUD_PROJECT: ${{ vars.GCP_PROJECT }}
          GOOGLE_CLOUD_LOCATION: global  # where current Gemini Flash models are offered
```

Finally, add the `eval` job as a required status check in a branch ruleset (Settings > Rules > Rulesets). Action major versions change over time, so check each action's page for the current one.

## Try it

1. In Cloud Shell, go to the folder that contains your agent folder (here `support_desk`) and activate your virtual environment.
2. Create a `tests/eval` folder and copy the evalset you saved earlier into it as `support_desk.evalset.json`.
3. Create `tests/eval/test_config.json` with the criteria shown above.
4. Create `tests/eval/test_support_desk.py` with the pytest file above. Change `agent_module` if your agent folder has a different name.
5. Run `pip install pytest pytest-asyncio`, then `python -m pytest tests/eval`. You should see one passing test.
6. Change the expected tool name in one case of the evalset and run the tests again. The test fails and the output names the case that missed its threshold.
7. Clean up: undo your edit to the evalset. Nothing was created in your project; the only cost was a few model calls.

## Exam tips

- A regression found in CI should block the merge. The fix belongs in the agent, not in a lower threshold or a smaller test set.
- Online evaluation samples production traffic; it does not need to score every conversation.
- Track tool metrics per tool: success rate, wrong-argument rate, and latency from trace spans.
- Alerts are tied to the success criteria agreed before testing, and fire on a sustained drop.
- Confirmed production failures, once anonymised, become new evalset cases.

## Key terms

- **Continuous evaluation**: evaluations that run automatically on every change and on live traffic.
- **Regression**: behaviour that used to pass and now fails.
- **Required status check**: a CI check that must pass before a pull request can merge.
- **Online evaluation**: scoring a sample of real production conversations.
- **Tool success rate**: the share of tool calls that complete without an error.
- **Wrong-argument rate**: the share of tool calls made with invalid or incorrect inputs.
