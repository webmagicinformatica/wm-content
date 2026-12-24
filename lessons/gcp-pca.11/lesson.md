# Hybrid and multicloud connectivity: Cloud Interconnect, HA VPN, Cross-Cloud Interconnect and Network Connectivity Center

A health records company moves its apps to Google Cloud but keeps legacy insurance integrations in its data centre for a few more years. A car maker connects factories, headquarters and two other clouds. In both cases the network between environments becomes part of the product: if it's slow or goes down, users notice. Hybrid design means choosing the right connection, making it redundant and routing it well.

## The options

| Option | What it is | Bandwidth | Good for |
|---|---|---|---|
| **HA VPN** | IPsec tunnels over the internet, two interfaces per gateway | A few Gbps per tunnel (check current limits); add tunnels for more | Quick start, smaller bandwidth, encrypted by default, backup path |
| **Dedicated Interconnect** | A direct physical connection between your network and Google's at a colocation facility | 10, 100 or 400 Gbps circuits, up to eight bundled | High, steady bandwidth when you can reach a Google colocation facility |
| **Partner Interconnect** | A connection through a supported service provider | From 50 Mbps up to 50 Gbps per attachment | When you can't reach a colocation facility or need less than a full circuit |
| **Cross-Cloud Interconnect** | A dedicated physical connection between Google Cloud and another cloud (AWS, Azure, Oracle Cloud Infrastructure, Alibaba Cloud) | 10 Gbps or 100 Gbps | Multicloud apps that move a lot of data between clouds |

Interconnect traffic doesn't cross the public internet and gives more predictable latency. It isn't encrypted by default: add **MACsec** (Dedicated or Cross-Cloud Interconnect) or run **HA VPN over Cloud Interconnect** (any type) when encryption in transit is required.

## Availability by design

- **HA VPN** has a 99.99% SLA when the gateway's two interfaces each have a tunnel to a redundant peer (two peer devices or one with two interfaces).
- **Dedicated and Partner Interconnect** reach a 99.9% SLA with two connections in different **edge availability domains** in one metro, and 99.99% with four connections across two metros (two in each), using Cloud Routers in two regions.
- A common pattern is Interconnect as the primary path and HA VPN as a backup.

## Routing with Cloud Router

**Cloud Router** exchanges routes with your network using **BGP**, so new subnets on either side are learned automatically. The VPC's **dynamic routing mode** decides scope: **regional** (routes learned only in the router's region) or **global** (learned in every region of the VPC). Use global mode when workloads in several regions need to reach on-premises through one connection.

## Network Connectivity Center

**Network Connectivity Center (NCC)** is a hub-and-spoke model for connectivity:

- **VPC spokes** connect many VPC networks to each other through the hub, a scalable alternative to building a mesh of peerings.
- **Hybrid spokes** (VLAN attachments, HA VPN tunnels, router appliances) connect on-premises sites and other clouds, and can carry site-to-site traffic over Google's network.

Combined with Cross-Cloud Interconnect, this is the basis of Google's **Cross-Cloud Network** design.

## Google Cloud to Google Cloud

Between VPCs or organisations you can use **VPC Network Peering**, **Shared VPC** (one host project's network shared with service projects), **NCC VPC spokes**, or **Private Service Connect** to publish one service privately to consumers in other VPCs without connecting whole networks. Plan IP ranges so they don't overlap anywhere you need routing.

## Worked example: health records provider

Requirements: a secure, high-performance connection between on-premises systems and Google Cloud; 99.9% availability for customer-facing systems that call legacy insurance integrations.

1. **Dedicated Interconnect**: two connections in different edge availability domains at the nearest colocation facility (99.9% topology), or four across two metros if the integrations become critical to 99.99%.
2. **HA VPN** as a backup path, and HA VPN over Interconnect or MACsec if traffic must be encrypted.
3. **Cloud Router** with **global dynamic routing**, so apps in two regions reach on-premises.
4. Pod and subnet ranges planned not to overlap with on-premises ranges.

## Try it

1. In Cloud Shell, create a custom VPC: `gcloud compute networks create hybrid-demo --subnet-mode=custom --bgp-routing-mode=global`
2. Create an HA VPN gateway: `gcloud compute vpn-gateways create demo-ha-gw --network=hybrid-demo --region=us-central1`
3. Describe it and note its two interfaces: `gcloud compute vpn-gateways describe demo-ha-gw --region=us-central1 --format="yaml(vpnInterfaces)"`
4. Clean up: `gcloud compute vpn-gateways delete demo-ha-gw --region=us-central1 --quiet` and `gcloud compute networks delete hybrid-demo --quiet`. (No tunnels were created, so there's nothing to pay for tunnels.)

## Exam tips

- "Secure, high-performance, low-latency connection" to a data centre points to Dedicated (or Partner) Interconnect, made redundant.
- "Quickly, low bandwidth, encrypted" points to HA VPN.
- Another cloud with high data volumes points to Cross-Cloud Interconnect.
- Workloads in several regions reaching on-premises through one router point to global dynamic routing.

## Key terms

- **VLAN attachment:** the logical link between an Interconnect connection and a Cloud Router.
- **Edge availability domain:** a separate failure domain for Interconnect connections in a metro.
- **BGP:** the routing protocol Cloud Router uses to exchange routes.
- **Hub and spoke:** many networks connected through one central hub.
