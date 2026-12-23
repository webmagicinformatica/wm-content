# Lab: Create a small Linux virtual machine and inspect the resources it needs

## Goal

Create one small Ubuntu virtual machine in the Azure portal and see that a "VM" is really several resources working together: the VM, its OS disk, a network interface, a virtual network, a network security group and a public IP address. Then stop it properly so that compute charges end.

## Where and cost

- **Where:** your own Azure subscription, in the Azure portal in your browser.
- **Time:** about 25 minutes.
- **Cost:** this lab costs a little. A Standard_B1s VM costs about one US cent an hour while it runs (check the current pricing page for your region), and a stopped VM's disk still costs a little until it is deleted. Your free account may cover some of this; check the Azure free account page. Do the clean-up at the end on the same day.

## Before you start

You need `rg-az900-labs` and the budget from the lab that prepared your Azure account, and the region you chose (`<your-region>`).

## Create the virtual machine

1. In the search bar, type `Virtual machines` and select **Virtual machines**, then **+ Create > Azure virtual machine**.
2. On the **Basics** tab, enter:
   - **Subscription:** your subscription
   - **Resource group:** `rg-az900-labs`
   - **Virtual machine name:** `vm-az900`
   - **Region:** `<your-region>`
   - **Availability options:** **No infrastructure redundancy required**
   - **Security type:** leave the default (**Trusted launch virtual machines**)
   - **Image:** **Ubuntu Server 24.04 LTS - x64 Gen2**
   - **Size:** select **See all sizes**, search for `B1s`, select **Standard_B1s** and then **Select**. If B1s is not offered in your region, choose **Standard_B2ats_v2** (an x64 size that runs the Ubuntu image) and check the price shown on **Review + create**.
3. Under **Administrator account**:
   - **Authentication type:** **SSH public key**
   - **Username:** `azureuser`
   - **SSH public key source:** **Generate new key pair**
   - **Key pair name:** leave the suggested name (`vm-az900_key`)
4. Under **Inbound port rules**, set **Public inbound ports** to **None**. Nobody on the internet can connect to the VM, which is fine for this lab.
5. Select **Next: Disks**. Set **OS disk type** to **Standard SSD (locally-redundant storage)**. Check that **Delete with VM** is ticked.
6. Select **Next: Networking**. Accept the new **Virtual network** (named like `vm-az900-vnet`), the **Subnet** (`default`) and the new **Public IP** (named like `vm-az900-ip`). New public IP addresses use the Standard SKU; the Basic SKU is retired. Leave **NIC network security group** as **Basic** with **Public inbound ports** **None**.
7. Tick **Delete public IP and NIC when VM is deleted**.
8. Select **Review + create**. Read the price shown for the size, wait for **Validation passed**, then select **Create**.
9. In the **Generate new key pair** window, select **Download private key and create resource**. Keep the `.pem` file private; you don't need it in this lab.
10. Wait for **Your deployment is complete** (usually a couple of minutes).

## List the resources the VM needs

11. Open **Resource groups > rg-az900-labs**. On **Overview**, the list now shows, with their **Type** column:
    - `vm-az900`: **Virtual machine**
    - `vm-az900_OsDisk_...`: **Disk** (the managed OS disk)
    - `vm-az900...`: **Network Interface** (connects the VM to the subnet)
    - `vm-az900-vnet`: **Virtual network**
    - `vm-az900-nsg`: **Network security group** (filters traffic to the NIC)
    - `vm-az900-ip`: **Public IP address**
    - `vm-az900_key`: **SSH key** (the public half of your key pair)
12. Select the network interface and look at **Overview**: it shows the virtual network, the subnet and the private IP address it was given.

## Inspect and stop the VM

13. Open `vm-az900`. On **Overview**, note:
    - **Size**: Standard B1s (1 vCPU, 1 GiB memory)
    - **Private IP address**: for example `10.0.0.4`
    - **Status**: **Running**
14. Select **Stop** on the toolbar and confirm with **Yes**.
15. After a minute, refresh. **Status** shows **Stopped (deallocated)**. Compute charges have stopped, but the OS disk and the public IP address still exist and still cost a little. "Stopped" is not "deleted".

CLI fallback (Azure Cloud Shell, Bash): the same stop, and a check of the power state:

```bash
az vm deallocate --resource-group rg-az900-labs --name vm-az900
az vm show --show-details --resource-group rg-az900-labs --name vm-az900 --query powerState --output tsv
```

The second command prints `VM deallocated`.

## Check your work

- `rg-az900-labs` lists the VM and at least its disk, network interface, virtual network and network security group.
- The VM's **Overview** shows **Stopped (deallocated)**.

## Clean up

Do this as soon as you have checked your work.

1. Open `vm-az900` and select **Delete**.
2. In the **Delete virtual machine** pane, tick **OS disk**, **Network interfaces** and **Public IP addresses**, tick the box that confirms you understand, and select **Delete**.
3. When the notification says the VM was deleted, open `rg-az900-labs`. Tick `vm-az900-vnet`, `vm-az900-nsg` and the SSH key `vm-az900_key` (if still listed), select **Delete**, type `delete` to confirm and select **Delete**.
4. Refresh the resource group. It should be empty again (apart from anything you kept on purpose from other labs).

A B1s VM costs about one US cent an hour while running, and a stopped VM's disk still costs a little until deleted, so don't leave any of these resources behind. Keep `rg-az900-labs` itself for the next labs.
