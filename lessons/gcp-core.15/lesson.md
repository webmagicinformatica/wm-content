# Spot VMs, availability policies, GPUs and TPUs, and VM Manager

A data team runs a nightly batch job on twenty large VMs and wants the bill cut sharply. A machine learning team needs GPUs and keeps getting "resource not available". Operations wants every VM patched on a schedule without logging in to each one. Each has a Compute Engine answer.

## Spot VMs

**Spot VMs** use spare Compute Engine capacity at a much lower price than standard VMs. The trade-off: Google can **preempt** (stop or delete) a Spot VM at any time when it needs the capacity back, with about 30 seconds' notice, and there is no guarantee one is available when you ask.

- Choose the action on preemption: **STOP** (keep the disks, start it again later) or **DELETE**.
- There is no maximum runtime, but you can set one if you want.
- **Preemptible VMs** are the older version, always stopped after at most 24 hours; new work should use Spot VMs.
- Good fits: batch processing, rendering, CI build agents, and stateless workers in a managed instance group that replaces preempted VMs. Bad fits: databases, single servers that must stay up.

```bash
gcloud compute instances create batch-1 --zone=us-central1-a \
  --machine-type=e2-standard-4 \
  --provisioning-model=SPOT --instance-termination-action=STOP
```

Your code can watch for preemption by checking the metadata server key `instance/preempted`, and should save its progress often so a restart costs little.

## Availability policies

Google maintains the physical hosts under your VMs. The **availability policy** says what happens to a VM during host maintenance:

- **On host maintenance: Migrate** (the default for most VMs): **live migration** moves the running VM to another host with no reboot.
- **On host maintenance: Terminate**: the VM is stopped, and restarted if automatic restart is on. VMs with GPUs usually need this setting, and so do Spot VMs.
- **Automatic restart**: whether Compute Engine restarts a VM that crashed or was stopped by the system.

```bash
gcloud compute instances set-scheduling web-1 --zone=us-central1-a \
  --maintenance-policy=MIGRATE --restart-on-failure
```

## GPUs and TPUs

- **GPUs** (graphics processing units) speed up machine learning training and inference, video and graphics. They come with **accelerator-optimized** machine series, such as G-series with NVIDIA L4 GPUs for inference and A-series with NVIDIA H100, H200, B200 and newer for training; on some older series you attach GPUs to the VM yourself. Older GPU models are being retired: NVIDIA P100 was shut down in 2026, and P4 and T4 are deprecated, so choose a current model for new work.
- **TPUs** (Tensor Processing Units) are Google's own accelerators for large machine learning models, offered as **Cloud TPU**.
- Rule of thumb: GPUs for broad framework support and smaller jobs; TPUs for very large-scale training and serving that suits them.

Accelerators are scarce. Check which zones offer a type with `gcloud compute accelerator-types list`, check your GPU quota per region, and use **reservations** to hold capacity for a planned period, or the **Dynamic Workload Scheduler** to queue a request until capacity is free.

## VM Manager

**VM Manager** manages the operating systems of many VMs through the **OS Config agent**, which is preinstalled on most public images. Enable the OS Config API and the metadata `enable-osconfig=TRUE`, and you get:

- **OS inventory**: installed packages and available updates on each VM;
- **Patch management**: run a patch job now, or a **patch deployment** on a schedule, for chosen VMs by label, zone or name, with pre and post scripts and a rollout plan, and a dashboard of compliance;
- **OS policies**: keep packages, files and services in a desired state, for example "the monitoring agent is installed and running".

```bash
gcloud services enable osconfig.googleapis.com
gcloud compute project-info add-metadata --metadata=enable-osconfig=TRUE
gcloud compute os-config patch-jobs execute --instance-filter-all \
  --description="Monthly patch" --display-name="monthly-patch"
```

## Worked example: the nightly batch job

The data team moves its job to a managed instance group of Spot VMs. Each worker takes tasks from a queue and saves results after each task. When a VM is preempted, the group recreates it when capacity returns, and the work continues from the queue. The job takes a little longer on busy nights, and the bill falls sharply.

## Try it

1. Create an `e2-micro` Spot VM with termination action STOP.
2. Describe it: `gcloud compute instances describe NAME --zone=ZONE --format="value(scheduling)"` and find `provisioningModel: SPOT`.
3. Run `gcloud compute accelerator-types list --filter="zone:us-central1-a"` to see the GPUs offered there.
4. Open **Compute Engine > VM Manager > Patch** in the console and look at the dashboard.
5. Clean up: delete the Spot VM.

## Exam tips

- Fault-tolerant batch work at the lowest cost: Spot VMs (preemptible VMs are the older, 24-hour version).
- Spot VMs and most GPU VMs can't live-migrate: their maintenance policy is terminate.
- "Patch all VMs on a schedule and report compliance" points to VM Manager patch deployments.
- No GPUs available in a zone: try another zone, check quota, or use reservations or the Dynamic Workload Scheduler.

## Key terms

- **Spot VM**: a low-cost VM that Google can preempt at any time.
- **Preemption**: Google stopping or deleting a Spot VM to reclaim capacity.
- **Live migration**: moving a running VM to another host without a reboot.
- **Availability policy**: maintenance behaviour and automatic restart settings.
- **Cloud TPU**: Google's machine learning accelerator.
- **VM Manager**: OS inventory, patching and OS policies for fleets of VMs.
