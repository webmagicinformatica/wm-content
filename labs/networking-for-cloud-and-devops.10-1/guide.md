# Lab (optional, Azure): A virtual network, NSGs and effective rules in Cloud Shell

**Goal:** build a virtual network with private `web` and `db` subnets, protect the `db` subnet with a network security group that uses application security groups, and work out which rule a packet hits.

**Where and cost:** Azure Cloud Shell (Bash) in your own Azure subscription. About 30 minutes. Free: resource groups, virtual networks, subnets, network security groups and application security groups have no charge. The lab creates no VM, NAT gateway or public IP address.

**Before you start:**

- Sign in to the Azure portal with an account that can create resources in a subscription (the Contributor role is enough).
- Choose a region close to you; the commands use `eastus`. Replace it everywhere if you pick another.

## Open Cloud Shell and create the network

1. In the portal's top bar, click the **Cloud Shell** icon. Choose **Bash**. If you are asked about storage, choose **No storage account required** and your subscription, then **Apply**. This keeps Cloud Shell free; files you save don't survive the session, which is fine here.
2. Check the subscription, then create the resource group and the virtual network:

```bash
az account show --query "{name:name, id:id}" -o table
az group create --name rg-netlab --location eastus
az network vnet create --resource-group rg-netlab --name vnet-netlab --address-prefixes 10.60.0.0/16
```

Each create command prints JSON with `"provisioningState": "Succeeded"`.

3. Create the two subnets as private subnets:

```bash
az network vnet subnet create -g rg-netlab --vnet-name vnet-netlab -n web \
  --address-prefixes 10.60.1.0/24 --default-outbound-access false
az network vnet subnet create -g rg-netlab --vnet-name vnet-netlab -n db \
  --address-prefixes 10.60.2.0/24 --default-outbound-access false
```

## Check that both subnets are private

1. List the subnets with their outbound setting:

```bash
az network vnet subnet list -g rg-netlab --vnet-name vnet-netlab \
  --query "[].{name:name, prefix:addressPrefix, defaultOutbound:defaultOutboundAccess}" -o table
```

Both rows show `False` under `DefaultOutbound`. Virtual networks created with recent API versions make subnets private by default; passing the flag makes it explicit.

2. In your notes, answer: what would a VM in `web` need to reach the internet? With no default outbound access, it needs an **explicit outbound method**: a NAT gateway on the subnet, a Standard public IP on the VM's network interface, a Standard load balancer with outbound rules, or a route to a firewall that does the NAT. All of those cost money, which is why this lab stops here.

## Application security groups and the db NSG

1. Create one application security group per role, and the NSG:

```bash
az network asg create -g rg-netlab -n asg-web --location eastus
az network asg create -g rg-netlab -n asg-db --location eastus
az network nsg create -g rg-netlab -n nsg-db --location eastus
```

2. Allow PostgreSQL only from `asg-web` to `asg-db`, at priority 100:

```bash
az network nsg rule create -g rg-netlab --nsg-name nsg-db -n allow-postgres-from-web \
  --priority 100 --direction Inbound --access Allow --protocol Tcp \
  --source-asgs asg-web --destination-asgs asg-db --destination-port-ranges 5432
```

3. Deny all other inbound traffic from inside the virtual network, at priority 4000:

```bash
az network nsg rule create -g rg-netlab --nsg-name nsg-db -n deny-vnet-inbound \
  --priority 4000 --direction Inbound --access Deny --protocol '*' \
  --source-address-prefixes VirtualNetwork --source-port-ranges '*' \
  --destination-address-prefixes '*' --destination-port-ranges '*'
```

Without this rule, the default rule `AllowVnetInBound` at 65000 would let every machine in the network reach the database on any port.

4. Attach the NSG to the `db` subnet:

```bash
az network vnet subnet update -g rg-netlab --vnet-name vnet-netlab -n db --network-security-group nsg-db
```

In the portal you can see the same thing: **Network security groups > nsg-db > Settings > Inbound security rules** lists your two rules above the three default inbound rules, and **Settings > Subnets** shows `db`.

## Read the rules in priority order

1. List every inbound rule, defaults included, sorted by priority:

```bash
az network nsg rule list -g rg-netlab --nsg-name nsg-db --include-default \
  --query "sort_by([?direction=='Inbound'], &priority)[].{Priority:priority, Name:name, Access:access, Source:sourceAddressPrefix, Ports:destinationPortRange}" \
  -o table
```

You see five rows:

| Priority | Name | Access |
|---|---|---|
| 100 | allow-postgres-from-web | Allow |
| 4000 | deny-vnet-inbound | Deny |
| 65000 | AllowVnetInBound | Allow |
| 65001 | AllowAzureLoadBalancerInBound | Allow |
| 65500 | DenyAllInBound | Deny |

The `Source` column is empty for rule 100, because its source is an application security group, not an address prefix. Run the same command with `Outbound` in place of `Inbound` to see the three default outbound rules (`AllowVnetOutBound`, `AllowInternetOutBound`, `DenyAllOutBound`).

2. Work out two packets in your notes. Rules are checked from the lowest number, and the first match wins:
   - **TCP 5432 from a VM whose NIC is in `asg-web`** to a VM in `asg-db`: matches rule 100 and is **allowed**. Rule 4000 is never reached.
   - **TCP 5432 from the internet** to the same VM: the source is not `asg-web` and not `VirtualNetwork`, so rules 100, 4000, 65000 and 65001 don't match. It reaches `DenyAllInBound` at 65500 and is **denied**. (It would also need a public IP to arrive at all.)
   - For practice: **TCP 22 from a VM in `web`** is denied by rule 4000, not allowed by 65000, because 4000 comes first.

3. Azure computes **effective security rules** (subnet and NIC NSGs combined, with ASGs and service tags expanded) for a running VM's network interface: **Network interface > Help > Effective security rules**, or `az network nic list-effective-nsg`. This lab has no VM, so you did the same reasoning by hand.

## Read the network back and draw it

1. Show the address space, subnets and their NSGs:

```bash
az network vnet show -g rg-netlab -n vnet-netlab \
  --query "{addressSpace:addressSpace.addressPrefixes, subnets:subnets[].{name:name, prefix:addressPrefix, nsg:networkSecurityGroup.id}}"
```

The output lists `10.60.0.0/16`, `web` with `10.60.1.0/24` and `nsg: null`, and `db` with `10.60.2.0/24` and the ID of `nsg-db`.

2. Draw the network: the virtual network box, the two subnets, `nsg-db` on `db`, and an arrow from `asg-web` to `asg-db` on port 5432. Compare your drawing with the portal: **Virtual networks > vnet-netlab > Settings > Subnets**.

## Check your work

- `az network nsg rule list --include-default` shows your allow rule at 100, your deny rule at 4000 and the default rules at 65000 and above.
- You can explain the outcome for the packet from `web` (allowed by 100) and the packet from the internet (denied by 65500).

## Clean up

Delete the resource group and everything in it:

```bash
az group delete -n rg-netlab --yes
```

The command returns when the deletion finishes, usually within a few minutes. Check with `az group exists -n rg-netlab`, which prints `false`. Close Cloud Shell.
