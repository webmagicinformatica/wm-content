# Hybrid connectivity: AWS Site-to-Site VPN, Client VPN and AWS Direct Connect

Your data centre must reach applications in AWS: next week for a pilot, and next year for terabytes of nightly backups. Those are two different connections. Picture an office on the left and AWS on the right, joined by a dotted tunnel through the internet (a VPN) and a thick solid line through a Direct Connect location.

## AWS Site-to-Site VPN

- Connects a **network** (an office or data centre) to AWS over the **internet**.
- Each VPN connection has **two IPsec tunnels** that end on two different AWS endpoints, so one tunnel can fail without losing the connection. Configure both on your customer gateway device.
- On the AWS side it ends at a **virtual private gateway** (attached to one VPC) or an **AWS Transit Gateway** (reaching many VPCs).
- Routing can be static or dynamic with BGP.
- **Quick to set up** (hours) and **encrypted**, but performance depends on the internet path, so latency and throughput vary.

## AWS Client VPN

- A managed remote-access VPN for **individual users** (for example people working from home), not whole networks.
- Users run a VPN client on their device and authenticate (for example with Active Directory, SAML-based federation or certificates).
- Scales with the number of users, with no VPN servers to run.

## AWS Direct Connect

A **dedicated, private network connection** from your premises to AWS that does not use the internet.

- You (or a partner) run a circuit from your data centre to a **Direct Connect location**, where it joins the AWS network.
- **Dedicated connection**: a physical Ethernet port for you alone, at 1, 10 or 100 Gbps (higher speeds at some locations; check the current documentation).
- **Hosted connection**: provisioned by an AWS Direct Connect Partner, with a range of smaller capacities.
- **Virtual interfaces**: a private VIF reaches VPCs, a transit VIF reaches Transit Gateways, and a public VIF reaches AWS public endpoints.
- Benefits: **consistent latency**, high bandwidth and often lower data transfer out charges than the internet for large, steady volumes.
- Drawback: a new connection usually takes **weeks** to provision.

### Encryption

Direct Connect is private but **not encrypted by default**. Two options:

| | MACsec | VPN over Direct Connect |
|---|---|---|
| How | Link-layer encryption on the connection | IPsec tunnels over the Direct Connect line |
| Availability | Supported dedicated connections and locations | Any connection |
| Throughput | Line speed | Limited by VPN tunnel throughput |

## Resilience

- **Two connections at two Direct Connect locations** remove single points of failure for critical workloads. AWS's resiliency recommendations describe several levels; check the current documentation.
- **Site-to-Site VPN as a backup** is the low-cost option: if the Direct Connect path fails, BGP routing moves traffic to the VPN, at lower and less predictable performance.
- **Direct Connect gateway**: a global resource that lets one connection reach VPCs in many Regions, through their virtual private gateways or Transit Gateways.

## Choosing

| Need | Choose |
|---|---|
| Connect an office in hours, modest traffic | Site-to-Site VPN |
| Staff connecting from laptops | Client VPN |
| Large, steady traffic with consistent latency | Direct Connect |
| Private line and encryption | Direct Connect with MACsec, or VPN over Direct Connect |
| Low-cost backup for Direct Connect | Site-to-Site VPN |
| One connection to VPCs in several Regions | Direct Connect gateway |

## Worked example

A retailer starts a migration with a Site-to-Site VPN to a Transit Gateway in `us-east-1`; it is running the same day. Meanwhile it orders two dedicated Direct Connect connections at two locations, with a Direct Connect gateway to reach VPCs in two Regions. When they arrive weeks later, BGP prefers Direct Connect, and the existing VPN stays as a backup. Because card data crosses the link, the team turns on MACsec where the ports support it.

## Try it

Direct Connect and VPN connections are charged, so explore without creating them:

1. In the VPC console in `us-east-1`, open **Virtual private network (VPN) > Site-to-Site VPN connections** and choose **Create VPN connection**. Read the fields (target gateway type, customer gateway, routing options) and cancel.
2. Open the **Direct Connect** console, choose **Connections > Create connection**, and look at the available locations and port speeds. Cancel without ordering.
3. Open **Direct Connect gateways** to see where a gateway would be created.
4. Nothing is created, so there is nothing to clean up.

## Exam tips

- "Quickly", "encrypted over the internet" or "low cost" for a site points to Site-to-Site VPN; "consistent latency" or "dedicated bandwidth" points to Direct Connect.
- Direct Connect is not encrypted by default: use MACsec or a VPN over Direct Connect.
- The cheapest backup for Direct Connect is a Site-to-Site VPN; the most resilient design uses connections at two locations.
- A Direct Connect gateway reaches VPCs in multiple Regions from one connection.

## Key terms

- **IPsec tunnel**: an encrypted tunnel between two network endpoints.
- **Virtual private gateway**: the VPN and Direct Connect endpoint attached to one VPC.
- **Direct Connect location**: a facility where your circuit meets the AWS network.
- **MACsec**: link-layer encryption on supported Direct Connect connections.
- **Direct Connect gateway**: a global resource that connects Direct Connect to VPCs in many Regions.
