# Autoscaling: managed instance groups, Cloud Run and GKE

Traffic to your service doubles at nine every morning and falls away at night. If you size for the peak, you pay for idle machines all night. If you size for the average, users wait every morning. Autoscaling adds capacity when demand rises and removes it when demand falls. The skill is choosing the right **signal** to scale on, and knowing which **limits** will stop scaling before you expect.

## Managed instance groups

A **managed instance group (MIG)** runs identical Compute Engine VMs from one instance template. Its autoscaler can scale on:

- **Average CPU utilisation**: for example, keep the group at 60% CPU. Simple, and right for CPU-bound work.
- **Load balancing serving capacity**: scale on how full the backends are, by utilisation or requests per second, when the group is a backend of an Application Load Balancer.
- **Cloud Monitoring metrics**: any per-instance or per-group metric, such as a queue length or connections per VM.
- **Schedules**: a minimum number of VMs for a time window, such as 20 VMs from 08:45 on weekdays, so capacity is ready *before* the morning rush instead of reacting to it.

You can combine signals; the autoscaler picks whichever asks for the most VMs. Give new VMs an **initialisation period** so the autoscaler ignores their start-up CPU. For CPU-based scaling, **predictive autoscaling** can also forecast daily patterns from history.

```bash
gcloud compute instance-groups managed set-autoscaling web-mig \
  --zone us-central1-a \
  --min-num-replicas 2 \
  --max-num-replicas 10 \
  --target-cpu-utilization 0.6
```

**Autohealing** is a separate feature: a health check on the MIG recreates VMs that stop answering. Autoscaling changes *how many* VMs run; autohealing replaces *broken* ones.

## Cloud Run

Cloud Run scales container instances from zero on incoming requests. Four settings shape it:

- **Concurrency**: the maximum number of requests one instance handles at once (80 by default, up to 1,000). Low concurrency means more instances for the same traffic; high concurrency means fewer instances, but each must cope with many requests at once.
- **Minimum instances**: instances kept warm even with no traffic. This removes most **cold starts** (the delay while a new instance starts), but you pay for those instances while they idle.
- **Maximum instances**: a cap that protects your budget and your downstream systems.
- **CPU allocation (billing)**: with **request-based billing**, CPU is available only while a request is being handled; with **instance-based billing**, CPU stays allocated for the instance's whole life, which suits background work after the response.

```bash
gcloud run services update web --region us-central1 \
  --concurrency 80 --min-instances 1 --max-instances 20
```

Startup CPU boost and a small container image also make cold starts shorter.

## GKE

Google Kubernetes Engine (GKE) scales at two levels: pods and nodes.

| Autoscaler | Scales | Use it for |
|---|---|---|
| **Horizontal Pod Autoscaler (HPA)** | The number of pod replicas | Stateless services whose load spreads across replicas |
| **Vertical Pod Autoscaler (VPA)** | Each pod's CPU and memory requests | Right-sizing requests, workloads that can't scale out |
| **Cluster autoscaler** | The number of nodes in node pools | Adding nodes when pods can't be scheduled, removing idle ones |
| **Node auto-provisioning** | Creates and deletes whole node pools | Workloads that need machine shapes no pool has yet |

Don't let HPA and VPA both act on the same CPU or memory metric for one workload: they fight each other. Use VPA in recommendation mode, or scale HPA on a different metric. In **Autopilot** clusters, Google manages the nodes, so you mostly think about HPA and pod requests.

An HPA that keeps average CPU at 60% across 2 to 10 replicas:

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
        averageUtilization: 60
```

## Custom and external metrics

CPU is often the wrong signal. A worker that pulls messages from Pub/Sub may sit at low CPU while thousands of messages wait. Scale it on the **backlog** instead: the number of undelivered messages in its subscription. In GKE, an HPA can use custom metrics (from your pods) and external metrics (from Cloud Monitoring, such as a Pub/Sub backlog) through a metrics adapter; check the current GKE documentation for the setup. MIGs can scale on the same Cloud Monitoring metrics directly.

## Limits that cap scaling

An autoscaler happily asks for more than you can get. Before relying on it, check:

- **Quotas**: regional CPUs, GPUs and IP addresses. A scale-out that hits a quota simply fails.
- **Maximum settings**: max instances on Cloud Run, max replicas on an HPA, max size on a MIG or node pool.
- **Downstream limits**: databases accept a fixed number of connections. Twenty Cloud Run instances with a pool of ten connections each need 200 connections, and a database that allows 100 starts refusing them. Cap max instances or use a connection pooler.

## Try it

1. Open any Cloud Run service you have and choose **Edit & deploy new revision**.
2. Find the concurrency, minimum instances and maximum instances fields, and read the note the console shows about the cost of minimum instances.
3. Write down which signal you would use to scale: a web front end, a Pub/Sub worker and a nightly batch job.
4. Close the page without deploying. Nothing was created, so there is nothing to clean up.

## Exam tips

- A predictable daily peak points to **scheduled scaling** on a MIG (or minimum instances) so capacity is ready in advance.
- Queue workers scale on **backlog**, not CPU.
- **Cold starts** on Cloud Run point to **minimum instances**; runaway cost or a flooded database points to **maximum instances**.
- **HPA** scales pods out, **VPA** resizes pods, the **cluster autoscaler** adds nodes for pending pods, and **node auto-provisioning** adds node pools.
- Autohealing replaces unhealthy VMs; it is not autoscaling.

## Key terms

- **Managed instance group (MIG)**: identical VMs from one template, managed as a unit.
- **Concurrency**: the most requests one Cloud Run instance handles at once.
- **Cold start**: the delay while a new instance starts before it can serve.
- **Horizontal Pod Autoscaler**: changes the number of pod replicas.
- **Vertical Pod Autoscaler**: changes pods' CPU and memory requests.
- **Cluster autoscaler**: changes the number of nodes in node pools.
