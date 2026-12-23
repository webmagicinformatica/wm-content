# Connecting VPCs: VPC peering and AWS Transit Gateway

A company starts with two VPCs and one peering connection. A year later there are six VPCs, fifteen peering connections, and nobody is sure which route goes where. Connecting many networks needs a plan. AWS offers two main ways to connect VPCs to each other: **VPC peering** for one-to-one links and **AWS Transit Gateway** for a central hub.

## VPC peering

A VPC peering connection links **two VPCs** so their resources communicate using private IP addresses.

- Works within an account, **across accounts** and **across Regions** (inter-Region traffic is encrypted).
- The two VPCs must **not have overlapping CIDR ranges**.
- One side requests, the other accepts. Then you add **routes on both sides** (destination: the other VPC's CIDR, target: `pcx-...`) and security group rules for the traffic you want.
- No gateway to run, no bandwidth bottleneck, and **no hourly charge**. You pay normal data transfer rates; check the current pricing page.

### Peering is not transitive

If VPC A is peered with B, and B with C, **A cannot reach C through B**. Traffic crosses only one peering connection. Peering also does not allow **edge-to-edge routing**: A cannot use B's internet gateway, NAT gateway, VPN connection or Direct Connect connection.

### Why a full mesh breaks down

If every VPC must reach every other VPC, each pair needs its own connection: `n × (n − 1) / 2` connections.

| VPCs | Peering connections |
|---|---|
| 3 | 3 |
| 6 | 15 |
| 20 | 190 |

Each connection also needs route table entries on both sides. Beyond a handful of VPCs this becomes hard to manage and to audit, and route tables have quotas on the number of entries.

## AWS Transit Gateway

A Transit Gateway is a **regional network hub**. Each network connects to it once, as an **attachment**:

- **VPC attachments** (one attachment subnet per AZ).
- **Site-to-Site VPN** attachments.
- **Direct Connect gateway** attachments.
- **Transit Gateway peering** attachments to Transit Gateways in other Regions.

Routing through the hub is **transitive**: an on-premises network on a VPN can reach every attached VPC through one connection.

### Route tables and segmentation

A Transit Gateway has its own **route tables**. Each attachment is **associated** with one route table, and can **propagate** its routes into one or more. This lets you segment traffic:

| Route table | Associated attachments | Can reach |
|---|---|---|
| Prod | Production VPCs | Shared services, on premises |
| Dev | Development VPCs | Shared services |
| Shared | Shared services VPC, VPN | Prod and Dev |

Production and development both reach shared services, but not each other.

### Sharing across accounts

A central network account owns the Transit Gateway and shares it through **AWS Resource Access Manager (RAM)**. Other accounts then attach their own VPCs, while the network team controls the route tables.

## Cost and choice

| | VPC peering | AWS Transit Gateway |
|---|---|---|
| Topology | One-to-one, not transitive | Hub and spoke, transitive |
| Scale | A few VPCs | Many VPCs, plus VPN and Direct Connect |
| Charges | No hourly charge; data transfer only | Per attachment per hour, plus per GB processed |
| Segmentation | Per connection | Route tables in the hub |

A few VPCs with heavy traffic between them often suit peering, because there is no processing charge. Many VPCs, or a mix of VPCs, VPNs and Direct Connect, suit Transit Gateway.

## Worked example

An organization has 40 VPCs in `us-east-1` across many accounts and an office connected by Site-to-Site VPN. The network account creates a Transit Gateway, shares it with the organization through AWS RAM, and creates Prod, Dev and Shared route tables. Application teams attach their VPCs; the VPN attaches once. Two analytics VPCs that exchange large data sets every night also get a direct peering connection to avoid the per-GB processing charge on that traffic.

## Try it

Peering costs nothing per hour, so you can try it in `us-east-1`:

1. Create two VPCs with CIDRs `10.30.0.0/16` and `10.31.0.0/16`.
2. In the VPC console, choose **Peering connections > Create peering connection**, choose the first as requester and the second as accepter, and create it.
3. Select it and choose **Actions > Accept request**.
4. In each VPC's main route table, add a route to the other VPC's CIDR with the peering connection as target.
5. Clean up: delete the peering connection, then both VPCs.

## Exam tips

- "Transitive routing", "hundreds of VPCs" or "hub and spoke" point to Transit Gateway.
- Peering requires non-overlapping CIDRs and is never transitive, not even through a hub VPC.
- A few VPCs at the lowest cost point to peering, which has no hourly charge.
- To share one Transit Gateway across accounts, use AWS RAM.

## Key terms

- **VPC peering connection**: a private, one-to-one link between two VPCs.
- **Transitive routing**: traffic passing through one network to reach another.
- **Transit Gateway**: a regional hub that routes between attachments.
- **Attachment**: a VPC, VPN, Direct Connect gateway or peering connection to a Transit Gateway.
- **Full mesh**: a design where every network connects directly to every other.
