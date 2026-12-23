# Lab: Build an isolated subnet and prove there is no path from the internet

**Goal:** build a VPC with a public and an isolated subnet, then use Network Access Analyzer to prove there is no path from the internet gateway into the isolated subnet. Add a wrong route on purpose, watch a path appear, remove it, and decide which control made the difference.

**Where and cost:** your own AWS account, in the AWS console in your browser, Region **US East (N. Virginia) us-east-1**. About 25 minutes. The VPC, subnets, route tables, network ACL and network interface are free. An Elastic IP address is charged per hour as a public IPv4 address, and each Network Access Analyzer analysis is charged per network interface analysed. You run three analyses on one interface, so the total is small, but check the current Amazon VPC pricing page first.

**Before you start:**

- Sign in as an IAM Identity Center user or IAM user with permissions for Amazon VPC and EC2 (an administrator role is fine in a lab account).
- Check the Region selector at the top right shows **us-east-1**.
- Keep a text file open to note the IDs you create: VPC, two subnets, two route tables, network ACL, internet gateway, network interface.

## Step 1: Create the VPC, subnets and internet gateway

1. Open **VPC > Your VPCs > Create VPC**. Choose **VPC only**. Name tag: `scs-lab-vpc`. IPv4 CIDR block: `10.20.0.0/16`. Choose **Create VPC**.
2. Open **Subnets > Create subnet**. VPC ID: `scs-lab-vpc`. Add two subnets:
   - Subnet name `scs-lab-public`, Availability Zone `us-east-1a`, IPv4 subnet CIDR block `10.20.1.0/24`.
   - Choose **Add new subnet**. Subnet name `scs-lab-isolated`, Availability Zone `us-east-1a`, CIDR `10.20.2.0/24`.
   - Choose **Create subnet**.
3. Open **Internet gateways > Create internet gateway**. Name tag: `scs-lab-igw`. Create it, then choose **Actions > Attach to VPC** and pick `scs-lab-vpc`.

## Step 2: Give each subnet its own route table

1. Open **Route tables > Create route table**. Name: `scs-lab-public-rt`, VPC: `scs-lab-vpc`. Create it.
2. On its **Routes** tab choose **Edit routes > Add route**. Destination `0.0.0.0/0`, Target **Internet Gateway** > `scs-lab-igw`. Save.
3. On its **Subnet associations** tab choose **Edit subnet associations**, tick `scs-lab-public` and save.
4. Create a second route table `scs-lab-isolated-rt` in the same VPC. Leave its routes alone: it has only the `local` route for `10.20.0.0/16`. Associate it with `scs-lab-isolated`.

The isolated subnet now has no route to the internet in either direction.

## Step 3: Add a network ACL to the isolated subnet

1. Open **Network ACLs > Create network ACL**. Name: `scs-lab-isolated-nacl`, VPC: `scs-lab-vpc`. A new custom NACL denies everything until you add rules.
2. **Inbound rules > Edit inbound rules > Add new rule**: Rule number `100`, Type **All traffic**, Source `10.20.0.0/16`, Allow. Save.
3. **Outbound rules > Edit outbound rules > Add new rule**: Rule number `100`, Type **Custom TCP**, Port range `1024-65535`, Destination `10.20.0.0/16`, Allow. Save. This lets replies go back to clients inside the VPC on their ephemeral ports.
4. **Subnet associations > Edit subnet associations**: tick `scs-lab-isolated` and save.

## Step 4: Add something to analyse

Network Access Analyzer looks for paths to network interfaces, so the isolated subnet needs one. To make sure the security group does not hide a path, this interface uses a deliberately open group. Nothing runs on it.

1. Open **EC2 > Security Groups > Create security group**. Name `scs-lab-open-sg`, description `Lab only - open on 443`, VPC `scs-lab-vpc`. Inbound rule: Type **HTTPS**, Source **Anywhere-IPv4**. Create it.
2. Open **EC2 > Network Interfaces > Create network interface**. Description `scs-lab-eni`, Subnet `scs-lab-isolated`, Private IPv4 address **Auto-assign**, Security groups `scs-lab-open-sg`. Create it.
3. Open **EC2 > Elastic IPs > Allocate Elastic IP address > Allocate**. Select it, choose **Actions > Associate Elastic IP address**, Resource type **Network interface**, choose `scs-lab-eni`, and associate.

The interface now has a public address and an open security group. Only the routing and the NACL stand between it and the internet.

## Step 5: Run the first analysis

Use AWS CloudShell (the terminal icon in the console's top bar). Replace the subnet ID with yours.

```bash
ISOLATED_SUBNET=subnet-0123456789abcdef0

SCOPE_ID=$(aws ec2 create-network-insights-access-scope \
  --match-paths "[{\"Source\":{\"ResourceStatement\":{\"ResourceTypes\":[\"AWS::EC2::InternetGateway\"]}},\"Destination\":{\"ResourceStatement\":{\"Resources\":[\"$ISOLATED_SUBNET\"]}}}]" \
  --tag-specifications 'ResourceType=network-insights-access-scope,Tags=[{Key=Name,Value=scs-lab-igw-to-isolated}]' \
  --query 'NetworkInsightsAccessScope.NetworkInsightsAccessScopeId' --output text)
echo $SCOPE_ID

aws ec2 start-network-insights-access-scope-analysis \
  --network-insights-access-scope-id $SCOPE_ID \
  --query 'NetworkInsightsAccessScopeAnalysis.NetworkInsightsAccessScopeAnalysisId' --output text
```

The first command prints a scope ID starting with `nis-`. The second prints an analysis ID starting with `nisa-`. Wait a minute or two, then check the result:

```bash
aws ec2 describe-network-insights-access-scope-analyses \
  --network-insights-access-scope-id $SCOPE_ID \
  --query 'NetworkInsightsAccessScopeAnalyses[].[StartDate,Status,FindingsFound]' --output table
```

When the status is `succeeded`, `FindingsFound` should be `false`: there is no path from the internet gateway into the isolated subnet. You can see the same result in the console under **VPC > Network Access Analyzer**, where the scope `scs-lab-igw-to-isolated` is listed. The console also offers Amazon-created scopes for internet gateway traffic; their names may differ from what you expect, so the custom scope keeps this lab predictable.

## Step 6: Break it on purpose, then fix it

1. Open the route table `scs-lab-isolated-rt` and add a route: Destination `0.0.0.0/0`, Target `scs-lab-igw`. Save.
2. The custom NACL still allows inbound traffic only from inside the VPC, so it would still block internet traffic. To see what the route alone does, open **Network ACLs**, select the VPC's default NACL (the one marked **Default: Yes**), choose **Actions > Edit subnet associations**, tick `scs-lab-isolated` and save. The default NACL allows everything.
3. Run the analysis again with the same `start-network-insights-access-scope-analysis` command, wait, and run the `describe` command. The newest row should show `FindingsFound` `true`. In the console, open the analysis and read the finding: internet gateway, route table, network ACL, security group, network interface.
4. Optional: move the subnet back to `scs-lab-isolated-nacl` and run a third analysis with the route still in place. It should show no findings, because the NACL blocks the path.
5. Fix it: delete the `0.0.0.0/0` route from `scs-lab-isolated-rt`, and make sure `scs-lab-isolated` is associated with `scs-lab-isolated-nacl` again. Run the analysis once more. The newest row should show `FindingsFound` `false`.

## Step 7: Write down what made the difference

Answer in your notes: which control made the difference, the route table, the NACL or both? The route table is what makes a subnet isolated: with no route to the internet gateway, there is no path, whatever the NACL says. The custom NACL is a second, independent layer that blocked the path even when the route was added. Good designs use both.

## Check your work

- The first analysis had no findings for the isolated subnet.
- The second, with the extra route, showed a path.
- After removing the route, it was clean again.

## Clean up

Delete the Network Access Analyzer scope if you created one, then delete the VPC (this removes its subnets, route tables, NACLs and internet gateway). Each analysis costs a small amount per network interface analysed.

1. Delete the scope: `aws ec2 delete-network-insights-access-scope --network-insights-access-scope-id $SCOPE_ID`. If the command says analyses still exist, delete them first with `aws ec2 delete-network-insights-access-scope-analysis --network-insights-access-scope-analysis-id <analysis-id>` for each analysis ID.
2. In **EC2 > Elastic IPs**, select the address, choose **Actions > Disassociate Elastic IP address**, then **Actions > Release Elastic IP addresses**. A released address stops costing money.
3. In **EC2 > Network Interfaces**, delete `scs-lab-eni`.
4. In **VPC > Your VPCs**, select `scs-lab-vpc` and choose **Actions > Delete VPC**. Type `delete` to confirm. This removes its subnets, route tables, network ACLs, the `scs-lab-open-sg` security group and the internet gateway.
5. Check **EC2 > Elastic IPs** is empty for this lab. Nothing from this lab is needed later.
