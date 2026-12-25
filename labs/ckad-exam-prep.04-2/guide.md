# Lab: When Jobs fail: backoff limits, deadlines, restart policies, a Pod failure policy and a stuck CronJob

**Goal:** see every way a Job ends badly and read the reason from its status: retries used up (`BackoffLimitExceeded`), out of time (`DeadlineExceeded`), restarts in place with `restartPolicy: OnFailure`, an exit code that fails the Job at once through a `podFailurePolicy`, and a CronJob that runs nothing because it is suspended.

**Where and cost:** your own computer, on the kind cluster from lab 01-1. Free. About 25 minutes.

**Before you start:** do the lab "Pick and build the right workload for four requirements" first (it covers completions, parallelism and CronJob schedules). Continue on the `ckad` cluster with the `k` alias, then:

```bash
mkdir -p ~/ckad/lab04b && cd ~/ckad/lab04b
k create namespace jobs-lab
k config set-context --current --namespace=jobs-lab
```

## Step 1: Retries used up

1. A Job whose container always fails, with `restartPolicy: Never` and two retries:

   ```bash
   k create job flaky --image=busybox:1.37 $do -- sh -c 'echo trying; exit 1' > flaky.yaml
   sed -i 's/^spec:/spec:\n  backoffLimit: 2/' flaky.yaml
   grep -A1 '^spec:' flaky.yaml
   k apply -f flaky.yaml
   k get pods -l job-name=flaky -w
   ```

   `backoffLimit: 2` sits under the Job's `spec`. `kubectl create job` already sets `restartPolicy: Never`. You see three Pods appear one after another, each ending in `Error`, with growing pauses between them (10 s, 20 s, ...: the back-off). Press **Ctrl+C** when the third one has failed.
2. Read why the Job stopped:

   ```bash
   k get job flaky
   k get job flaky -o jsonpath='{.status.conditions[?(@.type=="Failed")].reason}{"\n"}'
   k describe job flaky | tail -5
   ```

   STATUS `Failed`, and the reason `BackoffLimitExceeded`; the events say the Job has reached the specified backoff limit. One first try plus two retries: three failed Pods, all kept so you can read their logs (`k logs <pod>`).

## Step 2: Out of time

3. A Job that would take a minute, with a 15-second deadline:

   ```bash
   k create job slow --image=busybox:1.37 $do -- sleep 60 > slow.yaml
   sed -i 's/^spec:/spec:\n  activeDeadlineSeconds: 15/' slow.yaml
   k apply -f slow.yaml
   k wait --for=condition=Failed job/slow --timeout=90s
   k get job slow -o jsonpath='{.status.conditions[?(@.type=="Failed")].reason}{"\n"}'
   k get pods -l job-name=slow
   ```

   `job.batch/slow condition met` after about 45 seconds, and the reason is `DeadlineExceeded`. At 15 seconds the Job controller adds a `FailureTarget` condition and kills the Pod; you may see it `Terminating` for up to 30 seconds, because `sleep` ignores the stop signal. `Failed` is added only once the Pod is gone. `activeDeadlineSeconds` counts the Job's whole life, retries included, and wins over `backoffLimit`.

## Step 3: OnFailure restarts the container, not the Pod

4. Run the failing command with `restartPolicy: OnFailure`:

   ```bash
   sed 's/name: flaky/name: flaky-inplace/; s/restartPolicy: Never/restartPolicy: OnFailure/; s/backoffLimit: 2/backoffLimit: 5/' flaky.yaml > inplace.yaml
   k apply -f inplace.yaml
   k get pods -l job-name=flaky-inplace -w
   ```

   One Pod, with RESTARTS climbing (and `CrashLoopBackOff` between tries), instead of a new Pod each time. Press **Ctrl+C** after a minute. Container restarts count toward `backoffLimit` too: once they reach it, the Job is marked `Failed` with `BackoffLimitExceeded` and its Pod is stopped and removed, so `k get pods` may already show nothing. While it runs, `k logs <pod> --previous` shows only the attempt before the current one. Use `Never` when you want every failed attempt kept for debugging.

## Step 4: A Pod failure policy

5. Some exit codes mean "retrying won't help", such as a bad configuration. A `podFailurePolicy` can fail the Job at the first such exit. Save `policy.yaml`:

   ```yaml
   apiVersion: batch/v1
   kind: Job
   metadata:
     name: config-check
   spec:
     backoffLimit: 6
     podFailurePolicy:
       rules:
       - action: FailJob
         onExitCodes:
           containerName: check
           operator: In
           values: [42]
     template:
       spec:
         restartPolicy: Never
         containers:
         - name: check
           image: busybox:1.37
           command: ["sh", "-c", "echo config invalid; exit 42"]
   ```

   Then:

   ```bash
   k apply -f policy.yaml
   sleep 15
   k get pods -l job-name=config-check
   k get job config-check -o jsonpath='{.status.conditions[?(@.type=="Failed")].reason}{"\n"}'
   ```

   Only one Pod, and the reason is `PodFailurePolicy`, although `backoffLimit` allowed six retries. A `podFailurePolicy` needs `restartPolicy: Never`. Other actions are `Ignore` (don't count the failure, useful when a node is drained), `Count` (the normal behaviour) and `FailIndex` (Indexed Jobs with `backoffLimitPerIndex`).

## Step 5: A CronJob that runs nothing

6. Create a CronJob that runs every minute, then suspend it:

   ```bash
   k create cronjob tick --image=busybox:1.37 --schedule='*/1 * * * *' -- date
   k patch cronjob tick -p '{"spec":{"suspend":true}}'
   sleep 70
   k get cronjob tick
   k get jobs
   ```

   SUSPEND is `True` and no new `tick-...` Job appears (if one started in the seconds before your patch, it's the only one): a suspended CronJob keeps its schedule but creates nothing. An exam task that says "the CronJob doesn't run" often has this, a wrong schedule, or `startingDeadlineSeconds` too short.
7. Resume it and watch a run start at the next minute:

   ```bash
   k patch cronjob tick -p '{"spec":{"suspend":false}}'
   k get jobs -w
   ```

   A Job `tick-<number>` appears at once for the run it missed while suspended (or at the next minute), and completes. Press **Ctrl+C**. `k get cronjob tick` now shows a LAST SCHEDULE time.

## Check your work

```bash
for j in flaky slow config-check; do echo "$j: $(k get job $j -o jsonpath='{.status.conditions[?(@.type=="Failed")].reason}')"; done
k get cronjob tick -o jsonpath='{.spec.suspend} {.status.lastScheduleTime}{"\n"}'
```

You get `flaky: BackoffLimitExceeded`, `slow: DeadlineExceeded`, `config-check: PodFailurePolicy`, and `false` with a time for `tick`.

## Clean up

```bash
k delete namespace jobs-lab
k config set-context --current --namespace=default
cd ~ && rm -r ~/ckad/lab04b
```

## Troubleshooting

- **`sed` didn't add the field.** Check the file has a line that is exactly `spec:` at the start (the Job's), and look with `grep -n -A1 '^spec:' flaky.yaml`. On macOS, use `gsed` or add the line by hand with vim.
- **`flaky` is still running after a minute.** The back-off waits grow; three tries take about 40 seconds or more. Wait and check again.
- **No `tick` Job appears after resuming.** Wait up to two minutes for the next full minute, and check the schedule with `k get cronjob tick`.
