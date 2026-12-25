# Lab: Run a batch task on a schedule with Cloud Run jobs and Cloud Scheduler

**Goal:** run work that has a start and an end, not a web server. You create a Cloud Run job with parallel tasks and retries, run it by hand, then trigger it every 15 minutes with Cloud Scheduler through a service account that may only run that job.

**Where and cost:** your `ace-lab` project, in Cloud Shell and the console. About 25 minutes. Cloud Run's free tier covers the short job runs, and Cloud Scheduler includes three free jobs per billing account each month. This lab normally costs nothing. Delete the scheduler job at the end so it stops running.

**Before you start:** watch the lesson "Event-driven apps: Cloud Run functions, Cloud Run jobs, Pub/Sub and Eventarc". Continue in the project from the first lab, with the Cloud Run API enabled.

## Step 1: Create a job with parallel tasks

The sample job container sleeps for a few seconds and can fail on purpose, which is useful for seeing retries. `FAIL_RATE=0.3` makes each task attempt fail 30% of the time.

```bash
export PROJECT_ID=$(gcloud config get-value project)
export REGION=us-central1
gcloud run jobs create nightly-report --region=$REGION \
  --image=us-docker.pkg.dev/cloudrun/container/job:latest \
  --tasks=3 --parallelism=3 --max-retries=3 --task-timeout=5m \
  --set-env-vars=SLEEP_MS=5000,FAIL_RATE=0.3
```

The command prints `Job [nightly-report] has successfully been created.` `--tasks=3` splits the work into three tasks; each task sees its index in the `CLOUD_RUN_TASK_INDEX` variable, so real code can process one part of the data each.

## Step 2: Run it by hand and read the result

```bash
gcloud run jobs execute nightly-report --region=$REGION --wait
```

The command ends with `Execution [nightly-report-xxxxx] has successfully completed.` If a task failed more than three times, the execution fails instead; run it again.

Look at the attempts:

```bash
gcloud run jobs executions list --job=nightly-report --region=$REGION
```

You see the execution with `3/3` tasks complete. In the console, open **Cloud Run > Jobs > nightly-report**, select the execution and open the **Tasks** tab: some tasks may show more than one attempt. That is `--max-retries` absorbing the random failures.

## Step 3: Create an identity for the scheduler

Cloud Scheduler calls the Cloud Run Admin API to start the job. It needs an identity that may run this job and nothing else.

```bash
gcloud services enable cloudscheduler.googleapis.com
gcloud iam service-accounts create report-scheduler --display-name="Starts nightly-report"
export SCHED_SA=report-scheduler@${PROJECT_ID}.iam.gserviceaccount.com
gcloud run jobs add-iam-policy-binding nightly-report --region=$REGION \
  --member="serviceAccount:${SCHED_SA}" --role=roles/run.invoker
```

**Cloud Run Invoker** on the job lets the account run it. It is granted on the job, so the account can't start any other job or service.

## Step 4: Schedule the job

Create a scheduler job that runs every 15 minutes and calls the job's `run` method:

```bash
gcloud scheduler jobs create http nightly-report-trigger --location=$REGION \
  --schedule="*/15 * * * *" --time-zone="Etc/UTC" \
  --uri="https://run.googleapis.com/v2/projects/${PROJECT_ID}/locations/${REGION}/jobs/nightly-report:run" \
  --http-method=POST \
  --oauth-service-account-email=$SCHED_SA
```

The output shows the scheduler job with state `ENABLED`. The schedule uses cron syntax: minute, hour, day of month, month, day of week. A real nightly report would use `0 2 * * *` for 02:00.

Don't wait 15 minutes: force a run now and check that it started a new execution:

```bash
gcloud scheduler jobs run nightly-report-trigger --location=$REGION
sleep 60
gcloud run jobs executions list --job=nightly-report --region=$REGION --limit=2
```

A second execution appears, started by the scheduler. In **Cloud Scheduler**, the job's **Last run** shows **Success**.

**UI alternative:** on the job's page in Cloud Run, the **Triggers** tab has **Add scheduler trigger**, which creates the same thing.

## Step 5: Pause it

Pause the schedule, as you would during a maintenance window:

```bash
gcloud scheduler jobs pause nightly-report-trigger --location=$REGION
gcloud scheduler jobs describe nightly-report-trigger --location=$REGION --format="value(state)"
```

The state is `PAUSED`. Write down for your notes when you would choose a Cloud Run job (a batch task that ends) over a Cloud Run service (handles requests) or a Cloud Run function (reacts to one event).

## Check your work

- `gcloud run jobs executions list` shows at least two executions, one started by the scheduler.
- `report-scheduler` has **Cloud Run Invoker** on `nightly-report` only.
- The scheduler job is `PAUSED`.

## Clean up

```bash
gcloud scheduler jobs delete nightly-report-trigger --location=$REGION --quiet
gcloud run jobs delete nightly-report --region=$REGION --quiet
gcloud iam service-accounts delete $SCHED_SA --quiet
```

## Troubleshooting

- **The scheduler run shows `PERMISSION_DENIED` in its log.** The invoker binding is missing, or the scheduler job uses another service account. Check with `gcloud run jobs get-iam-policy nightly-report --region=$REGION`.
- **The scheduler run shows `404`.** Check the URI: it must name your project id, region and job name, and end with `:run`.
- **The execution fails every time.** With `FAIL_RATE=0.3` and three retries, failure is rare. Check the task logs in the execution's **Logs** tab; set `--update-env-vars=FAIL_RATE=0` with `gcloud run jobs update` to remove the random failures.
