# GKE node pools in operation: add, change, autoscale, upgrade and remove

Your Standard GKE cluster runs everything on one pool of `e2-standard-4` nodes. Now the team wants cheaper Spot nodes for batch jobs, more memory for one service, and a way to stop paying for idle nodes at night. All of that is node pool work, and doing it safely means knowing what can change in place and what needs a new pool.

## What a node pool is

A **node pool** is a group of nodes in one cluster that share a configuration: machine type, boot disk, node image, labels, taints, Spot or standard provisioning, and service account. A **Standard** cluster can have many pools; workloads choose pools through labels and taints. In **Autopilot**, Google manages nodes for you, so there are no pools to operate.

## Adding a pool

```bash
gcloud container node-pools create spot-pool \
  --cluster=prod-cluster --location=us-central1 \
  --machine-type=e2-standard-4 --spot \
  --num-nodes=1 \
  --node-labels=pool=spot \
  --node-taints=spot=true:NoSchedule
```

`--num-nodes` is per zone: in a regional cluster with three zones, `--num-nodes=1` gives three nodes. The taint keeps ordinary Pods off the Spot nodes; batch Pods add a matching toleration and a `nodeSelector` on `pool: spot` (or on the built-in label `cloud.google.com/gke-nodepool: spot-pool`).

## Changing a pool

- **Resize** by hand: `gcloud container clusters resize prod-cluster --node-pool=spot-pool --num-nodes=2 --location=us-central1`.
- **Update in place**: labels, taints, autoscaling limits and several other settings with `gcloud container node-pools update`.
- **Machine type or disk**: `gcloud container node-pools update --machine-type` (or `--disk-type`, `--disk-size`) recreates the nodes using the pool's upgrade strategy. For full control, or to change CPU architecture, create a new pool, move workloads over, then delete the old pool.

## Autoscaling

The **cluster autoscaler** adds nodes to a pool when Pods are pending for lack of room, and removes nodes that stay under-used.

```bash
gcloud container node-pools update spot-pool \
  --cluster=prod-cluster --location=us-central1 \
  --enable-autoscaling --min-nodes=0 --max-nodes=5
```

`--min-nodes` and `--max-nodes` are per zone; `--total-min-nodes` and `--total-max-nodes` set limits for the whole pool. A minimum of zero lets a pool cost nothing when idle. **Node auto-provisioning** goes further: it creates and deletes whole node pools to fit pending Pods, within CPU and memory limits you set for the cluster.

## Upgrades

GKE upgrades the control plane and nodes automatically, following the cluster's **release channel** (Rapid, Regular, Stable or Extended). You control when with **maintenance windows** and **maintenance exclusions**, and how with the pool's upgrade strategy:

| Strategy | How it works | Good for |
|---|---|---|
| **Surge upgrade** (default) | Adds up to `max-surge` new nodes and takes down up to `max-unavailable` old ones at a time | Most pools; cheap and gradual |
| **Blue-green upgrade** | Creates a full new set of nodes, moves workloads, keeps the old set for a soak time so you can roll back | Sensitive workloads that need a quick rollback |

You can also start an upgrade yourself with `gcloud container clusters upgrade prod-cluster --node-pool=spot-pool --location=us-central1`.

## Removing a pool safely

Before deleting a pool, make sure its workloads can run elsewhere. Cordon and drain the nodes (`kubectl cordon`, `kubectl drain --ignore-daemonsets`), or let GKE drain them during deletion. **PodDisruptionBudgets** limit how many Pods of an app are taken down at once. Then:

```bash
gcloud container node-pools delete old-pool --cluster=prod-cluster --location=us-central1
```

## Worked example: moving to bigger nodes

1. Create `mem-pool` with `e2-highmem-4` nodes and the label `pool=mem`.
2. Add `nodeSelector: {pool: mem}` to the memory-hungry Deployment and apply it; its Pods move.
3. Cordon and drain the nodes of the old pool, check the Pods are running elsewhere, then delete the old pool.

## Try it

1. Create a small zonal Standard cluster with one `e2-medium` node.
2. Add a Spot pool with the label `pool=spot`, autoscaling from 0 to 2.
3. Deploy a Pod with `nodeSelector: {pool: spot}` and watch a Spot node appear (`kubectl get nodes -w`).
4. Clean up: delete the cluster with `gcloud container clusters delete`.

## Exam tips

- Different machine types or Spot nodes in one cluster: add a node pool, and steer Pods with labels, taints and tolerations.
- `gcloud container clusters resize --node-pool` changes the size by hand; autoscaling sets min and max per zone.
- Upgrades follow the release channel; maintenance windows and exclusions control timing; surge or blue-green control the method.
- Drain before you delete a pool, and respect PodDisruptionBudgets.

## Key terms

- **Node pool**: a group of identically configured nodes in a GKE cluster.
- **Cluster autoscaler**: adds and removes nodes in a pool based on pending Pods and usage.
- **Node auto-provisioning**: creates and deletes node pools automatically.
- **Release channel**: the upgrade track a cluster follows.
- **Surge / blue-green upgrade**: the two node upgrade strategies.
