# Lab: Control traffic with security groups and a network ACL

## Goal

You build the two traffic filters a VPC gives you and compare them side by side. Two security groups model a web tier and an app tier, where the app tier accepts traffic only from the web tier. A custom network ACL guards one public subnet with numbered allow and deny rules.

## Where and cost

- **Where:** your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell in your browser.
- **Time:** about 25 minutes.
- **Cost:** nothing. Security groups and network ACLs have no charge, and this lab launches no instances.

## Before you start

Continue in `lab-vpc` from the previous lab, signed in as your admin user in the same Region. If you deleted it, rebuild it with **Create VPC > VPC and more** first (2 AZs, 2 public and 2 private subnets, NAT gateways None).

## Step 1: Create web-sg

1. Open **VPC > Security groups > Create security group** (the same page is under **EC2 > Security Groups**).
2. **Security group name:** `web-sg`. **Description:** `Web tier - HTTP from anywhere`. **VPC:** `lab-vpc`.
3. Under **Inbound rules** choose **Add rule**. **Type:** HTTP (port 80 fills in). **Source:** Anywhere-IPv4 (`0.0.0.0/0`). Add no SSH rule.
4. Leave **Outbound rules** as they are (All traffic to `0.0.0.0/0`). Choose **Create security group**.

## Step 2: Create app-sg that trusts web-sg

1. Choose **Create security group** again. **Name:** `app-sg`. **Description:** `App tier - 8080 from web-sg only`. **VPC:** `lab-vpc`.
2. **Add rule** under inbound. **Type:** Custom TCP. **Port range:** `8080`. **Source:** Custom, then click in the search box and choose `web-sg` (it shows as `sg-...` with the name).
3. Choose **Create security group**.

The rule now says "anything that has web-sg attached may reach port 8080". If the web servers change IP addresses or scale out, the rule still works, because it refers to the group, not to addresses.

## Step 3: Read the outbound rules

Select `web-sg`, then `app-sg`, and open the **Outbound rules** tab for each. Both allow **All traffic** to `0.0.0.0/0`.

Note for yourself why neither needs an inbound rule for replies: security groups are **stateful**. When a browser connects to port 80 on a web server, the group remembers that connection and lets the response back out automatically, whatever the outbound rules say. The same works the other way: a reply to a connection the instance started is let back in without an inbound rule.

## Step 4: Create and associate a network ACL

1. Open **VPC > Network ACLs > Create network ACL**. **Name:** `lab-public-nacl`. **VPC:** `lab-vpc`. Choose **Create network ACL**.
2. Select it and open **Inbound rules**. A new custom ACL has only the `*` rule: deny all. Choose **Edit inbound rules** and **Add new rule** three times:

| Rule number | Type | Port range | Source | Allow/Deny |
|---|---|---|---|---|
| 90 | All traffic | All | `203.0.113.0/24` | Deny |
| 100 | HTTP (80) | 80 | `0.0.0.0/0` | Allow |
| 110 | Custom TCP | `1024-65535` | `0.0.0.0/0` | Allow |

   Rule 90 blocks an example address range before the allow rules are checked. Rule 110 lets in replies to connections that servers in the subnet start themselves, because a network ACL does not remember connections. Choose **Save changes**.
3. Open **Outbound rules > Edit outbound rules** and add:

| Rule number | Type | Port range | Destination | Allow/Deny |
|---|---|---|---|---|
| 100 | Custom TCP | `1024-65535` | `0.0.0.0/0` | Allow |
| 110 | HTTPS (443) | 443 | `0.0.0.0/0` | Allow |

   Rule 100 lets responses go back to visitors' ephemeral ports. Rule 110 lets servers fetch updates over HTTPS. Choose **Save changes**.
4. Open **Subnet associations > Edit subnet associations**, tick `lab-subnet-public1-...` (your first public subnet) and choose **Save changes**. That subnet moves from the default ACL to yours.

CLI check in CloudShell:

```bash
NACL_ID=$(aws ec2 describe-network-acls --filters Name=tag:Name,Values=lab-public-nacl --query 'NetworkAcls[0].NetworkAclId' --output text)
aws ec2 describe-network-acls --network-acl-ids $NACL_ID \
  --query 'NetworkAcls[0].{Entries:Entries[].[Egress,RuleNumber,RuleAction,CidrBlock,PortRange.From,PortRange.To],Subnets:Associations[].SubnetId}' --output json
```

You see your rules (`Egress` false for inbound, true for outbound), the `32767` rules that AWS shows as `*`, and one subnet ID.

## Step 5: Compare the two

| | Security group | Network ACL |
|---|---|---|
| Applies to | A network interface (an instance, load balancer, and so on) | A whole subnet |
| State | Stateful: replies are allowed automatically | Stateless: replies need their own rule |
| Rules | Allow only | Allow and deny |
| Order | All rules are checked together | Lowest number first; the first match wins |
| Sources | IP ranges or other security groups | IP ranges only |

## Check your work

- `web-sg` allows HTTP 80 from `0.0.0.0/0` and has no SSH rule.
- `app-sg` allows TCP 8080 with `web-sg` as the source.
- `lab-public-nacl` has numbered rules (a deny at 90, allows at 100 and 110) and is associated with one public subnet.

## Clean up

1. **Network ACLs:** select the VPC's default ACL (the one where **Default** says Yes for `lab-vpc`), open **Subnet associations > Edit subnet associations**, tick the public subnet you moved, and **Save changes**. Then select `lab-public-nacl` and choose **Actions > Delete network ACLs**. An ACL cannot be deleted while a subnet uses it.
2. **Security groups:** delete `app-sg` first, then `web-sg` (**Actions > Delete security groups**). `web-sg` cannot be deleted while `app-sg` refers to it.
3. **VPC:** if you are done with networking, select `lab-vpc` in **Your VPCs**, choose **Actions > Delete VPC**, type `delete` and confirm. The EC2 labs use the default VPC, so you do not need to keep it.
