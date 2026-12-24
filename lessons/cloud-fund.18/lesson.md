# Connecting your network to the cloud: VPNs and dedicated links (Direct Connect, ExpressRoute, Cloud Interconnect)

A company moves its applications to the cloud, but its staff, its factory systems and an old database stay in the office. The cloud servers need to reach the office database privately, and staff need to reach cloud systems without exposing them to the internet. There are two main ways to join the networks, a VPN or a dedicated link, plus ways to join cloud networks to each other.

## Site-to-site VPN

A **site-to-site VPN** (virtual private network) creates an **encrypted tunnel over the internet** between your office router or firewall and the cloud network. Traffic inside the tunnel is private, even though it crosses the public internet.

- **Quick and cheap** to set up: often hours, using equipment you already have.
- **Internet performance**: speed and latency vary with the internet path.
- Services: **AWS Site-to-Site VPN**, **Azure VPN Gateway**, **Cloud VPN** on Google Cloud.

Think of an armoured van on the public motorway: the cargo is safe, but you share the road and its traffic jams.

## Client VPN for single users

A **point-to-site** or **client VPN** connects one person's laptop to the cloud network, for example a developer working from home. Services: **AWS Client VPN** and **Azure VPN Gateway** point-to-site connections. Many teams also use browser-based access tools or a zero-trust access service instead of a client VPN.

## Dedicated private links

A **dedicated link** is a private connection between your data centre and the provider's network, through a provider location or a telecom partner. Traffic does not travel over the public internet.

- **Steady bandwidth and latency**, suited to large or constant data flows.
- **Takes weeks to set up**, because physical circuits are involved, and **costs more**.
- Services: **AWS Direct Connect**, **Azure ExpressRoute**, **Cloud Interconnect** on Google Cloud (**Dedicated Interconnect** for a direct physical connection, **Partner Interconnect** through a service provider, which helps when you are far from a Google location).

This is your own private road: nobody else's traffic, but you pay to build and keep it.

| | VPN | Dedicated link |
|---|---|---|
| Path | Encrypted tunnel over the internet | Private connection, not over the internet |
| Set-up time | Hours | Weeks |
| Performance | Varies with the internet | Steady bandwidth and latency |
| Cost | Low | Higher |

## Connecting cloud networks together

Companies soon have many virtual networks: per team, per environment, per region.

- **Peering** joins two networks privately so they can talk as if they were one: **VPC peering** on AWS, **VNet peering** on Azure, **VPC Network Peering** on Google Cloud. Address ranges must not overlap.
- Peering every network to every other one quickly becomes a tangle. **Hubs** connect many networks and on-premises sites in one place: **AWS Transit Gateway**, **Azure Virtual WAN**, and **Network Connectivity Center** on Google Cloud.

## Private access to provider services

Many provider services, such as object storage or managed databases, have public endpoints. You can reach them privately instead, so traffic never goes over the internet:

- **AWS PrivateLink** and **VPC endpoints**
- **Azure Private Link** and **private endpoints**
- **Private Service Connect** and **Private Google Access** on Google Cloud

These give a service a private address inside your network, or a private route to it.

## How to choose

- **Start with a VPN.** It is fast and cheap, and good enough for many offices.
- **Move to a dedicated link** for heavy, steady or regulated traffic, such as large nightly data transfers or systems that need predictable latency.
- **Often use both**: the dedicated link for daily traffic, with a VPN as a backup if the link fails.

## A worked example

A manufacturer has a factory network and three cloud networks (production, test and shared services).

1. It starts with a site-to-site VPN from the factory to the cloud, set up in an afternoon.
2. As nightly data uploads grow, it orders a dedicated link, which arrives some weeks later. The VPN stays as a backup.
3. A hub connects the factory and all three cloud networks, so it doesn't need a peering for every pair.
4. Private endpoints let the servers reach object storage without using the internet.

## Try it

1. Open the networking section of a cloud console and find the VPN service.
2. Read the list of what it asks for: usually your router's public address and the address ranges on each side.
3. Find the dedicated link service and note that it asks for a location or partner.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Overlapping address ranges between the office and the cloud, which stops routing.
- Relying on a single dedicated link with no backup.
- Expecting a dedicated link to be ready in days.
- Sending traffic to provider services over the internet when private access is available.

## Key terms

- **Site-to-site VPN**: an encrypted tunnel over the internet between a site and a cloud network.
- **Client VPN**: a VPN for one user's device.
- **Dedicated link**: a private connection to the provider that does not use the public internet.
- **Peering**: a private connection between two virtual networks.
- **Hub**: a central service that connects many networks.
- **Private endpoint**: a private address in your network for a provider service.
