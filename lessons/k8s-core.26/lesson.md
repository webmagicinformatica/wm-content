# Taints, tolerations, topology spread constraints and Pod priority

Your cluster has two expensive GPU nodes, and within a day they are full of ordinary web Pods, so the training job that needs a GPU can't start. In another cluster, all six replicas of an API ended up in one zone, and a zone outage took the whole service down. And when the cluster filled up during a traffic peak, a batch job kept running while customer-facing Pods sat Pending. Four tools fix these: **taints**, **tolerations**, **topology spread constraints** and **Pod priority**.

A taint is a "staff only" sign on a door; a toleration is the staff badge. The badge lets you in, but it doesn't make you go there.

## Taints repel Pods

A **taint** on a node keeps Pods away unless they tolerate it. It has a key, an optional value and an **effect**:

```bash
kubectl taint nodes gpu-node-1 gpu=true:NoSchedule
kubectl taint nodes gpu-node-1 gpu=true:NoSchedule-    # the trailing minus removes it
```

| Effect | New Pods without a toleration | Running Pods without a toleration |
|---|---|---|
| **NoSchedule** | Not scheduled | Keep running |
| **PreferNoSchedule** | Avoided if possible | Keep running |
| **NoExecute** | Not scheduled | **Evicted**; a toleration with `tolerationSeconds` lets a Pod stay that long |

## Tolerations let Pods in

A **toleration** in the Pod spec matches a taint:

```yaml
tolerations:
- key: gpu
  operator: Equal
  value: "true"
  effect: NoSchedule
```

A toleration only **allows** the Pod onto tainted nodes. It doesn't **attract** it there: the Pod may still land on any untainted node. To **dedicate** nodes to a workload, combine both:

- a **taint** on the GPU nodes, so other Pods stay off;
- a **toleration** plus **node affinity** (or a node selector) on the GPU workload, so it can go there and only there.

## Built-in taints

Kubernetes adds some taints itself:

- **Control plane nodes** usually carry `node-role.kubernetes.io/control-plane:NoSchedule`, which keeps app Pods off them.
- **`node.kubernetes.io/not-ready`** and **`node.kubernetes.io/unreachable`** (NoExecute) are added when a node stops reporting. Pods get automatic tolerations for them with `tolerationSeconds: 300`, which is why Pods on a failed node are replaced after about five minutes.
- **`node.kubernetes.io/memory-pressure`**, **`disk-pressure`**, **`pid-pressure`** and **`unschedulable`** (set by `kubectl cordon`) keep new Pods off a node in trouble or under maintenance.

## Topology spread constraints

Anti-affinity can keep replicas apart, but it can't keep them **even**. **topologySpreadConstraints** are the modern way to spread:

```yaml
topologySpreadConstraints:
- maxSkew: 1
  topologyKey: topology.kubernetes.io/zone
  whenUnsatisfiable: DoNotSchedule
  labelSelector:
    matchLabels:
      app: web
- maxSkew: 1
  topologyKey: kubernetes.io/hostname
  whenUnsatisfiable: ScheduleAnyway
  labelSelector:
    matchLabels:
      app: web
```

- **topologyKey**: the node label that defines a domain, such as a zone or a single node.
- **labelSelector**: which Pods to count.
- **maxSkew**: the largest allowed difference between the domain with the most matching Pods and the one with the fewest. With `maxSkew: 1` and three zones, six replicas go 2, 2, 2.
- **whenUnsatisfiable**: **DoNotSchedule** is a hard rule (the Pod stays Pending rather than break it); **ScheduleAnyway** is a soft preference.

Here the replicas must be even across zones and should be even across nodes. Two more fields, **nodeAffinityPolicy** (default Honor) and **nodeTaintsPolicy** (default Ignore), decide whether nodes the Pod can't use anyway are counted.

## Pod priority and preemption

A **PriorityClass** gives Pods a priority number:

```yaml
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: business-critical
value: 100000
globalDefault: false
description: "Customer-facing services; may preempt batch work."
```

Pods refer to it with `priorityClassName: business-critical`. Two things follow:

- Pending Pods with **higher priority are scheduled first**.
- When no node has room, the scheduler can **preempt**: it evicts lower-priority Pods from a node so the higher-priority Pod fits. The evicted Pods are shut down gracefully and deleted; their controllers create replacements, which wait as Pending.

Two classes are built in, **system-cluster-critical** and **system-node-critical**, with very high values. They are for cluster components such as DNS and node agents; don't use them for apps. A class can set `preemptionPolicy: Never` to be scheduled first without evicting anyone.

## Putting it together

A typical production setup:

- **Dedicated node pools**: tainted GPU or high-memory nodes, used only by workloads with the toleration and affinity.
- **Zone spreading**: topology spread constraints on every multi-replica service.
- **Priority**: customer-facing services above batch work, so a full cluster sheds the right Pods first.

## Also worth knowing

Without constraints of your own, spreading is only a gentle default preference, and a busy zone can end up with most of your replicas.

## Try it

You need a cluster with at least two worker nodes, for example a three-node kind cluster, and kubectl.

1. List the workers: `kubectl get nodes`. Taint one: `kubectl taint nodes <worker-1> dedicated=batch:NoSchedule`.
2. Create six Pods: `kubectl create deployment web --image=nginx:1.29 --replicas=6`. Run `kubectl get pods -o wide`: none run on the tainted worker.
3. Look at the control plane taint: `kubectl describe node <control-plane-node> | grep Taints`.
4. Remove the taint: `kubectl taint nodes <worker-1> dedicated=batch:NoSchedule-`. Run `kubectl rollout restart deployment/web` and check again: Pods now use both workers.
5. Clean up: `kubectl delete deployment web`.

## Common mistakes

- Expecting a toleration to place a Pod on the tainted node.
- A NoExecute taint added without warning, evicting running Pods at once.
- DoNotSchedule spreading across zones when a zone has no capacity: Pods stay Pending.
- Giving every app a high priority, which means no app really has one.

## Key terms

- **Taint**: a node mark that repels Pods without a matching toleration.
- **Toleration**: lets a Pod onto a node with a matching taint.
- **NoExecute**: a taint effect that also evicts running Pods.
- **Topology spread constraint**: a rule for spreading Pods evenly across domains.
- **maxSkew**: the largest allowed imbalance between domains.
- **PriorityClass**: gives Pods a priority for scheduling and preemption.
- **Preemption**: evicting lower-priority Pods to make room.
