# Lab: Create a VM with encryption at host, add a data disk and resize it

**Goal:** create a small Linux VM with **encryption at host** and no public IP address, attach a data disk, resize the VM, look inside it with **Run Command**, and deallocate it.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash) and the Azure portal. About 30 minutes. A B2s VM costs a few cents an hour while it runs, plus a few cents a month for its disks until you delete them. Do the clean-up the same day.

**Before you start:**

- You need `rg-az104-labs`. Use the same region as before (`eastus` below).
- If `Standard_B2s` isn't available to you (the first lab's `az vm list-skus` command shows what is), choose another small size you saw there, and a size one step larger for the resize.

## 1. Register encryption at host (once per subscription)

```bash
az feature register --namespace Microsoft.Compute --name EncryptionAtHost
az feature show --namespace Microsoft.Compute --name EncryptionAtHost \
  --query properties.state -o tsv
```

Repeat the `show` command every minute or so until it prints `Registered` (it can take several minutes), then refresh the resource provider:

```bash
az provider register -n Microsoft.Compute
```

Encryption at host encrypts the temp disk and disk caches on the VM's host, so data is encrypted from the VM all the way to storage. It replaces Azure Disk Encryption, which retires in September 2028.

## 2. Create the VM

```bash
az vm create -g rg-az104-labs -n vm-lab1 --image Ubuntu2404 --size Standard_B2s \
  --admin-username azureuser --generate-ssh-keys \
  --public-ip-address "" --encryption-at-host true \
  --os-disk-delete-option Delete --nic-delete-option Delete
```

After a minute or two, the output shows `"powerState": "VM running"`, a `privateIpAddress`, and an empty `publicIpAddress`. With no public IP, nobody on the internet can reach it; you'll manage it with Run Command instead. The delete options make the OS disk and network interface go when the VM is deleted.

Check encryption at host:

```bash
az vm show -g rg-az104-labs -n vm-lab1 --query securityProfile.encryptionAtHost
```

It prints `true`. In the portal, the VM's **Settings > Disks** page shows **Encryption at host: Enabled**.

## 3. Attach a data disk

```bash
az vm disk attach -g rg-az104-labs --vm-name vm-lab1 --name vm-lab1-data \
  --new --size-gb 4 --sku StandardSSD_LRS
az vm show -g rg-az104-labs -n vm-lab1 \
  --query "storageProfile.dataDisks[].{name:name, lun:lun, size:diskSizeGb}" -o table
```

The table shows `vm-lab1-data` at LUN 0 with 4 GB. Adding a data disk doesn't need a restart.

## 4. Resize the VM

List the sizes the VM can move to without deallocating:

```bash
az vm list-vm-resize-options -g rg-az104-labs -n vm-lab1 -o table | head
```

Then resize:

```bash
az vm resize -g rg-az104-labs -n vm-lab1 --size Standard_B2ms
az vm show -g rg-az104-labs -n vm-lab1 --query hardwareProfile.vmSize -o tsv
```

The resize restarts the VM. The second command prints `Standard_B2ms`. If the size you want isn't in the list, you would deallocate the VM first, which lets Azure place it on other hardware.

## 5. Look inside with Run Command

```bash
az vm run-command invoke -g rg-az104-labs -n vm-lab1 \
  --command-id RunShellScript --scripts "lsblk"
```

After up to a minute, the `message` field shows the disks: `sda` (the OS disk), the temporary disk, and a `4G` disk such as `sdc`. That's your data disk, attached but not yet partitioned or mounted. Run Command uses the VM agent, so it works without SSH or a public IP.

## 6. Deallocate the VM

```bash
az vm deallocate -g rg-az104-labs -n vm-lab1
az vm get-instance-view -g rg-az104-labs -n vm-lab1 \
  --query "instanceView.statuses[1].displayStatus" -o tsv
```

It prints `VM deallocated`. A deallocated VM doesn't bill for compute, but its disks still cost money. Stopping a VM from inside the operating system leaves it **Stopped** (allocated), which still bills for compute.

## Check your work

- `securityProfile.encryptionAtHost` is `true`.
- `lsblk` showed a 4G disk.
- The size is `Standard_B2ms`.
- The VM is deallocated.

## Clean up

Delete the VM (its OS disk and network interface go with it), then the data disk and the network that `az vm create` made:

```bash
az vm delete -g rg-az104-labs -n vm-lab1 --yes
az disk delete -g rg-az104-labs -n vm-lab1-data --yes
az network vnet delete -g rg-az104-labs -n vm-lab1VNET
az network nsg delete -g rg-az104-labs -n vm-lab1NSG
az resource list -g rg-az104-labs -o table
```

The final list should be empty, or show only resources you are keeping. If a name differs, delete what the list shows. Keep `rg-az104-labs`.
