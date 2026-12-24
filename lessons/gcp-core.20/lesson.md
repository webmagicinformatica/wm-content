# Connecting networks: VPC Network Peering, Shared VPC, Cloud VPN and Cloud Interconnect

Your company has two teams with their own VPC networks and a data centre that still runs the billing system. Sooner or later these networks have to talk to each other privately. Google Cloud gives you several ways to do this, and each fits a different situation.

Think of **VPC Network Peering** as a footbridge between two buildings, **Shared VPC** as one building with many tenants, **Cloud VPN** as a tunnel under the public road, and **Cloud Interconnect** as your own private road.

## Connecting VPC networks to each other

### VPC Network Peering

VPC Network Peering joins two VPC networks so that resources in both can reach each other using internal IP addresses. The two networks can be in the same project, in different projects, or even in different organizations.

- **Both sides agree.** Each network creates its own peering configuration. The connection becomes active only when both exist.
- **Not transitive.** If network A peers with B, and B peers with C, A still cannot reach C through B. You would need a direct A-to-C peering.
- **No overlapping ranges.** Subnet IP ranges in the two networks must not overlap, because routes are exchanged between them.
- **Separate control.** Each side keeps its own firewall rules and its own administrators. Firewall rules still decide what is allowed.

Peering suits a small number of networks owned by different teams or companies.

### Shared VPC

Shared VPC lets one **host project** own a VPC network and its subnets, while other **service projects** in the same organization create their resources, such as VMs or GKE clusters, in those shared subnets.

- A central network team manages subnets, routes, firewall rules and hybrid links in the host project.
- Application teams keep their own projects, billing and IAM, but use the shared network, so network admins and app teams are separated.

Inside one organization, Shared VPC is usually the first choice, because there is only one network to manage.

### Network Connectivity Center and Private Service Connect

When many VPC networks and hybrid links need to connect, **Network Connectivity Center** acts as a **hub**. Each VPC network or hybrid link joins as a **spoke**, and the hub manages connectivity between them, avoiding a mesh of individual peerings.

**Private Service Connect** works differently: instead of joining whole networks, it lets a producer publish one service, and consumers reach it through an internal endpoint in their own VPC network. It is also how you reach many Google APIs and managed services privately.

## Connecting to on-premises networks

### Cloud VPN

Cloud VPN connects your on-premises network, or another cloud, to a VPC network through **IPsec** tunnels over the internet. Traffic is encrypted in transit.

- **HA VPN** is the current option. An HA VPN gateway has two interfaces, and with two tunnels configured correctly it offers a 99.99% availability SLA.
- **Dynamic routing** with **Cloud Router**: Cloud Router uses **BGP** (Border Gateway Protocol) to exchange routes with your on-premises router, so new subnets are learned automatically.
- **Classic VPN** is the legacy option. Use HA VPN for new designs.

VPN is quick to set up, but its bandwidth and latency depend on the internet path.

### Cloud Interconnect

Cloud Interconnect gives you a private, high-bandwidth connection that does not cross the public internet.

| Option | How it works | Typical fit |
|---|---|---|
| Dedicated Interconnect | Your own 10 Gbps or 100 Gbps links in a colocation facility where Google has a presence | Very high, steady bandwidth |
| Partner Interconnect | Through a supported service provider, from 50 Mbps upwards | You can't reach a Google facility, or need less bandwidth |
| Cross-Cloud Interconnect | Dedicated links between Google Cloud and another cloud provider | Multicloud designs |

Interconnect traffic is private but **not encrypted by default**. To encrypt it, use **MACsec** for Cloud Interconnect, or run **HA VPN over Cloud Interconnect**. Cloud Router exchanges routes over Interconnect with BGP, just as it does for VPN.

## Choosing an option

Ask five questions: how much **bandwidth** you need, how sensitive you are to **latency**, what **SLA** you need, what it will **cost**, and how fast you need it (**set-up time**). VPN can be running in an hour; Interconnect can take weeks because physical links have to be ordered. For prices, check the current pricing pages.

## Worked example

A retailer runs a host project `net-host` with a Shared VPC network `corp-vpc`. Two service projects, `shop-prod` and `shop-data`, deploy into its subnets. The data centre connects with HA VPN today, using Cloud Router with BGP. As traffic grows, the team orders Partner Interconnect and keeps HA VPN as a backup path. A partner company's VPC network is joined by VPC Network Peering, with firewall rules allowing only one port.

```bash
# Shared VPC: make a host project and attach a service project
gcloud compute shared-vpc enable net-host
gcloud compute shared-vpc associated-projects add shop-prod --host-project=net-host

# HA VPN gateway and a Cloud Router for BGP
gcloud compute vpn-gateways create ha-gw --network=corp-vpc --region=us-central1
gcloud compute routers create cr-1 --network=corp-vpc --region=us-central1 --asn=65001
```

## Try it

1. In a test project, create two custom-mode VPC networks, `vpc-a` and `vpc-b`, each with one subnet whose ranges don't overlap (for example `10.1.0.0/24` and `10.2.0.0/24`).
2. Create the peering from both sides:
   `gcloud compute networks peerings create a-to-b --network=vpc-a --peer-network=vpc-b`
   `gcloud compute networks peerings create b-to-a --network=vpc-b --peer-network=vpc-a`
3. Run `gcloud compute networks peerings list` and check that both show as active.
4. Open **VPC network > VPC network peering** in the console and look at the exchanged routes.
5. Clean up: delete both peerings with `gcloud compute networks peerings delete`, then delete the subnets and the networks.

## Exam tips

- Peering is not transitive, and peered ranges can't overlap. A question about reaching a third network through a peer points to a different design.
- Several projects in one organization sharing one centrally managed network means Shared VPC: host project plus service projects.
- High availability over the internet with dynamic routing means HA VPN with Cloud Router and BGP, not Classic VPN.
- Very high bandwidth with a private path means Dedicated Interconnect; no nearby facility or smaller bandwidth means Partner Interconnect. Interconnect is not encrypted by default.

## Key terms

- **VPC Network Peering**: private connection between two VPC networks; not transitive.
- **Shared VPC**: a host project's network used by service projects.
- **Network Connectivity Center**: a hub-and-spoke service for many networks and hybrid links.
- **Private Service Connect**: private endpoints for published services and Google APIs.
- **HA VPN**: highly available IPsec VPN with two interfaces.
- **Cloud Router**: managed BGP speaker that exchanges routes dynamically.
- **Dedicated, Partner and Cross-Cloud Interconnect**: private physical connections to Google's network.
