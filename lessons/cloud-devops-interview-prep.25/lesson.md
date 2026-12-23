# Scenario: a pod in CrashLoopBackOff or stuck Pending

"You deploy a new version and the pods never become ready. One shows CrashLoopBackOff, another sits in Pending. How do you find out why?" Kubernetes interviews almost always include a question like this. The good news is that the answer uses three `kubectl` commands, in the same order every time: **get**, **describe**, **logs**.

## Step 1: `kubectl get pods`, read the status

```bash
kubectl get pods
```

```text
NAME                        READY   STATUS             RESTARTS      AGE
shop-app-7d9f8b6c4d-x2lqp   0/1     CrashLoopBackOff   5 (40s ago)   4m
shop-app-7d9f8b6c4d-p8wzt   0/1     Pending            0             4m
```

The `STATUS` and `RESTARTS` columns tell you which family of problem you have:

| Status | What it means | First place to look |
|---|---|---|
| **CrashLoopBackOff** | The container starts, exits, and Kubernetes waits longer before each restart | logs from the previous run |
| **Pending** | The pod has not been placed on a node, or is waiting for something before it can start | events from `describe` |
| **ImagePullBackOff** (or `ErrImagePull`) | The node can't pull the container image | events from `describe` |
| **OOMKilled** | The container used more memory than its limit and was killed | `describe`: last state and limits |

Add `-o wide` to see which node each pod runs on, and `-n <namespace>` if the app isn't in the default namespace.

## Step 2: `kubectl describe pod`, read the events

```bash
kubectl describe pod shop-app-7d9f8b6c4d-x2lqp
```

The output is long. Two parts matter most:

- **The container's `State` and `Last State`**, with a `Reason` and `Exit Code`. For example `Last State: Terminated, Reason: OOMKilled, Exit Code: 137`, or `Reason: Error, Exit Code: 1`.
- **The `Events` list at the bottom**, in time order. It usually tells you most of the story: `FailedScheduling`, `Failed to pull image`, `Liveness probe failed`, `Back-off restarting failed container`.

You can also list recent events for the whole namespace:

```bash
kubectl get events --sort-by=.lastTimestamp
```

## Step 3: `kubectl logs`, and `--previous`

```bash
kubectl logs shop-app-7d9f8b6c4d-x2lqp
kubectl logs shop-app-7d9f8b6c4d-x2lqp --previous
```

For a pod in CrashLoopBackOff, the current container may have only just started and may have printed nothing yet. `--previous` (or `-p`) shows the logs of the **last container that crashed**, which is where the error usually is. If the pod has several containers, add `-c <container-name>`.

## CrashLoopBackOff: common causes

- **The app fails at start**: a bug, an exception on import, a missing dependency. The previous logs show the stack trace.
- **Missing or wrong configuration**: the app exits because a setting, a database address or a secret value it needs is missing or wrong. (If the ConfigMap or Secret object itself doesn't exist, the pod usually shows `CreateContainerConfigError` instead.)
- **A failing liveness probe**: the app is running, but the probe checks the wrong path or port, or gives the app too little time to start, so the kubelet keeps restarting it. Events show `Liveness probe failed`.
- **The wrong command**: the container's `command` or `args` point to a file that doesn't exist, or the process finishes and exits straight away.
- **OOMKilled**: the memory limit is too low for the app, or the app leaks memory.

## Pending: common causes

Pending means the scheduler can't find a node for the pod, or the pod is waiting for something. The `FailedScheduling` event says why:

- **Not enough CPU or memory**: `0/3 nodes are available: 3 Insufficient memory.` The pod's **requests** are larger than any node's free capacity. Lower the requests, or add nodes (or let the cluster autoscaler add them).
- **Node selectors, affinity or taints**: the pod asks for a node label that no node has, or every node has a **taint** the pod doesn't tolerate. The event mentions `didn't match Pod's node affinity/selector` or `untolerated taint`.
- **An unbound volume claim**: the pod needs a PersistentVolumeClaim that hasn't been bound to a volume, for example because the storage class name is wrong. Check it with `kubectl get pvc`.

## ImagePullBackOff: common causes

- **A wrong image name or tag**: a typo, or a tag that was never pushed. The event says the image was not found.
- **Missing registry credentials**: a private registry needs an `imagePullSecrets` entry. The event says access was denied or unauthorized.

Check the exact image line with `kubectl describe pod`, then try the same name and tag with `docker pull` on your own machine.

## Worked example

After a release, `kubectl get pods` shows CrashLoopBackOff with a rising restart count.

1. `kubectl describe pod` shows `Last State: Terminated, Reason: Error, Exit Code: 1` and the event `Back-off restarting failed container`.
2. `kubectl logs <pod> --previous` ends with `KeyError: 'DATABASE_URL'`.
3. The new version reads a setting that the deployment doesn't provide.
4. **Mitigate:** `kubectl rollout undo deployment/shop-app` returns to the previous version while you fix it.
5. **Fix and prevent:** add `DATABASE_URL` to the deployment from a Secret, and add a test or a startup check that fails clearly when required settings are missing.

## Try it

If you have a local cluster (for example kind or minikube) and `kubectl` set up:

1. Create a pod that crashes: `kubectl run crashy --image=busybox:1.36 --restart=Always -- sh -c "echo starting; exit 1"`.
2. Run `kubectl get pods -w` and watch the status turn to CrashLoopBackOff. Press Ctrl+C.
3. Run `kubectl describe pod crashy` and read the events at the bottom.
4. Run `kubectl logs crashy --previous` and find the line `starting`.
5. Clean up: `kubectl delete pod crashy`.

## Common mistakes

- Running `kubectl logs` without `--previous` on a crashing pod and seeing nothing useful.
- Skipping `describe` and missing the events that explain the problem.
- Looking for application errors in a Pending pod: it has never started, so it has no logs.
- Raising memory limits without asking whether the app leaks memory.
- Deleting the pod and hoping: the deployment creates a new one with the same problem.

## Key terms

- **CrashLoopBackOff:** a container keeps exiting and Kubernetes waits longer between restarts.
- **Pending:** the pod is accepted but not yet running, usually because it can't be scheduled.
- **Events:** time-ordered records of what Kubernetes did with an object, shown by `kubectl describe`.
- **Requests and limits:** the CPU and memory a container is guaranteed, and the most it may use.
- **Taint:** a mark on a node that keeps pods away unless they tolerate it.
- **imagePullSecrets:** credentials a pod uses to pull images from a private registry.
