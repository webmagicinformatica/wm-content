# Training and serving at scale: GPUs, TPUs, consumption models and where to run them

A media company wants to fine-tune a large model on its archive, then serve it to millions of viewers. Training needs hundreds of accelerators for a few weeks; serving needs a steady pool that grows on busy evenings. Getting the accelerators, paying for them sensibly and running them on the right platform are architecture decisions, and getting them wrong means either an idle bill or a launch with no capacity.

## GPUs or TPUs

| | GPUs | TPUs |
|---|---|---|
| What | NVIDIA accelerators on Compute Engine VMs (**A-series** for large training and serving, **G-series** for cost-efficient inference and graphics) | Google's own accelerators, built for large matrix maths, used in **slices** of many chips |
| Frameworks | Broad: PyTorch, TensorFlow, JAX and most libraries | JAX, PyTorch (with PyTorch/XLA) and TensorFlow |
| Best for | Wide library support, custom CUDA code, mixed workloads | Large-scale training and high-volume serving of models that fit the TPU software stack |

Check current machine types and chip generations on the docs pages; both families change often.

## Consumption models

- **On-demand:** pay as you go, if capacity is available.
- **Spot VMs:** large discount, but can be stopped at any time. Fine for fault-tolerant jobs that checkpoint often.
- **Reservations:** hold capacity in a zone for when you need it; combine with **committed use discounts** for steady serving.
- **Dynamic Workload Scheduler:** **flex-start** queues a job and starts it when all requested accelerators are available, for up to seven days, at a lower price; **calendar mode** reserves accelerators for a fixed future period, such as two weeks of training.

## Where to run

| Platform | Choose when |
|---|---|
| **Agent Platform** custom training and endpoints | You want managed training jobs and autoscaled serving with little infrastructure work |
| **GKE** with GPU or TPU node pools | You need control over scheduling, many models, or portability, and have Kubernetes skills |
| **Cloud Run with GPUs** | Serverless inference for smaller models that scales to zero |
| **Cloud Run functions** | Light event-driven AI tasks, such as calling a model when a file arrives |
| **Compute Engine** | Full control over VMs and drivers |

## Large-scale training

- **Multi-host slices** spread one job across many TPU hosts or GPU VMs with fast interconnects.
- **Checkpointing** saves progress often to **Cloud Storage** or **Managed Lustre** (a high-performance parallel file system), so a failure or Spot pre-emption costs minutes, not days.
- **Cluster Director** deploys and manages large clusters of accelerators, with topology-aware placement and health checks.
- These pieces together form **AI Hypercomputer**: accelerators, storage, networking and software tuned to work together.

## Serving optimisation

- **Autoscale** endpoints on traffic or accelerator use.
- **Batch** requests to use accelerators fully.
- Use a **smaller or distilled model** where quality allows.
- **Cache** repeated prompts or responses.
- Put latency-sensitive serving in regions close to users.

## Quotas and capacity

Accelerator quotas are per region and often start low. **Request quota early**, check which regions and zones have the accelerator you need, and use reservations or calendar mode for launches you can't miss.

## Worked example: a media company

1. Fine-tuning: a TPU slice booked with calendar mode for two weeks, checkpoints every 30 minutes to Cloud Storage.
2. Experiments: small GPU jobs on Spot VMs through Agent Platform custom training.
3. Serving: GKE with GPU node pools in two regions, a reservation for the base load and autoscaling for evenings; a small summarisation model on Cloud Run with GPUs.

## Try it

1. See which accelerators a zone offers: `gcloud compute accelerator-types list --filter="zone:us-central1-a"`
2. See TPU types: `gcloud compute tpus accelerator-types list --zone=us-central1-a`
3. Check GPU quota in **IAM & Admin > Quotas**, filtering for GPUs. Nothing to clean up.

## Exam tips

- Fault-tolerant training at lowest cost: Spot VMs with checkpointing.
- Guaranteed capacity for a fixed training window: Dynamic Workload Scheduler calendar mode or reservations.
- Managed training and serving with little ops: Agent Platform.
- Control and many models: GKE node pools.
- Serverless inference that scales to zero: Cloud Run with GPUs.

## Key terms

- **Slice:** a group of TPU chips connected to work as one.
- **Checkpoint:** a saved copy of training progress.
- **Flex-start:** a mode that starts a job when its accelerators are available.
- **Inference:** using a trained model to make predictions.
