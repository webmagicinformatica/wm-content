# Jobs in depth: completions, parallelism, backoff limits, deadlines and clean-up

A nightly task has to resize 600 images. It should run four at a time, give up on a broken image after a couple of tries, stop if it takes more than an hour, and leave nothing behind when it is done. A Deployment can't do this: it keeps Pods running forever. A **Job** runs Pods until a number of them finish successfully, and then stops.

## How a Job counts success

A Job creates Pods from its Pod template and watches them. When a Pod's containers exit with code 0, that Pod counts as one **completion**. The Job is complete when it reaches the number of completions you asked for.

| Field | What it does | Default |
|---|---|---|
| `completions` | How many Pods must succeed | 1 |
| `parallelism` | How many Pods may run at the same time | 1 |
| `completionMode` | `NonIndexed` or `Indexed` | `NonIndexed` |
| `backoffLimit` | How many failures before the Job is marked failed | 6 |
| `activeDeadlineSeconds` | Maximum run time for the whole Job | none |
| `ttlSecondsAfterFinished` | Delete the Job this long after it finishes | none |

With `completions: 6` and `parallelism: 2`, the Job runs two Pods, starts a new one each time one succeeds, and stops after six successes. If you set only `parallelism` and leave `completions` empty, the Job suits a **work queue**: the Pods pull items from a queue, and the Job is done when one Pod succeeds and the others have stopped.

## Indexed Jobs

With `completionMode: Indexed`, each Pod gets a number from 0 to `completions - 1` in the environment variable `JOB_COMPLETION_INDEX` (and in an annotation). Your code uses the number to pick its share of the work, for example file `part-3`. The Job is complete when every index has succeeded once.

## Failures and retries

The Pod template's `restartPolicy` must be `Never` or `OnFailure`; `Always` is rejected for a Job.

- `Never`: a failed container makes the Pod fail, and the Job creates a **new Pod**. You can read the failed Pods' logs afterwards.
- `OnFailure`: the kubelet **restarts the container** in the same Pod. Fewer Pods, but the old logs are replaced.

Either way, failures count toward `backoffLimit`. The Job waits longer between retries each time (an exponential back-off), and when the count passes the limit it marks the Job `Failed` and stops its Pods. For an Indexed Job, `backoffLimitPerIndex` gives each index its own retry budget, so one bad index doesn't fail all the others. A `podFailurePolicy` can end the Job at once when a container exits with a known code, for example a code that means "bad input, retrying won't help".

## Deadlines and clean-up

`activeDeadlineSeconds` limits the whole Job, however many retries are left. When the time is up, the Job's Pods are stopped and the Job fails with the reason `DeadlineExceeded`. It wins over `backoffLimit`.

A finished Job and its Pods stay in the cluster so you can read their logs. `ttlSecondsAfterFinished: 300` lets the cluster delete the Job and its Pods five minutes after it completes or fails. Without it, you delete finished Jobs yourself.

## A worked example

Generate a Job imperatively, then add the fields that `kubectl create job` has no flags for:

```bash
kubectl create job pi --image=perl:5.34.0 --dry-run=client -o yaml \
  -- perl -Mbignum=bpi -wle 'print bpi(200)' > pi.yaml
```

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: pi
spec:
  completions: 6
  parallelism: 2
  backoffLimit: 2
  activeDeadlineSeconds: 600
  ttlSecondsAfterFinished: 300
  template:
    spec:
      restartPolicy: Never
      containers:
      - name: pi
        image: perl:5.34.0
        command: ["perl", "-Mbignum=bpi", "-wle", "print bpi(200)"]
```

```bash
kubectl apply -f pi.yaml
kubectl get job pi -w                                  # COMPLETIONS goes 0/6, 2/6 ... 6/6
kubectl wait --for=condition=complete job/pi --timeout=300s
kubectl logs job/pi                                    # the output of one of its Pods
```

`kubectl get pods -l job-name=pi` lists the Job's Pods, because every Pod gets the `job-name` label.

## Try it

1. Generate the `pi` Job above with `--dry-run=client -o yaml` and add `completions: 4`, `parallelism: 2` and `backoffLimit: 2`.
2. Apply it and watch `kubectl get pods -l job-name=pi -w`: two Pods run at a time.
3. Run `kubectl describe job pi` and read the `Pods Statuses` line.
4. Change the image to `perl:does-not-exist` in a copy named `pi-bad` with `restartPolicy: Never` and `activeDeadlineSeconds: 60`, apply it, and read its condition after a minute with `kubectl get job pi-bad -o jsonpath='{.status.conditions[*].reason}'`.
5. Clean up: `kubectl delete job pi pi-bad`.

## Exam tips

- `kubectl create job` has no flags for `completions`, `parallelism` or `backoffLimit`: generate YAML with `--dry-run=client -o yaml`, then add them under `spec`, not under `template.spec`.
- `restartPolicy` lives in the Pod template and must be `Never` or `OnFailure`.
- `activeDeadlineSeconds` on the Job limits the whole Job; the same field on the Pod spec limits only one Pod.
- Verify with `kubectl get job` (the COMPLETIONS column) and `kubectl logs job/<name>`.

## Key terms

- **Completion**: a Pod of the Job that exited successfully.
- **Parallelism**: how many of the Job's Pods may run at once.
- **Indexed Job**: a Job whose Pods each get a number in `JOB_COMPLETION_INDEX`.
- **backoffLimit**: how many failures the Job tolerates before it is marked failed.
- **ttlSecondsAfterFinished**: how long a finished Job stays before the cluster deletes it.
