# Public IP addresses and outbound connectivity: Standard SKU, static addresses and NAT Gateway

Your application servers sit in a private subnet. They must download security updates and call a partner's API, and the partner will only accept calls from an address it has added to its allow list. At the same time, one management VM needs an address you can reach from the office. Both needs come down to **public IP addresses** and an explicit **outbound** design.

## Public IPs are their own resource

A **public IP address** in Azure is a separate resource. You create it, then associate it with something that needs it:

- a VM's **network interface (NIC)**;
- a **load balancer** front end;
- an **Azure NAT Gateway**;
- **Azure Bastion**, a **VPN gateway** or an **Application Gateway**.

Because it is its own resource, you can **disassociate** it from one resource and **reassociate** it with another and keep the same address. **Deleting** the public IP resource releases the address, and you can't get that exact address back.

## Standard SKU only

The **Basic SKU** for public IPs was retired on **30 September 2025**, so new public IPs use the **Standard SKU**:

| Property | Standard SKU |
|---|---|
| Allocation | **Static**: the address never changes while the resource exists |
| Security | **Secure by default**: inbound traffic is closed until a network security group (NSG) allows it |
| Zones | **Zone-redundant** (survives a zone failure) or **zonal** (pinned to one zone) |
| Versions | IPv4 and IPv6 |

Other options:

- A **public IP prefix** reserves a **contiguous range** of addresses, so you can give a partner one range to allow instead of single addresses.
- A **DNS name label** gives the address a name under `<region>.cloudapp.azure.com`.
- **Routing preference** chooses whether traffic travels mostly over the **Microsoft network** (the default) or leaves it early over the public **internet**.

## Outbound options for private subnets

New subnets are private by default, so VMs need an explicit way out.

| Option | How it works | When to use it |
|---|---|---|
| **Azure NAT Gateway** (recommended) | Attached to one or more subnets; all outbound traffic leaves through its static public IPs, with many SNAT ports | Most workloads |
| **Public IP on the VM** | The VM uses its own address for inbound and outbound | A single VM that must also be reachable |
| **Load balancer outbound rules** | Outbound through the load balancer's front-end IPs | VMs already behind a public load balancer |

**SNAT** (source network address translation) replaces the private source address with a public one. Each outbound connection uses a **SNAT port**; running out of ports causes failed connections, which NAT Gateway is designed to avoid. When a subnet has a NAT gateway, outbound traffic from that subnet uses the NAT gateway rather than the other methods; check the documentation for the exact precedence rules.

## Worked example

The `snet-app` subnet is private. You create a Standard, static, zone-redundant public IP `pip-nat` (example address `203.0.113.10`), create the NAT gateway `natgw-app` with it, and attach the gateway to `snet-app`. The application servers now reach the update servers and the partner API from `203.0.113.10`, which the partner adds to its allow list. In another subnet, the management VM `vm-mgmt` gets its own public IP `pip-mgmt`, and an NSG rule allows SSH only from the office range.

## Try it

Public IPs and NAT gateways bill by the hour, so finish with the clean-up step.

1. Create a network with a subnet:
   ```bash
   az group create --name rg-az104-labs --location eastus
   az network vnet create --resource-group rg-az104-labs --name vnet-app \
     --address-prefixes 10.10.0.0/16 --subnet-name snet-app --subnet-prefixes 10.10.2.0/24
   ```
2. Create a Standard static public IP:
   ```bash
   az network public-ip create --resource-group rg-az104-labs --name pip-nat \
     --sku Standard --allocation-method Static
   ```
3. Create the NAT gateway and attach it to the subnet:
   ```bash
   az network nat gateway create --resource-group rg-az104-labs --name natgw-app \
     --public-ip-addresses pip-nat --idle-timeout 4
   az network vnet subnet update --resource-group rg-az104-labs --vnet-name vnet-app \
     --name snet-app --nat-gateway natgw-app
   ```
4. Show the address: `az network public-ip show --resource-group rg-az104-labs --name pip-nat --query ipAddress -o tsv`.
5. Clean up: `az group delete --name rg-az104-labs --yes --no-wait`.

## Exam tips

- Only the Standard SKU remains: static, secure by default, zone-redundant or zonal.
- A Standard public IP blocks inbound traffic until an NSG allows it.
- NAT Gateway attaches to subnets and is the recommended outbound method.
- A public IP prefix gives a contiguous range for allow lists.
- Deleting a public IP releases the address; disassociating keeps it.

## Key terms

- **Public IP address**: an internet-routable address, as its own Azure resource.
- **Standard SKU**: the only public IP SKU for new addresses.
- **Public IP prefix**: a reserved contiguous range of public addresses.
- **NAT Gateway**: a managed service that gives subnets outbound internet access through static IPs.
- **SNAT port**: a port used to translate one outbound connection.
