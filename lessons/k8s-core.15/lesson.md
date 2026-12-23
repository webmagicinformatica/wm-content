# Jobs and CronJobs: run-to-completion and scheduled work

A database migration has to run once before a release. A report has to be built every night at half past two. Thousands of images need resizing, and you'd like several workers at once. None of these should run forever, so a Deployment is the wrong tool: it would restart them the moment they finish. Kubernetes has two controllers for work that ends: the **Job** and the **CronJob**.

Think of a Job as a to-do item that's done when it's ticked off, and a CronJob as the recurring reminder that creates that item every morning.

## Jobs

A Job creates Pods and tracks them until a given number **complete successfully**, meaning their containers exit with code 0. Then the Job is marked Complete and creates no more Pods.

- The Pod template's `restartPolicy` must be **OnFailure** (restart the container in the same Pod) or **Never** (start a new Pod instead). `Always`, the default for Pods, isn't allowed.
- `completions`: how many successful Pods the Job needs (default 1).
- `parallelism`: how many Pods may run at the same time (default 1).

With `completions: 6` and `parallelism: 3`, three Pods run, and as each one succeeds another starts, until six have succeeded.

### Indexed Jobs

With `completionMode: Indexed`, each Pod gets an index from 0 to completions minus 1, in the `JOB_COMPLETION_INDEX` environment variable. Each worker uses its index to pick its own slice of the work, for example shard 3 of 6. The Job is complete when every index has succeeded once.

## When things fail

| Field | What it does |
|---|---|
| `backoffLimit` | How many retries before the Job is marked Failed (default 6). Retries wait longer each time |
| `activeDeadlineSeconds` | A time limit for the whole Job; when it passes, running Pods are stopped and the Job fails |
| `podFailurePolicy` | Rules for specific failures: **FailJob** at once on an exit code that means "don't retry", **Ignore** failures caused by disruptions such as a node drain, so they don't use up retries |
| `backoffLimitPerIndex` | For Indexed Jobs: a retry limit for each index, so one bad shard doesn't use up the retries of the others |

`podFailurePolicy` needs `restartPolicy: Never`.

## Clean-up

Finished Jobs and their Pods stay in the cluster until someone deletes them, so you can read the logs. Set **`ttlSecondsAfterFinished`** and the TTL controller deletes the Job, and its Pods, that many seconds after it finishes.

## Worked example: a parallel Job

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: resize-images
spec:
  completions: 6
  parallelism: 3
  completionMode: Indexed
  backoffLimit: 4
  activeDeadlineSeconds: 600
  ttlSecondsAfterFinished: 3600
  podFailurePolicy:
    rules:
    - action: FailJob
      onExitCodes:
        containerName: worker
        operator: In
        values: [42]
    - action: Ignore
      onPodConditions:
      - type: DisruptionTarget
  template:
    spec:
      restartPolicy: Never
      containers:
      - name: worker
        image: busybox:1.37
        command: ["sh", "-c", "echo processing shard $JOB_COMPLETION_INDEX; sleep 5"]
```

Three workers run at a time, each on its own shard. Exit code 42 is this program's way of saying "bad input": retrying won't help, so the Job fails at once. A Pod evicted by a drain is retried without counting against the limit. An hour after the Job finishes, it is deleted.

## CronJobs

A CronJob creates a Job from its `jobTemplate` on a **cron schedule**: five fields for minute, hour, day of month, month and day of week. `*/5 * * * *` means every five minutes; `30 2 * * *` means 02:30 every day.

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: nightly-report
spec:
  schedule: "30 2 * * *"
  timeZone: "Asia/Kolkata"
  concurrencyPolicy: Forbid
  startingDeadlineSeconds: 300
  successfulJobsHistoryLimit: 3
  failedJobsHistoryLimit: 1
  jobTemplate:
    spec:
      backoffLimit: 2
      ttlSecondsAfterFinished: 86400
      template:
        spec:
          restartPolicy: OnFailure
          containers:
          - name: report
            image: busybox:1.37
            command: ["sh", "-c", "date; echo building the nightly report"]
```

- `timeZone`: an IANA time zone name. Without it, the schedule follows the time zone of the controller manager, which is usually UTC.
- `concurrencyPolicy`: **Allow** (default) lets runs overlap; **Forbid** skips a new run while the previous one is still going; **Replace** stops the old run and starts the new one.
- `startingDeadlineSeconds`: if a run can't start within this many seconds of its time (for example, the controller was down), it is skipped.
- History limits: how many finished Jobs to keep (defaults 3 successful, 1 failed).

## Make jobs idempotent

A Job may run a Pod more than once: after a crash, a node failure, or a retry. A CronJob may occasionally create two Jobs for one time, or skip one. So write the work to be **idempotent**: running it twice gives the same result as running it once. Use "insert if missing" rather than "insert", write output under a name derived from the date, and don't send a second email for the same report.

## Try it

You need a cluster and kubectl.

1. Save the Job above as `job.yaml`, apply it, and watch: `kubectl get pods -l job-name=resize-images -w`. Three run at a time until six have completed. Press Ctrl+C.
2. Check it: `kubectl get job resize-images` shows `6/6` completions. Read one shard's log with `kubectl logs <pod-name>`.
3. Save the CronJob as `cron.yaml` and apply it. Run it now instead of waiting: `kubectl create job report-test --from=cronjob/nightly-report`.
4. Read the result: `kubectl logs job/report-test`.
5. Clean up: `kubectl delete job resize-images report-test` and `kubectl delete cronjob nightly-report`.

## Common mistakes

- Leaving `restartPolicy` out of a Job's Pod template: the default, `Always`, is rejected.
- No `ttlSecondsAfterFinished` or history limits, so thousands of finished Pods pile up.
- Overlapping CronJob runs that both change the same data: use `Forbid` and idempotent work.
- Forgetting that a schedule without `timeZone` runs in the controller's time zone.

## Key terms

- **Job**: runs Pods until a number of them complete successfully.
- **Completions** and **parallelism**: how many must succeed, and how many may run at once.
- **Indexed Job**: a Job whose Pods each get an index for their share of the work.
- **CronJob**: creates Jobs on a cron schedule.
- **Idempotent**: safe to run more than once with the same result.
