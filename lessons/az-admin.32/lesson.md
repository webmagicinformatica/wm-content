# Virtual networks and subnets: address spaces, planning and private subnets

Your company is moving a three-tier application to Azure, and in six months it will connect the network to the office over VPN and to another team's network with peering. If you pick address ranges carelessly now, those connections will fail later, and renumbering a live network is painful. Planning the **Azure Virtual Network** comes first.

## What a virtual network is

A **virtual network (VNet)** is your private network in Azure. It lives in **one region** and **one subscription**. It has one or more **address spaces**, normally from the private ranges:

- `10.0.0.0/8`
- `172.16.0.0/12`
- `192.168.0.0/16`

You can add more address spaces later if you run out of room.

## Subnets

You divide the address space into **subnets**. Resources such as VMs get their private IP addresses from a subnet. In **every** subnet, Azure reserves **five addresses**. In `10.10.1.0/24`:

| Address | Reserved for |
|---|---|
| `10.10.1.0` | Network address |
| `10.10.1.1` | Default gateway |
| `10.10.1.2` and `10.10.1.3` | Mapping Azure DNS IPs to the network |
| `10.10.1.255` | Broadcast |

So a `/24` gives 251 usable addresses. The **smallest subnet is /29**: eight addresses, of which three are usable.

## Planning

- **No overlap** with on-premises ranges or with any other VNet you will peer or connect. Overlapping ranges can't be peered or routed.
- **Leave room to grow**: use a larger address space than you need today, and leave gaps between subnets.
- **Dedicated subnets** with fixed names: `GatewaySubnet` for a VPN or ExpressRoute gateway, and `AzureBastionSubnet` for Azure Bastion (it needs `/26` or larger).
- **Subnet delegation** hands a subnet to one Azure service, such as App Service virtual network integration, which can then create its own resources in it.

## Private subnets and outbound access

In the past, a VM without a public IP still reached the internet through **default outbound access**, a hidden address you didn't control. For VNets created with API versions after **31 March 2026**, subnets are **private by default** (`defaultOutboundAccess` is `false`). VMs in them have no internet access until you add an **explicit outbound method**:

- **Azure NAT Gateway** on the subnet (recommended);
- a **public IP address** on the VM;
- **load balancer outbound rules**.

Plan this before you deploy VMs, or updates and package downloads will fail.

## DNS settings

A VNet uses **Azure-provided DNS** by default. You can set **custom DNS servers**, such as domain controllers, on the VNet; VMs pick up the change after a restart or a DHCP lease renewal.

## Creating and changing

Use the portal, or `az network vnet create` and `az network vnet subnet create`. You can change a subnet's range **only when the subnet is empty** (or the new range still contains every address in use).

## Worked example

The application gets the address space `10.10.0.0/16`, which doesn't overlap the office range `192.168.0.0/16` or the other team's `10.20.0.0/16`. You cut it into `/24` subnets: `snet-web` `10.10.1.0/24`, `snet-app` `10.10.2.0/24` and `snet-db` `10.10.3.0/24`, leaving `10.10.4.0` to `10.10.254.0` free for growth. `GatewaySubnet` takes `10.10.255.0/27` for the future VPN. In `snet-web`, addresses `.0` to `.3` and `.255` are reserved, so the first VM gets `10.10.1.4`. Because the subnets are private by default, you plan a NAT gateway for outbound access.

## Try it

A VNet and subnets have no hourly charge.

1. Create a resource group: `az group create --name rg-az104-labs --location eastus`.
2. Create the VNet with its first subnet:
   ```bash
   az network vnet create --resource-group rg-az104-labs --name vnet-app \
     --address-prefixes 10.10.0.0/16 --subnet-name snet-web --subnet-prefixes 10.10.1.0/24
   ```
3. Add more subnets:
   ```bash
   az network vnet subnet create --resource-group rg-az104-labs --vnet-name vnet-app \
     --name snet-app --address-prefixes 10.10.2.0/24
   az network vnet subnet create --resource-group rg-az104-labs --vnet-name vnet-app \
     --name GatewaySubnet --address-prefixes 10.10.255.0/27
   ```
4. List them: `az network vnet subnet list --resource-group rg-az104-labs --vnet-name vnet-app -o table`.
5. Clean up: `az group delete --name rg-az104-labs --yes --no-wait`.

## Exam tips

- A VNet belongs to one region and one subscription.
- Azure reserves five addresses in each subnet; a /24 has 251 usable.
- Address spaces must not overlap if you plan to peer or connect networks.
- New subnets are private by default; VMs need NAT Gateway, a public IP or load balancer outbound rules.
- GatewaySubnet and AzureBastionSubnet must use those exact names.

## Key terms

- **Address space**: the CIDR ranges a VNet can use.
- **Subnet**: a range inside the address space where resources get addresses.
- **Subnet delegation**: handing a subnet to one Azure service.
- **Default outbound access**: the old implicit internet access, off in private subnets.
- **Private subnet**: a subnet with no default outbound access.
