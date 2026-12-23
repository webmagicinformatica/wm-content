# Amazon VPC basics: CIDR blocks, subnets, route tables and internet gateways

Two servers sit in the same network. One can be reached from the internet and the other cannot, and neither has a firewall rule that explains it. The difference is one route. Understanding how a VPC, its subnets, route tables and an internet gateway fit together lets you design networks that are public only where you mean them to be.

## A VPC: your network in one Region

**Amazon VPC** (Virtual Private Cloud) gives you a logically isolated network inside one AWS Region.

- **IPv4 CIDR block.** You give the VPC a private address range in CIDR notation, for example `10.0.0.0/16`. The `/16` means the first 16 bits are fixed, leaving 65,536 addresses. A VPC's primary block can be between `/16` and `/28`, and you can add secondary blocks later.
- **IPv6 (optional).** You can add an IPv6 block, assigned by AWS from its ranges, or bring your own.
- A VPC spans all the Availability Zones in its Region, but nothing gets in or out until you add gateways and routes.

## Subnets

A subnet is a slice of the VPC's range in **one Availability Zone**. It cannot span zones.

A `/24` subnet such as `10.0.1.0/24` has 256 addresses, but **AWS reserves five in every subnet**, so 251 are usable:

| Address | Reserved for |
|---|---|
| `10.0.1.0` | Network address |
| `10.0.1.1` | VPC router |
| `10.0.1.2` | Amazon-provided DNS |
| `10.0.1.3` | Future use |
| `10.0.1.255` | Last address (broadcast is not supported, but it is reserved) |

For resilience, repeat each kind of subnet (for example public and private) in at least two AZs.

## Route tables and the internet gateway

Every subnet is associated with exactly one **route table** (the VPC's main route table, unless you associate another). A route table lists destinations and targets.

- **Local route.** Every route table has a route for the VPC's own CIDR with target `local`. All subnets in the VPC can reach each other through it. You cannot delete it.
- **Internet gateway.** A horizontally scaled, redundant gateway managed by AWS. You create it and attach it to the VPC; one VPC has at most one.
- **Public subnet.** A subnet whose route table sends `0.0.0.0/0` (every other IPv4 address) to the internet gateway.
- **Private subnet.** A subnet with no route to an internet gateway.

| Destination | Target | Meaning |
|---|---|---|
| `10.0.0.0/16` | local | Traffic inside the VPC |
| `0.0.0.0/0` | `igw-...` | Everything else goes to the internet (public subnets only) |

## Public addresses

A route is necessary but not sufficient. An instance in a public subnet also needs a **public IPv4 address**.

- **Auto-assigned public IPv4**: a subnet setting gives instances a public address at launch. It is released when the instance stops and a new one is given when it starts.
- **Elastic IP address**: a static public IPv4 address that stays in your account until you release it. You can move it between instances.
- **Cost.** Since February 2024, AWS charges per hour for every public IPv4 address, whether it is an Elastic IP or auto-assigned, in use or idle. Release addresses you do not need; check the current Amazon VPC pricing page for the rate.

## Planning address ranges

Plan ranges before you build. VPC peering, Transit Gateway and VPN connections all require **non-overlapping** ranges.

- Give each VPC its own block, for example `10.0.0.0/16` for production and `10.1.0.0/16` for development.
- Keep VPC ranges clear of on-premises ranges (for example `192.168.0.0/16`).
- Leave room for more subnets and more VPCs than you need today.

## The default VPC

Each Region in an account has a **default VPC** (`172.31.0.0/16`) with a public subnet in each AZ, an internet gateway and auto-assigned public IPs. It is convenient for quick tests, but every subnet is public and the same range is used in every account and Region, which overlaps as soon as you connect them. Production workloads use their own VPC with public and private tiers and a planned address range.

## Worked example

A VPC `10.0.0.0/16` in two AZs:

| Subnet | AZ | Route table |
|---|---|---|
| `10.0.1.0/24` public-a | AZ a | local + `0.0.0.0/0` to `igw` |
| `10.0.2.0/24` public-b | AZ b | local + `0.0.0.0/0` to `igw` |
| `10.0.11.0/24` private-a | AZ a | local only |
| `10.0.12.0/24` private-b | AZ b | local only |

Load balancers go in the public subnets; application servers and databases in the private ones.

## Try it

In CloudShell in `us-east-1` (VPCs, subnets and route tables cost nothing):

1. `aws ec2 create-vpc --cidr-block 10.0.0.0/16` and note the `VpcId`.
2. `aws ec2 create-subnet --vpc-id <vpc-id> --cidr-block 10.0.1.0/24` and look at `AvailableIpAddressCount`: 251.
3. `aws ec2 describe-route-tables --filters Name=vpc-id,Values=<vpc-id>` and find the local route.
4. Clean up: `aws ec2 delete-subnet --subnet-id <subnet-id>`, then `aws ec2 delete-vpc --vpc-id <vpc-id>`.

## Exam tips

- A subnet is public only if its route table sends `0.0.0.0/0` to an internet gateway.
- Five addresses are reserved in every subnet: a `/24` gives 251 usable, a `/28` gives 11.
- A subnet lives in one AZ, so high availability needs subnets in several AZs.
- Plan non-overlapping CIDRs; overlapping ranges cannot be peered or routed together.

## Key terms

- **CIDR block**: an IP address range written as an address and a prefix length.
- **Subnet**: a range of the VPC's addresses in one Availability Zone.
- **Route table**: rules that decide where traffic from a subnet goes.
- **Internet gateway**: the VPC component that connects public subnets to the internet.
- **Elastic IP address**: a static public IPv4 address you own until you release it.
