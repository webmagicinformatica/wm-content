# How the scheduler places Pods: nodeSelector, node affinity and Pod affinity

You scale a Deployment to three replicas and all three land on the same node. When that node is restarted, your app is down, although you "had three". Elsewhere, a Pod sits in `Pending` with a message that begins `0/3 nodes are available`. Both come from the same component, the **scheduler**, and both are fixed by telling it what you need.

Think of the scheduler as a wedding planner: first rule out the tables that break the rules, then pick the best of the rest.

## How the scheduler decides

The scheduler watches for Pods that have no node yet. For each one, it works in two phases:

1. **Filtering**: drop every node the Pod can't run on. Does the node have enough unreserved CPU and memory for the Pod's requests? Is a host port it needs free? Does the Pod tolerate the node's taints? Does the node match its node selector and affinity rules? Can its volumes be attached in that node's zone?
2. **Scoring**: rank the nodes that are left. Plugins prefer, for example, spreading Pods of the same app, balancing resource use, and nodes that already have the image.

Then it **binds** the Pod to the highest-scoring node, and the kubelet on that node starts it. If no node passes filtering, the Pod stays **Pending** and gets an event:

```
Warning  FailedScheduling  0/3 nodes are available: 1 node(s) had untolerated taint {node-role.kubernetes.io/control-plane: }, 2 Insufficient memory.
```

Read it as a count per reason: here, one node is excluded by a taint and two don't have enough unreserved memory. `kubectl describe pod <name>` shows it under Events.

## nodeSelector: the simple way

`nodeSelector` lists node labels that must all match:

```yaml
nodeSelector:
  kubernetes.io/os: linux
  disktype: ssd
```

Nodes carry well-known labels such as `kubernetes.io/os`, `kubernetes.io/hostname`, `topology.kubernetes.io/zone` and `node.kubernetes.io/instance-type`, and you can add your own with `kubectl label node <node> disktype=ssd`.

## Node affinity: rules with operators

Node affinity does the same job with more expressive rules, in two strengths:

- **requiredDuringSchedulingIgnoredDuringExecution**: a hard rule. Nodes that don't match are filtered out.
- **preferredDuringSchedulingIgnoredDuringExecution**: a soft rule with a **weight** from 1 to 100. Matching nodes score higher, but others are still allowed.

"IgnoredDuringExecution" means a running Pod is not moved if the node's labels change later. Expressions use the operators **In**, **NotIn**, **Exists**, **DoesNotExist**, **Gt** and **Lt**.

## Pod affinity and anti-affinity

These rules look at **other Pods** instead of node labels: "place me in the same **topology domain** as Pods with this label" (affinity) or "not in the same one" (anti-affinity). The **topologyKey** defines the domain: `kubernetes.io/hostname` means the same node, `topology.kubernetes.io/zone` means the same zone.

- **Anti-affinity** spreads replicas: no two web Pods on the same node.
- **Affinity** keeps things together: put the cache next to the app that uses it, to cut latency.

Both come in required and preferred forms. Required anti-affinity with more replicas than nodes leaves the extra Pods Pending, so **preferred** is usually the safer choice. Topology spread constraints are often a better way to spread evenly.

## Worked example

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      nodeSelector:
        kubernetes.io/os: linux
      affinity:
        nodeAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
            nodeSelectorTerms:
            - matchExpressions:
              - key: topology.kubernetes.io/zone
                operator: In
                values: ["zone-a", "zone-b"]
          preferredDuringSchedulingIgnoredDuringExecution:
          - weight: 50
            preference:
              matchExpressions:
              - key: disktype
                operator: In
                values: ["ssd"]
        podAntiAffinity:
          preferredDuringSchedulingIgnoredDuringExecution:
          - weight: 100
            podAffinityTerm:
              topologyKey: kubernetes.io/hostname
              labelSelector:
                matchLabels:
                  app: web
      containers:
      - name: web
        image: nginx:1.29
        resources:
          requests:
            cpu: 100m
            memory: 64Mi
```

The Pods run only on Linux nodes in `zone-a` or `zone-b` (hard rules), prefer nodes labelled `disktype=ssd` (soft), and prefer not to share a node with another `web` Pod (soft anti-affinity).

## Two things to avoid or know

- **nodeName** sets the node directly and **bypasses the scheduler**: no filtering and no scoring, so the kubelet on that node may simply reject a Pod that doesn't fit. Avoid it; use a node selector or affinity instead.
- **Scheduling gates**: a Pod created with `spec.schedulingGates` waits, unscheduled, until every gate is removed, usually by a controller that is waiting for something external, such as quota or a resource being ready. `kubectl get pod` shows `SchedulingGated`.

## Also worth knowing

The scheduler decides only once: after a Pod is bound to a node, it stays there until it is deleted.

## Try it

You need a cluster with at least two worker nodes, for example a three-node kind cluster, and kubectl.

1. Save the example as `web.yaml` and apply it. kind nodes have no zone labels, so the Pods stay Pending.
2. Run `kubectl describe pod -l app=web` and read the FailedScheduling event: no node matched the affinity.
3. Remove the `requiredDuringSchedulingIgnoredDuringExecution` block from the file and apply it again. The Pods are scheduled.
4. Run `kubectl get pods -l app=web -o wide`: the anti-affinity spreads them over the worker nodes, with two sharing a node if there are only two workers.
5. Label one worker: `kubectl label node <worker-name> disktype=ssd`, then `kubectl rollout restart deployment/web` and look again.
6. Clean up: `kubectl delete deployment web` and `kubectl label node <worker-name> disktype-`.

## Common mistakes

- Using required anti-affinity with more replicas than nodes.
- A typo in a label value, so a hard rule matches no node.
- Setting `nodeName` to "pin" a Pod and skipping all of the scheduler's checks.
- No resource requests, so filtering can't protect busy nodes.

## Key terms

- **Scheduler**: the control plane component that picks a node for each Pod.
- **Filtering** and **scoring**: the two phases of choosing a node.
- **nodeSelector**: node labels a Pod requires.
- **Node affinity**: required or preferred rules about node labels.
- **Pod anti-affinity**: a rule to keep Pods apart within a topology domain.
- **topologyKey**: the node label that defines a domain, such as a node or a zone.
