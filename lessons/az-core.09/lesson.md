# Azure Virtual Network: address spaces, subnets and network security groups

A company moves a three-tier app to Azure: web servers, application servers and a database. The web servers must be reachable from the internet; the database must never be. The application servers sit in between. On-premises, the network team would build this with cables, switches and firewalls. In Azure, they build it with an **Azure Virtual Network**, **subnets** and **network security groups**.

## What a virtual network is

An **Azure Virtual Network (VNet)** is your own private network in Azure. It lets Azure resources, such as virtual machines, communicate securely with:

- **each other** inside the network,
- **the internet**, when you allow it,
- **on-premises networks**, through a VPN gateway or ExpressRoute.

A VNet belongs to one **region** and one **subscription**. Creating one costs nothing; you pay for some things connected to it, such as gateways or data sent between regions.

## Address space and subnets

When you create a VNet you give it an **address space**: one or more ranges of private IP addresses in **CIDR** notation, for example `10.0.0.0/16` (about 65,000 addresses).

You then divide it into **subnets**, such as:

| Subnet | Range | Holds |
|---|---|---|
| web | `10.0.1.0/24` | Web servers |
| app | `10.0.2.0/24` | Application servers |
| data | `10.0.3.0/24` | Database |

Subnets let you **segment** the network: group resources by role and apply different rules to each. Azure reserves **five addresses** in every subnet, so a `/24` subnet gives you 251 usable addresses. Resources in any subnet of the same VNet can reach each other by default.

## Internet communication

- **Inbound** from the internet: a resource needs a **public IP address**, or sits behind a public load balancer or gateway.
- **Outbound** to the internet: new virtual networks use **private subnets** by default, without automatic outbound internet access. To give outbound access, add a **NAT gateway**, a load balancer or a public IP. Check the current documentation, because Microsoft changed this default in 2026.

## Network security groups

A **network security group (NSG)** filters network traffic with **security rules**. Each rule has:

- a **priority** (lower numbers are processed first; processing stops at the first match),
- a **source and destination** (IP ranges, service tags such as `Internet`, or application security groups),
- a **port and protocol** (for example TCP 443),
- an **action**: **allow** or **deny**,
- a **direction**: inbound or outbound.

You attach an NSG to a **subnet**, to a **network interface**, or both. Every NSG has default rules: traffic inside the VNet is allowed, inbound traffic from the internet is denied unless a rule allows it.

## Name resolution

Resources in a VNet find each other by name using **Azure-provided DNS**, or you can point the VNet at your own DNS servers. Azure DNS private zones (covered with peering and DNS) give custom names.

## A worked example

1. VNet `vnet-shop`, address space `10.0.0.0/16`, in Central India.
2. Three subnets: `web` (`10.0.1.0/24`), `app` (`10.0.2.0/24`) and `data` (`10.0.3.0/24`).
3. An NSG on `web` allows inbound TCP 443 from `Internet`.
4. An NSG on `data` allows inbound TCP 1433 only from `10.0.2.0/24` (the app subnet) and denies everything else.
5. The database has no public IP. Nothing on the internet can reach it, and only the app tier can.

## Try it

1. In the Azure portal, select **Create a resource > Virtual network**, choose your resource group and region, and open the **IP addresses** tab.
2. See the default address space and subnet; add a subnet named `app`.
3. Create it (a VNet with no resources costs nothing), then open **Subnets**.
4. Clean up: delete the virtual network.

## Exam tips

- A VNet lets resources talk to **each other, the internet and on-premises**.
- A VNet is in **one region**; **subnets** divide its address space.
- **NSGs** allow or deny traffic by source, destination, port and protocol, processed by **priority**.
- An NSG can be attached to a **subnet** or a **network interface**.

## Key terms

- **Virtual network (VNet)**: a private network in Azure.
- **Address space**: the private IP ranges a VNet uses.
- **Subnet**: a range of addresses inside a VNet.
- **Network security group (NSG)**: a set of allow and deny rules for network traffic.
