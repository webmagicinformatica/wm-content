# Lab: Find risks with Defender CSPM: secure score, cloud security explorer, attack paths and a compliance standard

**Goal:** compare foundational CSPM with the paid Defender CSPM plan: read your secure score, then turn on Defender CSPM briefly to add a regulatory compliance standard, query your environment with the cloud security explorer and look for attack paths created by a deliberately exposed VM.

**Where and cost:** the Azure portal, Microsoft Defender for Cloud and Azure Cloud Shell (Bash), in your lab subscription. About 45 minutes of work; attack paths can take up to a day to appear. Defender CSPM is billed per billable resource (VMs, storage accounts, SQL servers and so on) across the whole subscription, prorated by the hour: about 17 US cents per billable resource per day, so check how many resources your subscription has before turning it on. The VM costs about a US cent an hour. Turn the plan off and delete the VM the same day.

**Before you start:** `rg-sc500-labs` exists and `Microsoft.Security` is registered. You did the governance lab in section 6. You are Owner of the subscription.

## Read your secure score (free foundational CSPM)

1. Open **Microsoft Defender for Cloud > Overview** and select the **Secure score** tile (or **Cloud security > Security posture**). Note your score and which environment it covers.
2. Open **Recommendations**. Group or sort by **Risk level** (risk-based prioritisation) or by security control, and open the top item. Each recommendation shows the affected resources, the remediation steps, and often a **Fix** button or a policy that would prevent it.

## Create something risky

3. In Cloud Shell, create a VM with SSH open to the internet and a managed identity that can read a storage account. This is the kind of chain attack path analysis looks for:

   ```bash
   RG=rg-sc500-labs
   az vm create -g $RG -n vm-sc500-exposed --image Ubuntu2404 --size Standard_B1s \
     --admin-username azureuser --generate-ssh-keys --public-ip-sku Standard --assign-identity
   SA=stsc500data$RANDOM
   az storage account create -g $RG -n $SA -l eastus --sku Standard_LRS --allow-blob-public-access false
   VM_PRINCIPAL=$(az vm show -g $RG -n vm-sc500-exposed --query identity.principalId -o tsv)
   az role assignment create --assignee-object-id $VM_PRINCIPAL --assignee-principal-type ServicePrincipal \
     --role "Storage Blob Data Reader" --scope $(az storage account show -g $RG -n $SA --query id -o tsv)
   ```

## Turn on Defender CSPM

4. Open **Environment settings >** your subscription **> Defender plans** and set **Defender CSPM** to **On**. Open its **Settings** and check that **Agentless scanning for machines** is on. Save. (Or `az security pricing create -n CloudPosture --tier standard`.)
5. The cloud security graph builds within a few hours. Meanwhile, read what the paid plan adds: attack path analysis, the cloud security explorer, agentless scanning, data-aware posture, and governance rules.

## Add a compliance standard

Regulatory compliance standards beyond the default benchmark need a paid Defender plan (any plan except Defender for Servers Plan 1 or Defender for APIs Plan 1), so add one now that Defender CSPM is on.

6. Open **Defender for Cloud > Environment settings >** your subscription **> Security policies**. The **Microsoft cloud security benchmark** is assigned by default.
7. Find a regulatory standard such as **ISO 27001** or **PCI DSS v4** and set its status to **On** (assign it).
8. After the standard loads (it can take a few hours), **Regulatory compliance** shows it as a tab with each control and the assessments behind it. You can **Download report** for an auditor.

## Query with the cloud security explorer

9. Open **Defender for Cloud > Cloud security explorer**. Build a query: **Virtual machines** > **+** > **Exposed to the internet**, then **+** > **Has permissions to** > **Storage accounts**. Select **Search**.
10. When the graph has your resources, `vm-sc500-exposed` appears in the results, with the storage account it can read. Templates (such as "Internet exposed VMs with high severity vulnerabilities") give ready-made queries.

## Look for attack paths

11. Open **Defender for Cloud > Attack path analysis**. Attack paths are computed periodically, so a new one can take up to a day. If one appears for `vm-sc500-exposed`, open it: it shows the entry point (internet exposure on port 22), the hops (the VM's identity) and the target (the storage account), with remediation that breaks the chain, such as closing port 22 or using JIT.

## Check your work

- You can state your secure score and the top recommendation.
- A regulatory standard is assigned and appears in **Regulatory compliance** (once loaded).
- The cloud security explorer query returns `vm-sc500-exposed` with its path to the storage account (once the graph is built).

## Clean up

12. Set the regulatory standard back to **Off**, then turn the plan off and delete the risky resources:

    ```bash
    az security pricing create -n CloudPosture --tier free
    az vm delete -g $RG -n vm-sc500-exposed --yes
    az network nic delete -g $RG -n vm-sc500-exposedVMNic
    az network public-ip delete -g $RG -n vm-sc500-exposedPublicIP
    az network nsg delete -g $RG -n vm-sc500-exposedNSG
    az network vnet delete -g $RG -n vm-sc500-exposedVNET
    az disk list -g $RG --query "[?starts_with(name,'vm-sc500-exposed')].name" -o tsv | xargs -r -n1 az disk delete -g $RG --yes -n
    az storage account delete -g $RG -n $SA --yes
    ```

## Troubleshooting

- **The explorer returns nothing:** the security graph hasn't picked up the new resources yet. Try again after a few hours, and check that Defender CSPM is **On** for the subscription.
- **No attack paths:** they're only created when a full chain exists and are refreshed periodically; an empty list after a day can mean the VM's exposure isn't recognised (for example, the NSG rule was removed). Use the explorer query instead.
- **You can't turn on a regulatory standard:** you need Security Admin or Owner on the subscription.
