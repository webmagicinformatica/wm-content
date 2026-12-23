# Azure Site Recovery: replicating Azure VMs and failing over to another region

An online shop runs its order system on VMs in **West Europe**. The board asks: "If that whole region goes down, how quickly are we selling again, and how many orders do we lose?" A backup can rebuild the servers, but restoring takes hours. **Azure Site Recovery** keeps a ready copy in another region, so the shop can be running again in minutes.

Think of it this way: **Backup is a photo album you can restore from; Site Recovery is a stand-in actor already dressed and waiting in the wings.**

## Two numbers that matter

- **RPO (recovery point objective)**: how much data you can afford to lose, measured in time. Site Recovery replicates **continuously**, so the RPO is usually seconds to minutes.
- **RTO (recovery time objective)**: how long until you're running again. With a ready replica, it's the time to fail over and start the VMs.

**Backup** and **Site Recovery** solve different problems, and most companies use **both**: Site Recovery for a regional outage, Backup for deleted files, corruption and long-term retention.

## Enabling replication

From the VM's **Disaster recovery** page (or the vault), you choose:

- The **target region** (for example North Europe).
- A **Recovery Services vault** in the **target** region.
- The **target resource group**, **virtual network** and subnet; Site Recovery can create them for you.
- A **cache storage account** in the **source** region, where changes are staged before they're sent.
- The **replication policy**.

Site Recovery installs the **Mobility service extension** on the source VM automatically. It captures disk writes and sends them on.

## Replication policy

- **Recovery point retention**: how far back you can choose a point when failing over (for example 24 hours).
- **App-consistent snapshot frequency**: how often a point is taken that applications such as databases recognise as clean (for example every 4 hours).
- Crash-consistent points are taken every few minutes automatically.

## Recovery plans

A **recovery plan** fails over **groups of VMs in order**: databases first, then application servers, then web servers. You can add **scripts** (Azure Automation runbooks) and **manual actions** between groups, such as "update the DNS record".

## Test failover

- Brings up copies of the VMs in the target region in an **isolated virtual network**, so production keeps running and the copies can't clash with it.
- Check that the application works, then choose **Cleanup test failover** to remove the copies.
- Run a test at least a few times a year, and after big changes.

## Failover, commit, re-protect

1. **Failover**: choose a recovery point: **latest** (lowest RPO, a bit slower), **latest processed** (fastest RTO), or **latest app-consistent**.
2. **Commit**: confirms the chosen point; after that you can't switch to another.
3. **Re-protect**: starts replicating back from the new region to the original one.
4. **Fail back** when the original region is healthy, then re-protect again.

Ahead of a known event, select **Shut down machines before beginning failover**: the source VMs stop first, so the latest changes replicate before failover.

## Networking after failover

- **Network mapping** pairs source and target virtual networks, so failed-over VMs land in the right subnet.
- You can **keep the same private IP addresses** if the target subnet uses the same address range; otherwise update **DNS** records, often as a step in the recovery plan.

## Worked example

The shop enables replication of its three VMs from West Europe to North Europe, with a vault and a virtual network in North Europe. A recovery plan starts the database first, then the app server, then the web server, and runs a script to update DNS. Every quarter, a **test failover** into an isolated network proves the plan works. When West Europe has a long outage, the admin fails over to the **latest processed** point, **commits**, and **re-protects**. A week later they **fail back**.

## Try it

1. Create a resource group in a source region: `az group create -n rg-asr-lab -l <source-region>`.
2. Create a small lab VM: `az vm create -g rg-asr-lab -n vm-lab --image Ubuntu2204 --size Standard_B1s --admin-username azureuser --generate-ssh-keys --nsg-rule NONE`.
3. On the VM's **Disaster recovery** page, choose a second region as the target, let Site Recovery create the vault, target resource group, network and cache storage account, and start replication. Wait until the item shows **Protected**.
4. In the vault's **Replicated items**, select the VM and run **Test failover** to the **latest processed** point, into a virtual network in the target region that is isolated from production. Check that the test VM starts.
5. Choose **Cleanup test failover** to remove the test VM.
6. Choose **Disable replication** on the replicated item.
7. Clean up: `az group delete -n rg-asr-lab --yes`, then delete the resource groups Site Recovery created in the target region (vault, network and target resources) with `az group delete -n <target-resource-group> --yes`.

## Exam tips

- Regional outage, minutes to recover: **Site Recovery**. Deleted file: **Backup**.
- The vault for Azure-to-Azure replication lives in the **target** region; the cache storage account in the **source** region.
- Test without touching production: **test failover** into an **isolated** network.
- After failover: **commit**, then **re-protect**.
- Ordered failover with scripts: a **recovery plan**.

## Key terms

- **RPO**: how much data, in time, you can lose.
- **RTO**: how long until you're running again.
- **Mobility service**: the agent that replicates a VM's disk writes.
- **Recovery plan**: an ordered failover of groups of VMs.
- **Re-protect**: replication in the reverse direction after failover.
