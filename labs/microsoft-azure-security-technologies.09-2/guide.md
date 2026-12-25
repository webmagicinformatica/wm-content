# Lab: Block SSH and RDP for every virtual network with a Virtual Network Manager security admin rule

**Goal:** use Azure Virtual Network Manager to apply one security admin rule to a group of virtual networks, and prove it wins over a network security group (NSG) that allows the traffic.

**Where and cost:** Azure Cloud Shell (Bash) and the Azure portal, in your lab subscription. About 40 minutes. A `Standard_B1s` VM and its public IP cost about a US cent an hour. Virtual Network Manager is billed per managed virtual network with an active configuration, about 2 US cents an hour each, so the two networks add about 4 cents an hour: about 5 US cents an hour in total. Remove the deployment and delete everything as soon as you finish.

**Before you start:** `rg-sc500-labs` exists and `Microsoft.Network` is registered (first lab). You did the NSG and ASG lab of this section. You are Owner of the subscription.

## Create two networks and a test VM

1. In Cloud Shell. The VM gets a public IP and an NSG that allows SSH from your Cloud Shell's address, so you can see the connection work first:

   ```bash
   RG=rg-sc500-labs
   az network vnet create -g $RG -n vnet-avnm-a -l eastus --address-prefixes 10.60.0.0/16 \
     --subnet-name snet-a --subnet-prefixes 10.60.1.0/24 --tags avnmGroup=prod
   az network vnet create -g $RG -n vnet-avnm-b -l eastus --address-prefixes 10.61.0.0/16 \
     --subnet-name snet-b --subnet-prefixes 10.61.1.0/24 --tags avnmGroup=prod
   MYIP=$(curl -s https://api.ipify.org)
   az vm create -g $RG -n vm-avnm --image Ubuntu2404 --size Standard_B1s \
     --vnet-name vnet-avnm-a --subnet snet-a --admin-username azureuser --generate-ssh-keys \
     --nsg-rule NONE --public-ip-sku Standard
   az network nsg rule create -g $RG --nsg-name vm-avnmNSG -n allow-ssh-cloudshell --priority 100 \
     --source-address-prefixes $MYIP --destination-port-ranges 22 --protocol Tcp --access Allow
   VMIP=$(az vm show -d -g $RG -n vm-avnm --query publicIps -o tsv)
   timeout 5 bash -c "</dev/tcp/$VMIP/22" && echo "SSH port open" || echo "SSH port blocked"
   ```

   Expected: `SSH port open`. (`az vm create` names the NSG `vm-avnmNSG`. If yours differs, find it with `az network nsg list -g $RG -o table`.)

## Create the network manager and a network group

2. In the portal, search for **Network managers** and select **+ Create**:
   - **Resource group:** `rg-sc500-labs`; **Name:** `avnm-sc500`; **Region:** East US
   - **Features:** tick **Security admin**
   - **Management scope:** **Add** your subscription
   Select **Review + create**, then **Create**.
3. Open `avnm-sc500` > **Network groups > + Create**: **Name** `ng-prod`, **Member type** **Virtual network**. Select **Create**.
4. Open `ng-prod` > **Add virtual networks** (static members) and add `vnet-avnm-a` and `vnet-avnm-b`. (Dynamic membership with Azure Policy, for example on the tag `avnmGroup=prod`, would add future networks automatically.)

## Write a security admin rule

5. Open `avnm-sc500` > **Configurations > + Create > Security admin configuration**:
   - **Name:** `sac-baseline`
   - **Rule collections > + Add**: **Name** `rc-block-mgmt`, **Target network groups** `ng-prod`
   - In the collection, **+ Add** a rule: **Name** `deny-ssh-rdp-from-internet`, **Priority** `10`, **Action** **Deny**, **Direction** **Inbound**, **Protocol** **TCP**, **Source type** **Service tag** `Internet`, **Destination** any (`*`), **Destination port** `22, 3389`.
   Select **Add**, then **Review + create** > **Create**.

   The three actions behave differently: **Deny** wins over any NSG, **Always allow** wins over any NSG deny, and **Allow** lets the traffic go on to be evaluated by NSGs.

## Deploy it

6. Configurations do nothing until you deploy them to regions. Open `avnm-sc500` > **Deployments > Deploy configurations**: tick **Include security admin in your goal state**, choose `sac-baseline`, target region **East US**, and select **Next > Deploy**.
7. When the deployment shows **Succeeded** (a minute or two), test again from Cloud Shell:

   ```bash
   timeout 5 bash -c "</dev/tcp/$VMIP/22" && echo "SSH port open" || echo "SSH port blocked"
   ```

   Expected: `SSH port blocked`, even though `allow-ssh-cloudshell` in the NSG still allows it.

## See why

8. Open the VM's network interface > **Effective security rules** (or **Help > Effective security rules**). The page lists the security admin rule from `avnm-sc500` alongside the NSG rules; admin rules are evaluated before NSG rules.
9. Open **Network Watcher > IP flow verify**, choose the VM, **Inbound**, **TCP**, local port `22`, remote IP your Cloud Shell address and any remote port. The result is **Access denied** and names the rule that decided.

## Check your work

- Before the deployment, port 22 was open; after it, port 22 is blocked with the NSG unchanged.
- The VM's effective rules include `deny-ssh-rdp-from-internet`.
- Use Bastion (section 13) for admin access instead of opening management ports.

## Clean up

10. Remove the deployment first: **Deployments > Remove configurations** (or deploy an empty goal state) for East US, and wait for it to succeed. Then delete the network manager and the test resources:

    ```bash
    az vm delete -g $RG -n vm-avnm --yes
    az network nic delete -g $RG -n vm-avnmVMNic
    az network public-ip delete -g $RG -n vm-avnmPublicIP
    az network nsg delete -g $RG -n vm-avnmNSG
    az disk list -g $RG --query "[?starts_with(name,'vm-avnm')].name" -o tsv | xargs -r -n1 az disk delete -g $RG --yes -n
    az network vnet delete -g $RG -n vnet-avnm-a
    az network vnet delete -g $RG -n vnet-avnm-b
    ```

    Delete `avnm-sc500` in the portal (**Delete**, and confirm removing its configurations and groups).

## Troubleshooting

- **The port is still open after the deployment:** check the deployment's region matches the VNet's region, and that both VNets are members of `ng-prod` (**Network groups > ng-prod > Group members**).
- **You can't delete the network manager:** remove its deployments first, then delete configurations and network groups.
- **The NIC, IP or NSG names differ:** list them with `az resource list -g $RG -o table` and delete the ones that start with `vm-avnm`.
