# Lab: Build a virtual network with two subnets and a network security group in Azure

## Goal

Create a virtual network with an address space and two subnets, then protect one subnet with a network security group (NSG) that allows only HTTPS from the internet. You practise reading CIDR ranges and see the default rules every NSG starts with.

## Where and cost

- **Where:** your own Azure account (a free account works), in the Azure portal in your browser.
- **Time:** about 25 minutes.
- **Cost:** nothing. Virtual networks, subnets and network security groups have no charge on their own.

## Before you start

Use the resource group `rg-cloudfund` (create it if needed: **Resource groups** > **+ Create**) and the same region as before.

## 1. Create the virtual network

1. Search `Virtual networks` and select **+ Create**.
2. **Basics** tab: Resource group `rg-cloudfund`, Virtual network name `vnet-cloudfund`, Region: your region.
3. Select **Next** until you reach the **IP addresses** tab.
4. Delete the default subnet if one is listed (select the bin icon), then change the address space to `10.10.0.0/16`.
5. Select **+ Add a subnet**: Name `snet-web`, Starting address `10.10.1.0`, Size `/24`. Leave **Enable private subnet** as the portal sets it; it doesn't affect this lab. Select **Add**.
6. Select **+ Add a subnet** again: Name `snet-data`, Starting address `10.10.2.0`, Size `/24`. Leave **Enable private subnet** as the portal sets it; it doesn't affect this lab. Select **Add**.
7. Select **Review + create**, then **Create**, then **Go to resource**.

## 2. Read the subnets

8. Open **Settings > Subnets**. Both subnets are listed with their ranges.
9. Look at **Available IPs**: each /24 has 256 addresses, and Azure reserves 5 in every subnet, so it shows 251 available.
10. Remember: a /16 holds 65,536 addresses, so this network has room for many more /24 subnets later. Plan ranges that don't overlap with your office or other networks, so they can be connected later.

## 3. Create a network security group

11. Search `Network security groups` and select **+ Create**. Resource group `rg-cloudfund`, Name `nsg-web`, Region: the same region. **Review + create** > **Create** > **Go to resource**.
12. Open **Settings > Inbound security rules**. You see three **default rules** that can't be deleted:
    - `AllowVnetInBound` (65000): traffic from inside the virtual network is allowed.
    - `AllowAzureLoadBalancerInBound` (65001).
    - `DenyAllInBound` (65500): everything else is denied.
13. Select **+ Add** and create a rule:
    - **Source:** Any
    - **Source port ranges:** `*`
    - **Destination:** Any
    - **Service:** **HTTPS** (this fills in TCP port 443)
    - **Action:** Allow
    - **Priority:** `100`
    - **Name:** `Allow-HTTPS-Inbound`
14. Select **Add**. Lower numbers are checked first, so your rule at 100 is evaluated before the default deny at 65500.

## 4. Associate the NSG with the web subnet

15. In `nsg-web`, open **Settings > Subnets** > **+ Associate**. Virtual network `vnet-cloudfund`, Subnet `snet-web`. Select **OK**.
16. Go back to `vnet-cloudfund` > **Subnets** and check that `snet-web` shows `nsg-web` in the **Security group** column, while `snet-data` shows none.

So a future web server in `snet-web` can be reached on HTTPS from the internet, and nothing else from outside gets in. NSGs are stateful: replies to allowed traffic go back out without an extra rule.

Command-line version for Azure Cloud Shell (Bash), if you prefer:

```bash
az network vnet create -g rg-cloudfund -n vnet-cloudfund --address-prefixes 10.10.0.0/16 --subnet-name snet-web --subnet-prefixes 10.10.1.0/24
az network vnet subnet create -g rg-cloudfund --vnet-name vnet-cloudfund -n snet-data --address-prefixes 10.10.2.0/24
az network nsg create -g rg-cloudfund -n nsg-web
az network nsg rule create -g rg-cloudfund --nsg-name nsg-web -n Allow-HTTPS-Inbound --priority 100 --protocol Tcp --destination-port-ranges 443 --access Allow --direction Inbound
az network vnet subnet update -g rg-cloudfund --vnet-name vnet-cloudfund -n snet-web --network-security-group nsg-web
```

## Check your work

`vnet-cloudfund` has two /24 subnets, and `nsg-web`, with its HTTPS rule at priority 100, is associated with `snet-web`.

## Clean up

Delete the resource group `rg-cloudfund` when you finish: **Resource groups** > `rg-cloudfund` > **Delete resource group**, type the name and confirm. Virtual networks and NSGs cost nothing, but it is a good habit to tidy up.
