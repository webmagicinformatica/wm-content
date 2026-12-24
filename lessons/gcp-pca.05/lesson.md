# Backup and disaster recovery: RTO, RPO, DR patterns and testing the plan

A finance team asks two questions after a ransomware scare at a competitor: "If our main region were lost tonight, how long until we're back?" and "How much data would we lose?" If the honest answer is "we don't know", there is no disaster recovery plan yet, whatever the backups say. Disaster recovery (DR) design starts with those two questions and ends with a plan that has been tested.

## RTO and RPO

- **Recovery time objective (RTO):** the longest the business can be without the system. "Back within 4 hours."
- **Recovery point objective (RPO):** the most data the business can afford to lose, measured in time. "No more than 15 minutes of transactions."

Smaller numbers cost more. An RPO of zero and an RTO of minutes need synchronous replication and running capacity in two places. An RPO of a day and an RTO of a day can be met with nightly backups and a rebuild.

## DR patterns

| Pattern | How it works | RTO and RPO | Cost |
|---|---|---|---|
| **Cold** (backup and restore) | Backups are copied to another region; infrastructure is rebuilt from code when needed | Hours to days | Lowest |
| **Warm** (pilot light or warm standby) | Data replicates continuously; a small or scaled-down environment is ready in the DR region | Minutes to hours | Medium |
| **Hot** (active-active) | Both regions serve traffic with replicated data | Near zero | Highest |

The same patterns work from on-premises to Google Cloud (the cloud as the DR site) and between Google Cloud regions.

## Protecting data

- **Backup and DR Service:** centrally managed, policy-based backups for workloads such as Compute Engine VMs and disks, Cloud SQL, databases running on VMs and VMware Engine (check the documentation for the current list). **Backup vaults** store backups that are immutable and indelible until their enforced retention period ends, which protects them from accidental deletion and from attackers with stolen credentials.
- **Cloud SQL:** automated backups, point-in-time recovery from transaction logs, and cross-region read replicas you can promote.
- **Spanner and AlloyDB:** backups and, for Spanner, multi-region configurations that keep data in several regions.
- **Cloud Storage:** dual-region and multi-region buckets, object versioning, soft delete, and retention policies.
- **GKE:** Backup for GKE protects cluster configuration and persistent volumes.
- **Compute Engine:** snapshot schedules, and machine images for whole VMs.

Keep backups in a different region (and ideally a different project with separate access) from the data they protect.

## Infrastructure as code is part of DR

Restoring data is only half the job. If your networks, clusters and services are defined in Terraform, you can rebuild them in another region quickly and the same way every time. Without code, a rebuild depends on memory, screenshots and luck.

## A business continuity plan

DR covers systems. **Business continuity** covers the whole business: who declares a disaster, who does what, how customers and staff are told, and the order in which systems come back (identity and networking before the apps that depend on them). Write it down and keep contact details current.

## Testing the plan

A plan that has never been tested doesn't count. Run:

- **Restore tests:** restore a backup into a test project regularly and check the data.
- **Failover tests:** promote a replica or switch traffic to the DR region on a schedule.
- **Game days:** a team practises a realistic disaster end to end, with timing.

Measure the real RTO and RPO during each test and fix the gaps.

## Worked example: an order system

Requirement: RTO 1 hour, RPO 5 minutes, survive a regional outage, keep cost moderate.

1. Cloud SQL with high availability in the main region, plus a **cross-region read replica** in the DR region (asynchronous, so the replica lag must stay within the RPO).
2. Application images in Artifact Registry with multi-region storage; infrastructure in Terraform.
3. A small, scaled-down application environment in the DR region (warm standby).
4. Backups with Backup and DR Service into a backup vault in another region, for ransomware recovery.
5. A quarterly failover test that promotes the replica and moves traffic with the global load balancer.

## Try it

1. Pick a system you know and write its RTO and RPO as the business would state them.
2. Choose cold, warm or hot, and explain why in one sentence.
3. List where its backups live and whether they are in another region and project.
4. Write the first three steps of its failover runbook.
5. Nothing to clean up: this is a planning exercise.

## Exam tips

- Match the pattern to RTO and RPO: hours or days means backup and restore; minutes means warm standby; near zero means active-active.
- "Protect backups from deletion or ransomware" points to backup vaults with enforced retention, or retention policies, in a separate project.
- A cross-region read replica is asynchronous: it meets a small RPO, not zero.
- Answers that include regular DR testing beat answers that only take backups.

## Key terms

- **RTO:** how long recovery may take.
- **RPO:** how much data, measured in time, may be lost.
- **Warm standby:** a smaller copy of the environment kept ready with replicated data.
- **Backup vault:** storage for backups that can't be changed or deleted before their retention ends.
- **Game day:** a planned exercise that rehearses a disaster.
