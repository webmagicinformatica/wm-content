# Hybrid connectivity: Azure VPN Gateway, ExpressRoute and Azure Virtual WAN

A retailer's head office runs a warehouse system that talks to Azure all day and needs predictable latency. Thirty stores need to reach Azure too, each with an ordinary broadband line. Staff working from home must reach internal apps. And the finance director wants it all at the lowest sensible cost. Three Azure services cover these needs: Azure VPN Gateway, Azure ExpressRoute and Azure Virtual WAN.

## Azure VPN Gateway

An encrypted tunnel over the internet.

- **Site-to-site (S2S):** IPsec/IKE tunnels between an on-premises VPN device and Azure.
- **Point-to-site (P2S):** individual users connect with the Azure VPN Client, authenticated with Microsoft Entra ID, certificates or RADIUS.
- **Active-active** gateways with two tunnels, and **zone-redundant** SKUs (the AZ SKUs) for resilience.
- **BGP** for dynamic routing between sites.
- Bandwidth and latency depend on the internet path, so it is the cheapest option but the least predictable.

## Azure ExpressRoute

A private connection between your network and Microsoft, through a connectivity provider. Traffic doesn't cross the public internet.

- **Predictable latency** and high bandwidth; **ExpressRoute Direct** connects to Microsoft's edge with 10 or 100 Gbps ports, and 400 Gbps in some locations.
- **Private peering** reaches your VNets; **Microsoft peering** reaches Microsoft 365 and Azure public services.
- **Global Reach** links your on-premises sites to each other through Microsoft's network.
- **FastPath** sends data traffic straight to VMs, bypassing the gateway, for the highest throughput.
- **Encryption:** ExpressRoute is private, not encrypted by default. Add **MACsec** on ExpressRoute Direct, or run **IPsec** over private peering.

## Resilience

- An ExpressRoute circuit has two connections, but both are in one **peering location**. For high resilience, use **two circuits in different peering locations**.
- A cheaper fallback: a **site-to-site VPN** as a backup path for an ExpressRoute circuit.
- Use **zone-redundant** gateways in Azure for both VPN and ExpressRoute.

## Azure Virtual WAN

**Azure Virtual WAN** is a Microsoft-managed networking service that brings branches, remote users, ExpressRoute and VNets together in **hubs**.

- Each **virtual hub** is managed by Microsoft and can host S2S VPN, P2S VPN, ExpressRoute gateways and Azure Firewall (a secured hub).
- **Any-to-any routing** between branches, users and VNets works without you building route tables.
- Integrates with SD-WAN partner devices for automated branch connections.
- **Standard** Virtual WAN supports the full feature set; check the documentation for Basic versus Standard.

It fits many branches and regions with the least management; a self-built hub-and-spoke gives more control.

## Choosing

| Need | Choice |
|---|---|
| Cheapest, internet is acceptable | Site-to-site VPN |
| Predictable latency, no internet path, high bandwidth | ExpressRoute |
| Remote users | Point-to-site VPN |
| Many branches with any-to-any routing and least management | Azure Virtual WAN |
| Encryption over a private link | MACsec on ExpressRoute Direct, or IPsec over private peering |

## Worked example

1. The **head office** connects with **ExpressRoute** for predictable latency, with a **site-to-site VPN** as a backup path.
2. The **thirty stores** connect to an **Azure Virtual WAN** hub with site-to-site VPN over their broadband lines, so the network team doesn't manage thirty tunnels by hand.
3. **Home workers** use **point-to-site VPN** on the same hub, signing in with Microsoft Entra ID.
4. The ExpressRoute circuit connects to the Virtual WAN hub too, so the head office, stores and VNets can all reach each other.

## Try it

1. In Cloud Shell list ExpressRoute providers and their peering locations: `az network express-route list-service-providers -o table`.
2. Read the VPN Gateway SKU table on Microsoft Learn and note which SKUs are zone-redundant.
3. Nothing is created, so there is nothing to clean up (VPN and ExpressRoute gateways take a long time to deploy and cost money while they exist).

## Exam tips

- "Predictable latency, traffic must not cross the internet" points to ExpressRoute.
- "Connect 30 branches with the least management" points to Azure Virtual WAN.
- "Cheapest connection" points to site-to-site VPN.
- "ExpressRoute must survive a peering location failure" points to a second circuit in another peering location.

## Key terms

- **Site-to-site VPN:** an encrypted tunnel between a network and Azure.
- **Point-to-site VPN:** an encrypted connection from one user's device.
- **ExpressRoute circuit:** a private connection to Microsoft through a provider.
- **Peering location:** the facility where an ExpressRoute circuit meets Microsoft.
- **Virtual hub:** a Microsoft-managed hub VNet in Azure Virtual WAN.
