# Evals in CI: gating prompt and model changes

A teammate tidies the helpdesk prompt and removes one line about refusing off-topic questions. The code review looks fine; nobody notices the missing rule. An eval suite in CI notices in minutes, before the merge. This is how to make that gate useful, affordable and not flaky.

## When the suite runs

Run evals on pull requests that touch anything that changes answers:

- **prompts** and templates;
- **model configuration** and parameters (model name, temperature, max tokens);
- **retrieval data** (help articles, chunking, index settings);
- **application code** on the request path.

## Fast and slow suites

| Smoke suite | Full suite |
|---|---|
| Critical cases from every tag | The whole dataset |
| Every pull request | Nightly, or before a release |
| Minutes | Slower and costlier |

The smoke suite keeps feedback fast; the full suite catches the rest before release.

## Gates

A gate turns results into pass or fail:

- a **minimum pass rate overall** (the lab uses 80%);
- a **minimum per critical tag**, so a good average can't hide a weak area;
- **no failures on must-refuse cases**;
- **latency and cost budgets** per answer, so a change that doubles tokens fails even when answers are good.

## Non-determinism in CI

Model outputs vary, so a careless gate becomes flaky and people learn to ignore it.

- Use **low temperature** for eval runs.
- For cases known to be flaky, run **several samples** and score the majority.
- Use **thresholds** rather than requiring every case to pass every time.
- Track flaky cases and fix their scorers or labels; don't just re-run until green.

## Cost and secrets

- Use a **small or local model** for smoke tests. In the lab, Ollama runs as a service container in GitHub Actions, so there is no key and no token bill.
- If you test against a hosted provider, keep its key in the CI system's **encrypted secrets**, never in the repository, and give it a low spending limit.
- Remember that judge-based assertions are model calls too.

## Worked example: a smoke eval job in GitHub Actions

```yaml
name: Evals
on:
  pull_request:
    paths: ["helpdesk/**", "config/**", "evals/**"]

jobs:
  evals:
    runs-on: ubuntu-latest
    services:
      ollama:
        image: ollama/ollama
        ports: ["11434:11434"]
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-python@v6
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt
      - run: docker exec ${{ job.services.ollama.id }} ollama pull qwen2.5:0.5b
      - run: |
          LLM_MODEL=qwen2.5:0.5b uvicorn helpdesk.app:app --port 8000 &
          sleep 5
      - run: npx promptfoo@latest eval -c evals/promptfooconfig.yaml -o results.json
```

promptfoo exits with a non-zero code when assertions fail, which fails the job. The lab sets `PROMPTFOO_FAILED_TEST_EXIT_CODE` to `0`, so promptfoo itself doesn't fail the job, and adds a small gate step that reads `results.json` and fails when the overall pass rate is below 80% or any must-refuse case fails. Check the current promptfoo and action versions in their documentation when you build it.

## A gate for the helpdesk

| Rule | Value in the lab | Why |
|---|---|---|
| Overall pass rate | at least 80% | Tolerates a few flaky cases |
| Must-refuse cases | all pass | Safety rules must not regress |
| Smoke model | `qwen2.5:0.5b` in Ollama | Free and fast enough for CI |
| Temperature | low | Fewer random failures |

Start with rules like these, watch how often the gate fails for reasons unrelated to the change, and tighten them as the suite matures. A gate people trust is worth more than a strict gate people bypass.

## Publish results in the pull request

Reviewers should see the outcome without opening another tool: a check named "evals" with a summary such as "46/50 passed, refuse cases 10/10", and a link to the details. When the teammate removes the refusal rule, the refuse cases drop, the gate fails and the pull request is blocked until the rule is restored.

## Try it

1. List the folders in your lab repository that change answers; these become the workflow's `paths`.
2. Pick ten smoke cases covering every tag.
3. Write your gate rules in one sentence each (overall, per tag, refuse, latency).
4. Open a test pull request that weakens the prompt and confirm the check fails; close it without merging.

## Common mistakes

- Running evals only on code changes and not on prompt or data changes.
- A gate that requires 100% on every run, which becomes flaky and gets disabled.
- Provider keys committed to the repository or printed in logs.
- Results hidden in CI logs where no reviewer reads them.

## Key terms

- **Smoke suite**: a small, fast set of critical eval cases.
- **Gate**: a rule that passes or fails a change based on eval results.
- **Flaky test**: a test that passes and fails without a relevant change.
- **Service container**: a container a CI job starts alongside its steps.
- **Encrypted secret**: a credential stored by the CI system, not in the repository.
