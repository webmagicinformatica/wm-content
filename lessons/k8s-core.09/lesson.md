# The Pod lifecycle: phases, container states and restart policies

`kubectl get pods` says `CrashLoopBackOff`, and the RESTARTS column says 7. Another Pod says `Running` but isn't serving traffic. A third says `Completed`. These words come from three different layers of status: the Pod's **phase**, each container's **state**, and the Pod's **conditions**. Once you can tell them apart, the status column stops being a mystery.

## Pod phases: the big picture

The **phase** is a one-word summary of where the Pod is in its life:

| Phase | Meaning |
|---|---|
| **Pending** | Accepted by the cluster, but not all containers are running yet: waiting to be scheduled, or pulling images |
| **Running** | Bound to a node, and at least one container is running or starting |
| **Succeeded** | All containers exited successfully and won't restart |
| **Failed** | All containers have stopped, and at least one failed |
| **Unknown** | The node can't be reached, so the state can't be read |

A Pod that crashes and restarts over and over is usually still **Running**: the phase is too coarse to show the problem. For that, look at container states.

## Container states: the detail

Each container is in one of three states:

- **Waiting**, with a **reason**: `ContainerCreating`, `ImagePullBackOff`, `CrashLoopBackOff` and others.
- **Running**.
- **Terminated**, with an **exit code** and a reason such as `Completed`, `Error` or `OOMKilled`.

`kubectl describe pod` shows each container's current **State** and its **Last State**, which is where you find the exit code of the run that crashed.

## Pod conditions

**Conditions** are true or false checks on the Pod:

- **PodScheduled**: a node has been chosen.
- **PodReadyToStartContainers**: the Pod's sandbox and network are set up.
- **Initialized**: all init containers have finished.
- **ContainersReady**: every container is ready.
- **Ready**: the Pod can receive traffic from Services.

A Pod can be Running but not Ready, for example while a readiness check fails.

## Restart policy and CrashLoopBackOff

The Pod's `restartPolicy` is the default for its containers (sidecars and per-container restart rules can override it):

- **Always** (the default, and what Deployments use): restart whenever a container stops.
- **OnFailure**: restart only after a non-zero exit. Used by Jobs.
- **Never**: don't restart. Also used by Jobs.

When a container keeps failing, the kubelet doesn't restart it instantly forever. It waits between restarts with an **exponential back-off**: the delay doubles each time, capped at **five minutes**, and resets after the container runs successfully for a while. While it waits, the container shows **CrashLoopBackOff**.

Think of a car that stalls every time you start it. The driver waits a little longer before each new try. **ImagePullBackOff** works the same way for image pulls: the kubelet failed to pull the image and is waiting before trying again.

## What the STATUS column means

`kubectl get pods` summarises phase and container reasons into one word:

```
NAME       READY   STATUS             RESTARTS      AGE
api        1/1     Running            0             5m
worker     0/1     CrashLoopBackOff   4 (30s ago)   3m
web        0/1     ImagePullBackOff   0             2m
setup      0/1     Init:0/1           0             1m
report     0/1     Completed          0             10m
```

- `Running` with `1/1`: healthy.
- `CrashLoopBackOff`: the container keeps exiting; read `kubectl logs --previous`.
- `ImagePullBackOff`: check the image name, tag and registry credentials.
- `Init:0/1`: an init container hasn't finished.
- `Completed`: the container exited with code 0, as a Job's Pod should.
- `Error`: the container exited with a non-zero code.

## Termination

When a Pod is deleted:

1. Its **preStop hook** runs, if it has one.
2. Each container's main process gets **SIGTERM**, a polite request to shut down.
3. If it is still running when **terminationGracePeriodSeconds** runs out (30 seconds by default), it gets **SIGKILL** and is stopped at once.

The grace period starts when deletion starts, so a long preStop hook uses up part of it. Apps should handle SIGTERM: stop taking new work, finish what they are doing and exit.

## Reading exit codes

| Exit code | Usual meaning |
|---|---|
| 0 | Success |
| 1 | An application error |
| 137 | Killed with SIGKILL (128 + 9), often **OOMKilled** for using too much memory |
| 143 | Stopped by SIGTERM (128 + 15) |

## Worked example

```bash
kubectl run crash --image=busybox:1.37 -- sh -c "echo starting; sleep 5; exit 1"
kubectl get pod crash -w
kubectl describe pod crash
kubectl logs crash --previous
```

`kubectl run` uses `restartPolicy: Always`, so the container exits with code 1, restarts, exits again, and after a few rounds shows `CrashLoopBackOff` with a growing restart count. `describe` shows **Last State: Terminated**, **Reason: Error**, **Exit Code: 1**, and the back-off events. `logs --previous` prints `starting` from the run that failed.

## Try it

You need a cluster and kubectl.

1. Run the crashing Pod above and watch it for a minute with `kubectl get pod crash -w`. Press Ctrl+C.
2. Read `kubectl describe pod crash` and find the exit code and the back-off events.
3. Run a Pod that succeeds once: `kubectl run once --image=busybox:1.37 --restart=Never -- sh -c "exit 0"`. Check its phase: `kubectl get pod once -o jsonpath='{.status.phase}'`.
4. Run a Pod with a missing tag: `kubectl run badimage --image=nginx:no-such-tag` and watch for `ErrImagePull` and `ImagePullBackOff`.
5. Clean up: `kubectl delete pod crash once badimage`.

## Common mistakes

- Reading only the phase. A crash-looping Pod can still say Running; check container states and restarts.
- Reading the current logs of a crash-looping container instead of `--previous`.
- Ignoring SIGTERM in the app, so every shutdown waits the full grace period and ends in SIGKILL.
- Treating exit code 137 as an app bug without checking for `OOMKilled`.

## Key terms

- **Phase**: the Pod's one-word lifecycle summary.
- **Container state**: Waiting, Running or Terminated, with a reason.
- **Condition**: a true or false check on the Pod, such as Ready.
- **restartPolicy**: Always, OnFailure or Never.
- **CrashLoopBackOff**: a container that keeps failing, waiting before its next restart.
- **Grace period**: the time between SIGTERM and SIGKILL.
