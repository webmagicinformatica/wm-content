# Lab: Replicate a VM to another region with Azure Site Recovery and run a test failover

**Goal:** set up disaster recovery for a VM the way the exam describes: enable Azure Site Recovery replication from East US to its paired region, watch the replication health and recovery points, run a test failover into an isolated network, clean it up, and disable replication.

**Where and cost:** your own Azure subscription, in the Azure portal and Azure Cloud Shell (Bash). About 45 minutes of work plus 30 to 60 minutes of waiting for the first replication. Site Recovery bills a monthly fee per protected VM, prorated (about 80 US cents a day), plus the replica disks and a small cache storage account; the source VM costs about 2 US cents an hour and the test VM about the same while it exists. If you finish and clean up the same day, the lab costs about 1 to 2 US dollars.

**Before you start:**

- You need `rg-az104-labs` in East US and **Owner** on the subscription.
- Watch the lessons on Azure Backup and Azure Site Recovery in this section. Backup protects data with restore points kept for days or years; Site Recovery keeps a whole VM continuously replicated in another region so you can fail over in minutes.

## 1. Create the VM to protect

```bash
RG=rg-az104-labs
az vm create -g $RG -n vm-dr -l eastus --image Ubuntu2404 --size Standard_B1s \
  --admin-username azureuser --generate-ssh-keys --public-ip-sku Standard --nsg-rule NONE -o table
```

The VM gets a public IP with no inbound rules only so it has outbound internet access: the Site Recovery extension on the VM must reach Azure endpoints, and new subnets have no default outbound access. In production you'd use a NAT gateway or service tags on a firewall instead.

## 2. Enable replication

1. In the portal, open `vm-dr` > **Backup + disaster recovery > Disaster recovery** (in some portal versions **Operations > Disaster recovery**).
2. On **Basics**, set **Target region** to **West US** (East US's pair). Select **Next**.
3. On **Advanced settings**, read the defaults Azure creates for you, and note their names:
   - a target resource group (named like `rg-az104-labs-asr`) and a target virtual network (ending in `-asr`) in West US;
   - a **cache storage account** in East US, where changes are staged before they're sent;
   - replica managed disks in West US;
   - a **Recovery Services vault** in West US and a **replication policy** (recovery point retention and app-consistent snapshot frequency).
4. Select **Review + Start replication**, then **Start replication**. The deployment takes a few minutes and installs the Site Recovery extension on the VM.

## 3. Watch replication

1. Open the vault (from the notification, or search **Recovery Services vaults**) > **Protected items > Replicated items**. `vm-dr` shows **Replication health** and a **Status** that goes from **Enabling protection** to an initial replication percentage and then **Protected**. This usually takes 30 to 60 minutes for a small VM.
2. When it's **Protected**, open `vm-dr`. Read the **RPO** (typically under a minute), the latest **crash-consistent** and **app-consistent** recovery points, and the map showing East US to West US.

## 4. Run a test failover

A test failover creates a copy of the VM in the target region from a recovery point, in a network you choose, without stopping replication or touching the source VM.

1. In the replicated item, select **Test failover**.
2. **Recovery point:** **Latest processed (low RTO)**. **Azure virtual network:** the `-asr` network in West US (for a real drill you'd use an isolated network with no route to production). Select **OK**.
3. Open **Monitoring > Site Recovery jobs**: the **Test failover** job runs through its steps in a few minutes.
4. Open **Virtual machines**: a VM named like `vm-dr-test` is running in West US in the `-asr` resource group. That's your recovered server.
5. Back in the replicated item, select **Cleanup test failover**. Enter a note such as `Drill OK`, tick **Testing is complete. Delete test failover virtual machine(s)**, and select **OK**. The test VM is deleted.

## 5. Understand a real failover

Read, but don't run, the real sequence in the replicated item's menu: **Failover** (start the VM in West US from a recovery point; optionally shut down the source first), **Commit** (finalise the recovery point), **Re-protect** (replicate back from West US to East US) and **Failback** (fail over again to East US). A **recovery plan** groups VMs to fail over in order, with scripts or manual steps between groups.

Write one line each: your RPO and RTO for this VM with Site Recovery, and with a daily Azure Backup instead.

## Check your work

- `vm-dr` showed **Protected** with an RPO and recovery points.
- The test failover job succeeded, `vm-dr-test` ran in West US, and the cleanup job deleted it.

## Clean up

Order matters: disable replication first, then delete the resources.

1. In the vault, open **Replicated items** > `vm-dr` > **...** > **Disable replication**. Choose a reason (for example **Other**), confirm, and wait for the **Disable replication** job to finish in **Site Recovery jobs**. This removes the replica disks and the replication; the Site Recovery extension stays on the VM, which you delete next.
2. Delete the source VM and its resources:

   ```bash
   RG=rg-az104-labs
   az vm delete -g $RG -n vm-dr --yes
   az network nic delete -g $RG -n vm-drVMNic
   az network public-ip delete -g $RG -n vm-drPublicIP
   az network nsg delete -g $RG -n vm-drNSG
   az network vnet delete -g $RG -n vm-drVNET
   az disk list -g $RG --query "[?starts_with(name,'vm-dr')].name" -o tsv | xargs -r -n1 az disk delete -g $RG --yes -n
   az storage account list --query "[?contains(name,'asrcache')].{name:name, rg:resourceGroup}" -o table
   ```

   The last command searches the whole subscription for the cache storage account. Delete each one it lists with `az storage account delete -g <its resource group> -n <name> --yes`.
3. Delete the target and vault resource groups that Site Recovery created in West US (check the names you noted in step 2; typically one ends in `-asr` and the vault's is named like `site-recovery-vault-RG`):

   ```bash
   az group list --query "[?location=='westus'].name" -o tsv
   az group delete -n <target resource group> --yes
   az group delete -n <vault resource group> --yes
   ```

   If the vault's group won't delete because the vault still holds items, wait for the disable job to finish and try again. Keep `rg-az104-labs`.

## Troubleshooting

- **Enabling replication fails with a Mobility service or extension error (for example `151196`):** the VM has no outbound connectivity. Check it has the public IP from step 1 and is running, then retry from **Replicated items > ... > Repair** or enable replication again.
- **Status stays at 0% for a long time:** initial replication of a small disk can still take up to an hour; check **Replication health** for errors.
- **Replication fails because the kernel isn't supported:** Site Recovery supports specific kernel versions per distribution. Update the VM's packages with `az vm run-command invoke -g rg-az104-labs -n vm-dr --command-id RunShellScript --scripts "apt-get update && apt-get -y upgrade"`, restart it, or check the support matrix, then retry.
- **The vault's resource group won't delete:** open the vault and select **Delete**: the portal lists what still blocks it (replicated items, replication policies, container mappings) and lets you remove them.
- **West US isn't offered as a target:** choose any other region; the pair is only the default suggestion.
- **The test failover VM fails to start because of a size:** pick another target VM size in the replicated item's **Compute** settings and run the test again.
