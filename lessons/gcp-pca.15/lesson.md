# Migrating workloads: Migrate to Virtual Machines, Migrate to Containers, VMware Engine and Bare Metal Solution

The wave plan is ready. Now each workload needs a path: a Windows file server, a Java app that would run better in containers, a thousand VMs on vSphere and an Oracle database with strict licensing. One tool won't fit all of them. A good migration architect picks the right path per workload, keeps the systems that stay on-premises working, and knows when to move first and modernise later.

## Migrate to Virtual Machines (rehost)

- Replicates VMs from **VMware vSphere**, **AWS**, **Azure** and **Google Cloud VMware Engine** into Compute Engine.
- Data replicates in the background while the source keeps running.
- **Test clones** let you boot a copy in Google Cloud and test it without affecting the source or replication.
- **Cut-over** does a final sync and starts the VM in Google Cloud, with short downtime.
- Good for: lift and shift when a deadline is close, or when the app can't be changed.

## Migrate to Containers (replatform)

- Turns suitable VMs (for example, Linux web apps, Tomcat or WebSphere apps, and some Windows IIS apps) into container images and deployment files for **GKE** or **Cloud Run**.
- A fit assessment shows which workloads are good candidates.
- Good for: apps you want to run more efficiently without rewriting them.

## Google Cloud VMware Engine (rehost the whole platform)

- Runs a **VMware private cloud** (vSphere, vSAN, NSX) on dedicated Google Cloud nodes, managed by Google.
- Workloads move **unchanged**, often with VMware HCX, keeping the team's tools and skills.
- Connects to your VPC and on-premises through private connections.
- Good for: fast data-centre exits with a large vSphere estate, and as a first step before modernising.

## Bare Metal Solution

- Dedicated physical servers in facilities close to Google Cloud regions, connected with low latency.
- Good for: **Oracle** databases and other workloads that need specific hardware, certification or licensing that VMs can't meet.

## Databases

**Database Migration Service** moves databases with continuous replication and a short cut-over:

- **Homogeneous** (same engine): MySQL, PostgreSQL or SQL Server to Cloud SQL, PostgreSQL to AlloyDB.
- **Heterogeneous** (different engine): Oracle to Cloud SQL for PostgreSQL or AlloyDB, using a conversion workspace to convert schema and code.

## Systems that stay behind

Not everything moves at once. Plan how moved apps keep talking to what stays:

- **Hybrid connectivity** (Interconnect or HA VPN) with routes and DNS both ways.
- **API facades** in front of legacy systems, so new apps call a clean API instead of old protocols.
- **File interfaces:** legacy batch files landing in Cloud Storage, with Storage Transfer Service or a scheduled job.

## Decision rules

| Situation | Path |
|---|---|
| Lease or contract ends soon | Rehost first (Migrate to VMs or VMware Engine), modernise later |
| Large vSphere estate, VMware skills | VMware Engine |
| Simple stateless app, want efficiency | Migrate to Containers |
| Oracle with special licensing or hardware | Bare Metal Solution, or Database Migration Service to PostgreSQL if the app can change |
| Managed database wanted | Database Migration Service |

## Worked example: a health records provider

Customer-facing apps, already containerised, are redeployed to regional GKE clusters (images in Artifact Registry), Migrate to Containers handles any remaining VM-based apps, the database layer moves with Database Migration Service, a set of vendor appliances moves unchanged to VMware Engine, and the legacy insurance integrations stay on-premises behind an API facade over Dedicated Interconnect.

## Try it

1. In the console, open **Migrate to Virtual Machines** and read the **Sources** page to see the source types supported.
2. Open **Database Migration Service** and start a **migration job** draft to see the source and destination engines offered. Cancel before creating anything.

## Exam tips

- Deadline and no time to change apps: rehost.
- "Keep using VMware tools": VMware Engine.
- Oracle with hardware or licensing constraints: Bare Metal Solution.
- Minimal downtime database move: Database Migration Service with continuous replication.
- Always test with test clones before cut-over.

## Key terms

- **Rehost:** move as-is ("lift and shift").
- **Replatform:** small changes to gain a benefit, such as containers.
- **Test clone:** a copy of a migrating VM used for testing.
- **Cut-over:** the moment production switches to the new environment.
