# Lab: A Trusted Launch VM with encryption at host, reached through Bastion

**Goal:** deploy a Linux VM with Trusted Launch (secure boot and vTPM) and encryption at host, without a public IP, and connect to it through Azure Bastion.

**Where and cost:** Azure Cloud Shell (Bash) and the Azure portal, in your lab subscription. About 30 minutes. A Standard_B2s VM costs a few cents an hour (check the current pricing page). Bastion Developer has no charge, but it is offered only in some regions; if it is not available for your VNet, the portal offers a paid SKU, so read the price before you deploy one. Delete the VM the same day.

**Before you start:** `rg-sc500-labs` exists. If you kept `vnet-sc500` from the network lab you can reuse it; otherwise this lab creates a VNet.

## Register encryption at host

1. Open Cloud Shell in Bash and set the resource group variable that the later commands use. Encryption at host is a subscription feature that you register once:

   ```bash
   RG=rg-sc500-labs
   az feature register --namespace Microsoft.Compute --name EncryptionAtHost
   az feature show --namespace Microsoft.Compute --name EncryptionAtHost --query properties.state -o tsv
   ```

   Repeat the `show` command until it prints `Registered` (usually a few minutes), then refresh the provider:

   ```bash
   az provider register -n Microsoft.Compute
   ```

## Create the network

2. Create a VNet with a workload subnet, or skip this step if `vnet-sc500` still exists:

   ```bash
   az network vnet create -g $RG -n vnet-sc500 -l eastus \
     --address-prefixes 10.50.0.0/16 --subnet-name snet-web --subnet-prefixes 10.50.1.0/24
   ```

## Create the Trusted Launch VM

3. Create the VM with no public IP:

   ```bash
   az vm create -g $RG -n vm-sc500-tl --image Ubuntu2404 --size Standard_B2s \
     --vnet-name vnet-sc500 --subnet snet-web \
     --security-type TrustedLaunch --enable-secure-boot true --enable-vtpm true \
     --encryption-at-host true \
     --public-ip-address "" \
     --admin-username azureuser --generate-ssh-keys
   ```

   The output shows a private IP address and an empty `publicIpAddress`. The SSH key pair is saved in `~/.ssh/` in Cloud Shell. If you get an error that encryption at host is not enabled, the feature registration has not finished yet.

4. Show the VM's security profile:

   ```bash
   az vm show -g $RG -n vm-sc500-tl --query securityProfile
   ```

   You see `"securityType": "TrustedLaunch"`, `"secureBootEnabled": true`, `"vTpmEnabled": true` and `"encryptionAtHost": true`. Encryption at host means the temp disk and the disk caches are encrypted on the host too, not only the managed disks.

## Prepare the SSH key for the portal

5. Bastion in the portal reads the private key from your computer. In Cloud Shell, select **Manage files > Download**, enter `.ssh/id_rsa` (or `.ssh/id_ed25519` if that is the file Cloud Shell created; check with `ls ~/.ssh`), and save the file. Delete the downloaded key from your computer at the end of the lab.

## Connect through Bastion

6. In the portal, open **Virtual machines > vm-sc500-tl > Connect > Connect via Bastion**.
7. If the VNet has no Bastion yet, the page offers to deploy **Bastion Developer**, a free, shared offering that needs no dedicated subnet. Select **Deploy Bastion Developer** and wait a few minutes.
8. Fill in: **Authentication Type:** SSH Private Key from Local File, **Username:** `azureuser`, **Local File:** the key you downloaded. Select **Connect**. A new browser tab opens an SSH session; no public IP or open port 22 was needed.

## Confirm secure boot inside the VM

9. In the SSH session run:

   ```bash
   mokutil --sb-state
   ```

   The output is `SecureBoot enabled`. If `mokutil` is missing, run `sudo apt-get install -y mokutil` first, or check with `sudo dmesg | grep -i "secure boot"`.

10. Type `exit` to close the session.

## Check your work

- `securityProfile` shows TrustedLaunch with `secureBootEnabled` and `vTpmEnabled` true, and `encryptionAtHost` true.
- `mokutil --sb-state` prints `SecureBoot enabled` in a session opened through Bastion.

## Clean up

Delete the VM and its leftovers the same day. If Cloud Shell has restarted, set `RG=rg-sc500-labs` again first.

```bash
az vm delete -g $RG -n vm-sc500-tl --yes
az disk list -g $RG --query "[?starts_with(name,'vm-sc500-tl')].id" -o tsv | xargs -r az disk delete --yes --ids
az network nic delete -g $RG -n vm-sc500-tlVMNic
az network nsg delete -g $RG -n vm-sc500-tlNSG
```

Open **Bastions** and delete the Bastion that the Connect page deployed (Bastion Developer has no charge, but it stays attached to the VNet); if it was a paid SKU, also delete its public IP. If you created `vnet-sc500` in this lab and do not need it, delete the Bastion first, then the VNet with `az network vnet delete -g $RG -n vnet-sc500`. Delete the private key you downloaded.
