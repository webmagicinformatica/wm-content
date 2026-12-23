# Safe patching and upgrades on GKE, and isolating agents with GKE Agent Sandbox

A GKE cluster upgrades itself on a Tuesday afternoon. The nodes are replaced, all three replicas of your checkout service end up on nodes that drain at the same moment, and users see errors for a few minutes. Nothing was broken; the upgrade simply wasn't planned. This page covers how to control when and how upgrades happen on GKE and on VMs, and how to run code written by AI agents without trusting it.

## Release channels and auto-upgrade

GKE keeps clusters on supported Kubernetes versions by **auto-upgrading** them. A **release channel** decides how new the versions are:

| Channel | Gets versions | Fits |
|---|---|---|
| **Rapid** | Earliest | Testing new features, non-production |
| **Regular** | After Rapid (the default) | Most production clusters |
| **Stable** | After Regular has run them longer | Clusters that value stability over new features |
| **Extended** | Stays on a minor version longer | Teams that need more time between minor upgrades; the extra support period costs more, so check the pricing page |

A common pattern is a staging cluster one channel ahead of production, so you meet a new version in staging first.

You control **when** upgrades happen with:

- **Maintenance windows**: recurring times when automatic maintenance may run, such as weekend nights.
- **Maintenance exclusions**: periods when certain upgrades must not run, such as a sales event. Exclusion types can block all upgrades, minor upgrades, or minor and node upgrades. Their limits are in the documentation.

Security patches can still apply in some cases, so don't treat a window as a guarantee of no change.

## Node pool upgrade strategies

When nodes upgrade, GKE replaces them. Two strategies exist on Standard clusters:

- **Surge upgrades** (the default): GKE adds extra nodes (`max-surge`) and takes some nodes down at once (`max-unavailable`), working through the pool in a rolling way. Cheap and simple; rollback means another upgrade.
- **Blue-green upgrades**: GKE creates a new set of nodes (green), moves workloads over in batches with a **soak time** between them, and keeps the old nodes (blue) until you are happy. You can roll back quickly during the soak, but you pay for two sets of nodes for a while.

```bash
gcloud container node-pools update default-pool \
  --cluster=prod-cluster --region=us-central1 \
  --max-surge-upgrade=1 --max-unavailable-upgrade=0
```

With `max-unavailable` at 0, capacity never drops during the upgrade.

### PodDisruptionBudgets

Whichever strategy you choose, nodes are **drained**: pods are evicted and rescheduled. A **PodDisruptionBudget** (PDB) tells Kubernetes how many replicas must stay running during voluntary disruptions like this:

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: checkout-pdb
spec:
  minAvailable: 2
  selector:
    matchLabels:
      app: checkout
```

GKE respects PDBs during node upgrades for a limited time before it continues, so a PDB that can never be satisfied (for example `minAvailable: 3` with three replicas) only delays the upgrade. Spread replicas across nodes and zones too.

## Autopilot vs Standard

In **Autopilot**, Google manages the nodes: upgrades, node pools, scaling and many security settings. Clusters are always on a release channel, and you pay for what pods request. In **Standard**, you manage node pools, choose upgrade strategies and pay for the nodes. If a team wants less operational work, Autopilot is usually the answer; Standard fits when you need node-level control.

## Patching VMs

Not everything runs in containers.

- **VM Manager OS patch management** runs **patch jobs** on Compute Engine VMs now or on a **schedule** (patch deployments), with a rollout that goes zone by zone and reports which VMs succeeded. The OS Config agent must be running on the VMs.
- For **managed instance groups** (MIGs), don't patch in place. Build a new image, create a new instance template, and run a **rolling update**:

```bash
gcloud compute instance-groups managed rolling-action start-update web-mig \
  --version=template=web-template-v2 \
  --max-surge=1 --max-unavailable=0 --zone=us-central1-a
```

- **Image families** point to the newest image in a family, such as `debian-12`. Publish your own hardened images into your own family, and deprecate a bad image so new VMs stop using it.

## GKE Agent Sandbox

AI agents increasingly **write and run code**: a data analysis script, a test, a tool call. That code is untrusted. It might be wrong, or a prompt injection might make it hostile. Running it in an ordinary pod next to your services, with your service account, is risky.

**GKE Agent Sandbox** runs agent-generated code in isolated sandboxes on GKE. It builds on **gVisor**, the same sandboxing behind GKE Sandbox, which gives each sandbox its own user-space kernel so code can't reach the host kernel directly. The design aims at many short-lived sandboxes that start quickly. Pair it with:

- no access to the cluster's or project's credentials,
- tight network policy (no internal services unless needed),
- resource limits and timeouts.

It is new, and its setup steps and APIs are changing, so check the current documentation before you build on it. For comparison, classic GKE Sandbox selects gVisor for a pod with `runtimeClassName: gvisor` on a node pool that has sandboxing turned on.

## Try it

This reads only and costs nothing. In Cloud Shell, list the versions each channel offers:

```bash
gcloud container get-server-config --region=us-central1 \
  --format="yaml(channels)"
```

You'll see each channel with its default and valid versions. Nothing to clean up.

## Exam tips

- "Fewest surprises in production" points to **Stable** (or Regular) channels with **maintenance windows** and **exclusions** for busy periods.
- Fast rollback during node upgrades points to **blue-green**; lowest cost points to **surge**.
- A **PodDisruptionBudget** keeps enough replicas serving while nodes drain.
- Patch MIGs with a **new template and a rolling update**; patch standalone VMs with **VM Manager**.
- Untrusted, agent-generated code belongs in **GKE Agent Sandbox**, with no credentials and limited network.

## Key terms

- **Release channel**: how quickly a cluster receives new GKE versions.
- **Maintenance exclusion**: a period when chosen upgrades must not run.
- **Surge / blue-green upgrade**: rolling node replacement vs a parallel node set with soak time.
- **PodDisruptionBudget**: the minimum replicas to keep during voluntary disruptions.
- **gVisor**: a user-space kernel that isolates containers from the host.
