# NAT gateways: outbound internet access for private subnets

Your application servers sit in a private subnet, out of reach of the internet. Then they need to download a security patch or call a payment API, and the request goes nowhere, because a private subnet has no route out. A **NAT gateway** gives private instances outbound-only internet access: they can start connections out, and nothing on the internet can start a connection in.

## What a NAT gateway does

NAT stands for network address translation. A (public) NAT gateway:

- Receives outbound traffic from instances in private subnets.
- Replaces the private source address with its own public address and sends the traffic on.
- Passes replies back to the instance that started the connection.
- Drops any connection that starts from the internet.

It is managed by AWS: no patching, no instance size to choose, and bandwidth scales automatically with traffic.

## How it is wired

1. Create the NAT gateway in a **public subnet** (one whose route table sends `0.0.0.0/0` to the internet gateway).
2. Give it an **Elastic IP address**. This is the source address the outside world sees for every instance behind it, which is useful when a partner allows your traffic by IP.
3. In each **private subnet's route table**, add `0.0.0.0/0` with the NAT gateway as the target.

| Route table | Destination | Target |
|---|---|---|
| Public subnet | `0.0.0.0/0` | Internet gateway `igw-...` |
| Private subnet | `0.0.0.0/0` | NAT gateway `nat-...` |

## Availability: one per AZ or one shared

A zonal NAT gateway is created in **one Availability Zone** and is redundant within that zone only. Since November 2025 you can also create a NAT gateway in **regional** availability mode, which spreads across the AZs where your workloads run with no per-AZ gateways or public subnet to manage (it does not support private NAT). Exam scenarios usually describe zonal NAT gateways.

| | One NAT gateway per AZ | One shared NAT gateway |
|---|---|---|
| AZ failure | Other AZs keep internet access | All private subnets lose internet access |
| Hourly charges | One per AZ | One |
| Data between AZs | Stays in each AZ | Cross-AZ data transfer charges |
| Good for | Production | Development and test |

For production, create one NAT gateway in each AZ's public subnet and point each private route table to the NAT gateway **in its own AZ**.

## What it costs

A NAT gateway has two charges (check the current Amazon VPC pricing page for the rates):

- An **hourly charge** for each NAT gateway, whether or not traffic flows.
- A **per-GB data processing charge** for all traffic through it, on top of normal data transfer charges.

The per-GB charge is the one that surprises teams. Instances that read large amounts from Amazon S3 or DynamoDB through a NAT gateway pay for every gigabyte. **VPC gateway endpoints** for S3 and DynamoDB add a route straight to the service with no hourly or processing charge, so that traffic bypasses the NAT gateway entirely.

## Alternatives and related gateways

| Option | When it fits |
|---|---|
| **NAT instance** | A self-managed EC2 instance doing NAT (source/destination check disabled). Can be cheaper for very small loads, but you patch it, size it and build failover yourself; otherwise it is a single point of failure. |
| **Egress-only internet gateway** | IPv6 addresses are globally unique, so IPv6 does not use NAT. This gateway allows outbound-only IPv6 traffic. |
| **Private NAT gateway** | No Elastic IP and no internet access. It translates addresses for traffic to other VPCs or on-premises networks (through a Transit Gateway or virtual private gateway), which helps connect networks with overlapping CIDR ranges. |

## Worked example

A production VPC has private application subnets in three AZs. The team creates three NAT gateways, one in each public subnet, each with an Elastic IP, and three private route tables, each sending `0.0.0.0/0` to its local NAT gateway. The servers download about 2 TB a month of data from S3 for processing. Adding an S3 gateway endpoint to the three private route tables moves that traffic off the NAT gateways and removes its processing charge, while patches and third-party API calls still go through NAT.

## Try it

A NAT gateway is charged by the hour, so this exercise only reads configuration:

1. In the VPC console, open **NAT gateways** and check whether any exist in `us-east-1`. Note each one's subnet and Elastic IP.
2. Open **Route tables**, select a private route table and check where `0.0.0.0/0` points.
3. Open **Endpoints** and see whether an S3 gateway endpoint exists for the same VPC.
4. If you find a NAT gateway you no longer need, delete it and then release its Elastic IP so you are not charged for either.

## Exam tips

- Outbound-only internet access for private IPv4 instances points to a NAT gateway; for IPv6, an egress-only internet gateway.
- Highly available NAT means one NAT gateway per AZ, each in a public subnet, with per-AZ route tables.
- To cut NAT gateway charges for S3 or DynamoDB traffic, add gateway endpoints.
- A NAT instance is the self-managed answer; a NAT gateway is the "least operational overhead" answer.

## Key terms

- **NAT gateway**: a managed service that lets private instances make outbound connections.
- **Elastic IP address**: the static public address a public NAT gateway uses.
- **Egress-only internet gateway**: outbound-only access for IPv6 traffic.
- **NAT instance**: an EC2 instance configured to perform NAT.
- **Private NAT gateway**: a NAT gateway for traffic between private networks.
