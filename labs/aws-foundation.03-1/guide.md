# Lab: Build a VPC with public and private subnets in two Availability Zones

## Goal

You plan and build a small network the way most real workloads start: one VPC, a public and a private subnet in each of two Availability Zones, an internet gateway for the public side, and an S3 gateway endpoint so private subnets can reach Amazon S3 without the internet. Then you read the route tables to see how each subnet's traffic leaves.

## Where and cost

- **Where:** your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell in your browser.
- **Time:** about 30 minutes.
- **Cost:** nothing. A VPC, subnets, route tables, an internet gateway and an S3 gateway endpoint have no charge. A NAT gateway is charged by the hour and for data, which is why this lab sets NAT gateways to **None**. Do not change that setting.

## Before you start

Sign in through your IAM Identity Center access portal as your admin user and choose your home Region. The examples use `ap-south-1` (Mumbai), so Availability Zones appear as `ap-south-1a` and `ap-south-1b`; yours may differ.

## Step 1: Write down the plan

The VPC gets `10.20.0.0/16` (65,536 addresses). Each subnet is a `/24` (256 addresses, of which AWS reserves 5).

| Subnet | Availability Zone | CIDR |
|---|---|---|
| Public 1 | first AZ (`ap-south-1a`) | `10.20.1.0/24` |
| Public 2 | second AZ (`ap-south-1b`) | `10.20.2.0/24` |
| Private 1 | first AZ | `10.20.11.0/24` |
| Private 2 | second AZ | `10.20.12.0/24` |

The ranges do not overlap, and leaving gaps (3 to 10) gives room for more subnets later.

## Step 2: Create the VPC with "VPC and more"

1. Open **VPC** (search for `VPC`), then **Your VPCs > Create VPC**.
2. **Resources to create:** VPC and more.
3. **Name tag auto-generation:** keep **Auto-generate** ticked and type `lab`. Every resource gets a name starting with `lab-`.
4. **IPv4 CIDR block:** `10.20.0.0/16`. **IPv6 CIDR block:** No IPv6 CIDR block. **Tenancy:** Default.
5. **Number of Availability Zones (AZs):** 2.
6. **Number of public subnets:** 2. **Number of private subnets:** 2.
7. Expand **Customize subnets CIDR blocks** and type the four CIDRs from your plan: public subnets `10.20.1.0/24` and `10.20.2.0/24`, private subnets `10.20.11.0/24` and `10.20.12.0/24`. (The wizard suggests larger `/20` ranges by default.)
8. **NAT gateways ($):** None.
9. **VPC endpoints:** S3 Gateway.
10. **DNS options:** keep **Enable DNS hostnames** and **Enable DNS resolution** ticked.
11. The **Preview** panel on the right draws what will be created. Check it shows 4 subnets, 3 route tables and 2 network connections (the internet gateway and the S3 endpoint). Choose **Create VPC**.
12. When every line shows a green tick, choose **View VPC**.

## Step 3: Follow the resource map

1. On the `lab-vpc` page, open the **Resource map** tab. It shows four columns: **VPC**, **Subnets (4)**, **Route tables**, **Network connections**.
2. Hover over `lab-subnet-public1-ap-south-1a`. Lines highlight its route table, `lab-rtb-public`, and from there `lab-igw`. Both public subnets share this one route table.
3. Hover over `lab-subnet-private1-ap-south-1a`. It uses its own table, `lab-rtb-private1-ap-south-1a`, which links to `lab-vpce-s3` and not to the internet gateway. The second private subnet has its own private table too.
4. You will also see a fourth route table with no name. That is the VPC's **main** route table. No subnet is explicitly associated with it here.

## Step 4: Read the routes

1. Go to **Route tables**, select `lab-rtb-public` and open the **Routes** tab:
   - `10.20.0.0/16` to `local`: traffic inside the VPC stays inside.
   - `0.0.0.0/0` to `igw-...`: everything else goes to the internet gateway. This route is what makes a subnet public.
2. Select `lab-rtb-private1-ap-south-1a` and open **Routes**:
   - `10.20.0.0/16` to `local`.
   - `pl-...` (the prefix list `com.amazonaws.ap-south-1.s3`) to `vpce-...`: traffic to S3 addresses goes to the gateway endpoint.
   - No `0.0.0.0/0` route. Instances here cannot reach the internet, but they can reach S3.
3. Open **Subnets**, select a private subnet and check the **Route table** tab matches what you just read.

CLI check in CloudShell:

```bash
VPC_ID=$(aws ec2 describe-vpcs --filters Name=tag:Name,Values=lab-vpc --query 'Vpcs[0].VpcId' --output text)
aws ec2 describe-subnets --filters Name=vpc-id,Values=$VPC_ID \
  --query 'Subnets[].[Tags[?Key==`Name`]|[0].Value,AvailabilityZone,CidrBlock]' --output table
aws ec2 describe-route-tables --filters Name=vpc-id,Values=$VPC_ID \
  --query 'RouteTables[].[Tags[?Key==`Name`]|[0].Value,Routes[].[DestinationCidrBlock||DestinationPrefixListId,GatewayId]]' --output json
```

The first table lists four subnets, two per AZ, with your CIDRs. The JSON shows the public table with `0.0.0.0/0` to an `igw-` ID and each private table with a `pl-` destination to a `vpce-` ID.

## Step 5: Note what a NAT gateway would change

Write two or three sentences in your own notes. For example:

> A NAT gateway would sit in a public subnet. Each private route table would get `0.0.0.0/0` pointing to it, so private instances could start connections to the internet (for updates) while nothing on the internet could connect in. I left it out because a NAT gateway is charged for every hour it exists plus each GB it processes, even when idle, and the S3 gateway endpoint already gives private subnets free access to S3.

## Check your work

- `lab-vpc` has four subnets in two Availability Zones: `10.20.1.0/24` and `10.20.11.0/24` in one, `10.20.2.0/24` and `10.20.12.0/24` in the other.
- `lab-rtb-public` has `0.0.0.0/0` to the internet gateway and is used by both public subnets.
- The private route tables have no `0.0.0.0/0` route, only `local` and the S3 prefix list to the gateway endpoint.

## Clean up

If you are doing the security group and network ACL lab next, keep `lab-vpc`: it builds on this VPC. It costs nothing while it has no NAT gateway.

If you are stopping here, open **Your VPCs**, select `lab-vpc`, choose **Actions > Delete VPC**, type `delete` and confirm. This also deletes its subnets, route tables, internet gateway and S3 endpoint.
