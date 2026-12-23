# Monitoring and troubleshooting runner performance

Developers complain that "CI is slow". Is it slow because jobs take long to run, or because they wait a long time before any runner picks them up? Those two problems have different causes and different fixes. As an administrator, you need data that separates them, then a short list of checks for each. This page shows where GitHub gives you that data and how to act on it.

## Two numbers that matter

- **Run time**: how long a job runs once a runner has started it. Long run times point to the work itself: slow tests, no caching, an undersized machine.
- **Queue time**: how long a job waits between being queued and a runner starting it. Long queue times point to capacity or routing: too few runners, wrong labels, a runner group that blocks the repository.

Add the **failure rate** and you have the three signals that answer most "CI is slow or flaky" questions.

## Where the data lives

**Actions metrics in Insights.** In an organization, open **Insights**, then **Actions Usage Metrics** or **Actions Performance Metrics**. Repositories have the same pages under their own **Insights** tab.

- **Usage metrics**: minutes used and run counts by workflow, job, repository, operating system and runner type.
- **Performance metrics**: average run time, average queue time and job failures, with the same breakdowns, for GitHub-hosted and self-hosted runners.
- A **Period** menu (current week, last 30 or 90 days, custom ranges and more), filters, and a CSV export for usage.
- Organization owners can give others access with a custom organization role that includes "View organization Actions metrics". Plan availability changes, so check the current documentation.

**The runners list.** **Settings > Actions > Runners** (at repository, organization or enterprise level) shows each self-hosted runner's status:

| Status | Meaning |
|---|---|
| Idle | Online and waiting for a job |
| Active | Running a job now |
| Offline | Not connected to GitHub |

Open a runner to see its labels, its group and the job it is running. A self-hosted runner that has not connected for 14 days is removed automatically (one day for an ephemeral runner).

**The REST API.** For dashboards and scheduled checks, use `GET /orgs/{org}/actions/runners` for runner status and `GET /repos/{owner}/{repo}/actions/runs/{run_id}/jobs` for each job's `created_at`, `started_at` and `completed_at` times.

## Why a job sits in the queue

The run page shows "Waiting for a runner to pick up this job". Work through these causes:

1. **No runner has every label** in `runs-on`. A job needs a runner with all of its labels, not just one.
2. **The runner group does not allow the repository** (or the workflow), so matching runners exist but cannot take it.
3. **Matching runners are offline** or busy, and nothing adds more.
4. **An autoscaling limit is reached**: `maxRunners` in an Actions Runner Controller scale set, or the maximum concurrency of a larger runner.
5. **Hosted runner concurrency limits** for your plan are reached (check the current documentation).

## Why a self-hosted runner does not pick up jobs

- Read its logs in the `_diag` folder of the runner directory: `Runner_*.log` shows the connection to GitHub and job assignment; `Worker_*.log` shows each job.
- Look for network errors (a proxy or firewall blocking GitHub), authentication errors after re-registration, or an outdated runner version that GitHub no longer sends jobs to.
- Check that the runner service is running on the machine.

## Debugging a slow or failing job

Turn on extra logging when the normal log is not enough:

- **Re-run jobs > Enable debug logging** in the run page, for one re-run.
- The variables or secrets `ACTIONS_RUNNER_DEBUG` (runner diagnostic logs) and `ACTIONS_STEP_DEBUG` (step debug lines), set to `true`.

Debug logs can be large and can show more detail than usual, so turn them off afterwards.

## Fixes that work

| Symptom | Fix |
|---|---|
| Long queue time, one runner type | Add runners, raise the autoscaling maximum, or move jobs to another runner group |
| Long queue time, one repository | Fix labels or the runner group's repository access |
| Long run time | Right-size the runner, cache dependencies, split long jobs and run them in parallel |
| Many runs on the same branch | Use `concurrency` with `cancel-in-progress: true` to cancel superseded runs |
| High failure rate on one runner | Take it offline, read `_diag`, rebuild its image |

## Worked example

Performance metrics for the last 30 days show the `integration` job with a short run time but an average queue time of many minutes, only on the `linux-gpu` self-hosted runners. The runners list shows two of three GPU runners offline. Their `_diag` logs show connection errors after a proxy change. The admin fixes the proxy settings, the runners come back to Idle, and queue time drops. To avoid a repeat, a scheduled script now calls `GET /orgs/{org}/actions/runners` and alerts when any runner is offline.

```bash
gh api orgs/my-org/actions/runners --jq '.runners[] | select(.status=="offline") | .name'
```

## Try it

1. In an organization you own, open **Insights** and find the Actions metrics pages, if your plan shows them.
2. Open **Settings > Actions > Runners** and note each runner's status.
3. Open a recent workflow run, select a job and compare when it was queued and when it started.
4. Run the `gh api` command above with your organization name.
5. Nothing to clean up: these steps only read data.

## Exam tips

- Queue time points to capacity or routing; run time points to the job itself.
- A queued job needs a runner with all its labels, in a runner group that allows the repository.
- Self-hosted runner logs are in the `_diag` folder; `ACTIONS_RUNNER_DEBUG` and `ACTIONS_STEP_DEBUG` add debug output.
- Actions performance metrics live in organization or repository **Insights**.
- `concurrency` with `cancel-in-progress` stops wasted runs.

## Key terms

- **Queue time**: the wait between a job being queued and a runner starting it.
- **Run time**: how long a job runs on its runner.
- **Actions performance metrics**: Insights pages with run time, queue time and failures.
- **`_diag` folder**: where a self-hosted runner writes its own logs.
- **Concurrency group**: a workflow setting that limits runs and can cancel older ones.
