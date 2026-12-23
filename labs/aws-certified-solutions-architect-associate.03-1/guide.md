# Lab: Build a two-tier VPC with public and private subnets and an S3 gateway endpoint

**Goal:** build a small VPC by hand: a public subnet that routes to an internet gateway, a private subnet with only local routes plus a private path to Amazon S3 through a gateway endpoint, and two chained security groups.

**Where and cost:** your own AWS account, in the VPC console (CloudShell for the optional CLI checks), Region us-east-1. About 25 minutes. Nothing in this lab is charged: VPCs, subnets, route tables, internet gateways, security groups and S3 gateway endpoints are free. Do not create a NAT gateway or instances here.

**Before you start:** sign in as your admin identity, switch the console to **US East (N. Virginia) us-east-1**, and open the **VPC** console.

## Part 1: Create the VPC

1. Choose **Your VPCs > Create VPC**.
2. **Resources to create:** **VPC only** (not **VPC and more**).
3. **Name tag:** `saa-lab-vpc`. **IPv4 CIDR block:** **IPv4 CIDR manual input**, `10.20.0.0/16`. **IPv6 CIDR block:** **No IPv6 CIDR block**. **Tenancy:** **Default**.
4. Choose **Create VPC**. The new VPC's **Resource map** shows one main route table and no subnets yet.

## Part 2: Create two subnets in different Availability Zones

5. Choose **Subnets > Create subnet**. **VPC ID:** `saa-lab-vpc`.
6. First subnet: **Subnet name:** `saa-lab-public-a`, **Availability Zone:** `us-east-1a`, **IPv4 subnet CIDR block:** `10.20.1.0/24`.
7. Choose **Add new subnet**. Second subnet: **Subnet name:** `saa-lab-private-b`, **Availability Zone:** `us-east-1b`, **IPv4 subnet CIDR block:** `10.20.11.0/24`.
8. Choose **Create subnet**. In the subnet list, **Available IPv4 addresses** shows `251` for each: AWS reserves five addresses in every subnet.

## Part 3: Internet gateway and public route table

9. Choose **Internet gateways > Create internet gateway**. **Name tag:** `saa-lab-igw`. Choose **Create internet gateway**.
10. On the green banner choose **Attach to a VPC** (or **Actions > Attach to VPC**), pick `saa-lab-vpc`, and choose **Attach internet gateway**. The **State** becomes **Attached**.
11. Choose **Route tables > Create route table**. **Name:** `saa-lab-public-rt`, **VPC:** `saa-lab-vpc`. Choose **Create route table**.
12. On the **Routes** tab choose **Edit routes > Add route**. **Destination:** `0.0.0.0/0`. **Target:** **Internet Gateway**, then `saa-lab-igw`. Choose **Save changes**.
13. On the **Subnet associations** tab choose **Edit subnet associations**, tick `saa-lab-public-a`, and choose **Save associations**.

## Part 4: Private route table

14. Choose **Route tables > Create route table**. **Name:** `saa-lab-private-rt`, **VPC:** `saa-lab-vpc`. Choose **Create route table**.
15. On **Subnet associations**, choose **Edit subnet associations**, tick `saa-lab-private-b`, and save.
16. Open the **Routes** tab. There is one route only: `10.20.0.0/16` with target `local`. With no route to the internet gateway, this subnet is private.

## Part 5: S3 gateway endpoint

17. Choose **Endpoints > Create endpoint**. **Name tag:** `saa-lab-s3-gw`. **Type:** **AWS services**.
18. Under **Services**, filter for `s3` and select `com.amazonaws.us-east-1.s3` with **Type** **Gateway**.
19. **VPC:** `saa-lab-vpc`. **Route tables:** tick `saa-lab-private-rt` only. **Policy:** **Full access**. Choose **Create endpoint**.
20. Open `saa-lab-private-rt` again and look at **Routes**. A new route has appeared: destination `pl-...` (the prefix list for S3, named `com.amazonaws.us-east-1.s3`) with target `vpce-...`. Private instances in this subnet would now reach S3 without any internet path.

## Part 6: Two chained security groups

21. Choose **Security groups > Create security group**. **Security group name:** `saa-lab-web-sg`. **Description:** `Web tier: HTTPS from anywhere`. **VPC:** `saa-lab-vpc`.
22. Under **Inbound rules** choose **Add rule**: **Type** **HTTPS**, **Source** **Anywhere-IPv4** (`0.0.0.0/0`). Leave the outbound rule as it is. Choose **Create security group**.
23. Create a second group: **Security group name:** `saa-lab-app-sg`, **Description:** `App tier: 8080 from web tier only`, **VPC:** `saa-lab-vpc`.
24. **Add rule:** **Type** **Custom TCP**, **Port range** `8080`, **Source** **Custom**, then start typing `saa-lab-web-sg` and select it (its `sg-...` ID). Choose **Create security group**.

Optional CLI check in CloudShell:

```bash
VPC_ID=$(aws ec2 describe-vpcs --filters Name=tag:Name,Values=saa-lab-vpc --query 'Vpcs[0].VpcId' --output text)
aws ec2 describe-route-tables --filters Name=vpc-id,Values=$VPC_ID \
  --query 'RouteTables[].{Name: Tags[?Key==`Name`]|[0].Value, Cidrs: Routes[].DestinationCidrBlock, PrefixLists: Routes[].DestinationPrefixListId}' --output json
```

You should see `saa-lab-public-rt` with `10.20.0.0/16` and `0.0.0.0/0`, `saa-lab-private-rt` with `10.20.0.0/16` and a `pl-...` prefix list, and the unnamed main route table with only the local route.

## Check your work

- `saa-lab-public-rt` sends `0.0.0.0/0` to `saa-lab-igw` and is associated with `saa-lab-public-a`.
- `saa-lab-private-rt` has only the `local` route and the S3 prefix-list route to the gateway endpoint, and is associated with `saa-lab-private-b`.
- The inbound rule of `saa-lab-app-sg` allows TCP 8080 with the `sg-...` ID of `saa-lab-web-sg` as its source, not a CIDR.

## Clean up

Nothing here is charged, but delete it so the next labs start clean. Work in this order, because some resources depend on others:

1. **Endpoints:** select `saa-lab-s3-gw`, **Actions > Delete VPC endpoints**, type `delete`, confirm.
2. **Security groups:** delete `saa-lab-app-sg` first (it references the web group), then `saa-lab-web-sg`.
3. **Subnets:** select `saa-lab-public-a` and `saa-lab-private-b`, **Actions > Delete subnet**.
4. **Route tables:** delete `saa-lab-public-rt` and `saa-lab-private-rt` (the main route table goes with the VPC).
5. **Internet gateways:** select `saa-lab-igw`, **Actions > Detach from VPC**, then **Actions > Delete internet gateway**.
6. **Your VPCs:** select `saa-lab-vpc`, **Actions > Delete VPC**, type `delete`, confirm.

The **Your VPCs** list should now show only your default VPC.
