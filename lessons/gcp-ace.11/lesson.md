# Pod autoscaling on GKE: HPA, VPA and Autopilot resource requests

Every evening your shop's API gets five times its daytime traffic. During the day, its Pods sit mostly idle, and nobody is sure whether the CPU and memory requests the team guessed a year ago are right. On GKE, three tools answer this: the **Horizontal Pod Autoscaler** changes how many Pods run, the **Vertical Pod Autoscaler** changes how big each Pod is, and on **Autopilot** those requests also decide what you pay.

## Horizontal Pod Autoscaler (HPA)

An HPA watches a metric and changes the `replicas` of a Deployment or StatefulSet to keep the metric near a target.

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: api
spec:
  scaleTargetRef: {apiVersion: apps/v1, kind: Deployment, name: api}
  minReplicas: 2
  maxReplicas: 20
  metrics:
  - type: Resource
    resource: {name: cpu, target: {type: Utilization, averageUtilization: 60}}
```

- **Resource metrics**: CPU and memory, as a percentage of the Pods' **requests**. Without requests, utilisation can't be calculated, so set them.
- **Custom and external metrics**: for example requests per second from the app, or the number of undelivered messages in a Pub/Sub subscription, read from Cloud Monitoring.
- A quick way to create a CPU-based HPA is `kubectl autoscale deployment api --min=2 --max=20 --cpu=60%`. Check it with `kubectl get hpa`, and run `kubectl describe hpa api` to see scaling events and why it did or didn't scale. The console's workload details page also shows GKE's request recommendations.

## Vertical Pod Autoscaler (VPA)

A VPA watches actual usage and recommends, or sets, better CPU and memory requests. On GKE Standard, turn it on for the cluster first; Autopilot has it on already.

```bash
gcloud container clusters update prod-cluster --location=us-central1 \
  --enable-vertical-pod-autoscaling
```

```yaml
apiVersion: autoscaling.k8s.io/v1
kind: VerticalPodAutoscaler
metadata:
  name: api-vpa
spec:
  targetRef: {apiVersion: apps/v1, kind: Deployment, name: api}
  updatePolicy:
    updateMode: "Off"
```

| `updateMode` | Effect |
|---|---|
| `Off` | Only recommendations; read them with `kubectl describe vpa api-vpa` |
| `Initial` | Sets requests when Pods are created, never changes running Pods |
| `Recreate` / `Auto` | Applies new requests by evicting and recreating Pods |

Don't let an HPA and a VPA act on the **same** CPU or memory metric for one workload: they fight each other. A common combination is HPA on CPU (or a custom metric) and VPA in `Off` mode for advice, or GKE's multidimensional Pod autoscaling, which scales replicas on CPU and requests on memory together.

## Autopilot: requests are the bill

On GKE Autopilot you don't manage nodes. For most workloads, you pay for the CPU, memory and ephemeral storage your Pods **request**, not for nodes.

- If a container sets no requests, Autopilot applies default values.
- Requests are adjusted up to allowed minimums and CPU-to-memory ratios. Check the current Autopilot resource rules in the documentation.
- **Compute classes** pick the kind of hardware for a Pod, for example `Scale-Out` for cost-efficient single-threaded work or `Performance` for a specific machine series, selected with a `nodeSelector` on `cloud.google.com/compute-class`.

So right-sizing requests (with VPA advice) lowers the Autopilot bill directly, and HPA scaling down at quiet times does too.

## How Pod and node autoscaling work together

On **Standard**, when the HPA adds Pods that don't fit, they stay `Pending`, and the cluster autoscaler adds nodes. On **Autopilot**, capacity is added for pending Pods automatically. Either way, Pod autoscaling is the trigger.

## Worked example: the evening rush

1. Set requests on the API's containers, then create an HPA with min 2, max 20 and a CPU target of 60%.
2. Add a VPA in `Off` mode and read its recommendations after a week.
3. Update the requests in the Deployment to the recommended values; the HPA now scales on accurate percentages.

## Try it

1. Deploy a sample app with a CPU request of `200m`.
2. Create an HPA with `kubectl autoscale` (min 1, max 5, CPU 50%).
3. Generate load with a looping `wget` from a busybox Pod and watch `kubectl get hpa -w`.
4. Clean up: delete the HPA, the load Pod and the Deployment (or the whole cluster).

## Exam tips

- More Pods under load: HPA. Right-sized requests: VPA. More nodes for pending Pods: cluster autoscaler.
- HPA utilisation is relative to requests; no requests, no CPU-based scaling.
- VPA `Off` gives recommendations without restarting anything.
- On Autopilot you pay for Pod requests, so right-sizing requests is the main cost lever.

## Key terms

- **HorizontalPodAutoscaler**: changes the number of replicas to meet a metric target.
- **VerticalPodAutoscaler**: recommends or sets CPU and memory requests.
- **Resource request**: the CPU and memory a container asks the scheduler to reserve.
- **Compute class**: an Autopilot setting that picks the kind of hardware for a Pod.
- **Pending Pod**: a Pod that the scheduler can't place yet.
