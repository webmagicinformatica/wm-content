# Lab: Capstone readiness review of your helpdesk

**Goal:** decide, with evidence, whether the helpdesk is ready for real users. You fill in a ten-area production readiness checklist with links to the files and runs in your repository, mark each area green, amber or red, open GitHub issues for the two most important gaps with an owner and a definition of done, and write a go or no-go decision.

**Where and cost:** your `llmops-lab` repository and Codespace. About 20 minutes, mostly reading your own work and writing. Free; nothing new runs.

**Before you start:** continue in your `llmops-lab` Codespace from the Kubernetes lab, on `main` with everything pulled (`git pull`). Have the repository open on github.com in another tab, so you can copy links to files and workflow runs.

## 1. Copy the checklist

1. Create `docs/readiness.md` from this template. The ten areas follow the request path and the release process; the status column uses green (in place, with evidence), amber (partly in place, or only proven in the lab) and red (missing):

   ```bash
   cat > docs/readiness.md <<'EOF'
   # Production readiness review: Nimbus Notes helpdesk

   Date: YYYY-MM-DD. Reviewers: your name. Scope: /ask and /triage, prompt answer_v2, models in config/models.yaml.

   | # | Area | Status | Evidence | Gaps | Owner |
   |---|---|---|---|---|---|
   | 1 | Serving and capacity | | | | |
   | 2 | Gateway and resilience | | | | |
   | 3 | Prompts and models as code | | | | |
   | 4 | Evals and CI gates | | | | |
   | 5 | Tracing and metrics | | | | |
   | 6 | SLOs, alerts and runbooks | | | | |
   | 7 | Cost and budgets | | | | |
   | 8 | Guardrails and supply chain | | | | |
   | 9 | Governance (data, logging, inventory) | | | | |
   | 10 | Release plan and rollback | | | | |

   ## Top gaps
   1.
   2.

   ## Decision
   Go / No-go:
   Reasons:
   EOF
   ```

## 2. Fill in each area with evidence

2. Open `docs/readiness.md` in the editor and fill in each row. Link to evidence in the repository with relative links, for example `[benchmarks](benchmarks.md)` or `[workflow](../.github/workflows/evals.yml)`, and to a workflow run by pasting its URL from the **Actions** tab. Use this guide to what you built, and judge the status yourself:

| Area | Evidence in your repository | Typical status and gaps |
|---|---|---|
| 1 Serving and capacity | `docs/benchmarks.md`, `k8s/ollama.yaml` | Amber: measured on a CPU only; one Ollama pod; no autoscaling or GPU sizing |
| 2 Gateway and resilience | `helpdesk/llm.py`, `helpdesk/cache.py` | Green for the lab: timeouts, retries with jitter, fallback, cache; no circuit breaker; the cache is per process |
| 3 Prompts and models as code | `helpdesk/prompts/`, `config/models.yaml`, `config/prices.yaml`, `models.lock.json` | Green: versioned and reviewed; model digests recorded and checked by `scripts/check_models.sh` |
| 4 Evals and CI gates | `evals/`, `docs/evals.md`, `.github/workflows/evals.yml`, the failed and passed pull request runs | Amber: the gate runs 6 smoke cases on the 0.5B model only; v2 pass rate about 75%; the judge was wrong at least once |
| 5 Tracing and metrics | `helpdesk/telemetry.py`, `helpdesk/metrics.py`, `prometheus/` | Amber: works locally; no long-term storage or dashboard; GenAI conventions still in Development status |
| 6 SLOs, alerts and runbooks | `docs/slo.md`, `prometheus/alerts.yml`, `docs/runbook.md` | Amber: alerts load and fired in the drill, but nobody is paged |
| 7 Cost and budgets | `docs/cost.md`, `helpdesk/cost.py`, `helpdesk/router.py` | Amber: prices are illustrative; the budget is in memory and resets on restart |
| 8 Guardrails and supply chain | `helpdesk/guardrails.py`, `evals/attacks.yaml`, `requirements.lock`, `docs/pip-audit.md`, `ollama-image.lock`, `.github/dependabot.yml` | Amber: keyword filters with 2 false negatives and 1 false positive; dependencies scanned and hash-locked, findings recorded but not yet fixed, and the build doesn't use the lock yet |
| 9 Governance | `docs/runbook.md`, the tracing notes (no prompt content captured) | Red: no written data-retention or logging policy, no AI inventory entry, no owner named |
| 10 Release plan and rollback | `k8s/helpdesk.yaml`, the rollout and `rollout undo` you ran | Amber: zero-downtime rollout and rollback proven in kind; no kill switch or feature flag for the assistant |

3. Under **Top gaps**, pick the two red or amber gaps that would hurt users most if you launched tomorrow. Good candidates are the missing kill switch (area 10: there is no fast way to switch the assistant off during an incident) and the missing data and logging policy (area 9). Missing basics such as a kill switch, evals in CI, tracing, budgets or a runbook are reasons to block a launch; other gaps can be scheduled.

## 3. Open issues for the top gaps

4. On github.com, open your repository's **Issues** tab and select **New issue**. (If the tab is missing, turn it on under **Settings > General > Features > Issues**.) Fill in:
   - **Title:** `Add a kill switch for the assistant`
   - **Description:**

     ```text
     Gap from docs/readiness.md, area 10 (release plan and rollback).
     Owner: <your GitHub username>
     Definition of done:
     - An ASSISTANT_ENABLED setting (config or feature flag) makes /ask return the support email without calling a model.
     - It can be switched off and on without a deploy, and the runbook says how.
     - A unit test covers the disabled path.
     ```

   - **Assignees:** select yourself.

   Select **Create**.

5. Create the second issue the same way, for your second gap, for example:
   - **Title:** `Write a data retention and logging policy for the helpdesk`
   - **Description:** the gap, the owner, and a definition of done (for example: what is logged, for how long, who can read it, and that prompt and answer content is not captured by default).

   CLI alternative, from the Codespace terminal (the `gh` CLI is signed in to your account there):

   ```bash
   gh issue create --title "Add a kill switch for the assistant" --assignee "@me" \
     --body "Gap from docs/readiness.md, area 10. Definition of done: ASSISTANT_ENABLED switches /ask to the support email without a model call; switchable without a deploy; documented in the runbook; unit test for the disabled path."
   ```

   `gh` prints the new issue's URL.

6. Add the two issue links to the **Top gaps** section of `docs/readiness.md`.

## 4. Decide go or no-go

7. Under **Decision**, write **Go** or **No-go** and one paragraph of reasons. Base it on the evidence, not on how much work went in. For example: "No-go for real customers: there is no kill switch and no logging policy, and the CI gate covers only six cases on the small model. Go for an internal pilot with support staff once the kill switch issue is done, reviewed again after two weeks or after any incident."

8. Commit and push:

   ```bash
   git add docs/readiness.md
   git commit -m "Add production readiness review"
   git push
   ```

9. Delete the kind cluster and stop the Codespace (see **Clean up**).

## Check your work

- `docs/readiness.md` covers all ten areas, each with a green, amber or red status and links to evidence in the repository.
- Two GitHub issues exist for the top gaps, each with an owner (assignee) and a definition of done, and they are linked from the review.
- The review ends with a go or no-go decision and a paragraph of reasons.

## Clean up

1. Delete the cluster: `kind delete cluster`. It prints `Deleting cluster "kind" ...`.
2. Stop the Codespace: on github.com/codespaces, select **...** next to `llmops-lab` and **Stop codespace**. If you no longer need it, select **Delete** instead; your repository keeps all your work, and the models and Docker images are downloaded again if you create a new Codespace later.
