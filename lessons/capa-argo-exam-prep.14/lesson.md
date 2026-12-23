# CronWorkflow: scheduled workflows

Every night at two o'clock, a data job has to load the day's orders into a report. Most nights it takes twenty minutes. One night the source system is slow and the job is still running when the next night's run is due. Should the new run start anyway, wait, or replace the old one? A **CronWorkflow** runs a workflow on a schedule, and it lets you answer that question in one field.

## What a CronWorkflow is

A CronWorkflow is an Argo Workflows resource that creates a new Workflow each time its schedule fires. It is modelled on the Kubernetes CronJob, and many of its options have the same names. In short: CronWorkflow = Workflow spec + schedule options.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: CronWorkflow
metadata:
  name: nightly-orders
  namespace: argo
spec:
  schedules:
  - "0 2 * * *"                  # 02:00 every day
  timezone: "Asia/Kolkata"
  concurrencyPolicy: Forbid
  startingDeadlineSeconds: 300
  successfulJobsHistoryLimit: 3
  failedJobsHistoryLimit: 1
  suspend: false
  workflowSpec:
    entrypoint: load
    templates:
    - name: load
      container:
        image: busybox
        command: [sh, -c]
        args: ["echo loading orders for {{workflow.scheduledTime}}"]
```

- **`schedules`**: a list of cron expressions in standard five-field cron syntax (minute, hour, day of month, month, day of week). It must have at least one entry. Older releases used a single `schedule` string; current releases have removed it, so use the list.
- **`timezone`**: an IANA time zone name, such as `Asia/Kolkata` or `America/Los_Angeles`. Without it, the controller machine's time zone is used. Daylight saving time is taken into account.
- **`workflowSpec`**: a normal Workflow spec, the same type as `Workflow.spec`. Each run is a new Workflow named after the CronWorkflow plus a random suffix, such as `nightly-orders-x7k2p`.

## concurrencyPolicy

This field decides what happens when a run is due while an earlier run is still going:

| Value | What happens |
|---|---|
| `Allow` (default) | The new run starts. Both run at the same time. |
| `Forbid` | The new run is skipped while the old one is still running. |
| `Replace` | The old run is stopped and removed, then the new one starts. |

For the nightly orders job, `Forbid` is a good fit: you never want two loads writing the same report. `Replace` suits jobs where only the latest data matters, such as refreshing a cache.

## Other options

| Field | Default | Meaning |
|---|---|---|
| `startingDeadlineSeconds` | `0` | How long after a missed schedule time (for example, while the controller was down) a run may still start |
| `successfulJobsHistoryLimit` | `3` | How many succeeded Workflows to keep |
| `failedJobsHistoryLimit` | `1` | How many failed Workflows to keep |
| `suspend` | `false` | When `true`, no new runs are scheduled |

There is also an optional `when` expression, checked at each schedule time, and a `stopStrategy` that stops scheduling once an expression is true, for example after a number of failures.

## Managing CronWorkflows

```bash
argo cron create -n argo nightly.yaml       # create it
argo cron list -n argo                      # schedules, last run, suspended
argo cron get -n argo nightly-orders        # details, next scheduled time
argo cron suspend -n argo nightly-orders    # pause scheduling
argo cron resume -n argo nightly-orders     # start again
argo submit -n argo --from cronwf/nightly-orders   # run it now, once
argo cron delete -n argo nightly-orders
```

You can also use `kubectl get cwf`, manage CronWorkflows in the UI, or keep them in Git and sync them with Argo CD. Running one with `argo submit --from` is the quickest way to test a CronWorkflow without waiting for its schedule.

## Worked example: choosing the settings

For the nightly orders job, the choices follow from the situation:

1. **Schedule**: `"0 2 * * *"` with `timezone: "Asia/Kolkata"`, so "two o'clock" means two o'clock where the business is, not on the controller's clock.
2. **Overlap**: `Forbid`, because two loads must never write the same report. A skipped night is easier to fix than a corrupted report.
3. **Missed runs**: `startingDeadlineSeconds: 300`, so if the controller restarts at 02:03, the run still starts. After five minutes it is skipped.
4. **History**: the defaults keep three good runs and one failed run, which is enough to compare tonight with last night.

## Typical uses

- Nightly data loads and transformations.
- Daily or weekly reports.
- Clean-up jobs, such as deleting old files or temporary resources.

## Try it

You need Argo Workflows in the `argo` namespace from the earlier labs.

1. Save the example as `nightly.yaml`, but set the schedule to `"* * * * *"` (every minute) so you don't have to wait.
2. Create it: `argo cron create -n argo nightly.yaml`.
3. After two minutes, run `argo cron list -n argo` and `argo list -n argo`.
4. Run `argo cron suspend -n argo nightly-orders` and see that new runs stop.
5. Clean up: `argo cron delete -n argo nightly-orders` and `argo delete -n argo --all`.

## Exam tips

- `concurrencyPolicy` values are `Allow` (default), `Forbid` (skip the new run) and `Replace` (stop the old run, start the new one).
- Current CronWorkflows use `schedules`, a list of cron expressions; the single `schedule` field is gone.
- `workflowSpec` holds an ordinary Workflow spec.
- History limits default to 3 succeeded and 1 failed; `suspend: true` pauses scheduling.

## Key terms

- **CronWorkflow**: a resource that creates a Workflow on a cron schedule.
- **schedules**: the list of cron expressions that trigger runs.
- **concurrencyPolicy**: what to do when a run is due while another is still running.
- **startingDeadlineSeconds**: the grace period for starting a missed run.
- **workflowSpec**: the Workflow spec each run is created from.
