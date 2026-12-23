from h import *
L = Lesson("17", "llmops-evals-in-ci", "Run evals on every change and block the ones that make quality worse")
L.l("t1","title","A teammate opens a pull request that tidies the helpdesk prompt and removes one line about refusing off-topic questions. The code review looks fine. Nobody notices the missing rule.")
L.l("t2","title","An eval suite running in CI would notice, in minutes, before the change is merged. Here is how to set that gate up so it is useful, affordable and not flaky.")
L.l("w1","when","First, decide when the suite runs. Run it on pull requests that touch anything that changes answers: prompts, model configuration, retrieval data, and the application code.")
L.l("w2","when","A change to the help articles is a change to the system under test, just like a code change. So is a new temperature setting.")
L.l("w3","when","Run it on the pull request itself, not after the merge, so the author sees the result while the change is still fresh.")
L.l("s1","suites","Then split the suite in two. A small smoke set runs on every pull request. It covers the critical cases and finishes in minutes.")
L.l("s2","suites","The full set runs nightly, or before a release. It is slower and costs more, so it doesn't block every small change.")
L.l("s3","suites","Many teams also run the full suite on any pull request that changes the model, because a model change affects every case.")
L.l("g1","gates","Next, the gates: the rules that decide whether the check passes. Start with a minimum pass rate overall.")
L.l("g2","gates","Add a minimum per critical tag, so a good average can't hide a weak area. And allow no new failures on must-refuse cases at all.")
L.l("g3","gates","Finally, add budgets for latency and cost per answer, so a change that doubles the tokens fails even when its answers are good.")
L.l("n1","nondet","Model outputs vary between runs, so CI needs care, or the check becomes flaky and people stop trusting it.")
L.l("n2","nondet","Use a low temperature for eval runs. For cases known to be flaky, run several samples and score the majority.")
L.l("n3","nondet","And use thresholds rather than all-or-nothing rules. Requiring every single case to pass every time will fail for reasons that have nothing to do with your change.")
L.l("n4","nondet","And keep a list of flaky cases. Fix their scorers or their labels, instead of re-running the job until it turns green.")
L.l("c1","code","Here is the shape of a workflow in GitHub Actions. It runs on pull requests that change the helpdesk code, its config or the evals.")
L.l("c2","code","Ollama runs as a service container, so the job can pull a small model and test against it, with no API key and no token bill.")
L.l("c3","code","Then promptfoo runs the smoke suite. A failed gate fails the job, and the pull request shows a red check.")
L.l("c4","code","If you test against a hosted provider instead, keep its key in the CI system's encrypted secrets. Never put keys in the repository, and use a small, cheap model for smoke tests.")
L.l("p1","publish","Last, publish the results where reviewers look: in the pull request itself.")
L.l("p2","publish","A good summary reads like this: evals, forty-six of fifty passed, refuse cases ten of ten. Reviewers can see what changed without opening a dashboard.", cap="A good summary reads like this: evals, 46/50 passed, refuse cases 10/10. Reviewers can see what changed without opening a dashboard.")
L.l("p3","publish","When the teammate removes the refusal line, the refuse cases drop, the gate fails, and the pull request is blocked until the rule is back.")
L.l("q1","quiz","Quick question. Your eval gate requires all fifty cases to pass on every run, and it fails randomly about once a week. What is the better design?", cap="Quick question. Your eval gate requires all 50 cases to pass on every run, and it fails randomly about once a week. What is the better design?")
L.l("q2","quiz","Use thresholds: a minimum pass rate overall and per critical tag, zero failures on must-refuse cases, low temperature, and several samples for flaky cases.")
L.l("r1","recap","So, run evals on pull requests that touch prompts, model config, retrieval data or code: a smoke set every time, the full set nightly.")
L.l("r2","recap","Gate on pass rates overall and per tag, zero must-refuse failures, and latency and cost budgets.")
L.l("r3","recap","Handle non-determinism with low temperature, samples and thresholds; keep keys in CI secrets; and publish results in the pull request.")
L.l("o9","outro","Next, we'll look at monitoring and observability: metrics, logs and traces.")

L.s("title","title","Evals in CI: gating prompt and model changes",["Block changes that make quality worse"])
L.s("when","bullets","When evals run",["Pull requests touching **prompts**","**Model config** and parameters","**Retrieval data** and code"],
    [("w1","prompts"),("w1","model"),("w1","retrieval")])
L.s("suites","compare","Smoke suite vs full suite",["Smoke suite | Full suite","Every pull request | Nightly or before release","Critical cases | The whole dataset","Minutes | Slower and costlier"],
    [("s1","every"),("s1","critical"),("s2","slower")])
L.s("gates","bullets","Gates",["Minimum **pass rate** overall","Minimum per **critical tag**","**Zero** must-refuse failures","**Latency** and **cost** budgets"],
    [("g1","pass"),("g2","critical"),("g2","no"),("g3","budgets")])
L.s("nondet","bullets","Handling non-determinism",["**Low temperature** for evals","**Several samples** for flaky cases","**Thresholds**, not all-or-nothing"],
    [("n2","low"),("n2","several"),("n3","thresholds")])
L.s("code","code","A smoke eval job in GitHub Actions",["**Ollama** service: no API key","Hosted keys only in **CI secrets**"],
    code="on:\n  pull_request:\n    paths: [\"helpdesk/**\", \"config/**\", \"evals/**\"]\n\njobs:\n  evals:\n    runs-on: ubuntu-latest\n    services:\n      ollama:\n        image: ollama/ollama\n        ports: [\"11434:11434\"]\n\n    steps:\n      - uses: actions/checkout@v5\n      - run: docker exec ${{ job.services.ollama.id }} ollama pull qwen2.5:0.5b\n      - run: npx promptfoo@latest eval -c evals/promptfooconfig.yaml",
    language="yaml", cues=[("c1","pull"),("c2","Ollama"),("c3","promptfoo")])
L.s("publish","diagram","Results in the pull request",["Pull request -> Evals check: 46/50, refuse 10/10","Prompt without refusal rule -> Evals check -> Blocked: refuse cases drop"],
    [("p2","summary"),("p3","removes")])
L.s("quiz","quiz","An all-50-must-pass gate fails randomly once a week. Better design?",["Remove the eval gate from CI entirely","Thresholds per tag, zero refuse failures, samples","Raise the temperature to vary answers","Re-run the job until it turns green"],[("q2","thresholds")],answer="B")
L.s("recap","recap","Quick recap",["**Smoke set** per pull request, **full set** nightly","Gate on **pass rates**, refuse cases, budgets","**Thresholds**, secrets in CI, results in the PR"],
    [("r1","smoke"),("r2","gate"),("r3","non-determinism")])
L.s("outro","outro","Thanks for learning with us",["Next: monitoring and observability"])

NOTES = r"""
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
      - uses: actions/checkout@v5
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt
      - run: docker exec ${{ job.services.ollama.id }} ollama pull qwen2.5:0.5b
      - run: |
          LLM_MODEL=qwen2.5:0.5b uvicorn helpdesk.app:app --port 8000 &
          sleep 5
      - run: npx promptfoo@latest eval -c evals/promptfooconfig.yaml -o results.json
```

promptfoo exits with a non-zero code when assertions fail, which fails the job. The lab adds a small gate step that reads `results.json` and fails when the overall pass rate is below 80% or any must-refuse case fails. Check the current promptfoo and action versions in their documentation when you build it.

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
"""
L.save(NOTES, "Evals belong in CI, running on every pull request that touches prompts, model config, retrieval data or code. This lesson covers smoke and full suites, gates on pass rates per tag and must-refuse cases, how to handle non-determinism with thresholds, keeping keys in CI secrets, and a GitHub Actions job that runs promptfoo against a local model.",
 ["LLMOps","GitHubActions"], ["evals in CI","LLM CI/CD","promptfoo GitHub Actions","eval gate","prompt regression testing","non-deterministic tests","Ollama service container","LLMOps"])
