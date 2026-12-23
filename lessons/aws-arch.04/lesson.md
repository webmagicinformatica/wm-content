# Resilient hybrid connectivity: Direct Connect resiliency models, VPN backup and AWS Cloud WAN

A retailer runs its stores' payment systems on AWS, connected to the head-office data centre with a single AWS Direct Connect link. One evening a fibre is cut near the colocation building, and every store stops taking cards. The link was fast and private, but it was a single point of failure. Hybrid connectivity has to be designed for the failure of a device, a location and, for critical systems, a Region.

## The Direct Connect building blocks

- **Connections:** a *dedicated* connection is a physical port you order from AWS at a Direct Connect location; a *hosted* connection is provided by an AWS Direct Connect Partner, often at smaller speeds.
- **Link aggregation groups (LAGs)** bundle several dedicated connections at the same location into one logical link.
- **Virtual interfaces (VIFs):** a *private VIF* reaches VPCs, a *public VIF* reaches public AWS endpoints, and a *transit VIF* reaches AWS Transit Gateway.
- A **Direct Connect gateway** is a global object: one set of VIFs can reach virtual private gateways or transit gateways in many Regions.

## The resiliency models

AWS describes three models in the **AWS Direct Connect Resiliency Toolkit**, which guides you through ordering them:

| Model | Layout | Protects against |
|---|---|---|
| **Maximum resiliency** | Two connections on separate devices at **each of two** locations | Device, connection and whole-location failures |
| **High resiliency** | One connection at **each of two** locations | Location failure |
| **Development and test** | Two connections on separate devices at **one** location | Device failure only |

Critical production workloads use maximum resiliency. Each location should also connect to a different on-premises router and, ideally, a different carrier path.

## A VPN as the backup path

When a second Direct Connect location is too expensive, an **AWS Site-to-Site VPN** over the internet is a common backup. It has lower and less predictable throughput, but it keeps you running. Routing decides which path is used, through BGP:

- The **longest prefix** wins first: a more specific route is always preferred.
- For the same prefix, AWS prefers Direct Connect routes over VPN routes.
- On the on-premises side, you steer return traffic with BGP attributes such as **local preference** and **AS path prepending**, so traffic doesn't leave on one path and come back on another.

**Accelerated Site-to-Site VPN** sends VPN traffic through the AWS global network from the nearest edge location; it is available for VPN connections on a transit gateway. For encryption on private links, **MACsec** is available on many dedicated connections, or you can run an IPsec VPN over a Direct Connect public or transit VIF.

## The hub inside AWS: Transit Gateway or Cloud WAN

**AWS Transit Gateway** is a regional hub. VPCs, VPNs and Direct Connect gateways attach to it, and **route tables** on the transit gateway separate traffic, for example production from development. Transit gateways in different Regions can be **peered**.

**AWS Cloud WAN** builds a global network from a single **core network policy**. You define **segments** (such as production, development and shared services), the Regions where the network has **core network edges**, and rules that put each **attachment** (VPCs, VPNs, Connect attachments, transit gateway route tables) into a segment by its tags. Cloud WAN then creates and maintains the routing between Regions.

| Choose | When |
|---|---|
| Transit Gateway | One or a few Regions, a hub you manage per Region |
| Cloud WAN | Many Regions and sites, segments defined once, central policy |

## A worked example

A bank has two data centres and workloads in two Regions. Each data centre connects to a different Direct Connect location with two connections each (maximum resiliency), using transit VIFs to a Direct Connect gateway. The gateway is associated with a transit gateway in each Region; the two transit gateways are peered. A Site-to-Site VPN from each data centre to each transit gateway is the last-resort backup. Route tables keep payment VPCs in their own segment. As the bank grows to six Regions, it moves the hub to Cloud WAN with production and development segments.

## Try it

1. In the AWS Direct Connect console, open the **Resiliency Toolkit** (Create connection, **Connection wizard**) and read the three models without ordering anything.
2. In the VPC console, open **Transit gateways** and read the route table options without creating anything.
3. Nothing to clean up: you didn't create resources (Direct Connect and transit gateways cost money per hour).

## Exam tips

- "Survive the loss of a Direct Connect location" needs connections at **two locations**; "survive any device or location failure" needs **maximum resiliency**.
- Cheapest backup for Direct Connect: a **Site-to-Site VPN**.
- One set of VIFs to VPCs in many Regions: a **Direct Connect gateway**.
- Many Regions with consistent segments and a central policy: **AWS Cloud WAN**.
- Encryption on Direct Connect: **MACsec** or **IPsec VPN over Direct Connect**.

## Key terms

- **Virtual interface (VIF):** the logical BGP session that carries traffic over a Direct Connect connection.
- **Direct Connect gateway:** a global gateway that links VIFs to gateways in many Regions.
- **Core network policy:** the JSON document that defines a Cloud WAN network.
- **Segment:** an isolated routing domain in Cloud WAN.
