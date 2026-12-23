# Lab: Pick and build the right workload for four requirements

**Goal:** match four requirements to the right workload and build each one: something on every worker node (a DaemonSet), a fixed batch of numbered work items (an indexed Job), and a scheduled task in a named time zone (a CronJob), and the fourth: run the scheduled task once on demand, as exam tasks often ask.

**Where and cost:** your own computer, on the kind cluster from lab 01-1. Free. About 20 minutes.

**Before you start:** continue on the `ckad` kind cluster from lab 01-1. Then set up a namespace and folder:

```bash
mkdir -p ~/ckad/lab04 && cd ~/ckad/lab04
k create namespace workloads-lab
k config set-context --current --namespace=workloads-lab
```

## Step 1: A log agent on every worker node (DaemonSet)

There is no `kubectl create daemonset`, so the quick route is to write it from a template. Save this as `ds.yaml`:

```yaml
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: log-agent
spec:
  selector:
    matchLabels:
      app: log-agent
  template:
    metadata:
      labels:
        app: log-agent
    spec:
      containers:
      - name: agent
        image: busybox:1.37
        command: ["sh", "-c", "while true; do echo log agent on $NODE_NAME; sleep 30; done"]
        env:
        - name: NODE_NAME
          valueFrom:
            fieldRef:
              fieldPath: spec.nodeName
```

Apply and check where the Pods landed:

```bash
k apply -f ds.yaml
k get ds log-agent
k get pods -l app=log-agent -o wide
k logs -l app=log-agent
```

DESIRED and READY are `2`, and the NODE column shows `ckad-worker` and `ckad-worker2`. The control-plane node carries the taint `node-role.kubernetes.io/control-plane:NoSchedule`, and this DaemonSet adds no toleration, so it is skipped. The logs print `log agent on ckad-worker` and `log agent on ckad-worker2`, taken from the downward API.

## Step 2: An indexed Job with six completions

Save this as `job.yaml`:

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: counter
spec:
  completions: 6
  parallelism: 2
  completionMode: Indexed
  backoffLimit: 2
  ttlSecondsAfterFinished: 120
  template:
    spec:
      restartPolicy: Never
      containers:
      - name: worker
        image: busybox:1.37
        command: ["sh", "-c", "echo processing item $JOB_COMPLETION_INDEX; sleep 5"]
```

- `completionMode: Indexed` gives each Pod a number from 0 to 5 in the variable `JOB_COMPLETION_INDEX`.
- `parallelism: 2` runs two at a time; `backoffLimit: 2` fails the Job after two retries.
- `ttlSecondsAfterFinished: 120` deletes the Job and its Pods two minutes after it finishes, so do the checks below promptly.

Apply and watch:

```bash
k apply -f job.yaml
k get job counter -w
```

COMPLETIONS climbs from `0/6` to `6/6` in about 20 seconds, two Pods at a time. Press Ctrl+C. Then read the log of each index:

```bash
for i in 0 1 2 3 4 5; do
  k logs -l batch.kubernetes.io/job-name=counter,batch.kubernetes.io/job-completion-index=$i
done
```

You see six lines, `processing item 0` to `processing item 5`. If the TTL has already removed the Job, apply `job.yaml` again and repeat.

## Step 3: A CronJob in the Asia/Kolkata time zone

Generate the skeleton, then add the fields `kubectl create cronjob` has no flags for:

```bash
k create cronjob report --image=busybox:1.37 --schedule="*/5 * * * *" $do -- sh -c 'date; echo report done' > cj.yaml
```

Edit `cj.yaml` so the `spec` looks like this (the complete file is shown):

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: report
spec:
  schedule: "*/5 * * * *"
  timeZone: Asia/Kolkata
  concurrencyPolicy: Forbid
  successfulJobsHistoryLimit: 2
  jobTemplate:
    metadata:
      name: report
    spec:
      template:
        spec:
          restartPolicy: OnFailure
          containers:
          - name: report
            image: busybox:1.37
            command: ["sh", "-c", "date; echo report done"]
```

- `timeZone` takes an IANA name; without it the schedule follows the time zone of the kube-controller-manager.
- `concurrencyPolicy: Forbid` skips a run if the previous one is still going.
- `successfulJobsHistoryLimit: 2` keeps only the last two finished Jobs.

```bash
k apply -f cj.yaml
k get cronjob report
```

The output shows the schedule, the time zone `Asia/Kolkata` and `SUSPEND False`.

## Step 4: Run the CronJob now

Tasks often ask you to test a CronJob without waiting for the schedule. Create a Job from its template:

```bash
k create job report-now --from=cronjob/report
k wait --for=condition=complete job/report-now --timeout=60s
k logs job/report-now
```

`k wait` prints `job.batch/report-now condition met`, and the logs show the date and `report done`.

## Check your work

```bash
k get ds log-agent
k get job counter
k get job report-now
```

- The DaemonSet shows `2` desired and `2` ready, one Pod per worker node.
- `counter` shows `6/6` completions (within two minutes of finishing), and the loop in Step 2 printed logs for indexes 0 to 5.
- `report-now` shows `1/1` completions.

## Clean up

```bash
k delete ds log-agent
k delete job counter report-now --ignore-not-found
k delete cronjob report
k delete namespace workloads-lab
k config set-context --current --namespace=default
```

Keep the `ckad` cluster for the next lab.
