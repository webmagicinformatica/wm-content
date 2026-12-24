# Attaching GPUs and TPUs: VMs, GKE node pools and quotas

A data scientist asks for "a GPU machine for a week" to fine-tune a model, and a platform team wants their GKE cluster to run a few inference Pods on GPUs. The first attempt fails: the chosen zone has no such GPU, and the project's GPU quota is zero. Attaching accelerators is mostly about three things: picking the right machine, finding a zone that has it, and having the quota.

## GPU machine choices on Compute Engine

There are two ways to get GPUs on a VM:

- **Accelerator-optimized machine types** come with GPUs built in. Examples: the **G2** series with NVIDIA L4 GPUs for inference and graphics, the **G4** series with NVIDIA RTX PRO 6000 Blackwell GPUs for inference, graphics and simulation, the **A3** series with NVIDIA H100 GPUs and the **A4** series with NVIDIA B200 GPUs for large-scale training. The machine type decides the number of GPUs.
- **N1 general-purpose VMs** with attached GPUs, such as NVIDIA T4, where you choose the GPU type and count yourself.

```bash
# An accelerator-optimized VM: the GPU comes with g2-standard-4
gcloud compute instances create infer-1 --zone=us-central1-a \
  --machine-type=g2-standard-4 --maintenance-policy=TERMINATE \
  --image-family=debian-12 --image-project=debian-cloud --boot-disk-size=100GB

# An N1 VM with one attached T4
gcloud compute instances create train-1 --zone=us-central1-a \
  --machine-type=n1-standard-8 \
  --accelerator=type=nvidia-tesla-t4,count=1 \
  --maintenance-policy=TERMINATE
```

Two details matter:

- **Host maintenance**: VMs with GPUs can't live-migrate, so the on-host-maintenance policy is `TERMINATE`; plan for restarts during maintenance events.
- **Drivers**: install the NVIDIA driver (Google provides an installation script), or start from an image that has it, such as a Deep Learning VM image.

## Availability and quota

Accelerators exist only in some zones. Check before you choose:

```bash
gcloud compute accelerator-types list --filter="name:nvidia-l4"
```

GPU **quotas** are per region for each GPU type, plus a global "GPUs (all regions)" quota. In many new projects these start at zero, so request an increase from **IAM & Admin > Quotas & system limits** early.

## GPUs on GKE

On a **Standard** cluster, add a node pool with GPUs. GKE can install the driver for you:

```bash
gcloud container node-pools create gpu-pool \
  --cluster=ml-cluster --location=us-central1 --node-locations=us-central1-a \
  --machine-type=g2-standard-4 \
  --accelerator=type=nvidia-l4,count=1,gpu-driver-version=default \
  --num-nodes=1 --enable-autoscaling --min-nodes=0 --max-nodes=3
```

GPU nodes get a taint, so only Pods that request GPUs (`resources.limits: nvidia.com/gpu: 1`) land there. On **Autopilot**, there are no node pools to create: a Pod asks for a GPU with a nodeSelector such as `cloud.google.com/gke-accelerator: nvidia-l4` and a `nvidia.com/gpu` limit, and Autopilot provisions a matching node.

## TPUs

**Cloud TPUs** are Google's accelerators for large matrix workloads, mainly training and serving models built with JAX, PyTorch/XLA or TensorFlow.

- A **TPU VM** is created with `gcloud compute tpus tpu-vm create`, choosing an accelerator type (the TPU version and slice size) and a software version.
- When capacity is short, **queued resources** (`gcloud compute tpus queued-resources create`) wait for capacity instead of failing.
- GKE supports **TPU node pools** and Autopilot TPU Pods, in the same way as GPUs.

Prefer GPUs for broad framework support, graphics and many inference cases; consider TPUs for large training jobs on frameworks that support them well.

## Keeping the bill under control

Accelerators are the most expensive resources most projects use. Options include **Spot VMs** for interruptible work, **Dynamic Workload Scheduler** (flex-start) to get capacity for a job for a set time, **committed use discounts** for steady use, node pools that scale to zero, and deleting idle VMs and TPUs straight away. Check the current pricing page for each option.

## Try it

1. Run `gcloud compute accelerator-types list --filter="zone:us-central1-a"` and note which GPUs that zone offers.
2. Open **IAM & Admin > Quotas & system limits** and find the GPU quota for one GPU type in your region, and the "GPUs (all regions)" quota.
3. If your quota allows it, create a small `g2-standard-4` Spot VM (`--provisioning-model=SPOT`) and run `nvidia-smi` after installing the driver.
4. Clean up: delete the VM straight away with `gcloud compute instances delete`.

## Exam tips

- GPU VMs need `--maintenance-policy=TERMINATE`; they can't live-migrate.
- "GPU creation fails in a zone" points to zone availability or regional GPU quota.
- On GKE Standard, GPUs come from a GPU node pool; on Autopilot, from the Pod's GPU request and nodeSelector.
- TPUs suit large ML training on supported frameworks; GPUs suit general ML, inference and graphics.

## Key terms

- **Accelerator-optimized machine type**: a machine type with GPUs built in, such as G2 or A3.
- **On-host maintenance policy**: what happens to a VM during host maintenance; `TERMINATE` for GPUs.
- **GPU node pool**: GKE nodes with GPUs attached.
- **TPU VM**: a VM with direct access to Cloud TPU chips.
- **Queued resource**: a TPU request that waits for capacity.
