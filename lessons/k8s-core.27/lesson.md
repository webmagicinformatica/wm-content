# Autoscaling: the Metrics API, HorizontalPodAutoscaler, VerticalPodAutoscaler and node autoscaling

At 9 in the morning your API runs comfortably on three Pods. At lunchtime traffic triples, responses slow down, and someone scales it up by hand, then forgets to scale it back down at night. Autoscaling removes the person from that loop: Kubernetes watches the numbers and changes the capacity for you, at three levels: **more Pods**, **bigger Pods** and **more nodes**.

Picture a shop: the HorizontalPodAutoscaler opens more checkout lanes when the queue grows; the node autoscaler builds more shop floor when the lanes run out of space.

## The Metrics API

Autoscalers need numbers. The **Metrics API** (`metrics.k8s.io/v1`, **stable since v1.37**) provides current CPU and memory use for Pods and nodes. It is served by **metrics-server**, an add-on that collects the numbers from each kubelet. Many managed clusters install it for you; on others you add it.

```bash
kubectl top nodes
kubectl top pods
```

These commands read the Metrics API. If they fail with "Metrics API not available", metrics-server isn't installed or isn't healthy. In a kind cluster, metrics-server needs the `--kubelet-insecure-tls` flag, because the kubelets use self-signed certificates.

## HorizontalPodAutoscaler

The **HorizontalPodAutoscaler** (HPA, `autoscaling/v2`) changes the **number of replicas** of a Deployment or StatefulSet to keep a metric near a target. The basic rule is:

```
desired replicas = ceil(current replicas × current value / target value)
```

So 4 replicas at 90% CPU with a 60% target become 6.

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: web
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: web
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  behavior:
    scaleUp:
      stabilizationWindowSeconds: 0
      tolerance: 0.05
      policies:
      - type: Percent
        value: 100
        periodSeconds: 60
    scaleDown:
      stabilizationWindowSeconds: 300
      policies:
      - type: Pods
        value: 1
        periodSeconds: 60
```

- **Metrics**: CPU or memory (`Resource`), or **custom and external metrics**, such as requests per second or queue length, provided through a metrics adapter.
- **behavior** controls speed: here it may double the replicas every minute when scaling up, but removes at most one Pod a minute, and only after the load has stayed low for five minutes (the **stabilization window**), so it doesn't flap.
- **tolerance**: how far the metric may drift from the target before the HPA acts. The default is 10%; setting it per direction is **stable since v1.37**.

The shortcut `kubectl autoscale deployment web --min=2 --max=10 --cpu=70%` creates a simple HPA.

### HPA needs requests

**Utilization is a percentage of the container's request.** A Pod with `cpu: 200m` requested and using 140m is at 70%. With no request set, the HPA can't compute utilization and reports that it is missing the request. Set requests on every container of a scaled workload.

### Scaling to zero

Setting `minReplicas: 0` with an object or external metric (for example, queue length) is **beta in v1.37**. Event-driven autoscalers such as **KEDA** scale on queue length, events and many other sources, and can scale to zero and back.

## VerticalPodAutoscaler

The **VerticalPodAutoscaler** (VPA) is an **add-on** from the Kubernetes autoscaler project. Instead of adding Pods, it **sizes** them: it watches actual usage and recommends, or applies, CPU and memory **requests**.

```yaml
apiVersion: autoscaling.k8s.io/v1
kind: VerticalPodAutoscaler
metadata:
  name: web
spec:
  targetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: web
  updatePolicy:
    updateMode: "Off"
```

Modes include **Off** (recommend only: read them with `kubectl describe vpa web`), **Initial** (set requests when Pods are created), **Recreate** (evict Pods to apply new values) and **InPlaceOrRecreate**, which uses in-place resize to change resources **without recreating** Pods where it can. Starting with Off is a safe way to learn what your app really needs.

Don't let the HPA and the VPA both act on **CPU** (or both on memory) for the same workload: the VPA changes the request that the HPA's percentage is based on, and they fight. A common split is HPA on CPU or a custom metric, VPA on memory or in Off mode.

## Node autoscaling

More Pods need somewhere to run. When Pods are **Pending** because no node has room:

- **Cluster Autoscaler** adds nodes to a node group, and removes nodes that stay underused when their Pods fit elsewhere.
- **Karpenter** looks at the Pending Pods and provisions **right-sized nodes** directly, choosing the instance type, and consolidates nodes when they are underused.

Managed Kubernetes services offer one or both. Node autoscalers only see **requests**, like the scheduler, so honest requests make them work well.

## The scaling chain

Load rises → the HPA adds Pods → some Pods are Pending because the nodes are full → the node autoscaler adds a node → the Pending Pods are scheduled. Each step takes time, from seconds for Pods to minutes for a new node, so leave some headroom.

## Also worth knowing

When load falls, the same chain runs in reverse: the HPA removes Pods, nodes empty out, and the node autoscaler removes them.

## Try it

You need a cluster and kubectl. On kind, install metrics-server first:

1. `kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/download/v0.9.2/components.yaml`, then add the flag: `kubectl patch deployment metrics-server -n kube-system --type=json -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'`. After a minute, `kubectl top nodes` shows numbers.
2. Create an app with a CPU request: `kubectl create deployment web --image=nginx:1.29`, `kubectl set resources deployment web --requests=cpu=50m` and `kubectl expose deployment web --port=80`.
3. Create an HPA: `kubectl autoscale deployment web --min=1 --max=5 --cpu=50%`.
4. Generate load: `kubectl run load --image=busybox:1.37 --restart=Never -- /bin/sh -c "while true; do wget -q -O- http://web > /dev/null; done"`.
5. Watch it: `kubectl get hpa web -w`. Within a few minutes the replicas rise. Press Ctrl+C, then `kubectl delete pod load` and watch them fall slowly after the stabilization window.
6. Clean up: `kubectl delete hpa web`, `kubectl delete service web` and `kubectl delete deployment web`.

## Common mistakes

- No CPU request, so the HPA shows `<unknown>` and never scales.
- HPA and VPA both acting on CPU for the same Deployment.
- A `maxReplicas` the nodes can't hold, with no node autoscaler.
- Setting `replicas` in a manifest that GitOps re-applies, fighting the HPA. Leave `replicas` out once an HPA owns the count.

## Key terms

- **Metrics API**: current CPU and memory use, served by metrics-server.
- **HorizontalPodAutoscaler**: changes the replica count to meet a target.
- **Stabilization window**: how long the HPA waits before acting on a lower value.
- **VerticalPodAutoscaler**: recommends or applies requests from observed usage.
- **Cluster Autoscaler** and **Karpenter**: add and remove nodes.
