# Right-sizing GKE, Cloud Run and Compute Engine workloads

A checkout service on GKE asks for 2 vCPUs and 4 GiB of memory per pod. On a normal day it uses a fifth of that. Nobody changed the numbers because nothing was broken. Multiply that by fifty workloads and you are paying for a cluster several times bigger than you need. Right-sizing means matching what you reserve to what you use, without hurting reliability.

## The idea in one line

You pay for what you **reserve**, not for what you use: the VM's machine type, the pod's resource requests, the Cloud Run instance's CPU and memory. Right-sizing closes the gap between the two, leaving enough headroom for peaks. Measure first, change one thing, then check your SLOs.

## Compute Engine

- **Machine type recommendations**: the machine type recommender compares a VM's recent CPU and memory use with its size and suggests a smaller (or larger) type, with the estimated saving.
- **Custom machine types**: choose the exact number of vCPUs and amount of memory, instead of the next predefined size up.
- **Idle resources**: recommenders also find idle VMs, unattached persistent disks and unused external IP addresses. These are pure waste.

Changing a VM's machine type needs a stop and start:

```bash
gcloud compute instances stop app-vm --zone=us-central1-a
gcloud compute instances set-machine-type app-vm \
  --zone=us-central1-a --machine-type=e2-standard-2
gcloud compute instances start app-vm --zone=us-central1-a
```

For a managed instance group, change the instance template and roll it out instead, so autoscaling and autohealing keep working.

## GKE: requests decide the bill

In Kubernetes, each container declares **requests** (what the scheduler reserves for it) and **limits** (the most it may use).

- On **GKE Standard** you pay for nodes. Oversized requests leave nodes half empty, and the cluster autoscaler adds nodes you don't need.
- On **GKE Autopilot** you pay for the resources your pods **request**. Oversized requests cost money directly.

Tools that help:

- **Vertical Pod Autoscaler (VPA)** in recommendation mode watches real usage and suggests requests, without changing anything.
- **GKE cost optimisation insights** in the console compare requests, limits and actual usage for clusters and workloads, and point to the biggest gaps.
- **GKE cost allocation** adds namespace and label detail to the Cloud Billing export, so each team sees its share of a shared cluster.

Set memory limits equal to memory requests for most workloads: memory can't be throttled, so a container that goes over its limit is killed.

### Worked example: a VPA recommendation

This VPA watches the `checkout` Deployment and only recommends:

```yaml
apiVersion: autoscaling.k8s.io/v1
kind: VerticalPodAutoscaler
metadata:
  name: checkout-vpa
spec:
  targetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: checkout
  updatePolicy:
    updateMode: "Off"
```

After it has seen a few days of traffic, `kubectl describe vpa checkout-vpa` shows a **target** recommendation for CPU and memory. The team lowers the requests in its manifest, ships the change through the normal pipeline, and watches the latency SLO for a week. On Standard clusters, VPA must be turned on for the cluster first; Autopilot has it on.

## Cloud Run

Cloud Run gives you four dials:

| Setting | What it changes |
|---|---|
| **Billing** | Request-based billing allocates CPU only while a request is handled; instance-based billing keeps CPU allocated for the instance's whole life |
| **Concurrency** | How many requests one instance handles at once. Higher concurrency means fewer instances |
| **Min instances** | Instances kept warm to avoid cold starts. They are billed while idle |
| **Memory and CPU** | The size of each instance. Set them from what the service really uses |

Choose **instance-based billing** for services that do work outside requests, such as background threads, or that are busy most of the time. Keep **request-based billing** for spiky traffic and services that are often idle. With gcloud, `--no-cpu-throttling` selects instance-based billing and `--cpu-throttling` selects request-based billing. Check the current documentation and pricing page for how each is charged.

```bash
gcloud run services update hello-devops --region=us-central1 \
  --concurrency=80 --min-instances=0 --memory=512Mi --cpu-throttling
```

## Scale down what nobody uses at night

Development and test environments often sit idle for most of the week.

- **Compute Engine**: instance schedules start and stop VMs at set times.
- **GKE**: a scheduled job resizes a non-production node pool to zero in the evening and back in the morning.
- **Cloud Run**: set min instances to zero outside working hours; it already scales to zero when idle.
- **Preview environments**: delete them automatically when the pull request closes.

## Check reliability after every change

Right-sizing can go too far. After each change, compare the four signals and the SLO with the week before. If latency or errors rise, or memory kills appear, roll back and choose a size between the two. Change one workload at a time, so you know which change caused what.

## Try it

1. In Cloud Shell, read the current settings of your service: `gcloud run services describe hello-devops --region=us-central1`.
2. Note the concurrency, min instances, memory and CPU billing setting.
3. Open the service's **Metrics** tab and compare the memory utilisation chart with the memory limit.
4. Nothing was changed, so there is nothing to clean up.

## Exam tips

- "Pods request far more than they use" points to **VPA recommendations** and lowering requests, not adding nodes.
- On **Autopilot**, you pay for pod requests, so right-sizing requests lowers the bill directly.
- "Service does background work after the response" points to **instance-based billing** on Cloud Run.
- Idle VMs, unattached disks and unused IP addresses are found by **recommenders**; delete or stop them.
- Every right-sizing change is followed by an **SLO check**.

## Key terms

- **Right-sizing**: matching reserved resources to real usage plus headroom.
- **Requests and limits**: what Kubernetes reserves for a container and the most it may use.
- **Vertical Pod Autoscaler**: suggests or sets pod requests from observed usage.
- **Custom machine type**: a VM with a chosen number of vCPUs and amount of memory.
- **Request-based billing**: Cloud Run CPU allocated only while handling requests.
