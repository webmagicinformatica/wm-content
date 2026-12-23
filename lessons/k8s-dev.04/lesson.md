# Choosing the right workload: Deployment, StatefulSet, DaemonSet, Job or CronJob

Five requests arrive on the same morning: run the shop's web API with four replicas; run a log collector on every node; run a three-member database cluster where each member keeps its own data; resize yesterday's uploads once; and send a summary email every weekday at nine. Each one needs a different Kubernetes workload resource. Picking the right one is half the work, and requirements usually contain the clue words that tell you which.

## The five workload resources

| Resource | Use it for | Key behaviour |
|---|---|---|
| **Deployment** | Stateless apps: web servers, APIs, workers | Keeps N identical, interchangeable Pods; rolling updates and rollbacks |
| **StatefulSet** | Apps where each replica has an identity and its own data | Stable names (`db-0`, `db-1`), ordered start, one volume per replica from `volumeClaimTemplates`, a headless Service for stable DNS |
| **DaemonSet** | Node agents | One Pod on every node (or every node that matches a selector), added automatically when a node joins |
| **Job** | Work that finishes | Runs Pods until a number succeed; retries failures |
| **CronJob** | Work that finishes, on a schedule | Creates a Job at each scheduled time |

A **bare Pod**, created on its own, has none of these controllers behind it. If it fails or its node disappears, nothing recreates it. Use bare Pods for quick experiments and debugging, not for anything that must keep running.

## Clue words in a requirement

| The requirement says | Choose |
|---|---|
| "replicas", "scale to", "rolling update", "stateless" | Deployment |
| "stable network identity", "each replica its own volume", "ordered", "database cluster" | StatefulSet |
| "on every node", "one per node", "node agent", "log collector", "monitoring agent" | DaemonSet |
| "once", "until it completes", "batch", "migration" | Job |
| "every night", "every hour", "on a schedule", "at 09:00 on weekdays" | CronJob |

## Edge cases worth knowing

- A DaemonSet can run on only some nodes: add a `nodeSelector` (or node affinity) to its Pod template, for example to run a GPU driver only on GPU nodes.
- Control plane nodes usually carry a taint such as `node-role.kubernetes.io/control-plane:NoSchedule`. A DaemonSet skips them unless its Pods have a matching toleration.
- A StatefulSet needs a **headless Service** (`clusterIP: None`) named in its `serviceName`. Each replica then gets a stable DNS name such as `db-0.db.<namespace>.svc.cluster.local`.
- Jobs and CronJobs need `restartPolicy: Never` or `OnFailure` in the Pod template.

## Why not the others

- A Deployment **could** run a log collector with as many replicas as nodes, but the scheduler may put two on one node and none on another, and a new node gets nothing. A DaemonSet guarantees exactly one per node.
- A Deployment with a PersistentVolumeClaim gives **every** replica the **same** claim. A StatefulSet gives each replica its **own** claim and keeps it when the Pod is replaced.
- A Deployment running a one-time task restarts the container when it exits, forever, because Deployments expect Pods to keep running (`restartPolicy: Always`). A Job expects them to finish.
- A Job started by hand every night is a chore that will be forgotten. A CronJob does it on time.

## A worked example

The five requests from the start become:

```bash
k create deployment api --image=nginx:1.27 --replicas=4
k create job resize --image=busybox:1.37 -- sh -c 'echo resizing'
k create cronjob summary --image=busybox:1.37 --schedule='0 9 * * 1-5' -- sh -c 'echo summary'
```

There is no `kubectl create` generator for a DaemonSet or a StatefulSet. A quick way is to generate a Deployment and change it:

```bash
k create deployment logs --image=busybox:1.37 $do > logs.yaml
```

In `logs.yaml`, change `kind: Deployment` to `kind: DaemonSet`, and delete `replicas`, `strategy` and `status`. For a StatefulSet, the docs' StatefulSet page has a complete example with a headless Service and `volumeClaimTemplates`; copy it and change the names.

## Try it

1. Generate a Deployment `node-agent` with `$do` into a file, turn it into a DaemonSet as above, and add a command `sleep 3600`.
2. Apply it and run `kubectl get pods -o wide -l app=node-agent`: one Pod per worker node (on kind, the control-plane node is skipped because of its taint).
3. Create a Job and a CronJob with the commands above and check `kubectl get jobs,cronjobs`.
4. Clean up: `kubectl delete ds node-agent`, `kubectl delete job resize`, `kubectl delete cronjob summary`.

## Exam tips

- Underline the clue words in the task first: "every node", "once", "schedule", "replicas", "own storage".
- DaemonSets and StatefulSets have no `kubectl create` generator: convert a generated Deployment, or copy the docs example.
- When converting to a DaemonSet, remove `replicas` and `strategy` (a DaemonSet uses `updateStrategy` instead).
- Check the result with `kubectl get <kind>` and the columns it shows (DESIRED and CURRENT for a DaemonSet, COMPLETIONS for a Job).

## Key terms

- **Workload resource**: a controller that creates and manages Pods for you.
- **Stateless**: any replica can serve any request; no data is tied to one replica.
- **volumeClaimTemplates**: the StatefulSet field that gives each replica its own PersistentVolumeClaim.
- **Bare Pod**: a Pod with no controller; nothing recreates it.
