# Google Kubernetes Engine: Autopilot and Standard, regional and private clusters, node pools

Your team has decided to run its services on Kubernetes. Before the first Pod starts, you face several choices: who manages the nodes, how many zones the cluster spans, whether nodes get public IP addresses, and how upgrades happen. Making these choices well at creation matters, because some of them can't be changed later.

## What GKE does for you

**Google Kubernetes Engine (GKE)** runs the Kubernetes **control plane** for you: the API server, scheduler and cluster state are managed, patched and upgraded by Google. What differs between the two modes is who manages the **nodes**, the VMs where your Pods run.

| | Autopilot | Standard |
|---|---|---|
| Nodes | Google manages them | You manage **node pools** |
| You pay for | The CPU, memory and storage your **Pods request** | Each **node** (VM), whether full or empty |
| Security | Hardened defaults applied for you | You configure them |
| Flexibility | Choose **compute classes** for special hardware | Any machine type, node settings and add-ons |

**Autopilot** is the recommended mode for most workloads. Think of Standard as renting a kitchen and hiring your own cooks, and Autopilot as ordering from the menu and paying only for what you eat. Both modes have a cluster management fee; GKE's free tier gives a monthly credit that covers one zonal or Autopilot cluster per billing account. Check the pricing page for the details.

## Zonal and regional clusters

- A **zonal** cluster has one control plane in one zone. If that zone has a problem, you can't change the cluster until it recovers.
- A **regional** cluster replicates the control plane and nodes across **three zones** in a region. It keeps running through a zone failure and allows control plane upgrades without downtime.

Autopilot clusters are always regional. For production on Standard, prefer regional.

## Networking: VPC-native and private clusters

- **VPC-native** clusters give Pods and Services IP addresses from **secondary ranges** of the cluster's subnet. Pods are then directly reachable inside the VPC network, and firewall rules and routes understand them. This is the default and recommended setup.
- In a **private cluster**, nodes have **internal IP addresses only**, so they can't be reached from the internet. To pull public images or call outside APIs, nodes use **Cloud NAT** for outbound traffic.
- You reach the control plane through its **DNS-based endpoint**, controlled with IAM, or through an IP endpoint limited by **authorised networks**.

## Node pools in Standard mode

A **node pool** is a group of nodes with the same configuration. A cluster can have several:

- **Machine type**, such as general-purpose or memory-optimised.
- **Spot nodes**: much cheaper VMs that Google can reclaim at short notice; good for fault-tolerant batch work.
- **GPUs** for machine learning.
- **Cluster autoscaler** adds or removes nodes based on Pods waiting to be scheduled.
- **Auto-repair** replaces unhealthy nodes; **auto-upgrade** keeps node versions current.

In Autopilot, you ask for special hardware with **compute classes** in your Pod spec instead of node pools.

## Upgrades: release channels

GKE upgrades the control plane for you. A **release channel** decides how quickly new Kubernetes versions arrive:

- **Rapid**: newest versions first, for testing.
- **Regular**: the default balance.
- **Stable**: versions that have been out longer.
- **Extended**: longer support for teams that need to upgrade less often.

**Maintenance windows** say when upgrades may happen, and **maintenance exclusions** block them during busy periods.

## Connecting with kubectl

```bash
gcloud container clusters get-credentials web-auto --region=us-central1
kubectl get nodes
```

`get-credentials` writes the cluster's details to your kubeconfig. `kubectl` then authenticates through the **gke-gcloud-auth-plugin**, which uses your gcloud credentials. Cloud Shell has both installed.

## Worked example

```bash
gcloud container clusters create-auto web-auto --region=us-central1

gcloud container clusters create batch-std --region=us-central1 \
    --num-nodes=1 --release-channel=regular
gcloud container node-pools create spot-pool --cluster=batch-std \
    --region=us-central1 --spot --machine-type=e2-standard-4 \
    --enable-autoscaling --min-nodes=0 --max-nodes=3
```

The web team gets an Autopilot cluster: regional, nodes managed by Google, billed per Pod request. The data team needs specific settings, so it gets a regional Standard cluster. `--num-nodes=1` means one node **per zone**, so three nodes in total. A Spot node pool that scales from zero to three nodes per zone runs batch jobs cheaply.

## Try it

1. Create an Autopilot cluster: `gcloud container clusters create-auto demo-auto --region=us-central1`. It takes several minutes and costs money while it exists.
2. Connect: `gcloud container clusters get-credentials demo-auto --region=us-central1`, then `kubectl get nodes`. Autopilot may show few or no nodes until you deploy something.
3. In the console, open the cluster's **Details** tab and find its release channel and maintenance window.
4. Clean up: `gcloud container clusters delete demo-auto --region=us-central1`.

## Exam tips

- Recommended mode with no node management and per-Pod billing: Autopilot.
- Survive a zone failure: a regional cluster (control plane and nodes in three zones).
- Nodes without public IPs: a private cluster, with Cloud NAT for outbound traffic.
- Cheap, interruptible capacity for batch: Spot node pools; control upgrade timing with release channels and maintenance windows.

## Key terms

- **Control plane**: the managed Kubernetes API and scheduler.
- **Node pool**: a group of nodes with the same configuration.
- **VPC-native**: Pods and Services use subnet secondary ranges.
- **Release channel**: how quickly a cluster receives new versions.
- **Compute class**: an Autopilot way to request specific hardware.
