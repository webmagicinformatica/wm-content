# Lab: A dual-stack VPC with an egress-only internet gateway

## Goal

Build a VPC with IPv4 and IPv6, give the private subnet outbound-only IPv6 internet access, and use VPC Reachability Analyzer to explain a path.

## Where and cost

- Your own AWS account: the AWS console and AWS CloudShell in us-east-1.
- About 30 minutes.
- Cost: each Reachability Analyzer analysis costs US$0.10; a t3.micro running for a few minutes costs cents (and may be in the Free Tier). Gateways and subnets are free.

## Before you start

Sign in as your admin identity in **us-east-1**.

## Step 1: Create the VPC

1. Open **VPC > Your VPCs > Create VPC** and choose **VPC only**.
2. Name tag: `sap-dual`. IPv4 CIDR: `10.20.0.0/16`.
3. IPv6 CIDR block: **Amazon-provided IPv6 CIDR block**. Choose **Create VPC**.
4. Note the IPv6 CIDR: a `/56`.

## Step 2: Create two subnets

1. **Subnets > Create subnet**, VPC `sap-dual`.
2. Subnet 1: name `sap-public`, Availability Zone `us-east-1a`, IPv4 `10.20.1.0/24`, IPv6 block: choose the first `/64` (for example ending `00::/64`).
3. **Add new subnet**. Subnet 2: name `sap-private`, `us-east-1b`, IPv4 `10.20.2.0/24`, IPv6 the next `/64` (`01::/64`).
4. Choose **Create subnet**.

## Step 3: Gateways and routes

1. **Internet gateways > Create internet gateway**, name `sap-igw`, then **Actions > Attach to VPC** `sap-dual`.
2. **Egress-only internet gateways > Create egress only internet gateway**, name `sap-eigw`, VPC `sap-dual`.
3. **Route tables > Create route table**: `sap-public-rt` in `sap-dual`. **Edit routes**: add `0.0.0.0/0` to `sap-igw` and `::/0` to `sap-igw`. **Subnet associations**: `sap-public`.
4. Create `sap-private-rt`. **Edit routes**: add `::/0` to the egress-only internet gateway `sap-eigw`. Associate `sap-private`.

The private subnet has no IPv4 internet route (a NAT gateway would provide one, at an hourly cost).

## Step 4: Analyze a path

1. Launch a test instance in the private subnet: **EC2 > Launch instance**, name `sap-test`, Amazon Linux, `t3.micro`, no key pair, network `sap-dual`, subnet `sap-private`, **Auto-assign IPv6 IP: Enable**. Launch it.
2. Open **VPC > Reachability Analyzer > Create and analyze path**.
3. Source type **Instances**, source `sap-test`. Destination type **Internet Gateways**, destination `sap-igw`. Protocol **TCP**.
4. Choose **Create and analyze path** and wait for the result.

The result is **Not reachable**. The explanation shows that the private route table has no route to the internet gateway: its only internet route sends IPv6 to the egress-only gateway.

## Step 5: Compare the route tables

| Route table | IPv4 internet | IPv6 internet |
|---|---|---|
| `sap-public-rt` | In and out through `sap-igw` | In and out through `sap-igw` |
| `sap-private-rt` | None | Out only, through `sap-eigw` |

Only the public subnet can receive connections started from the internet. The private subnet can start IPv6 connections out, and replies come back, but the egress-only gateway drops new inbound connections.

## Check your work

- `sap-dual` has an IPv6 `/56`, and both subnets have a `/64`.
- `sap-private-rt` sends `::/0` to the egress-only internet gateway.
- The analysis explains why the path is not reachable.

## Clean up

1. **EC2 > Instances**: terminate `sap-test` and wait until it shows **Terminated**.
2. **Reachability Analyzer**: delete the analysis and the path.
3. Detach and delete `sap-igw`; delete `sap-eigw`.
4. Delete both subnets, the two route tables, then the VPC `sap-dual` (deleting the VPC removes any leftovers it owns).
