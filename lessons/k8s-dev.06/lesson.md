# CronJobs in depth: schedules, time zones, concurrency policy and history limits

A report must be built every night at 2 in the morning, India time. Some nights the report runs long. What should happen when the next run is due and the last one is still going? And how many old runs should stay around for you to read? A **CronJob** answers all of this with a handful of fields.

## What a CronJob does

A CronJob creates a **Job** on a schedule. The Job then creates the Pods that do the work, exactly as any Job does, so everything you know about `completions`, `backoffLimit` and `activeDeadlineSeconds` still applies: those settings live in the CronJob's `jobTemplate`.

```bash
kubectl create cronjob report --image=busybox:1.37 --schedule='0 2 * * *' \
  -- sh -c 'date; echo building report'
```

Each Job the CronJob creates is named after it, with a number added that comes from the scheduled time, for example `report-29012345`. Its Pods get the Job's name plus a random suffix, so `kubectl get jobs` and `kubectl get pods` show the history of runs at a glance.

## The schedule

`schedule` uses the five cron fields: minute, hour, day of month, month and day of week.

| Schedule | Meaning |
|---|---|
| `*/5 * * * *` | Every 5 minutes |
| `0 2 * * *` | Every day at 02:00 |
| `30 9 * * 1-5` | 09:30, Monday to Friday |
| `0 0 1 * *` | Midnight on the first of each month |
| `@hourly`, `@daily`, `@weekly` | Macros for common schedules |

By default the schedule is read in the time zone of the controller manager, which is often UTC. Set `timeZone` to an IANA time zone name to make the times mean what you expect:

```yaml
spec:
  schedule: "0 2 * * *"
  timeZone: "Asia/Kolkata"
```

Don't put `CRON_TZ=` or `TZ=` inside `schedule`: the API rejects it. Use the `timeZone` field.

## When runs overlap: concurrencyPolicy

| Value | When the next run is due and the last is still running |
|---|---|
| `Allow` (default) | Start another Job; both run |
| `Forbid` | Skip this run; the running Job continues |
| `Replace` | Stop the running Job and start a new one |

Use `Forbid` for work that must not run twice at once (a backup that locks a database). Use `Replace` when only the newest run matters (a cache refresh).

`Allow` is the default, so if you don't think about overlaps you get them: a slow run plus the next one, both writing the same files or the same table. Decide on purpose. If a run sometimes takes longer than the gap between runs, either set `Forbid` or `Replace`, or set `activeDeadlineSeconds` in the job template so a run can never last longer than the gap.

## Missed runs, pausing and history

- `startingDeadlineSeconds`: if a run could not start on time (the controller was down, or a run was skipped), it may still start within this many seconds; after that it is counted as missed.
- `suspend: true` pauses the CronJob: no new Jobs start, running ones continue. Set it back to `false` to resume.
- `successfulJobsHistoryLimit` (default 3) and `failedJobsHistoryLimit` (default 1) say how many finished Jobs to keep. Older ones are deleted with their Pods.

## A worked example

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: report
spec:
  schedule: "0 2 * * *"
  timeZone: "Asia/Kolkata"
  concurrencyPolicy: Forbid
  startingDeadlineSeconds: 300
  successfulJobsHistoryLimit: 2
  failedJobsHistoryLimit: 1
  jobTemplate:
    spec:
      backoffLimit: 2
      activeDeadlineSeconds: 3600
      template:
        spec:
          restartPolicy: OnFailure
          containers:
          - name: report
            image: busybox:1.37
            command: ["sh", "-c", "date; echo building report"]
```

You don't want to wait until 2 a.m. to test it. Create a Job from the CronJob's template now:

```bash
kubectl create job report-test --from=cronjob/report
kubectl logs job/report-test
kubectl get cronjob report          # SCHEDULE, TIMEZONE, SUSPEND, ACTIVE, LAST SCHEDULE
```

## Reading a CronJob's status

`kubectl get cronjob report` shows the schedule, the time zone, whether it is suspended, how many Jobs are active now and when it last ran. `kubectl describe cronjob report` adds the events: each Job it created, and a warning when a run was missed or skipped because of `Forbid`. When a scheduled run never seems to happen, check these in order: is `suspend` true, is the time zone what you think, and does the schedule mean what you think (a common slip is swapping the minute and hour fields).

## Try it

1. Create a CronJob `tick` with `kubectl create cronjob tick --image=busybox:1.37 --schedule='*/1 * * * *' -- date`.
2. Edit it with `kubectl edit cronjob tick` to add `timeZone: "Asia/Kolkata"`, `concurrencyPolicy: Forbid` and `successfulJobsHistoryLimit: 2`.
3. Wait three minutes and run `kubectl get jobs`: only the two newest successful Jobs remain.
4. Run `kubectl create job tick-now --from=cronjob/tick` and read its logs.
5. Pause it with `kubectl patch cronjob tick -p '{"spec":{"suspend":true}}'`.
6. Clean up: `kubectl delete cronjob tick` and `kubectl delete job tick-now`.

## Exam tips

- `kubectl create cronjob` takes `--schedule` and the command after `--`; add `timeZone`, `concurrencyPolicy` and the history limits by editing the generated YAML.
- Job settings such as `backoffLimit` and `activeDeadlineSeconds` go under `spec.jobTemplate.spec`, and `restartPolicy` under `spec.jobTemplate.spec.template.spec`.
- Quote the schedule in YAML and in the shell: `'0 2 * * *'`.
- To prove a CronJob works without waiting, use `kubectl create job <name> --from=cronjob/<cronjob>`.

## Key terms

- **CronJob**: creates a Job on a cron schedule.
- **timeZone**: the IANA time zone the schedule is read in.
- **concurrencyPolicy**: Allow, Forbid or Replace when runs overlap.
- **startingDeadlineSeconds**: how late a missed run may still start.
- **History limits**: how many successful and failed Jobs are kept.
