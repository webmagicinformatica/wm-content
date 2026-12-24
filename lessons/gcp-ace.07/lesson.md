# VM Manager in practice: OS patch management, OS inventory and OS policies

A security bulletin lands on Monday: a critical OpenSSL fix for Debian and Ubuntu. You run 200 VMs across three zones. Which ones have the vulnerable package, how do you patch them without taking the whole service down, and how do you prove afterwards that every VM is done? Logging in to each VM isn't an answer. **VM Manager** is.

## What VM Manager is

VM Manager is a set of Compute Engine tools for managing the operating systems of large fleets of VMs, Linux and Windows. It has three parts:

- **OS inventory**: what is installed on each VM, and which updates are available.
- **Patch management**: patch jobs that apply OS updates now or on a schedule, with reports.
- **OS policies**: a declared state (packages, repositories, files, scripts) that VM Manager keeps applied.

It works through the **OS Config agent** on each VM, which talks to the OS Config API.

## Turning it on

1. Enable the API: `gcloud services enable osconfig.googleapis.com`.
2. Set the metadata `enable-osconfig=TRUE`, on the project (for every VM) or on single VMs:

```bash
gcloud compute project-info add-metadata --metadata=enable-osconfig=TRUE
```

3. Make sure the agent is there. It comes preinstalled on most current Google-provided images; for custom images, install it.
4. Each VM needs a service account attached, and a path to Google APIs: an external IP, Cloud NAT, or Private Google Access on its subnet.

## OS inventory

Once the agent reports, you see each VM's OS version, installed packages and available updates in the console (**Compute Engine > VM Manager > OS inventory**, or the VM's details page), or from the command line:

```bash
gcloud compute os-config inventories list --location=us-central1-a
gcloud compute os-config inventories describe web-1 \
  --location=us-central1-a --view=full
```

## Patch management

A **patch job** applies updates to a set of VMs once. A **patch deployment** runs patch jobs on a schedule, for example every Sunday at 02:00.

You choose:

- **Targets**: all VMs, or VMs filtered by zone, name prefix, or label (for example `env=prod`).
- **What to patch**: all available updates, security updates only (yum, zypper and Windows), or named packages; and per-OS settings for apt, yum, zypper or Windows Update.
- **Reboot**: default (reboot if the update needs it), always or never.
- **Rollout**: zone by zone or all at once, with a disruption budget, such as at most 10% of VMs at a time.
- **Pre-patch and post-patch scripts**: for example, drain a node from a load balancer first.

```bash
gcloud compute os-config patch-jobs execute \
  --instance-filter-group-labels="env=prod" \
  --apt-dist --reboot-config=default \
  --rollout-mode=zone-by-zone --rollout-disruption-budget-percent=10 \
  --display-name="openssl-fix"
```

The **Patch** dashboard shows compliance: which VMs are up to date and which have missing critical or security updates.

## OS policies

An **OS policy** declares a state, and an **OS policy assignment** applies it to VMs selected by labels, zones and OS. Resources in a policy include:

- `pkg`: a package must be installed (or removed).
- `repository`: an apt, yum, zypper or Goo repository must be configured.
- `file`: a file must exist with given content.
- `exec`: a script that checks state and fixes it.

Each assignment is per zone and rolls out with a disruption budget. In **validation** mode it only reports drift; in **enforcement** mode it corrects it.

## Worked example: the OpenSSL bulletin

1. Use OS inventory to list VMs with the old OpenSSL package.
2. Run a patch job on `env=staging` first that updates only the OpenSSL packages (`--apt-exclusive-packages=openssl,libssl3`), then check the dashboard.
3. Run it on `env=prod` zone by zone with a 10% disruption budget and a pre-patch script that removes each VM from the load balancer.
4. Add a weekly patch deployment so the next fix is applied automatically.

## Try it

1. In your lab project, enable `osconfig.googleapis.com` and set `enable-osconfig=TRUE` on one small Debian VM.
2. After a few minutes, open the VM's **OS info** tab and check the package inventory.
3. Run a patch job on that VM only (`--instance-filter-names=zones/ZONE/instances/VM`) and open its report.
4. Clean up: delete the VM; remove the project metadata with `gcloud compute project-info remove-metadata --keys=enable-osconfig` if you set it there.

## Exam tips

- "Patch hundreds of VMs on a schedule and report compliance" points to VM Manager patch deployments.
- "Keep a package or config file present on every VM of a label" points to OS policies.
- VM Manager needs the API, the `enable-osconfig` metadata, the agent, a service account and access to Google APIs.
- Use zone-by-zone rollout and a disruption budget to keep a service up while patching.

## Key terms

- **VM Manager**: Compute Engine tools for inventory, patching and OS configuration of VM fleets.
- **OS Config agent**: the agent on each VM that VM Manager uses.
- **Patch job / patch deployment**: a one-off patch run / a scheduled one.
- **OS policy assignment**: a declared OS state applied to selected VMs.
- **Disruption budget**: the most VMs that can be patched or changed at the same time.
