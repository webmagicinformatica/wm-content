# Lab: Audit a VM's guest settings with Azure Machine Configuration

**Goal:** install the Azure Machine Configuration prerequisites on a Linux VM, assign a built-in machine configuration policy that checks settings inside the operating system, make the VM non-compliant on purpose, and read the per-setting compliance reason.

**Where and cost:** Azure Cloud Shell (Bash) and the Azure portal, in your lab subscription. About 40 minutes of work, plus up to an hour for compliance results. A `Standard_B1s` VM costs about a US cent an hour; machine configuration on Azure VMs has no extra charge. Delete the VM the same day.

**Before you start:** `rg-sc500-labs` exists. You did the Azure Policy lab in section 6. You are Owner of the subscription.

## Create a VM with no inbound access

1. In Cloud Shell:

   ```bash
   RG=rg-sc500-labs
   az vm create -g $RG -n vm-sc500-mc --image Ubuntu2404 --size Standard_B1s \
     --admin-username azureuser --generate-ssh-keys --public-ip-sku Standard --nsg-rule NONE
   ```

   The VM gets a public IP only for outbound traffic: new virtual networks have private subnets by default (no default outbound access), and the agent needs to reach Azure endpoints. `--nsg-rule NONE` leaves no inbound rule open; you manage the VM with Run Command.

## Install the prerequisites

2. Machine configuration needs two things on each machine: a system-assigned managed identity (to read its assignments) and the machine configuration extension (the agent that runs the checks):

   ```bash
   az vm identity assign -g $RG -n vm-sc500-mc
   az vm extension set -g $RG --vm-name vm-sc500-mc \
     --name ConfigurationForLinux --publisher Microsoft.GuestConfiguration --enable-auto-upgrade true
   az vm extension list -g $RG --vm-name vm-sc500-mc --query "[].{name:name, state:provisioningState}" -o table
   ```

   Expected: `ConfigurationForLinux` with `Succeeded`. At scale you'd assign the built-in initiative **Deploy prerequisites to enable machine configuration policies on virtual machines** (older name: ...Guest Configuration...) and run a remediation task instead.

## Assign a machine configuration policy

3. Assign the built-in audit policy that checks for accounts without passwords:

   ```bash
   DEF=$(az policy definition list --query "[?displayName=='Audit Linux machines that have accounts without passwords'].name" -o tsv)
   echo $DEF
   RG_ID=$(az group show -n $RG --query id -o tsv)
   az policy assignment create -n mc-no-empty-passwords --display-name "MC: accounts without passwords" \
     --policy $DEF --scope $RG_ID
   ```

   If `DEF` is empty, the display name has changed: list candidates with
   `az policy definition list --query "[?policyType=='BuiltIn' && metadata.category=='Guest Configuration' && contains(displayName,'Linux')].displayName" -o tsv`
   and pick one about accounts without passwords. (The policy category is still named **Guest Configuration**.)
4. Make the VM non-compliant on purpose by giving a test account an empty password, through Run Command:

   ```bash
   az vm run-command invoke -g $RG -n vm-sc500-mc --command-id RunShellScript \
     --scripts "useradd -m labtest && passwd -d labtest && grep '^labtest:' /etc/shadow | cut -d: -f1,2"
   ```

   The output ends with `labtest:` and nothing after the colon: the account has no password.

## Read the compliance result

5. Start an evaluation (results take 15 to 60 minutes the first time):

   ```bash
   az policy state trigger-scan -g $RG --no-wait
   ```

6. In the portal, open **Policy > Compliance**, select `MC: accounts without passwords`, then the VM. The **Compliance reason** (or **Last evaluated resource** > **View details**) shows the machine-level result, for example that `labtest` has no password.
7. Open **Policy > Machine Configuration** (or search for **Guest Assignments**). The guest assignment for the VM shows the configuration package, its status **NonCompliant**, and each setting with its reason.

## Fix it and re-check

8. Lock the account and evaluate again:

   ```bash
   az vm run-command invoke -g $RG -n vm-sc500-mc --command-id RunShellScript \
     --scripts "passwd -l labtest && userdel -r labtest; echo removed"
   az policy state trigger-scan -g $RG --no-wait
   ```

   On its next run (the agent checks every 15 minutes), the guest assignment becomes **Compliant**.

**Audit versus enforce:** this policy only audits. Machine configuration can also apply settings (`ApplyAndAutoCorrect`) with custom packages, which is how you'd enforce a security baseline. The built-in **Linux machines should meet requirements for the Azure compute security baseline** checks dozens of settings at once; Defender for Cloud shows its results as a recommendation.

## Check your work

- The VM has a system-assigned identity and the `ConfigurationForLinux` extension.
- The guest assignment showed **NonCompliant** with a reason naming `labtest`, then **Compliant** after the fix.

## Clean up

9. Delete the assignment and the VM's resources:

   ```bash
   az policy assignment delete -n mc-no-empty-passwords --scope $RG_ID
   az vm delete -g $RG -n vm-sc500-mc --yes
   az network nic delete -g $RG -n vm-sc500-mcVMNic
   az network public-ip delete -g $RG -n vm-sc500-mcPublicIP
   az network nsg delete -g $RG -n vm-sc500-mcNSG
   az disk list -g $RG --query "[?starts_with(name,'vm-sc500-mc')].name" -o tsv | xargs -r -n1 az disk delete -g $RG --yes -n
   ```

   If `az vm create` created a VNet `vm-sc500-mcVNET` for this VM, delete it too: `az network vnet delete -g $RG -n vm-sc500-mcVNET`.

## Troubleshooting

- **The guest assignment never appears:** the VM needs the managed identity and the extension, and outbound access to Azure. Check the extension's status and that the VM is running.
- **Compliance stays `Not started`:** first results can take up to an hour; the trigger scan only speeds up the Azure Policy side.
- **Run Command fails:** another Run Command may still be running; wait a minute.
