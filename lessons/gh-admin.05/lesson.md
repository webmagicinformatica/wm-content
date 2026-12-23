# GitHub Enterprise Server for administrators: the appliance, upgrades, backups and high availability

It is Monday morning and your company's GitHub Enterprise Server instance shows a banner: a new patch release fixes a security issue. On GitHub Enterprise Cloud, GitHub would apply it for you. On Server, you are the one who plans the upgrade, takes the backup first and keeps the instance running if hardware fails. This page explains what running GitHub Enterprise Server (GHES) involves: the appliance, its two admin interfaces, upgrades, backups and high availability.

## The appliance

GHES is a **virtual appliance**: a ready-made virtual machine image that contains the whole GitHub application and its databases. You run it on:

- a hypervisor in your own data centre: VMware ESXi, Microsoft Hyper-V or OpenStack KVM, or
- a virtual machine in your own cloud account on AWS, Azure or Google Cloud.

You do not install GitHub's software piece by piece. You deploy the image, attach storage, and configure the instance. GHES ships in **release series** (feature releases such as 3.x), and each one receives patch releases for a while. Each feature release has an **end-of-support date**, after which it gets no more fixes, so plan to upgrade regularly. Check the current documentation for the dates.

## Two admin interfaces

| Interface | How you reach it | What it is for |
|---|---|---|
| **Management Console** | A browser at `https://HOSTNAME/setup` | Instance settings: authentication, email, TLS certificate, hostname, features such as GitHub Actions and Advanced Security, monitoring and maintenance mode |
| **Administrative shell** | SSH on **port 122** as the `admin` user | Command-line utilities whose names start with `ghe-`, for configuration, diagnostics, replication and support |

There is also the **site admin dashboard** inside the web interface, used for user and repository administration and the instance's audit log.

To open the administrative shell you add your SSH public key in the Management Console, then connect:

```bash
ssh -p 122 admin@github.example.com
ghe-config core.github-hostname
```

The second command, run on the appliance, prints one configuration value: the instance's hostname.

## Upgrades

There are two kinds:

- **Patch releases** (for example 3.x.1 to 3.x.2) stay within one release series. They are often installed as a **hotpatch**, which usually needs little or no downtime.
- **Feature releases** (3.x to the next 3.y) move to a new series with new features. They take longer, need a maintenance window, and may require you to pass through intermediate releases.

Good practice for every upgrade:

1. Read the release notes and the upgrade requirements.
2. Take a fresh backup.
3. Test the upgrade on a **staging instance** restored from a recent backup.
4. Put the production instance in **maintenance mode**, upgrade, then check it.

## Backups

The classic tool is **GitHub Enterprise Server Backup Utilities**, installed on a **separate Linux host**, not on the appliance itself. It takes snapshots over SSH and keeps several of them.

```bash
./bin/ghe-backup
./bin/ghe-restore -c 192.0.2.20
```

`ghe-backup` takes a snapshot of the instance. `ghe-restore` restores the latest snapshot to a new or staging appliance at the given address; `-c` also restores its configuration settings.

Recent releases also offer a **built-in backup service** that you schedule in the Management Console and that writes to a dedicated storage volume. Check the current documentation for which option your release supports. Whichever you use, keep a copy of your backups away from the appliance they protect, and practise restoring them.

## High availability

**High availability (HA)** adds a **replica** appliance that receives a continuous copy of the primary's data. It is an active/passive design: the replica waits, and if the primary fails you **promote** the replica and point DNS or your load balancer at it. Failover is a manual decision.

```bash
ghe-repl-setup 192.0.2.10
ghe-repl-start
ghe-repl-status
```

On the new replica, `ghe-repl-setup` points it at the primary's address, `ghe-repl-start` begins replication, and `ghe-repl-status` reports whether every service is in sync. When the primary fails, `ghe-repl-promote` on the replica makes it the new primary.

A replica does **not** replace backups. A mistake such as deleted or corrupted data is copied to the replica within seconds, so the replica cannot undo it. A recently deleted repository can usually be restored by an enterprise owner for a limited time (90 days at the time of writing), but anything beyond that needs a backup.

**Clustering** is a different design that spreads GitHub's services over several nodes for very large workloads. It is more complex to run, and most companies use a single primary with an HA replica instead. Check the current documentation before choosing it.

## Monitoring and staying supported

- The Management Console includes a **monitor dashboard** with graphs of CPU, memory, storage and services.
- You can send metrics and logs to external tools, and forward logs to a syslog server.
- Watch disk space and the end-of-support date of your release.

## Worked example

Asha runs a GHES instance with a replica, and a feature release is due.

1. She reads the release notes and checks that her current version can upgrade directly.
2. She runs `ghe-backup` from the backup host and restores the snapshot to a staging appliance.
3. She upgrades staging, tests sign-in, a push and an Actions workflow.
4. In the maintenance window she enables maintenance mode, upgrades the primary and then the replica, and confirms with `ghe-repl-status` that replication is healthy.

## Try it

You do not need a server for these steps.

1. Open the GitHub Enterprise Server documentation and find the release notes of the latest release.
2. Find its end-of-support date in the releases list.
3. Find the command-line utilities reference and read the entries for `ghe-repl-status` and `ghe-maintenance`.
4. Nothing is created, so there is nothing to clean up.

## Exam tips

- The Management Console is at `/setup`; the administrative shell uses SSH on port 122.
- Backup Utilities run on a separate host, not on the appliance.
- An HA replica protects against hardware failure, not against deleted data. You still need backups.
- Failover to a replica is manual: you promote it.
- Test upgrades on a staging instance restored from a backup.

## Key terms

- **Virtual appliance**: a ready-made virtual machine image containing the whole product.
- **Management Console**: the browser interface for instance settings.
- **Administrative shell**: SSH access on port 122 with `ghe-` utilities.
- **Hotpatch**: a patch upgrade within a release series with little downtime.
- **Backup Utilities**: the backup tool installed on a separate host.
- **Replica**: a passive copy of the primary appliance used for high availability.
