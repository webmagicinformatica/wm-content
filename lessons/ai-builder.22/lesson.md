# Regression testing for LLM apps: catch it before a prompt change breaks things

A teammate opens a pull request with a one-line prompt change: "Be brief." It reads well, the reviewer approves it, and it merges. The next day, refund answers stop mentioning that the item must be unused, because "brief" made the model drop that sentence. A regression suite would have caught it before the merge.

## What a regression suite is

A **regression** is something that used to work and now doesn't. For an LLM app, a regression suite is:

- **the golden set**: your realistic cases with expected outcomes;
- **scorers**: code checks (required facts, source, tool call, format) and, where needed, an LLM judge;
- **a threshold**: the minimum pass rate, overall and per category, that a change must keep.

It runs automatically in continuous integration (CI) on every pull request that touches **prompts, models, retrieval settings or tools**. If the pass rate falls below the threshold, the check fails and the merge is blocked until someone looks.

## Living with non-determinism

The same input can give different outputs from one run to the next. Exact-text comparisons ("the answer must equal this string") break all the time and teach the team to ignore red builds. Instead:

- **Use temperature 0** where the provider allows it, to reduce variation. It reduces variation; it doesn't always remove it.
- **Check properties, not exact text**: required facts, the cited source, the tool name and arguments, the format.
- **Run flaky cases more than once** and count a case as passing if it passes, for example, two runs out of three.
- **Compare pass rates with a tolerance**: fail the build when the rate drops by more than a few points or falls under a fixed floor, not when one case flips.

## Speed and cost

Running every case through a model on every pull request can be slow and costs model calls. Split the work:

| When | What runs |
|---|---|
| Every pull request | A **fast subset**: 10 to 20 representative cases, plus code-only checks |
| Nightly or before a release | The **full set**, including judge-scored cases |
| Before switching models | The full set on both models, side by side |

**Cache model calls** for cases whose inputs, prompt and model haven't changed, so a pull request that only touches the user interface reruns almost nothing. Checks that need no model at all, such as JSON schema validation, prompt loading and retrieval hit rate on a fixed index, can run on every push in seconds.

## Report per category

A total hides problems. A change can raise the overall pass rate from 82 to 85 percent while refund cases drop from 9 out of 10 to 6 out of 10, because other categories improved. Report the pass rate **per category** (returns, delivery, orders, off-topic) and set a threshold for the categories that matter most. The CI message should say exactly what fell: "refunds 9/10 → 6/10".

## A worked example

A pytest test can be the whole gate:

```python
from evals.run import run_cases, load_cases

def test_fast_subset_keeps_quality():
    results = run_cases(load_cases(subset="fast"))
    by_type = results["by_type"]
    assert results["pass_rate"] >= 0.8
    assert by_type["returns"]["pass_rate"] >= 0.8
```

In GitHub Actions, a workflow runs `pytest` on every pull request. Mark the check as **required** in the repository's branch protection rules, and a failing eval blocks the merge button.

## Tools

You can build this with **pytest** and your own scorers, which keeps everything in plain Python. Tools such as **promptfoo** and **DeepEval** offer test runners, assertions and reports, and LLM observability platforms offer "experiments" that compare runs. All of them can run in GitHub Actions. Pick one the team will read every day.

## A model upgrade is a regression test

A new model version is a change like any other. Before you switch, run the full suite on the old and the new model and compare per category. A newer model is often better overall and still worse on one thing you care about.

## Try it

1. Choose ten cases from your golden set that cover each category and mark them `fast`.
2. Write a pytest test that runs them and asserts a minimum pass rate overall and for one important category.
3. Make a deliberately bad prompt change on a branch and run the test. It should fail.
4. Revert the change and confirm the test passes again.

## Common mistakes

- Comparing exact answer text, so every run fails a little and people stop reading the results.
- Running the full, slow suite on every pull request until someone turns it off.
- Reporting only the total pass rate.
- Upgrading a model in production because it scored well on a public benchmark, without running your own suite.

## Key terms

- **Regression**: something that used to work and no longer does.
- **Regression suite**: golden set plus scorers plus a threshold, run automatically.
- **Fast subset**: a small set of cases run on every pull request.
- **Tolerance**: how far a pass rate may move before a change counts as worse.
