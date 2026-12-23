# Lab: Find rejected traffic with VPC Flow Logs and CloudWatch Logs Insights

**Goal:** turn on a flow log for rejected traffic in your default VPC, cause some rejected connections on purpose, and find them with a CloudWatch Logs Insights query.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region **US East (N. Virginia) us-east-1**. About 20 minutes, including a 10-minute wait. A t3.micro instance may be covered by the AWS Free Tier for new accounts; otherwise it, its public IPv4 address and the flow log data cost cents if you remove them the same day. Check the current pricing pages.

**Before you start**

- Sign in as an administrator user (not the root user) and choose us-east-1.
- You need the **default VPC** in us-east-1. Check with `aws ec2 describe-vpcs --filters Name=is-default,Values=true --query 'Vpcs[0].VpcId' --output text` in CloudShell. If it prints `None`, create one with `aws ec2 create-default-vpc`.
- This lab does not use the trail from the previous lab.

## Step 1: Create the log group and the delivery role

1. In CloudShell, create a log group that keeps data for one day:

```bash
aws logs create-log-group --log-group-name /scs-lab/flow-reject
aws logs put-retention-policy --log-group-name /scs-lab/flow-reject --retention-in-days 1
```

Both commands print nothing when they succeed.

2. Create the IAM role that VPC Flow Logs uses to write to CloudWatch Logs:

```bash
aws iam create-role --role-name scs-lab-flowlogs-role \
  --assume-role-policy-document '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"vpc-flow-logs.amazonaws.com"},"Action":"sts:AssumeRole"}]}'

aws iam put-role-policy --role-name scs-lab-flowlogs-role --policy-name write-flow-logs \
  --policy-document '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":["logs:CreateLogGroup","logs:CreateLogStream","logs:PutLogEvents","logs:DescribeLogGroups","logs:DescribeLogStreams"],"Resource":"*"}]}'
```

The first command prints the new role, including its `Arn`. Keep it for the next step.

## Step 2: Create the flow log

1. Open **VPC > Your VPCs** and select the VPC whose **Default VPC** column says **Yes**.
2. Open the **Flow logs** tab and choose **Create flow log**.
3. Fill in:
   - **Name:** `scs-lab-flow`
   - **Filter:** **Reject**
   - **Maximum aggregation interval:** **1 minute**
   - **Destination:** **Send to CloudWatch Logs**
   - **Destination log group:** `/scs-lab/flow-reject`
   - **IAM role** (or **Service access > Use an existing service role**): `scs-lab-flowlogs-role`
   - **Log record format:** **AWS default format**
4. Choose **Create flow log**. The **Flow logs** tab shows it with **Status: Active**.

CLI fallback (does the same thing):

```bash
VPC_ID=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true --query 'Vpcs[0].VpcId' --output text)
ROLE_ARN=$(aws iam get-role --role-name scs-lab-flowlogs-role --query Role.Arn --output text)
aws ec2 create-flow-logs --resource-type VPC --resource-ids "$VPC_ID" \
  --traffic-type REJECT --max-aggregation-interval 60 \
  --log-destination-type cloud-watch-logs --log-group-name /scs-lab/flow-reject \
  --deliver-logs-permission-arn "$ROLE_ARN"
```

Expected output: a `FlowLogIds` list with one ID and an empty `Unsuccessful` list.

## Step 3: Launch an instance that allows nothing inbound

1. Open **EC2 > Instances > Launch instances**.
2. **Name:** `scs-lab-target`. **Application and OS Images:** **Amazon Linux 2023 AMI**. **Instance type:** `t3.micro` (or `t4g.nano` with an Arm AMI).
3. **Key pair:** **Proceed without a key pair**.
4. **Network settings > Edit:** **VPC:** the default VPC; **Auto-assign public IP:** **Enable**; **Firewall:** **Create security group**, **Security group name:** `scs-lab-nothing-in`. **Remove** the inbound SSH rule the console suggests, so the group has **no inbound rules**.
5. Choose **Launch instance**, then open the instance and note its **Public IPv4 address** and **Private IPv4 address**.

## Step 4: Try to connect from CloudShell

In CloudShell, try port 22 a few times (replace the address with your instance's public IP):

```bash
for i in 1 2 3 4 5; do nc -vz -w 3 203.0.113.10 22; done
```

Expected output: each attempt ends with a timeout message such as `Ncat: TIMEOUT.` The security group silently drops the packets. If CloudShell says `nc: command not found`, install it with `sudo dnf install -y nmap-ncat`, or use `timeout 3 bash -c '</dev/tcp/203.0.113.10/22'` instead.

## Step 5: Query the flow log with Logs Insights

1. Wait about 10 minutes for records to be delivered.
2. Open **CloudWatch > Logs > Logs Insights**. **Select log group(s):** `/scs-lab/flow-reject`. Time range: **Last 30 minutes**.
3. Run:

```
fields @timestamp, srcAddr, dstAddr, dstPort, action
| filter action = "REJECT" and dstPort = 22
| stats count(*) as attempts by srcAddr, dstAddr, dstPort
| sort attempts desc
```

Expected result: a row with your CloudShell's public address as `srcAddr`, your instance's **private** IP as `dstAddr`, and `22` as `dstPort`. You may also see other addresses: internet scanners probe every public IP, and the flow log records their rejected attempts too.

## Step 6: Explain the result

Write two sentences in your notes:

- **Why REJECT?** Security groups allow only what an inbound rule permits. `scs-lab-nothing-in` has no inbound rules, so the connection attempts were rejected. The flow log shows the private IP because it records traffic at the network interface, after the public address is translated.
- **What would change it?** An inbound rule on `scs-lab-nothing-in` for **TCP port 22** from your CloudShell address only (for example `203.0.113.25/32`). New attempts would then be accepted, and a REJECT-only flow log would no longer show them. Don't add it; leave the group closed.

## Check your work

Logs Insights shows REJECT records to your instance's private IP on port 22.

## Clean up

The instance and flow log cost cents if removed the same day. Remove them all:

1. **Instance:** **EC2 > Instances**, select `scs-lab-target`, **Instance state > Terminate instance**. When it shows **Terminated**, delete the security group `scs-lab-nothing-in` in **EC2 > Security Groups**.
2. **Flow log:** **VPC > Your VPCs > Flow logs** tab, select `scs-lab-flow`, **Actions > Delete flow logs**. Or: `aws ec2 delete-flow-logs --flow-log-ids <flow-log-id>`.
3. **Log group:** `aws logs delete-log-group --log-group-name /scs-lab/flow-reject`
4. **Role:**

```bash
aws iam delete-role-policy --role-name scs-lab-flowlogs-role --policy-name write-flow-logs
aws iam delete-role --role-name scs-lab-flowlogs-role
```
