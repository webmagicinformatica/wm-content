# Compute Engine: machine families, machine types and images

You need a server for a small internal web app. Compute Engine offers dozens of machine series and hundreds of machine types, and a long list of operating system images. It is easy to pick something too big, too small or on the wrong processor. A few rules make the choice quick.

## Compute Engine in one paragraph

**Compute Engine** gives you virtual machines (VMs, also called instances) on Google's infrastructure. A VM lives in one **zone**, has a **machine type** (vCPUs and memory), a **boot disk** made from an **image**, a network interface in a VPC subnet, and optionally a **service account** so it can call Google Cloud APIs. You pay per second while it runs, with a one-minute minimum, and for its disks whether it runs or not.

## Machine families and series

Machine types are grouped into **families** by purpose, and each family has **series** (generations and processor types).

| Family | Example series | Good for |
|---|---|---|
| General-purpose | E2 (lowest cost), N4 and N2 (balanced), C4 and C4D (high performance), C4A (Google Axion, Arm), Tau T2D | Web servers, apps, small databases, development |
| Compute-optimized | H-series, C2 | High-performance computing, gaming servers |
| Memory-optimized | M-series | Very large in-memory databases such as SAP HANA |
| Accelerator-optimized | A-series and G-series (with GPUs) | Machine learning, inference, graphics |
| Storage-optimized | Z3 | Very high local storage throughput |

Start with **general-purpose**. E2 is the cheapest place to begin; N4 or C4 when you need steadier or faster performance. Arm-based series such as C4A can cost less for the same work, if your software runs on Arm.

## Machine types

A **machine type** is a size within a series, written `series-shape-vCPUs`:

- **Predefined**: `e2-medium`, `n4-standard-4` (4 vCPUs, 4 GB per vCPU), `n4-highmem-8` (more memory per vCPU), `n4-highcpu-16` (less).
- **Shared-core**: `e2-micro`, `e2-small` and `e2-medium` share physical cores and can burst for short periods. Good for light or test workloads.
- **Custom machine types**: on some series, such as E2, N2 and N4, you choose the vCPUs and memory yourself, for example `e2-custom-4-8192` (4 vCPUs, 8,192 MB). Useful when a predefined size wastes memory or CPU.

You can change a machine type later: stop the VM, change it, start it again.

## Images

The boot disk is created from an **image**:

- **Public images** maintained by Google and vendors: Debian, Ubuntu, Rocky Linux, Red Hat Enterprise Linux, SUSE, Windows Server, and Container-Optimized OS for running containers. Premium images (such as Windows Server and RHEL) add a licence charge.
- **Image families** point to the latest image in a line, for example family `debian-12` in project `debian-cloud`. Using a family gets you the newest patched image without changing scripts.
- **Custom images** you create from a disk or another image, to bake in your software; you can share them with other projects.
- **Machine images** capture a whole VM: all its disks, machine type, metadata and network settings. Good for backups and cloning a VM exactly.

## Creating a VM

The console's **Create instance** page asks for a name, region and zone, machine configuration, boot disk, identity and API access (service account), firewall checkboxes, and advanced options such as networking, labels and a startup script. The **Equivalent code** link shows the matching command:

```bash
gcloud compute instances create web-1 \
  --zone=us-central1-a \
  --machine-type=e2-medium \
  --image-family=debian-12 --image-project=debian-cloud \
  --boot-disk-size=20GB \
  --labels=app=web,env=dev
```

## VM states and costs

A VM moves through states: `PROVISIONING`, `STAGING`, `RUNNING`, `STOPPING`, then `TERMINATED` (stopped), and back to `RUNNING` when started. You can also **suspend** a VM, which saves its memory to disk.

- **Running**: you pay for vCPUs, memory, disks and any external IP.
- **Stopped** (`TERMINATED`): no vCPU or memory charge, but disks and reserved static IPs are still charged.
- **Deleted**: the VM and, by default, its boot disk are gone.

```bash
gcloud compute instances list
gcloud compute instances stop web-1 --zone=us-central1-a
gcloud compute instances start web-1 --zone=us-central1-a
gcloud compute instances delete web-1 --zone=us-central1-a
```

## Worked example: right-sizing a choice

An internal app needs about 2 vCPUs and 3 GB of memory, used in office hours. `e2-medium` (2 shared vCPUs, 4 GB) is a cheap fit for light load. If monitoring later shows the CPU busy all day, move to `e2-standard-2` or `n4-standard-2`, or a custom type with exactly the memory you need. Stopping it outside office hours with an instance schedule, which stops and starts VMs at set times, cuts the vCPU and memory cost further.

## Try it

1. List the public Debian images: `gcloud compute images list --filter="family~debian"`.
2. Create an `e2-micro` VM in `us-central1-a` from family `debian-12` with the label `env=practice`.
3. Run `gcloud compute instances describe NAME --zone=us-central1-a --format="value(status,machineType)"`.
4. Stop it and check its status again.
5. Clean up: `gcloud compute instances delete NAME --zone=us-central1-a`.

## Exam tips

- Start with general-purpose machine types; choose memory-, compute- or accelerator-optimized only when the workload clearly needs them.
- Custom machine types fit workloads whose CPU-to-memory ratio doesn't match a predefined type.
- Use image families so new VMs get the latest patched image.
- A stopped VM still costs money for its disks and reserved IPs.

## Key terms

- **Machine family / series**: a group of machine types for a purpose and processor generation.
- **Machine type**: the vCPUs and memory of a VM, such as `n4-standard-4`.
- **Custom machine type**: a size where you choose vCPUs and memory.
- **Image family**: a name that always points to the latest image in a line.
- **Custom image**: an image you create with your own software.
- **Machine image**: a copy of a whole VM, all disks and settings.
