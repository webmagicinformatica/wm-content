# Lab: Find a blocked path with VPC Flow Logs and Reachability Analyzer

## Goal

Create a connection that fails, find the cause with VPC Reachability Analyzer, see the dropped packets in VPC Flow Logs, fix the rule and prove the path works.

## Where and cost

- Your own AWS account, in the AWS console and AWS CloudShell, Region **US East (N. Virginia) us-east-1**, in the **default VPC**.
- About 30 minutes.
- Cost warning: two t3.micro instances bill by the hour, flow logs bill for data ingested into CloudWatch Logs, and **Reachability Analyzer charges per analysis** (a few cents each). Clean up when you finish. Check the current pricing pages for Amazon EC2, Amazon VPC and Amazon CloudWatch.

## Step 1: Launch instances A and B

You need an IAM role with **AmazonSSMManagedInstanceCore** for EC2. Reuse `lab-ssm-role` from the VPC lab, or create it in **IAM > Roles > Create role > AWS service > EC2**.

1. **EC2 > Security groups > Create security group**. **Name**: `lab-a-sg`, **VPC**: the default VPC, no inbound rules. Create it.
2. Create another: **Name**: `lab-b-sg`, default VPC, **no inbound rules**.
3. **EC2 > Instances > Launch instances**. **Name**: `lab-a`. **AMI**: **Amazon Linux 2023**. **Type**: **t3.micro**. **Key pair**: **Proceed without a key pair**. **Network settings > Edit**: default VPC, any default subnet, **Auto-assign public IP**: **Enable**, **Select existing security group**: `lab-a-sg`. **Advanced details > IAM instance profile**: `lab-ssm-role`. Launch.
4. Launch `lab-b` the same way, with security group `lab-b-sg`. Under **Advanced details > User data**, paste this so B runs a web server:

```bash
#!/bin/bash
dnf install -y nginx
systemctl enable --now nginx
```

5. Note B's **Private IPv4 address**.

The public addresses let the SSM Agent reach Systems Manager through the default VPC's internet gateway. Public IPv4 addresses are charged by the hour.

## Step 2: Turn on flow logs

1. **CloudWatch > Log groups > Create log group**. **Name**: `lab-flow-logs`. **Retention**: **1 day**. Create it.
2. **VPC > Your VPCs**, select the default VPC, open the **Flow logs** tab, choose **Create flow log**.
3. **Filter**: **All**. **Maximum aggregation interval**: **1 minute**. **Destination**: **Send to CloudWatch Logs**. **Destination log group**: `lab-flow-logs`.
4. **Service access**: choose **Create and use a new service role** (or pick an existing role that lets `vpc-flow-logs.amazonaws.com` write to CloudWatch Logs). Keep the **AWS default format**. Choose **Create flow log**.

## Step 3: Try the connection

1. Select `lab-a`, choose **Connect > Session Manager > Connect**.
2. Run, with B's private IP:

```bash
curl -m 5 http://172.31.x.x
```

It fails with a timeout after 5 seconds: packets are being dropped, not refused.

## Step 4: Ask Reachability Analyzer

1. Open **VPC > Reachability Analyzer** and choose **Create and analyze path**.
2. **Name tag**: `lab-a-to-b`. **Source type**: **Instances**, **Source**: `lab-a`. **Destination type**: **Instances**, **Destination**: `lab-b`.
3. **Protocol**: **TCP**. Expand the optional settings and set **Destination port** to `80`. Choose **Create and analyze path**.
4. When the status is **Succeeded**, the result shows **Not reachable**. Under **Analysis explanations**, it names `lab-b-sg` as the blocking component: no inbound rule allows TCP 80.

CLI fallback (with your instance IDs):

```bash
PATH_ID=$(aws ec2 create-network-insights-path --source i-AAAA --destination i-BBBB \
  --protocol tcp --destination-port 80 --query NetworkInsightsPath.NetworkInsightsPathId --output text)
AN=$(aws ec2 start-network-insights-analysis --network-insights-path-id $PATH_ID \
  --query NetworkInsightsAnalysis.NetworkInsightsAnalysisId --output text)
sleep 30
aws ec2 describe-network-insights-analyses --network-insights-analysis-ids $AN \
  --query 'NetworkInsightsAnalyses[0].[NetworkPathFound,Explanations[0].ExplanationCode,Explanations[0].SecurityGroup.Id]'
```

## Step 5: Read the flow logs, fix and re-analyze

1. Run the curl from Step 3 once more, then wait a few minutes for records to arrive.
2. Open **CloudWatch > Logs Insights**, select `lab-flow-logs`, and run (with B's private IP):

```
fields @timestamp, srcAddr, dstAddr, dstPort, action
| filter action = "REJECT" and dstAddr = "172.31.x.x"
| sort @timestamp desc
| limit 20
```

You see records from A's private IP to B on port 80 with action **REJECT**.

3. Fix it: **EC2 > Security groups > lab-b-sg > Edit inbound rules > Add rule**. **Type**: **HTTP**, **Source**: **Custom**, choose `lab-a-sg`. **Save rules**.
4. In Reachability Analyzer, select `lab-a-to-b` and choose **Analyze path**. The new analysis shows **Reachable**, with each hop from A's network interface to B's.
5. From the Session Manager shell on A, run the curl again: it returns the nginx welcome page.

## Check your work

- The first analysis is **Not reachable** and names `lab-b-sg` as the blocker.
- Logs Insights shows **REJECT** records to B's address on port 80.
- The second analysis shows the path as **Reachable**.

## Clean up

1. **EC2 > Instances**: terminate `lab-a` and `lab-b`.
2. **VPC > Your VPCs > default VPC > Flow logs**: select the flow log, choose **Actions > Delete flow logs**.
3. **CloudWatch > Log groups**: delete `lab-flow-logs`.
4. When the instances are terminated, delete `lab-a-sg` and `lab-b-sg` (delete B's rule first, or delete `lab-b-sg` before `lab-a-sg`, because B's rule references A's group).
5. Optionally delete the path in Reachability Analyzer; saved paths and analyses do not cost anything more. You can also delete `lab-ssm-role` and the flow logs service role if you no longer need them.

```bash
aws ec2 terminate-instances --instance-ids i-AAAA i-BBBB
aws ec2 delete-flow-logs --flow-log-ids fl-XXXX
aws logs delete-log-group --log-group-name lab-flow-logs
```
