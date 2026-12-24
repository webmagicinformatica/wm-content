# Lab: An isolated subnet that reaches only one S3 bucket: a gateway endpoint policy, aws:SourceVpce and EC2 Instance Connect Endpoint

## Goal

Build a subnet with no route to the internet, and let an instance in it reach exactly one S3 bucket through a **gateway endpoint** with an **endpoint policy**. Lock the bucket so it can be read only through that endpoint (`aws:SourceVpce`), and reach the instance without a public IP or a NAT gateway through an **EC2 Instance Connect Endpoint**.

## Where and cost

- Your own AWS account: AWS CloudShell in us-east-1.
- About 40 minutes.
- Cost: a few cents. One `t3.micro` instance for under an hour (about US$0.01 an hour, or covered by free plan credits). Gateway endpoints for S3 and EC2 Instance Connect Endpoints have no charge. No NAT gateway and no interface endpoints are used.

## Before you start

- Watch the lessons "Private connectivity: gateway and interface endpoints, AWS PrivateLink and VPC peering" and "Network segmentation: isolated subnets, north-south and east-west traffic".
- Sign in as your admin identity in **us-east-1** and open CloudShell. Run every command in the same CloudShell tab: later steps use the variables set earlier.

## Step 1: A VPC with one isolated subnet

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
VPC=$(aws ec2 create-vpc --cidr-block 10.20.0.0/16 \
  --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=sap-isolated}]' --query Vpc.VpcId --output text)
aws ec2 modify-vpc-attribute --vpc-id $VPC --enable-dns-hostnames
SUBNET=$(aws ec2 create-subnet --vpc-id $VPC --cidr-block 10.20.1.0/24 --availability-zone us-east-1a \
  --query Subnet.SubnetId --output text)
RT=$(aws ec2 describe-route-tables --filters Name=vpc-id,Values=$VPC --query 'RouteTables[0].RouteTableId' --output text)
aws ec2 describe-route-tables --route-table-ids $RT --query 'RouteTables[0].Routes[].[DestinationCidrBlock,GatewayId]' --output text
```

The route table has one route, `10.20.0.0/16 local`. There is no internet gateway: nothing in this subnet can reach the internet, and nothing on the internet can reach it.

## Step 2: Two buckets, one of them allowed

```bash
ALLOWED=sap-vpce-allowed-$ACCOUNT; OTHER=sap-vpce-other-$ACCOUNT
for B in $ALLOWED $OTHER; do aws s3 mb s3://$B; echo "hello from $B" > f.txt; aws s3 cp f.txt s3://$B/f.txt; done
```

## Step 3: A gateway endpoint whose policy allows one bucket

```bash
cat > ep-policy.json <<JSON
{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":"*",
 "Action":["s3:GetObject","s3:ListBucket"],
 "Resource":["arn:aws:s3:::$ALLOWED","arn:aws:s3:::$ALLOWED/*"]}]}
JSON
VPCE=$(aws ec2 create-vpc-endpoint --vpc-id $VPC --service-name com.amazonaws.us-east-1.s3 \
  --route-table-ids $RT --policy-document file://ep-policy.json --query VpcEndpoint.VpcEndpointId --output text)
echo $VPCE
aws ec2 describe-route-tables --route-table-ids $RT --query 'RouteTables[0].Routes[].[DestinationCidrBlock,DestinationPrefixListId,GatewayId]' --output text
```

The route table now has a second route: destination a prefix list (`pl-...`, the S3 address ranges in us-east-1) with target `vpce-...`. A gateway endpoint is a route, not a network interface, which is why it is free. The endpoint policy is a filter on what may pass through it, whatever the caller's IAM permissions say.

## Step 4: Lock the allowed bucket to the endpoint

```bash
cat > bucket-policy.json <<JSON
{"Version":"2012-10-17","Statement":[{"Sid":"OnlyThroughEndpoint","Effect":"Deny","Principal":"*",
 "Action":"s3:GetObject","Resource":"arn:aws:s3:::$ALLOWED/*",
 "Condition":{"StringNotEquals":{"aws:SourceVpce":"$VPCE"}}}]}
JSON
aws s3api put-bucket-policy --bucket $ALLOWED --policy file://bucket-policy.json
aws s3 cp s3://$ALLOWED/f.txt -
```

The last command, from CloudShell (outside the VPC), now fails with `AccessDenied`, even for your admin identity. Only `GetObject` is denied, so you can still manage and delete the bucket.

## Step 5: An instance with no public IP, and an Instance Connect Endpoint

```bash
aws iam create-role --role-name sap-vpce-ec2 --assume-role-policy-document \
  '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"ec2.amazonaws.com"},"Action":"sts:AssumeRole"}]}' >/dev/null
aws iam attach-role-policy --role-name sap-vpce-ec2 --policy-arn arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess
aws iam create-instance-profile --instance-profile-name sap-vpce-ec2 >/dev/null
aws iam add-role-to-instance-profile --instance-profile-name sap-vpce-ec2 --role-name sap-vpce-ec2
SG=$(aws ec2 create-security-group --group-name sap-vpce-sg --description "SSH from inside the VPC" \
  --vpc-id $VPC --query GroupId --output text)
aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 22 --cidr 10.20.0.0/16 >/dev/null
sleep 10
INSTANCE=$(aws ec2 run-instances --instance-type t3.micro --subnet-id $SUBNET --security-group-ids $SG \
  --image-id resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 \
  --iam-instance-profile Name=sap-vpce-ec2 --no-associate-public-ip-address \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=sap-vpce-test}]' \
  --query 'Instances[0].InstanceId' --output text)
EICE=$(aws ec2 create-instance-connect-endpoint --subnet-id $SUBNET --security-group-ids $SG \
  --query InstanceConnectEndpoint.InstanceConnectEndpointId --output text)
aws ec2 wait instance-running --instance-ids $INSTANCE
echo $INSTANCE $EICE
```

If `run-instances` says the instance profile is invalid, wait 15 seconds (IAM is still spreading) and run that command again.

The Instance Connect Endpoint takes a few minutes. Check until it says `create-complete`:

```bash
aws ec2 describe-instance-connect-endpoints --instance-connect-endpoint-ids $EICE --query 'InstanceConnectEndpoints[0].State' --output text
```

## Step 6: Test from inside the isolated subnet

Connect (answer `yes` to the host key prompt):

```bash
aws ec2-instance-connect ssh --instance-id $INSTANCE --connection-type eice --os-user ec2-user
```

On the instance, replace `ACCOUNT_ID` with your account ID (shown by `echo $ACCOUNT` in CloudShell):

```bash
aws s3 cp s3://sap-vpce-allowed-ACCOUNT_ID/f.txt - --region us-east-1
aws s3 cp s3://sap-vpce-other-ACCOUNT_ID/f.txt - --region us-east-1
curl -m 5 -sI https://aws.amazon.com || echo "no internet"
exit
```

- The allowed bucket prints `hello from sap-vpce-allowed-...`: the request went through the endpoint, so `aws:SourceVpce` matches.
- The other bucket fails with `AccessDenied`. The instance role allows reading every bucket, but the endpoint policy does not let the request through.
- `curl` prints `no internet`.

## Check your work

- From CloudShell, reading the allowed bucket is denied; from the instance it works.
- From the instance, the other bucket is denied by the endpoint policy, and the internet is unreachable.
- You reached a private instance with no public IP, bastion host or NAT gateway.

## Clean up

In the same CloudShell tab:

```bash
aws ec2 terminate-instances --instance-ids $INSTANCE >/dev/null
aws ec2 delete-instance-connect-endpoint --instance-connect-endpoint-id $EICE >/dev/null
aws ec2 delete-vpc-endpoints --vpc-endpoint-ids $VPCE >/dev/null
aws ec2 wait instance-terminated --instance-ids $INSTANCE
for B in $ALLOWED $OTHER; do aws s3 rb s3://$B --force; done
aws iam remove-role-from-instance-profile --instance-profile-name sap-vpce-ec2 --role-name sap-vpce-ec2
aws iam delete-instance-profile --instance-profile-name sap-vpce-ec2
aws iam detach-role-policy --role-name sap-vpce-ec2 --policy-arn arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess
aws iam delete-role --role-name sap-vpce-ec2
sleep 60
aws ec2 delete-security-group --group-id $SG
aws ec2 delete-subnet --subnet-id $SUBNET
aws ec2 delete-vpc --vpc-id $VPC
```

If the security group or subnet is still in use, the Instance Connect Endpoint is still being deleted: wait a minute and run the last three commands again. If you lost the variables, delete the VPC `sap-isolated` from **VPC > Your VPCs** after terminating the instance and deleting both endpoints in the console.

## Troubleshooting

- **`ssh` hangs or is refused:** the Instance Connect Endpoint is not `create-complete` yet, or the security group lacks the port 22 rule from `10.20.0.0/16`.
- **`Unable to locate credentials` on the instance:** the instance profile was attached late; wait a minute, or check **EC2 > instance > Security > IAM role**.
- **The allowed bucket is denied on the instance too:** check that `bucket-policy.json` contains your real `vpce-...` ID and that the endpoint is attached to the subnet's route table.
