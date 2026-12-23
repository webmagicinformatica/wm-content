# Lab: Find a queued job and read runner performance data

**Goal:** create a job that no runner can take, read how GitHub shows it, cancel it, and then find job time and queue time in the Actions metrics and from the command line.

**Where and cost:** your free practice organization (`<org>` below) in the browser and a Codespace. About 12 minutes. Free: a queued job uses no minutes, and the Codespace uses your personal free quota.

**Before you start**

- Continue in `platform-workflows` from the previous lab. No self-hosted runner needs to be online; that is the point.
- The Actions metrics pages in **Insights** are not shown on every plan. If you cannot find them, use the run summary and the CLI steps instead; they give the same timings for one run.

## 1. Push a job that no runner can take

1. Open `https://github.com/<org>/platform-workflows` and select **Add file > Create new file**.
2. Name: `.github/workflows/queue-test.yml`
3. Paste:

```yaml
name: Queue test

on: workflow_dispatch

permissions:
  contents: read

jobs:
  stuck:
    runs-on: [self-hosted, missing-label]
    steps:
      - run: echo "This never runs"
```

4. Select **Commit changes** and commit directly to `main`.
5. Open the **Actions** tab, select **Queue test**, then **Run workflow > Run workflow**.

## 2. Read the waiting message and cancel

1. Open the new run and select the `stuck` job.
2. Read the message: **Waiting for a runner to pick up this job...** The job status is **Queued**. No runner in `<org>` has both labels `self-hosted` and `missing-label`, so GitHub keeps waiting.
3. Think through the checklist from the lesson: labels (here, the cause), runner group access, runners offline, scaling limits.
4. Wait about a minute so the queue time is visible, then select **Cancel workflow** at the top of the run. The run turns grey with the status **Cancelled**.

## 3. Read the Actions metrics

1. Open `https://github.com/<org>` and select the **Insights** tab.
2. In the sidebar, select **Actions Usage Metrics**. Set **Period** to **Current month**. Open the **Workflows** tab and find workflows such as `Docs check` and `Runner test`, with the minutes and run counts for each.
3. In the sidebar, select **Actions Performance Metrics**. Open the **Jobs** tab and find the average run time and average queue time for your jobs.
4. Note the difference: jobs on GitHub-hosted runners usually show a short queue time. Your `where` job from the previous lab, if it is listed, shows how long it waited for the self-hosted runner. Metrics can take a while to update and leave out runs that used zero minutes, so very short or cancelled runs may not appear; step 4 below gives the same timings from the API.
5. If your plan does not show these pages, open any finished run of **Docs check** in `org-handbook` instead. The run summary shows the total duration, and each job shows when it started.

## 4. Inspect runs from the command line

1. Open a Codespace on `platform-workflows` (**Code > Codespaces > Create codespace on main**), or reuse a stopped one.
2. List the recent runs:

```bash
gh run list -R <org>/platform-workflows --limit 5
```

Expected output: rows for `Queue test` with status `cancelled` and `Runner test` with `success`, each with its event, branch and age.

3. View the cancelled run (the first command finds its ID):

```bash
id=$(gh run list -R <org>/platform-workflows --workflow "Queue test" --limit 1 --json databaseId --jq '.[0].databaseId')
gh run view "$id" -R <org>/platform-workflows
```

Expected output: the run marked cancelled and the `stuck` job with no steps run.

4. Compare queue and start times for the jobs of the `Runner test` run:

```bash
rid=$(gh run list -R <org>/platform-workflows --workflow "Runner test" --limit 1 --json databaseId --jq '.[0].databaseId')
gh api repos/<org>/platform-workflows/actions/runs/$rid/jobs --jq '.jobs[] | {name, runner_name, created_at, started_at, completed_at}'
```

Expected output: one job, `where`, with `runner_name` `codespace-lab`. The gap between `created_at` and `started_at` is its queue time; the gap between `started_at` and `completed_at` is its run time.

## Check your work

- You saw the **Waiting for a runner to pick up this job** message on the `stuck` job and cancelled the run.
- You found job time and queue time for your workflows in **Insights > Actions Performance Metrics**, or, if your plan does not show it, in the run summary and the `jobs` API output.
- You can name the one setting you would change to let the `stuck` job run (its labels, or a runner with the `missing-label` label).

## Clean up

1. In `platform-workflows`, open `.github/workflows/queue-test.yml`, select **...** then **Delete file**, and commit to `main`.
2. Keep `platform-workflows` and its other workflows.
3. Stop the Codespace: **Code > Codespaces**, then **...** next to it and **Stop codespace**.
