# Disaster recovery for compute: Azure Site Recovery for Azure and hybrid workloads

A region goes offline, or a fire takes out the company datacentre. Backups will bring the data back eventually, but the business needs its applications running again within the hour. That is the job of disaster recovery, and for virtual machines the Azure service is **Azure Site Recovery**.

## What Site Recovery replicates

- **Azure VMs** to another Azure region, or to another **availability zone** in the same region (zone-to-zone DR).
- **VMware VMs**, **Hyper-V VMs** and **physical servers** on premises to Azure.

Replication is **continuous**: changes are copied to managed disks in the target as they happen. Nothing runs in the target until you fail over, so you pay mainly for storage and the Site Recovery licence per protected instance.

## Recovery points, RPO and RTO

- **Crash-consistent** recovery points are created every few minutes: like pulling the power cord, but disks are consistent with each other.
- **App-consistent** recovery points are taken on a schedule (for example every hour) using VSS or scripts, so databases and apps start cleanly.
- Typical **RPO** is minutes; **RTO** is the time to start VMs and run your recovery plan, usually minutes to an hour.
- For multi-VM apps, **multi-VM consistency** gives recovery points that are consistent across a group of machines.

## Recovery plans

A **recovery plan** groups machines and fails them over in order:

1. Group 1: database servers.
2. Group 2: application servers.
3. Group 3: web servers.

Between groups you can add **Azure Automation runbooks** (for example to update DNS or attach a load balancer) and **manual actions** (for example "confirm the database is up"). One click fails over the whole application.

## Test failover

A **test failover** starts replicated VMs in an **isolated virtual network** in the target, while replication and production carry on untouched. Run it regularly to prove the plan and measure the real RTO, then **clean up** the test. After a real failover, you **commit**, and later **re-protect** and **fail back** when the primary is healthy.

## Network design for the target

DR works only if the target network is ready:

- A **virtual network** in the target region with a non-overlapping address space (or the same space if you fail over everything together), subnets and NSGs created in advance.
- **DNS** that can point users to the new addresses: Azure DNS with short TTLs, or private DNS zones linked to both regions.
- **Load balancers** and **Application Gateway** prepared in the target.
- **Azure Front Door** or **Traffic Manager** in front of both regions to move users automatically.
- Connectivity to on premises (VPN or ExpressRoute) into the target region.

## Site Recovery versus Azure Backup

| | Azure Site Recovery | Azure Backup |
|---|---|---|
| **Goal** | Keep the service running | Recover data |
| **How** | Continuous replication and failover | Point-in-time copies kept for a long time |
| **History** | Recovery points for up to 15 days | Days to years |

Use both: Site Recovery for an outage, Backup for deletion, corruption and ransomware.

## PaaS is different

You don't use Site Recovery for PaaS. **App Service**, **Azure Functions** and **AKS** are **redeployed from code** (infrastructure as code and pipelines) into a second region, while the data services replicate their own data: geo-replication for Azure SQL, multi-region writes or reads for Cosmos DB, GRS for storage.

## Worked example

A company runs a three-tier app of 50 VMs in West Europe and some on-premises Hyper-V servers. It wants recovery within two hours and a yearly audit proof. The design: **Site Recovery** replicates the Azure VMs to **North Europe** and the Hyper-V VMs to Azure; a **recovery plan** fails over the database, app and web groups in order, with a **runbook** that updates DNS; the target virtual network and an Application Gateway are pre-built; **Front Door** routes users; **test failovers** into an isolated network every quarter give the auditors their proof. Azure Backup still protects the VMs against ransomware.

## Try it

1. Create a small Linux VM in one region.
2. On the VM, open **Backup + disaster recovery**, then **Disaster recovery**, and select a target region. Review the target resources Site Recovery proposes, then start replication.
3. When it's protected, run **Test failover**, choose a test virtual network, then **Cleanup test failover**.
4. Clean up: **Disable replication**, then delete both resource groups, including the Recovery Services vault.

## Exam tips

- Fail over many VMs **in order with scripts**: a **recovery plan**.
- **Test DR with no impact** on production: **test failover** into an isolated network.
- On-premises VMware, Hyper-V or physical servers to Azure: **Site Recovery**.
- PaaS apps: **redeploy** in a second region; data services replicate the data.

## Key terms

- **Azure Site Recovery:** replication and failover service for VMs and servers.
- **Recovery plan:** an ordered set of groups, scripts and manual steps for failover.
- **Test failover:** a DR test in an isolated network.
- **App-consistent recovery point:** a snapshot taken with applications quiesced.
- **Failback:** returning workloads to the primary site after recovery.
