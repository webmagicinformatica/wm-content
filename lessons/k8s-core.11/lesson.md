# Resource requests, limits and QoS classes

A node has plenty of free memory according to the dashboard, yet the scheduler says no node can fit your new Pod. Elsewhere, an API keeps restarting with exit code 137, and a batch job runs mysteriously slowly. All three come down to two numbers you set on every container: its **requests** and its **limits**.

## Units

- **CPU** is measured in cores. `1` is one core; `250m` is 250 millicores, a quarter of a core.
- **Memory** is measured in bytes, with suffixes: `256Mi` (mebibytes) and `1Gi` (gibibytes). Use the `i` forms; `256M` means megabytes, which is a slightly different number.

## Requests and limits

```yaml
resources:
  requests:
    cpu: 250m
    memory: 256Mi
  limits:
    memory: 512Mi
```

- **Requests** are what the **scheduler reserves** on a node. A Pod is placed only on a node with enough unreserved CPU and memory for the sum of its requests. Requests are a reservation, not a measure of use: a node can be nearly idle and still be "full" of requests.
- **Limits** are the **ceiling the kernel enforces**, through cgroups on the node.

Think of a restaurant. A request is a table reservation: the restaurant keeps that table for you whether or not you eat much. A limit is the spending limit on your card: you can't go past it.

## What happens at the limit

The two resources behave very differently:

| | Over the CPU limit | Over the memory limit |
|---|---|---|
| What happens | The container is **throttled**: it gets less CPU time and slows down | The container is **killed**: **OOMKilled**, exit code 137 |
| Visible as | Slow responses | Restarts, `OOMKilled` in `kubectl describe pod` |

CPU can be shared out more slowly; memory can't be taken back from a process, so the kernel stops it instead.

## QoS classes

From the requests and limits, Kubernetes gives each Pod a **Quality of Service (QoS) class**:

- **Guaranteed**: every container has CPU and memory requests **equal** to its limits.
- **Burstable**: at least one container has some request or limit, but the Pod isn't Guaranteed.
- **BestEffort**: no container has any requests or limits.

When a node runs short of memory or disk, the kubelet evicts Pods to protect the node, and **BestEffort Pods are evicted first**. You can read the class with `kubectl get pod <name> -o jsonpath='{.status.qosClass}'`.

## Namespace guard rails

Two objects let you set rules for a whole namespace:

- **LimitRange** sets **defaults** for containers that don't set their own, and minimum and maximum values.
- **ResourceQuota** caps the **totals**: for example, all requests in the namespace may add up to at most 10 CPUs.

## In-place resize

You can change a running container's CPU and memory **without recreating the Pod**, through the Pod's `resize` subresource. In-place resize is **stable since v1.35**. Each container's `resizePolicy` says whether a change needs a container restart; by default it doesn't.

```bash
kubectl patch pod api --subresource resize --patch \
  '{"spec":{"containers":[{"name":"api","resources":{"requests":{"cpu":"500m"}}}]}}'
```

You can also set **Pod-level resources**: a `resources` block on the Pod spec that sets a shared budget for all its containers. Pod-level resources, and resizing them in place, are **stable in v1.38**.

## Sizing in practice

- **Measure** with `kubectl top pods`, which needs the metrics-server add-on.
- Set **requests near typical use**, so the scheduler places Pods realistically.
- Set **memory limits with headroom** above normal peaks, so a busy hour doesn't end in OOM kills.
- **Many teams skip CPU limits** to avoid throttling, and rely on CPU requests to share the node fairly.

## Worked example

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: api
spec:
  containers:
  - name: api
    image: registry.example.com/team/api:1.4.2
    resources:
      requests:
        cpu: 250m
        memory: 256Mi
      limits:
        memory: 512Mi
```

The scheduler places this Pod only on a node with a quarter of a core and 256 MiB unreserved. The container may use more CPU when the node has spare time, because there's no CPU limit. If it goes past 512 MiB of memory, it is OOMKilled and restarted. Requests are set but not equal to limits, so the QoS class is **Burstable**.

## Try it

You need a cluster and kubectl.

1. Save a Pod like the example, using `image: nginx:1.27` and the name `web` for the Pod and container, and apply it.
2. Read its class: `kubectl get pod web -o jsonpath='{.status.qosClass}'`. It prints `Burstable`.
3. See the reservation on its node: run `kubectl get pod web -o wide`, then `kubectl describe node <node-name>` and read **Allocated resources**.
4. Resize it in place: `kubectl patch pod web --subresource resize --patch '{"spec":{"containers":[{"name":"web","resources":{"requests":{"cpu":"500m"}}}]}}'`.
5. Check the new request with `kubectl get pod web -o jsonpath='{.spec.containers[0].resources}'`, and that RESTARTS is still 0 with `kubectl get pod web`.
6. Clean up: `kubectl delete pod web`.

## Common mistakes

- Setting no requests, so the scheduler packs Pods onto nodes that can't really hold them, and they are evicted first.
- Memory limits with no headroom, causing OOM kills at normal peaks.
- Tight CPU limits that throttle a latency-sensitive app.
- Writing `M` instead of `Mi`, or `1` CPU when you meant `100m`.

## Key terms

- **Request**: the CPU and memory the scheduler reserves for a container.
- **Limit**: the maximum the kernel lets a container use.
- **Throttling**: slowing a container that hits its CPU limit.
- **OOMKilled**: a container killed for going over its memory limit.
- **QoS class**: Guaranteed, Burstable or BestEffort.
- **In-place resize**: changing resources without recreating the Pod.
