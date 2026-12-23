# Disruptions and graceful shutdown: PodDisruptionBudgets, drains and termination

It's upgrade night. You drain a node, and for a few seconds users see errors: two of your three API Pods were on that node and were evicted together, and the remaining one was still finishing its start-up. On the next node, requests fail as Pods stop mid-request. Neither is a bug in the upgrade. Kubernetes gives you two tools to make maintenance invisible: **PodDisruptionBudgets**, which limit how many Pods are taken down at once, and **graceful shutdown**, which lets each Pod finish its work before it stops.

A PodDisruptionBudget is like a rota rule on a hospital ward: no matter who wants a day off, at least two nurses stay on duty.

## Voluntary and involuntary disruptions

| Voluntary (someone chose it) | Involuntary (it just happened) |
|---|---|
| Draining a node for an upgrade or repair | Hardware failure, a node that loses power |
| A node autoscaler removing an underused node | Kernel panic, a VM deleted by the cloud |
| Deleting Pods, a rollout | A node running out of memory |

You can't prevent involuntary disruptions, only survive them with replicas spread across nodes and zones. Voluntary ones you can **control**, and a PodDisruptionBudget only applies to those that go through the Eviction API.

## Cordon and drain

```bash
kubectl cordon node-2        # mark unschedulable: no new Pods
kubectl drain node-2 --ignore-daemonsets --delete-emptydir-data
kubectl uncordon node-2      # after maintenance: schedulable again
```

- `cordon` marks the node **unschedulable**. Running Pods stay.
- `drain` cordons the node and then **evicts** its Pods through the **Eviction API**, which checks PodDisruptionBudgets before each eviction. Their controllers create replacements on other nodes.
- `--ignore-daemonsets` is needed because DaemonSet Pods would only come back on the same node; they are left in place.
- `--delete-emptydir-data` confirms that you accept losing emptyDir contents.

## PodDisruptionBudgets

A **PodDisruptionBudget** (PDB) protects the Pods matching its selector:

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: web
spec:
  minAvailable: 2
  selector:
    matchLabels:
      app: web
```

- **minAvailable**: at least this many matching Pods must stay available. Or use
- **maxUnavailable**: at most this many may be unavailable at once.

Both take a number or a percentage. If an eviction would break the budget, the API server **refuses** it, and `kubectl drain` waits and retries until replacements elsewhere are Ready. With three replicas and `minAvailable: 2`, a drain evicts one Pod, waits for its replacement to be Ready, then evicts the next.

**unhealthyPodEvictionPolicy** decides what happens to Pods that are running but not Ready: `IfHealthyBudget` (default) evicts them only while the budget is met; `AlwaysAllow` always lets them go, so a broken Pod can't block a drain.

### Leave room

A budget that can **never** be met blocks maintenance forever. `minAvailable: 3` with three replicas, or `maxUnavailable: 0`, means no voluntary eviction is ever allowed, so drains hang and node upgrades stall. Leave room for at least one Pod to go. A PDB for a single-replica app either blocks drains or protects nothing; give important apps at least two replicas.

## Graceful shutdown

When a Pod is deleted or evicted, Kubernetes runs a sequence, and the grace period counts from the moment deletion starts:

1. The Pod is marked **Terminating** and **removed from EndpointSlices**, so Services and load balancers stop sending it new traffic. This takes a moment to reach every node and load balancer.
2. The **preStop** hook runs, if there is one.
3. The container gets **SIGTERM**: the signal to shut down.
4. When **terminationGracePeriodSeconds** (default 30) is up, anything still running gets **SIGKILL**.

Your app's part: on SIGTERM, **stop accepting new work, finish in-flight requests, close connections and exit**. An app that ignores SIGTERM is simply killed 30 seconds later, mid-request.

### A short preStop sleep

Removal from endpoints and SIGTERM happen at nearly the same time, so a fast-exiting app can stop before every load balancer has noticed, and the last requests fail. A short **preStop sleep** keeps the app serving for a few seconds while the change spreads:

```yaml
    spec:
      terminationGracePeriodSeconds: 45
      containers:
      - name: web
        image: nginx:1.29
        lifecycle:
          preStop:
            sleep:
              seconds: 5
```

The built-in `sleep` action needs no shell or sleep binary in the image. Keep the sleep plus the app's shutdown time inside the grace period.

## Putting it together

Upgrading nodes without downtime takes several pieces at once: **enough replicas**, spread with **anti-affinity or topology spread constraints** so one node or zone never holds them all, **readiness probes** so replacements only get traffic when ready, a **PDB** that leaves room, and **graceful shutdown** in the app.

## Also worth knowing

On a managed cluster, node upgrades usually run these same drains for you, so your budgets apply there too.

## Try it

You need a cluster with at least two worker nodes, for example a three-node kind cluster, and kubectl.

1. Create an app: `kubectl create deployment web --image=nginx:1.29 --replicas=3`.
2. Save the PDB above as `pdb.yaml` and apply it. Run `kubectl get pdb web`: ALLOWED DISRUPTIONS is 1.
3. Find a node with web Pods: `kubectl get pods -l app=web -o wide`.
4. Drain it: `kubectl drain <node-name> --ignore-daemonsets --delete-emptydir-data`. If two web Pods are on it, you see one eviction refused and retried until the first replacement is Ready.
5. Uncordon it: `kubectl uncordon <node-name>`.
6. Clean up: `kubectl delete pdb web` and `kubectl delete deployment web`.

## Common mistakes

- A PDB with `minAvailable` equal to the replica count, blocking every drain.
- A selector that matches no Pods, so the PDB protects nothing.
- Apps that ignore SIGTERM, or take longer to stop than the grace period.
- Expecting a PDB to help with a node that suddenly fails.

## Key terms

- **Voluntary disruption**: a chosen action such as a drain; PDBs apply to it.
- **Drain**: cordoning a node and evicting its Pods through the Eviction API.
- **PodDisruptionBudget**: a minimum available or maximum unavailable count for a set of Pods.
- **Graceful shutdown**: finishing work after SIGTERM, before the grace period ends.
- **preStop hook**: an action that runs before the container gets SIGTERM.
