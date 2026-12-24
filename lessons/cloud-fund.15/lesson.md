# Virtual networks: VPCs and VNets, subnets, CIDR ranges and routes

You create a web server and a database in the cloud. The web server must be reachable from the internet; the database must not be. Both need to talk to each other, and later you may want to connect them to your office network. All of this is decided by the **virtual network** they live in: its address range, its subnets and its routes.

## What a virtual network is

A **virtual network** is your own private, isolated network inside a cloud provider. Other customers cannot see into it, and nothing enters it unless you allow it.

| | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Service | Amazon VPC | Azure Virtual Network (VNet) | VPC network |
| Scope of the network | One region | One region | Global |
| Scope of a subnet | One Availability Zone | Spans the zones of its region | One region |

Think of a private estate: the address range is the land, subnets are the streets, route tables are the road signs, and the gateway is the estate's main gate.

## Private IP ranges and CIDR notation

Virtual networks normally use **private IP address ranges**, which are not routed on the public internet: `10.0.0.0/8`, `172.16.0.0/12` and `192.168.0.0/16`.

Ranges are written in **CIDR notation**: an address, a slash and a number. The number says how many bits at the start are fixed; the rest are free for hosts. The smaller the number, the bigger the range.

| CIDR | Addresses | Typical use |
|---|---|---|
| `10.0.0.0/16` | 65,536 (about 65,000) | A whole virtual network |
| `10.0.1.0/24` | 256 | One subnet |

Each /24 subnet inside `10.0.0.0/16` changes the third number: `10.0.1.0/24`, `10.0.2.0/24` and so on. Providers **reserve a few addresses in each subnet** for their own use, such as the network address and the gateway, so you get slightly fewer than the full count. Check each provider's documentation for the exact number.

## Subnets

A **subnet** is a slice of the network's range. You place resources in subnets, and you group resources that need the same rules together. How far a subnet reaches differs:

- **AWS**: each subnet lives in **one Availability Zone**, so a design across three zones needs at least three subnets.
- **Azure**: a subnet **spans all the zones of its region**.
- **Google Cloud**: the VPC network is **global**, and each subnet is **regional**, so one network can have subnets in Mumbai and Frankfurt.

On Azure and Google Cloud, one subnet can therefore serve several zones of a region.

## Public and private subnets

- A **public subnet** has a route to the internet. On AWS, that means a route to an **internet gateway**. On Google Cloud, a default route to the internet exists, and a VM also needs an external IP address to be reached. On Azure, subnets in new virtual networks are private by default: resources need a public IP address, a NAT gateway or a load balancer to reach the internet.
- A **private subnet** has no direct route in from the internet. Resources there reach out, for updates for example, through **NAT** (network address translation): a **NAT gateway** on AWS, **Azure NAT Gateway**, or **Cloud NAT** on Google Cloud. NAT allows outgoing connections but not incoming ones.

## Route tables

A **route table** is a list of rules saying where traffic for each destination goes. Each rule has a destination range and a next hop:

| Destination | Next hop | Meaning |
|---|---|---|
| `10.0.0.0/16` | Local | Traffic inside the network stays inside |
| `0.0.0.0/0` | Internet gateway | Everything else goes to the internet (public subnet) |
| `0.0.0.0/0` | NAT gateway | Everything else goes out through NAT (private subnet) |

The most specific matching rule wins, so local traffic never leaves the network.

## Plan ranges that don't overlap

Networks can later be connected to each other with **peering**, or to an office with a **VPN**. That only works if their address ranges don't overlap. If two networks both use `10.0.0.0/16`, a router cannot tell which one an address belongs to. Write down which range each network and office uses before you create anything.

## A worked example

A shop's network uses `10.0.0.0/16`, split into four /24 subnets across two zones:

| Subnet | Range | Type | Holds |
|---|---|---|---|
| public-a | `10.0.1.0/24` | Public | Load balancer |
| public-b | `10.0.2.0/24` | Public | Load balancer |
| private-a | `10.0.11.0/24` | Private | Web servers and database |
| private-b | `10.0.12.0/24` | Private | Web servers and database |

The public subnets route `0.0.0.0/0` to the internet gateway. The private subnets route `0.0.0.0/0` to a NAT gateway, so servers can download updates but cannot be reached directly. The office uses `192.168.0.0/16`, which doesn't overlap, so a VPN can be added later.

## Try it

1. Open the networking section of a cloud console and find the default virtual network, if one exists.
2. Look at its address range and its subnets, and note which zone or region each subnet is in.
3. Open a route table and find the local route and any route for `0.0.0.0/0`.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Using the same range for every network, then being unable to connect them.
- Making a subnet too small for future growth.
- Putting databases in public subnets.
- Forgetting that AWS subnets are tied to one zone.

## Key terms

- **Virtual network**: a private, isolated network inside a cloud.
- **CIDR notation**: a way to write an address range, such as `10.0.0.0/16`.
- **Subnet**: a slice of a virtual network's range.
- **Route table**: rules that send traffic for each destination to a next hop.
- **Internet gateway**: the AWS component that connects a VPC to the internet.
- **NAT**: network address translation, which lets private resources reach out without being reachable.
- **Peering**: connecting two virtual networks privately.
