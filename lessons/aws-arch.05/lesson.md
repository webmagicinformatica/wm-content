# IP planning at scale: Amazon VPC IPAM, subnet strategy and IPv6 dual stack

Two teams each created a VPC with the range `10.0.0.0/16`. Years later the company wants to connect them through a transit gateway, and to the data centre, which also uses `10.0.0.0/16`. Overlapping ranges can't be routed to each other, so one of the networks has to be rebuilt. IP address planning sounds dull until it blocks a migration. At scale it needs a system, not a spreadsheet.

## Why overlaps hurt

VPC peering, AWS Transit Gateway, AWS Cloud WAN and hybrid routing all route by destination address. If two networks use the same range, a router can't tell them apart. NAT and AWS PrivateLink can work around some overlaps, but they add cost and complexity. The cheapest fix is never to overlap.

## Amazon VPC IP Address Manager (IPAM)

**IPAM** plans, allocates and monitors IP addresses across accounts and Regions in an AWS Organization.

- **Pools** form a hierarchy: a top-level pool (for example `10.0.0.0/8`), regional pools beneath it, and pools per environment or business unit beneath those.
- **Allocation rules** on a pool set the allowed netmask lengths and required tags, so a team can only take a correctly sized range for the right environment.
- **Sharing:** pools are shared with accounts or OUs through **AWS RAM**. Teams then create VPCs by asking IPAM for a CIDR instead of typing one.
- **Monitoring:** IPAM tracks usage, finds overlapping and non-compliant CIDRs, and keeps a history of which address belonged to which resource.

IPAM has a free tier and an advanced tier with more features; check the current pricing page.

## A subnet strategy

Inside each VPC, use the same tiers in every Availability Zone:

| Tier | Route to the internet | Typical use |
|---|---|---|
| Public | Internet gateway | Load balancers, NAT gateways |
| Private | NAT gateway or none | Application servers, containers |
| Isolated | None | Databases, sensitive data |

Size subnets for growth. Some services use many addresses: **Amazon EKS** gives each pod a VPC IP address by default, and Lambda functions in a VPC and interface endpoints use network interfaces too. Leave unused space in each VPC so you can add subnets later.

## IPv6 on AWS

IPv6 removes address scarcity. When you add an **Amazon-provided** IPv6 block, a VPC gets a **/56**, and each subnet gets a **/64**. You can also bring your own IPv6 addresses or allocate from an IPAM pool.

- IPv6 addresses are **globally unique and public**; there is no NAT. A resource with an IPv6 address and a route to an internet gateway is reachable unless security groups and network ACLs block it.
- For outbound-only access from private subnets, use an **egress-only internet gateway**: it allows connections that start inside the VPC and blocks connections that start outside.
- Public IPv4 addresses are charged per hour; IPv6 addresses are not, which makes IPv6 a cost lever too.

## Moving to dual stack and IPv6-only

1. Add an IPv6 CIDR block to the VPC and a /64 to each subnet.
2. Add `::/0` routes: to the internet gateway for public subnets, to the egress-only internet gateway for private ones.
3. Update security groups and network ACLs: IPv4 rules don't cover IPv6 traffic.
4. Turn on dual stack for load balancers, endpoints and DNS records (AAAA records).
5. Where everything supports it, create **IPv6-only subnets**. To reach IPv4-only destinations from them, turn on **DNS64** on the subnet and use **NAT64** on a NAT gateway.

## A worked example

A company with 300 accounts creates an IPAM with a top-level pool `10.0.0.0/8`, a /12 per Region, and production and development pools beneath each, shared with the matching OUs through AWS RAM. The allocation rule on the production pool allows only /20 VPCs tagged `env=prod`. A new EKS cluster gets a dual-stack VPC; its pods use IPv6, which removes the pressure on the private IPv4 range.

## Try it

1. In the VPC console, choose **Create VPC**, **VPC only**, with IPv4 CIDR `10.30.0.0/16` and **Amazon-provided IPv6 CIDR block**.
2. Note the /56 you received, then create a subnet and give it a /64 from that block.
3. Create an egress-only internet gateway and look at the route you would add.
4. Clean up: delete the egress-only gateway, the subnet and the VPC (none of these are charged).

## Exam tips

- Avoid overlapping CIDRs across hundreds of accounts: **VPC IPAM** pools shared with AWS RAM, with allocation rules.
- Outbound-only IPv6: **egress-only internet gateway** (NAT gateways are for IPv4, plus NAT64).
- IPv6-only workloads that call IPv4 services: **DNS64 + NAT64**.
- Security groups and NACLs need **separate IPv6 rules**.
- EKS exhausting IPv4 addresses: larger subnets, prefix delegation, or **IPv6 clusters**.

## Key terms

- **IPAM pool:** a range of addresses that IPAM allocates from, with rules.
- **Dual stack:** a resource with both IPv4 and IPv6 addresses.
- **Egress-only internet gateway:** outbound-only IPv6 internet access.
- **NAT64 / DNS64:** let IPv6-only clients reach IPv4-only services.
