# Cost management for Kubernetes: rightsizing, autoscaling and OpenCost

The monthly bill for your cluster keeps growing, yet the dashboards show most nodes half idle. Nobody launched anything new. The money is going somewhere, and Kubernetes makes it easy to lose track of where. Cost management starts with knowing what you actually pay for.

## Where the money goes

- **Nodes**: how many you run and how big they are. For most clusters this is the largest part of the bill.
- **Storage**: persistent volumes keep costing money while they exist, even when no Pod uses them.
- **Load balancers**: a cloud load balancer is often created for each Service of type `LoadBalancer`.
- **Data transfer**: traffic between zones, between regions and out to the internet is often charged. Check your provider's current pricing page.

The key link: **Pods don't pay directly.** They reserve node capacity through their **resource requests**, and the scheduler places them by those requests, not by real use. You pay for the nodes that hold the requests.

## Too high or too low

| Requests and limits set too high | Set too low |
|---|---|
| Requested capacity sits unused, and no other Pod can use it | Pods are packed too tightly and compete for the node |
| The cluster needs extra nodes just to hold reservations | A low CPU limit throttles the app |
| Money wasted every hour | A low memory limit gets containers killed when they run out of memory (OOMKilled) |

Over-requesting is the most common source of waste. Under-requesting looks cheap but costs you in slow responses, restarts and evictions.

## Rightsizing

**Rightsizing** means setting requests from real usage:

- `kubectl top pods` shows current CPU and memory use (it needs metrics-server).
- Usage over days or weeks, from Prometheus, shows peaks and patterns that one snapshot misses.
- The **Vertical Pod Autoscaler (VPA)**, an add-on, can recommend requests from observed usage. Run it in recommendation-only mode (`updateMode: "Off"`) if you want advice without automatic changes.

Set requests a little above typical use, give memory a limit with headroom, and review again as the app changes.

## Autoscaling to match demand

- The **Horizontal Pod Autoscaler (HPA)** adds Pods when load rises and removes them when it falls.
- When new Pods can't fit, they wait as **Pending**. A **node autoscaler** reacts:
  - **Cluster Autoscaler**, a Kubernetes autoscaler project, grows and shrinks node groups.
  - **Karpenter**, a Kubernetes SIG Autoscaling project, chooses and launches suitable nodes directly from the Pods' needs.
- Both also **remove underused nodes** after moving their Pods elsewhere. Scaling down is where the savings are.
- For idle workloads, **KEDA** or **Knative** can scale all the way to **zero**.

## Cheaper capacity

- **Spot or preemptible nodes** cost less, but the provider can take them back at short notice. Use them for work that tolerates interruption, such as batch jobs or stateless replicas.
- **Instance types** that match the workload (for example memory-optimised nodes for memory-heavy apps).
- **Bin packing**: fewer, fuller nodes. Accurate requests make good packing possible.

## Visibility and guard rails

You can't reduce what you can't see.

- Give each team its own **namespace**, and **label** workloads with team, app and environment.
- **OpenCost**, a CNCF incubating project, allocates cluster cost by namespace, workload or label, using your provider's prices or prices you set.
- **FinOps** is the practice of sharing cost ownership with engineering: the people who choose requests see and own the cost. The FinOps Foundation is part of the Linux Foundation.
- A **ResourceQuota** caps the total a namespace can request; a **LimitRange** sets default and maximum requests and limits per container. Together they stop one team using everything.

## Worked example: one over-requested service

A `checkout` Deployment runs 10 replicas, each requesting 1 CPU. Over a week, Prometheus shows each replica using about 0.2 CPU at peak. (These numbers are only an illustration.)

1. The scheduler reserves 10 CPUs, but the service uses about 2. Roughly 8 CPUs of node capacity sit idle, and you pay for them.
2. You change the request to `250m` and set a memory limit with headroom:

```yaml
resources:
  requests:
    cpu: 250m
    memory: 256Mi
  limits:
    memory: 512Mi
```

3. You add an HPA so replicas follow demand instead of staying at 10.
4. The node autoscaler sees spare nodes and removes them. OpenCost then shows the namespace's cost going down.

## Try it

You need a cluster with metrics-server, or any cluster for the quota steps.

1. Create a namespace: `kubectl create namespace cost-demo`.
2. Add a quota: `kubectl create quota team-quota -n cost-demo --hard=requests.cpu=1,requests.memory=1Gi`.
3. Try to exceed it: `kubectl create deployment big -n cost-demo --image=nginx --replicas=3`, then `kubectl set resources deployment big -n cost-demo --requests=cpu=500m,memory=128Mi`. The first Pods are refused because they set no requests; after you set requests, two of the three fit.
4. Run `kubectl describe quota -n cost-demo` and `kubectl get events -n cost-demo`. Only the Pods that fit inside the quota are created; the events say why the others were refused.
5. Clean up: `kubectl delete namespace cost-demo`.

## Exam tips

- Pods consume node capacity through **requests**; over-requesting wastes money, under-sizing risks throttling and OOM kills. Exam questions often describe a half-idle cluster and ask for the cause.
- HPA scales Pods; Cluster Autoscaler and Karpenter scale nodes; VPA recommends or sets requests.
- OpenCost (CNCF) allocates cost by namespace, workload or label; FinOps is the practice of shared cost ownership.
- ResourceQuota limits a namespace's total; LimitRange sets per-container defaults and limits.

## Key terms

- **Rightsizing**: matching requests to real usage.
- **Bin packing**: placing Pods so nodes are well filled.
- **Spot node**: discounted capacity that can be reclaimed.
- **OpenCost**: open source cost allocation for Kubernetes.
- **FinOps**: shared financial ownership of cloud spending.
