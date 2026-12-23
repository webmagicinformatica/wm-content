# Hybrid connectivity: Azure VPN Gateway and ExpressRoute

A bank keeps its core systems in its own datacenter but runs new apps in Azure. The apps need to call the core systems every second. A branch office needs the same access, and an engineer working from home needs to reach a test server in Azure. The bank has two main ways to connect its networks to Azure: **Azure VPN Gateway** and **ExpressRoute**.

## Azure VPN Gateway

A **virtual private network (VPN)** creates an **encrypted tunnel** across a network you don't trust, usually the public internet. **Azure VPN Gateway** is a type of virtual network gateway that sends encrypted traffic between an Azure virtual network and another location over the public internet.

It supports three kinds of connection:

| Connection | Connects |
|---|---|
| **Site-to-site** | An on-premises network (an office or datacenter, through its VPN device) to an Azure virtual network |
| **Point-to-site** | One computer (a laptop at home) to an Azure virtual network |
| **VNet-to-VNet** | Two Azure virtual networks, for example in different regions |

Key facts:

- You deploy one VPN gateway per virtual network, in a dedicated subnet named `GatewaySubnet`.
- **Policy-based** VPNs choose the tunnel by matching traffic to IP address pairs; **route-based** VPNs use routes, and are the type to choose for most new connections (they support point-to-site and more).
- For **high availability**, you can run the gateway **active-active** (two instances, two tunnels) and use **zone-redundant** gateways.
- Because traffic crosses the internet, speed and latency depend on the internet path.

## ExpressRoute

**ExpressRoute** extends your on-premises network into the Microsoft cloud over a **private connection** provided by a connectivity partner. The traffic **doesn't go over the public internet**.

Compared with a VPN, ExpressRoute gives:

- **more reliability** and **higher speeds**,
- **lower and more consistent latency**,
- a connection that stays off the public internet.

ExpressRoute can connect you to **Microsoft cloud services**: Azure and Microsoft 365, across all the regions in a geopolitical area (and globally with the premium add-on). Other features:

- **ExpressRoute Global Reach:** connects your own on-premises sites to each other through the Microsoft network.
- **ExpressRoute Direct:** dedicated ports directly into Microsoft's network for very high bandwidth.
- Partners offer several connectivity models: at a co-location facility, point-to-point Ethernet, or any-to-any (IPVPN) networks.

**Private does not mean encrypted.** ExpressRoute traffic is private, but not encrypted by default. Customers who need encryption run a VPN over ExpressRoute or use MACsec on ExpressRoute Direct.

## Comparing the two

| | Azure VPN Gateway | ExpressRoute |
|---|---|---|
| Path | Public internet | Private connection through a provider |
| Encrypted | Yes (IPsec/IKE) | Not by default |
| Speed and latency | Depends on the internet | Higher, more consistent |
| Set-up | Minutes to hours | Weeks (a provider circuit) |
| Cost | Lower | Higher |

Many companies use **both**: ExpressRoute for the main path, and a site-to-site VPN as a **backup** if the circuit fails.

## A worked example

- The bank's **datacenter** connects to Azure with **ExpressRoute**: core-system calls are private, fast and predictable.
- A site-to-site **VPN** over the internet is configured as a **failover** path.
- The **branch office** uses a **site-to-site VPN** from its VPN device.
- The **engineer at home** uses a **point-to-site VPN** from their laptop.

## Exam tips

- "Encrypted tunnel over the internet" points to **VPN Gateway**; "traffic must not cross the public internet" points to **ExpressRoute**.
- **Site-to-site** = a whole network; **point-to-site** = one device.
- ExpressRoute is **private but not encrypted by default**.
- A VPN can be a **backup** for ExpressRoute.

## Key terms

- **VPN gateway**: a virtual network gateway that sends encrypted traffic over the internet.
- **Site-to-site VPN**: a tunnel between an on-premises network and an Azure virtual network.
- **Point-to-site VPN**: a tunnel from one computer to an Azure virtual network.
- **ExpressRoute circuit**: a private connection to Microsoft through a connectivity provider.
