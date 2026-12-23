# Lab: Build a VPC with public and private subnets and an S3 gateway endpoint

## Goal

Build a VPC with public and private subnets and no NAT gateway, then give a private instance access to Amazon S3 and Systems Manager through VPC endpoints only, and prove it has no internet access.

## Where and cost

- Your own AWS account, in the AWS console and AWS CloudShell, Region **US East (N. Virginia) us-east-1**.
- About 30 minutes.
- Cost warning: the three **interface endpoints bill by the hour, per Availability Zone**, plus data processed, and the instance bills by the hour. Do the clean-up as soon as you finish. The S3 gateway endpoint is free. Check the current pricing pages for AWS PrivateLink and Amazon EC2.

## Step 1: Create the VPC with the wizard

1. Open the **VPC** console and choose **Create VPC**.
2. Choose **VPC and more**. **Name tag auto-generation**: `lab`. **IPv4 CIDR block**: `10.20.0.0/16`. **IPv6 CIDR block**: **No IPv6 CIDR block**.
3. **Number of Availability Zones**: **2**. **Number of public subnets**: **2**. **Number of private subnets**: **2**.
4. **NAT gateways**: **None**. **VPC endpoints**: **S3 Gateway**.
5. Under **DNS options**, keep **Enable DNS hostnames** and **Enable DNS resolution** ticked (interface endpoints need both for private DNS).
6. Check the preview, then choose **Create VPC**, and **View VPC** when it finishes.

## Step 2: Read the route tables

1. Choose **Route tables** and filter by the new VPC.
2. Select the public route table (`lab-rtb-public`) and open **Routes**: `10.20.0.0/16` to **local**, and `0.0.0.0/0` to the internet gateway (`igw-...`).
3. Select each private route table (`lab-rtb-private1-...`, `lab-rtb-private2-...`): `10.20.0.0/16` to **local**, and a destination `pl-...` (the S3 prefix list) to the gateway endpoint (`vpce-...`). There is no `0.0.0.0/0` route, so private subnets have no way to the internet.

CLI check:

```bash
VPC=$(aws ec2 describe-vpcs --filters Name=tag:Name,Values=lab-vpc --query 'Vpcs[0].VpcId' --output text)
aws ec2 describe-route-tables --filters Name=vpc-id,Values=$VPC \
  --query 'RouteTables[].[Tags[?Key==`Name`]|[0].Value,Routes[].[DestinationCidrBlock||DestinationPrefixListId,GatewayId]]'
```

## Step 3: Launch a private instance

1. If you have no SSM role yet: **IAM > Roles > Create role**, **AWS service**, **EC2**, attach **AmazonSSMManagedInstanceCore**, name it `lab-ssm-role`. Add an inline or managed policy with S3 read access too, such as **AmazonS3ReadOnlyAccess**, so `aws s3 ls` can work later.
2. **EC2 > Instances > Launch instances**. **Name**: `lab-private`. **AMI**: **Amazon Linux 2023**. **Instance type**: **t3.micro**. **Key pair**: **Proceed without a key pair**.
3. **Network settings > Edit**: **VPC**: `lab-vpc`; **Subnet**: `lab-subnet-private1-us-east-1a`; **Auto-assign public IP**: **Disable**. Create a security group `lab-private-sg` and remove the SSH rule, so it has no inbound rules.
4. **Advanced details > IAM instance profile**: `lab-ssm-role`. Choose **Launch instance**.
5. After two or three minutes, open **Systems Manager > Fleet Manager**. The instance does not appear: the SSM Agent cannot reach the Systems Manager endpoints because there is no route out. Note this.

## Step 4: Add interface endpoints and connect

1. **VPC > Security groups > Create security group**. **Name**: `lab-endpoints-sg`, **VPC**: `lab-vpc`. Inbound rule: **HTTPS**, port 443, source `10.20.0.0/16`. Create it.
2. **VPC > Endpoints > Create endpoint**. **Name**: `lab-ssm`. **Type**: **AWS services**. Search for and select `com.amazonaws.us-east-1.ssm`.
3. **VPC**: `lab-vpc`. Under **Additional settings**, keep **Enable DNS name** ticked. **Subnets**: tick both Availability Zones and choose the **private** subnet in each. **Security groups**: `lab-endpoints-sg` only. **Policy**: **Full access**. Choose **Create endpoint**.
4. Repeat for `com.amazonaws.us-east-1.ssmmessages` (name `lab-ssmmessages`) and `com.amazonaws.us-east-1.ec2messages` (name `lab-ec2messages`).

CLI fallback (replace the subnet and security group IDs with yours):

```bash
for svc in ssm ssmmessages ec2messages; do
  aws ec2 create-vpc-endpoint --vpc-id $VPC --vpc-endpoint-type Interface \
    --service-name com.amazonaws.us-east-1.$svc --private-dns-enabled \
    --subnet-ids subnet-PRIVATE1 subnet-PRIVATE2 --security-group-ids sg-ENDPOINTS
done
```

5. Wait until all three show **Available**. Then, in **EC2 > Instances**, select `lab-private` and choose **Actions > Monitor and troubleshoot > Reboot instance** (or wait a few minutes) so the agent registers.
6. Select the instance, choose **Connect > Session Manager > Connect**.

## Step 5: Test S3 and the internet

In the Session Manager shell, run:

```bash
aws s3 ls --region us-east-1
curl -m 5 https://example.com
```

`aws s3 ls` lists your buckets (or prints nothing if you have none) through the gateway endpoint. `curl` fails after 5 seconds with a timeout, because the private subnet has no route to the internet.

## Check your work

- The instance appears in **Fleet Manager** and Session Manager opens a shell, through the three interface endpoints.
- `aws s3 ls` works from the private subnet.
- `curl -m 5 https://example.com` times out.

## Clean up

Nothing here is needed by the next lab.

1. **EC2 > Instances**: select `lab-private`, choose **Instance state > Terminate instance**.
2. **VPC > Endpoints**: select `lab-ssm`, `lab-ssmmessages` and `lab-ec2messages`, choose **Actions > Delete VPC endpoints**. These bill by the hour, so do not skip this.
3. When the instance is terminated, **VPC > Your VPCs**: select `lab-vpc`, choose **Actions > Delete VPC**. This removes the subnets, route tables, internet gateway and the S3 gateway endpoint created by the wizard. If it reports a dependency, delete `lab-private-sg` and `lab-endpoints-sg` first.
4. Keep `lab-ssm-role`: the troubleshooting lab later uses an SSM instance profile.

```bash
aws ec2 terminate-instances --instance-ids i-INSTANCE
aws ec2 delete-vpc-endpoints --vpc-endpoint-ids vpce-SSM vpce-SSMMESSAGES vpce-EC2MESSAGES
```
