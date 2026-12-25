# Lab: Lock management ports with just-in-time VM access and read Defender for Servers findings

**Goal:** turn on Microsoft Defender for Servers Plan 2 for a short time, enable just-in-time (JIT) access on a VM so SSH is closed until someone asks for it, request access for your own IP for one hour, and read the vulnerability and agentless scanning findings for the VM.

**Where and cost:** Azure Cloud Shell (Bash), the Azure portal and Microsoft Defender for Cloud, in your lab subscription. About 45 minutes of work; findings can take a few hours to appear. A `Standard_B1s` VM with a public IP costs about a US cent an hour. Defender for Servers Plan 2 is billed per server per hour while it's on: a few US cents for one VM over a few hours. Turn the plan off and delete the VM the same day.

**Before you start:** `rg-sc500-labs` exists and `Microsoft.Security` is registered. You did the Trusted Launch and Bastion lab of this section. You are Owner of the subscription.

## Create a VM with SSH open

1. In Cloud Shell:

   ```bash
   RG=rg-sc500-labs
   az vm create -g $RG -n vm-sc500-jit --image Ubuntu2404 --size Standard_B1s \
     --admin-username azureuser --generate-ssh-keys --public-ip-sku Standard
   VMIP=$(az vm show -d -g $RG -n vm-sc500-jit --query publicIps -o tsv)
   timeout 5 bash -c "</dev/tcp/$VMIP/22" && echo "SSH port open" || echo "SSH port blocked"
   ```

   `az vm create` adds an NSG rule allowing SSH from anywhere, so you see `SSH port open`. That's the exposure JIT removes.

## Turn on Defender for Servers Plan 2

2. JIT needs Plan 2. In Cloud Shell:

   ```bash
   az security pricing create -n VirtualMachines --tier standard --subplan P2
   az security pricing show -n VirtualMachines --query "{tier:pricingTier, plan:subPlan}"
   ```

   Expected: `"tier": "Standard"` and `"plan": "P2"`. The plan covers every VM in the subscription while it's on, so make sure only lab VMs are running.
3. In the portal, open **Defender for Cloud > Environment settings >** your subscription **> Defender plans > Servers > Settings**. Look at the components: **Vulnerability assessment for machines** (Microsoft Defender Vulnerability Management), **Endpoint protection** (Defender for Endpoint), and **Agentless scanning for machines**. Make sure agentless scanning is **On**. Agentless scanning takes a snapshot of the disk and scans it outside the VM: no agent, no performance cost on the VM.

## Enable JIT on the VM

4. Open the VM > **Settings > Configuration** (or **Defender for Cloud > Workload protections > Just-in-time VM access**). Select **Enable just-in-time**. Wait a minute for it to apply.
5. Open **Defender for Cloud > Workload protections > Just-in-time VM access > Configured**, select `vm-sc500-jit` > **... > Edit**. Enabling JIT from the VM's **Configuration** page creates a policy for SSH port 22 only (on a Linux VM), with a maximum request time of 3 hours and allowed source **Any**. (Enabling it from this page's **Not configured** tab instead adds the default ports 22, 3389, 5985 and 5986.) Change port 22's **Max request time** to `1` hour and save.
6. Test again:

   ```bash
   timeout 5 bash -c "</dev/tcp/$VMIP/22" && echo "SSH port open" || echo "SSH port blocked"
   ```

   Expected: `SSH port blocked`. JIT added a deny rule for port 22 with a higher priority than the open rule. See it under the VM's **Networking > Network settings**: a rule whose name starts with `SecurityCenter-JITRule`, action **Deny**.

## Request access

7. Open the VM > **Connect**. The page shows that just-in-time access is required. Your SSH key is in Cloud Shell, so test from Cloud Shell. Get Cloud Shell's outgoing IP:

   ```bash
   curl -s https://api.ipify.org; echo
   ```

   Open **Just-in-time VM access > Configured**, select the VM, **Request access**, tick port 22, choose **Allowed source IP** > **IP range** and enter that IP, **Time range** 1 hour, then **Open ports**. (The VM's **Connect** page offers **Request access** with **My IP**, which is your browser's IP, not Cloud Shell's.)
8. The NSG now has an allow rule for port 22 from that IP only, ahead of the deny rule. In Cloud Shell:

   ```bash
   timeout 5 bash -c "</dev/tcp/$VMIP/22" && echo "SSH port open" || echo "SSH port blocked"
   ssh -o StrictHostKeyChecking=accept-new azureuser@$VMIP hostname
   ```

   Expected: `SSH port open` and the VM's name. After an hour, the allow rule is removed by itself.
9. Who requested access, and when? Open the VM's **Activity log** and find the `Initiate JIT Network Access Policy` operation with your name.

## Read the findings

10. After a few hours, open **Defender for Cloud > Inventory** and select `vm-sc500-jit`. Look at:
    - **Recommendations**, such as installing endpoint protection or applying system updates
    - **Machines should have vulnerability findings resolved**: open it for the list of CVEs found by Defender Vulnerability Management or agentless scanning, with affected packages and fixes
11. Open **Defender for Cloud > Recommendations** and search for `just-in-time`. The recommendation **Management ports of virtual machines should be protected with just-in-time network access control** shows this VM as healthy.

You can do step 10 later, as long as the plan is still on; then come back for the clean-up.

## Check your work

- `SSH port blocked` after JIT was enabled, and an allow rule appeared only for your IP after the request.
- The Activity log records your JIT request.
- The VM shows vulnerability findings in Defender for Cloud (after a few hours).

## Clean up

12. Turn the plan off and delete the VM's resources:

    ```bash
    az security pricing create -n VirtualMachines --tier free
    az vm delete -g $RG -n vm-sc500-jit --yes
    az network nic delete -g $RG -n vm-sc500-jitVMNic
    az network public-ip delete -g $RG -n vm-sc500-jitPublicIP
    az network nsg delete -g $RG -n vm-sc500-jitNSG
    az network vnet delete -g $RG -n vm-sc500-jitVNET
    az disk list -g $RG --query "[?starts_with(name,'vm-sc500-jit')].name" -o tsv | xargs -r -n1 az disk delete -g $RG --yes -n
    ```

    Deleting the VM also removes its JIT policy from the list in a while.

## Troubleshooting

- **No Enable just-in-time button:** Plan 2 isn't on yet (it can take a few minutes), or the VM has no NSG or Azure Firewall in front of it.
- **SSH still open after enabling JIT:** check the NIC and the subnet NSGs; JIT writes its deny rule to the NSG it finds. Another NSG at the other level can still allow traffic only if both allow it, so check **Effective security rules**.
- **No vulnerability findings:** agentless scanning runs about once a day; wait, and check that agentless scanning and vulnerability assessment are on in the plan's settings.
