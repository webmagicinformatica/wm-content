# Hub-and-spoke network topology: peering, routing and shared services

A company has fifteen application teams, each wanting its own virtual network. All of them need the same things: a route to the head office over ExpressRoute, a firewall that inspects traffic, a way for admins to sign in, and DNS that resolves both Azure private endpoints and on-premises names. Building fifteen copies of those shared pieces would cost a fortune and drift apart. A hub-and-spoke topology builds them once.

## The topology

- **Hub VNet:** shared services: **Azure Firewall**, **VPN** or **ExpressRoute gateways**, **Azure Bastion**, DNS (Azure DNS Private Resolver).
- **Spoke VNets:** one per workload or team, holding the application resources.
- **VNet peering** joins each spoke to the hub over the Microsoft backbone, with low latency and no gateway in the path.

Spokes are isolated from each other by default, which suits separate teams and environments.

## Peering is not transitive

If spoke A peers with the hub and spoke B peers with the hub, A and B still can't talk to each other through the hub on their own. Options:

- **User-defined routes (UDRs)** in each spoke send traffic for other spokes (or all traffic, `0.0.0.0/0`) to the **Azure Firewall** private IP in the hub, and the firewall forwards what its rules allow. This also lets you **inspect** spoke-to-spoke traffic.
- **Azure Virtual Network Manager connected groups** create direct connectivity between spokes when inspection isn't needed.
- Direct spoke-to-spoke peering for a few pairs, though it gets hard to manage at scale.

## Gateway transit

With **gateway transit**, spokes use the hub's VPN or ExpressRoute gateway: set **Allow gateway transit** on the hub side of the peering and **Use remote gateways** on the spoke side. One gateway serves every spoke.

## Routing at scale

- **Azure Route Server** exchanges routes by **BGP** with network virtual appliances (third-party firewalls or SD-WAN devices) in the hub, so you don't maintain static routes.
- **Azure Virtual Network Manager** manages connectivity (hub-and-spoke or mesh) across many VNets and subscriptions, and **security admin rules** that apply above network security groups across the whole estate.

## DNS

- **Azure Private DNS zones** (for example `privatelink.database.windows.net`) are linked to the hub VNet (and spokes as needed), so private endpoints resolve to private IPs.
- **Azure DNS Private Resolver** in the hub gives on-premises DNS servers an inbound endpoint to query Azure private zones, and an outbound endpoint with forwarding rules to resolve on-premises names from Azure.

## Hub-and-spoke or Virtual WAN

- **Self-built hub-and-spoke:** full control of the hub, any network virtual appliance, custom routing.
- **Azure Virtual WAN:** Microsoft-managed hubs, any-to-any routing built in, less to manage, especially with many regions and branches.

The Azure landing zone reference architecture supports both.

## Worked example

1. A **hub VNet** in the primary region holds Azure Firewall Premium, the ExpressRoute gateway, Azure Bastion and an Azure DNS Private Resolver.
2. Fifteen **spoke VNets** peer with the hub; each uses **gateway transit** to reach the head office.
3. Each spoke has a **UDR** sending `0.0.0.0/0` and other spokes' ranges to the firewall, so all spoke-to-spoke and internet traffic is inspected.
4. **Private DNS zones** for private endpoints link to the hub; the resolver answers on-premises queries.
5. **Azure Virtual Network Manager** applies a security admin rule blocking inbound RDP from the internet in every VNet.

## Try it

1. In Cloud Shell: `az group create -n rg-az305-hub -l <region>`.
2. Create two VNets: `az network vnet create -g rg-az305-hub -n hub --address-prefixes 10.0.0.0/16` and `az network vnet create -g rg-az305-hub -n spoke1 --address-prefixes 10.1.0.0/16`.
3. Peer them both ways: `az network vnet peering create -g rg-az305-hub -n hub-to-spoke1 --vnet-name hub --remote-vnet spoke1 --allow-vnet-access` and `az network vnet peering create -g rg-az305-hub -n spoke1-to-hub --vnet-name spoke1 --remote-vnet hub --allow-vnet-access`.
4. Check: `az network vnet peering list -g rg-az305-hub --vnet-name hub -o table`.
5. Clean up: `az group delete -n rg-az305-hub --yes`.

## Exam tips

- "Inspect all spoke-to-spoke traffic" points to UDRs sending traffic to Azure Firewall in the hub.
- "Spokes share one VPN or ExpressRoute gateway" points to gateway transit.
- "Resolve Azure private zones from on-premises" points to Azure DNS Private Resolver.
- "Manage connectivity and security rules across hundreds of VNets" points to Azure Virtual Network Manager.

## Key terms

- **Hub VNet:** the VNet with shared network services.
- **Spoke VNet:** a VNet for one workload, peered with the hub.
- **VNet peering:** a low-latency connection between two VNets.
- **User-defined route:** a custom route that overrides Azure's default routing.
- **Gateway transit:** letting peered VNets use a hub's gateway.
