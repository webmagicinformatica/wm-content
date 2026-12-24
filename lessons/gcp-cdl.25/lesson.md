# Compute Engine: virtual machines on Google's infrastructure

An insurance company has an old claims application. It runs on a specific version of an operating system, it needs a
licence tied to that system, and nobody wants to rewrite it this year. The data centre contract ends soon. The company
needs somewhere to run that application exactly as it is, but without buying new hardware. That is the classic job for
virtual machines in the cloud.

## What Compute Engine is

**Compute Engine** is Google Cloud's service for creating and running **virtual machines (VMs)** on Google's
infrastructure. You choose a machine type (how many virtual CPUs and how much memory), a disk, an operating system image
and a region and zone. The VM is ready in minutes, and you delete it when you no longer need it.

Compute Engine offers several **machine families** for different needs:

| Machine family | Built for |
|---|---|
| General purpose | Most business applications, web servers, small databases |
| Compute optimised | Work that needs a lot of processing power per core |
| Memory optimised | Large in-memory databases and analytics |
| Accelerator optimised | AI training and inference and other work that uses GPUs |
| Storage optimised | Workloads that need very fast local storage |

You can also adjust sizes, and recommendations point out VMs that are bigger than they need to be.

## When VMs are the right choice

VMs give you the most control of any compute option. They are a good fit when:

- you are **rehosting** (lift and shift) an application from your data centre with few changes;
- the software needs a **specific operating system**, version or configuration;
- **licences** are tied to a server or operating system;
- your team needs **full control** of the environment, including what is installed.

## How you pay

- **Per-second billing**: you pay for the time a VM runs, not for whole months.
- **Sustained use discounts** apply automatically to some machine types that run for a large part of the month.
- **Committed use discounts** lower the price when you commit to a level of use for one or three years. They suit steady
  workloads.
- **Spot VMs** use spare capacity at a large discount, but Google can stop them at short notice. They suit
  fault-tolerant work like batch jobs.

The discounts and prices change, so check the current pricing page.

## Managed instance groups

A single VM is a single point of failure. A **managed instance group (MIG)** runs a group of identical VMs from one
template and adds three things:

- **Autoscaling**: adds VMs when load rises and removes them when it falls.
- **Autohealing**: replaces a VM that fails its health check.
- **Rolling updates**: replaces VMs gradually with a new version, so the service stays up.

Put a load balancer in front, and users reach whichever healthy VM has capacity.

## Live migration

Google maintains its physical servers regularly. **Live migration** moves a running VM to another host during that
maintenance, without rebooting it, so your application keeps running. This applies to most machine types; a few,
such as some with attached GPUs, handle maintenance differently, so check the documentation for yours.

## What you still manage

Compute Engine is **infrastructure as a service (IaaS)**. Google runs the data centres, hardware and virtualisation. You
manage the operating system (patching and updates), the software you install, your data and who has access. That
control is the reason to choose VMs, and it is also the work they bring.

## A worked example

The insurance company rehosts its claims application onto Compute Engine VMs with the same operating system and
licences. Its web front end runs in a managed instance group behind a load balancer: at month end, when claims peak,
autoscaling adds VMs, and when a VM fails its health check, autohealing replaces it. The steady database VM uses a
committed use discount, and nightly report generation runs on Spot VMs.

## Try it

1. Open the Google Cloud pricing calculator in a browser.
2. Add a Compute Engine VM and compare a general-purpose machine with a memory-optimised one.
3. Compare the estimate with and without a committed use discount. Nothing is created, so there is nothing to clean up.

## Exam tips

- Choose **Compute Engine** for lift and shift, specific operating systems, licences or full control.
- VMs are **IaaS**: you still patch the operating system.
- **Managed instance groups** give autoscaling, autohealing and rolling updates.
- **Committed use** suits steady work; **Spot VMs** suit interruptible work.

## Key terms

- **Compute Engine**: Google Cloud's service for virtual machines.
- **Machine family**: a set of machine types built for a kind of workload.
- **Managed instance group (MIG)**: identical VMs managed together, with autoscaling and autohealing.
- **Live migration**: moving a running VM during host maintenance without a reboot.
- **Committed use discount**: a lower price for committing to steady use.
- **Sustained use discount**: an automatic discount for VMs that run much of the month.
