# Transit Gateway, Site-to-Site VPN, Client VPN and Direct Connect

A company starts with one VPC and a VPN to its office. Two years later it has twelve VPCs, three offices, a data centre and remote staff, all joined by a tangle of peering connections and VPNs nobody can draw from memory. AWS Transit Gateway replaces the tangle with a hub, and three services connect the outside world to it: AWS Site-to-Site VPN, AWS Client VPN and AWS Direct Connect.

## AWS Transit Gateway

**AWS Transit Gateway** is a regional router that VPCs and on-premises networks attach to. Each VPC connects once, to the hub, instead of peering with every other VPC.

- **Attachments**: VPCs, Site-to-Site VPN connections, Direct Connect gateways, and peering attachments to transit gateways in other Regions (or accounts).
- **Transit gateway route tables** decide where traffic goes inside the hub.
  - **Association**: each attachment is associated with one route table, which is used to look up where its traffic goes.
  - **Propagation**: an attachment can propagate its routes (a VPC's CIDR, or routes learned over BGP from a VPN) into one or more route tables.
  - **Static routes** and **blackhole** routes can be added by hand.
- Separate route tables let you isolate environments: production VPCs and development VPCs can each reach shared services but not each other.
- The **VPC's own route tables** still need routes that send traffic for other networks to the transit gateway.
- Share a transit gateway with other accounts through **AWS Resource Access Manager (AWS RAM)**.
- **Appliance mode** on a VPC attachment keeps both directions of a flow in the same Availability Zone, which stateful firewalls in an inspection VPC need.

Transit Gateway is charged per attachment per hour and per gigabyte processed; check the current pricing page.

## AWS Site-to-Site VPN

**Site-to-Site VPN** connects an on-premises network to AWS over encrypted IPsec tunnels across the internet.

- **AWS side**: a **virtual private gateway** attached to one VPC, or a **transit gateway** for many VPCs.
- **Customer side**: a **customer gateway** resource that describes your device, its public IP address and, for dynamic routing, its BGP autonomous system number (ASN).
- Every connection has **two tunnels** to two different AWS endpoints. Configure both on your device: AWS maintenance can take one tunnel down, and with only one configured you lose the connection.
- **Static routing** lists your on-premises prefixes by hand. **Dynamic routing with BGP** exchanges routes automatically and fails over between tunnels; prefer it when your device supports it.
- With a virtual private gateway, turn on **route propagation** in the VPC route tables so learned routes appear there.
- **Accelerated Site-to-Site VPN** (transit gateway only) sends traffic into the AWS network at the nearest edge location, through AWS Global Accelerator, for more consistent performance.

## AWS Client VPN

**AWS Client VPN** is a managed VPN for individual users on laptops.

- A **Client VPN endpoint** with a client CIDR range that must not overlap the VPC.
- **Target network associations** place the endpoint in subnets.
- **Authorization rules** say which users or groups may reach which networks, and the endpoint's **route table** says where traffic goes.
- Authentication with mutual certificates, Active Directory or a SAML identity provider.
- **Split tunnel** sends only AWS-bound traffic through the VPN.

## AWS Direct Connect at a glance

**AWS Direct Connect** is a private, dedicated network connection from your premises or colocation site to AWS, for consistent bandwidth and latency.

- **Dedicated connections** come straight from AWS; **hosted connections** come through a Direct Connect partner.
- **Virtual interfaces (VIFs)**: a **private VIF** reaches VPCs, a **transit VIF** reaches transit gateways through a **Direct Connect gateway**, and a **public VIF** reaches public AWS service endpoints.
- A **Direct Connect gateway** is a global object that links connections to virtual private gateways or transit gateways in any Region.
- Direct Connect traffic is **not encrypted** by default. Run a Site-to-Site VPN over it, or use MACsec where supported, when encryption is required.
- For resilience, use two connections at two locations, or a Site-to-Site VPN as backup.

## Monitoring

| What | Where |
|---|---|
| VPN tunnel up or down | CloudWatch metric `TunnelState` (1 up, 0 down) per tunnel; alarm on it |
| VPN traffic | `TunnelDataIn` and `TunnelDataOut` |
| VPN negotiation details | Site-to-Site VPN logs in CloudWatch Logs |
| Flows through the hub | Transit Gateway flow logs |
| Direct Connect link | `ConnectionState` metric |

## Common problems

- **One tunnel down**: often only one tunnel is configured on-premises. Traffic still flows, but you have no redundancy.
- **Routes not propagated**: route propagation is off in the VPC route table, the attachment does not propagate into the right transit gateway route table, or BGP is not advertising the prefix.
- **Missing return route**: traffic reaches the far side, but the far side has no route back.
- **Overlapping CIDRs**: two networks use the same range and cannot be routed to each other.

## Worked example

Four VPCs and a data centre attach to one transit gateway. VPC attachments propagate their CIDRs into a shared route table; the VPN attachment propagates on-premises prefixes learned over BGP. Each VPC route table sends `10.0.0.0/8` to the transit gateway. An alarm on `TunnelState` below 1 for either tunnel notifies the network team.

```bash
aws ec2 describe-transit-gateway-route-tables
aws ec2 search-transit-gateway-routes \
  --transit-gateway-route-table-id tgw-rtb-0abc123example \
  --filters Name=type,Values=propagated,static
aws ec2 describe-vpn-connections --query 'VpnConnections[].VgwTelemetry[].[OutsideIpAddress,Status]' --output table
```

## Try it

1. In the VPC console, open **Transit gateways** and **Site-to-Site VPN connections** to see what exists (likely nothing in a lab account).
2. In CloudWatch, open **All metrics** and look for the **VPN** namespace.
3. Nothing to clean up. Do not create a transit gateway or VPN just to look: both bill by the hour.

## Exam tips

- Transit Gateway: associations pick the route table an attachment uses; propagations add routes to tables.
- A Site-to-Site VPN always has two tunnels; configure both, and alarm on `TunnelState`.
- BGP routing gives automatic failover; static routing does not learn routes.
- Direct Connect is private but not encrypted; add a VPN over it for encryption.
- Client VPN is for individual users; Site-to-Site VPN is for networks.

## Key terms

- **Attachment**: a connection from a VPC, VPN or gateway to a transit gateway.
- **Propagation**: automatically adding an attachment's routes to a route table.
- **Customer gateway**: the AWS record of your on-premises VPN device.
- **BGP**: the routing protocol that exchanges routes between networks.
- **Virtual interface**: a logical connection over Direct Connect to VPCs or public services.
