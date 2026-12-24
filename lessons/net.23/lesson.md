# Connecting cloud networks: peering, hub and spoke, transit and private endpoints

Your company started with one cloud network. Now there are fifteen: one per team and environment, plus a shared services network and a VPN to the office. Some of them need to talk, some must not, and all of them need to reach the provider's storage and databases without crossing the internet. How you connect them decides how hard the next year will be.

Peering is like building a private road between two neighbours. A hub is a roundabout that every road joins. A private endpoint is a delivery hatch from the shop straight into your building.

## Peering

**Peering** joins two networks directly, so machines use private addresses to talk across. It is simple, fast and has no single box in the middle. Two rules:

- **It is not transitive.** If A peers with B and B peers with C, A still cannot reach C through B. You need a direct A–C peering.
- **Address ranges must not overlap.** Two networks that both use `10.0.0.0/16` cannot be peered.

With a handful of networks, peering is fine. With many, the number of peerings grows quickly: five networks need ten peerings for a full mesh, and every new network adds one per existing network.

## Hub and spoke

In a **hub-and-spoke** design, shared things live in a **hub** network: firewalls, DNS, and the connections to on-premises networks (VPNs and dedicated links). Each workload network is a **spoke** connected to the hub. Spokes don't connect to each other directly.

**Transit services** do the routing between many networks for you:

| Cloud | Transit services |
|---|---|
| AWS | **AWS Transit Gateway** (a regional router for VPCs and VPNs), **AWS Cloud WAN** (a managed global network) |
| Azure | **Azure Virtual WAN** (managed hubs), **Azure Virtual Network Manager** (creates hub-and-spoke or mesh connectivity and rules across many virtual networks) |
| Google Cloud | **Network Connectivity Center** (a hub with VPC and hybrid spokes) |

## Inspecting traffic between spokes

To inspect traffic from one spoke to another, you **route it through a firewall in the hub**:

- On Azure, **user-defined routes** in each spoke send traffic to the firewall's address; in Virtual WAN, **routing intent** does it for the hub.
- On AWS, Transit Gateway route tables send spoke traffic to an inspection VPC, and **appliance mode** keeps both directions of a flow on the same firewall.

Check that the return path goes through the same firewall, or stateful inspection drops the replies.

## Private access to provider services

By default, a storage bucket or managed database is reached at a public address. Private access keeps that traffic inside the provider's network:

- **AWS**: **gateway endpoints** (for Amazon S3 and DynamoDB) add a route in your route table; **interface endpoints** powered by **AWS PrivateLink** put a network interface with a private IP in your subnet.
- **Azure**: **Azure Private Link** and **private endpoints** give a service such as a storage account a private IP in your virtual network.
- **Google Cloud**: **Private Google Access** lets VMs without external IPs reach Google APIs; **Private Service Connect** creates an endpoint with an internal IP for Google APIs or for published services.

Private endpoints need **DNS** to work: the service's normal name must resolve to the private IP inside your network, usually through a private DNS zone.

## Publishing your own service privately

You can offer a service to other teams or customers without peering their networks with yours. **AWS PrivateLink** (an endpoint service behind a Network Load Balancer), **Private Service Connect** on Google Cloud and **Azure Private Link service** expose one service, not a whole network. The consumer gets an endpoint with an address from **their own** range, so it works even when the two networks' ranges overlap.

## Worked example: five networks

A company has five VPCs. At first, the team peers them as they need: A–B, B–C, C–D. Then A needs C, and it doesn't work, because peering isn't transitive. They redraw it as hub and spoke: a hub with a firewall and the office VPN, and four spokes attached through a transit service. Spoke-to-spoke traffic passes the firewall. The app in one spoke reaches a storage service through a private endpoint in its own subnet, so its data never uses a public address.

## How to choose

- **A few networks**: peer them.
- **Many networks**, shared services or central inspection: a hub or a transit service.
- **One service, many consumers**: a private link, with no peering at all.

## Try it

1. Draw your own networks (or an imagined set of five) with their address ranges.
2. Mark every pair that needs to talk, and count how many peerings a full mesh would need.
3. Redraw it as hub and spoke and mark where the firewall and the on-premises connection go.
4. For each provider service you use, note whether it is reached through a private endpoint or a public address.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Expecting traffic to pass through a peered network to a third one.
- Choosing overlapping ranges, then finding out they block peering.
- Creating a private endpoint but not the private DNS zone, so the name still resolves to the public address.
- Sending spoke traffic to a hub firewall one way but not the other.

## Key terms

- **Peering**: a direct, non-transitive link between two networks.
- **Hub and spoke**: shared services in a hub, workloads in spokes.
- **Transit service**: a managed router between many networks.
- **Private endpoint**: a private IP in your network for a provider or partner service.
- **Private Service Connect / PrivateLink**: publishing or consuming one service privately.
