# Lab (optional, AWS): Build a two-tier VPC with the AWS CLI in CloudShell

**Goal:** build a VPC with a public and a private subnet, an internet gateway, a public route table, two security groups that reference each other and a network ACL, then read it all back and draw it.

**Where and cost:** AWS CloudShell in your own AWS account. About 35 minutes. Free: VPCs, subnets, route tables, internet gateways, security groups and network ACLs have no charge. The lab creates no instance, NAT gateway or public IP address, which are the parts that cost money. CloudShell itself has no charge.

**Before you start:**

- Sign in to the AWS Management Console with a user or role that can manage VPC resources (for example one with the `AmazonVPCFullAccess` policy). Avoid the root user.
- Pick a Region in the Region selector at the top right, for example US East (N. Virginia). Everything below is created in that Region.
- Commands save each new ID in `~/netlab-ids.sh`. CloudShell keeps your home folder, so if the session times out, run `source ~/netlab-ids.sh` to get the IDs back.

## Open CloudShell and create the VPC

1. In the console's top navigation bar, click the **CloudShell** icon (a small terminal symbol). Wait for the prompt. CloudShell uses your console credentials and Region:

```bash
echo $AWS_REGION
aws sts get-caller-identity --query Arn --output text
```

The first line prints your Region code, for example `us-east-1`; the second prints the ARN of the identity you are using.

2. Create the VPC with a name tag:

```bash
VPC_ID=$(aws ec2 create-vpc --cidr-block 10.50.0.0/16 \
  --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=netlab-vpc}]' \
  --query Vpc.VpcId --output text)
echo "VPC_ID=$VPC_ID" > ~/netlab-ids.sh
echo $VPC_ID
```

It prints an ID that starts with `vpc-`. AWS also created a main route table, a default network ACL and a default security group for the VPC.

## Subnets, internet gateway and the public route table

1. Pick the first Availability Zone and create the two subnets in it:

```bash
AZ=$(aws ec2 describe-availability-zones --query 'AvailabilityZones[0].ZoneName' --output text)
PUB=$(aws ec2 create-subnet --vpc-id $VPC_ID --cidr-block 10.50.1.0/24 --availability-zone $AZ \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=netlab-public}]' \
  --query Subnet.SubnetId --output text)
PRIV=$(aws ec2 create-subnet --vpc-id $VPC_ID --cidr-block 10.50.2.0/24 --availability-zone $AZ \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=netlab-private}]' \
  --query Subnet.SubnetId --output text)
echo "PUB=$PUB" >> ~/netlab-ids.sh; echo "PRIV=$PRIV" >> ~/netlab-ids.sh
echo $AZ $PUB $PRIV
```

2. Create the internet gateway and attach it:

```bash
IGW=$(aws ec2 create-internet-gateway \
  --tag-specifications 'ResourceType=internet-gateway,Tags=[{Key=Name,Value=netlab-igw}]' \
  --query InternetGateway.InternetGatewayId --output text)
aws ec2 attach-internet-gateway --internet-gateway-id $IGW --vpc-id $VPC_ID
echo "IGW=$IGW" >> ~/netlab-ids.sh
```

3. Create the public route table, add the default route to the gateway, and associate it with the public subnet only:

```bash
RT=$(aws ec2 create-route-table --vpc-id $VPC_ID \
  --tag-specifications 'ResourceType=route-table,Tags=[{Key=Name,Value=netlab-public-rt}]' \
  --query RouteTable.RouteTableId --output text)
aws ec2 create-route --route-table-id $RT --destination-cidr-block 0.0.0.0/0 --gateway-id $IGW
aws ec2 associate-route-table --route-table-id $RT --subnet-id $PUB
echo "RT=$RT" >> ~/netlab-ids.sh
```

`create-route` prints `"Return": true`. A subnet is **public** only because its route table sends `0.0.0.0/0` to an internet gateway. The private subnet has no explicit association, so it uses the main route table, which has only the `local` route.

## Security groups that reference each other

1. Create `web`, allowing HTTPS from anywhere:

```bash
WEB_SG=$(aws ec2 create-security-group --group-name web --description "Web tier" \
  --vpc-id $VPC_ID --query GroupId --output text)
aws ec2 authorize-security-group-ingress --group-id $WEB_SG --protocol tcp --port 443 --cidr 0.0.0.0/0
echo "WEB_SG=$WEB_SG" >> ~/netlab-ids.sh
```

2. Create `db`, allowing PostgreSQL only from members of `web`:

```bash
DB_SG=$(aws ec2 create-security-group --group-name db --description "Database tier" \
  --vpc-id $VPC_ID --query GroupId --output text)
aws ec2 authorize-security-group-ingress --group-id $DB_SG --protocol tcp --port 5432 --source-group $WEB_SG
echo "DB_SG=$DB_SG" >> ~/netlab-ids.sh
```

Each `authorize` call prints `"Return": true` and the new rule. The `db` rule names a group, not an address range: any instance with the `web` group can connect, whatever its IP address, and nothing else can. Security groups are stateful, so replies need no rule.

## A network ACL for the private subnet

1. Create a network ACL with two rules: inbound PostgreSQL from the public subnet, and outbound replies to that subnet's ephemeral ports (protocol `6` is TCP):

```bash
ACL=$(aws ec2 create-network-acl --vpc-id $VPC_ID \
  --tag-specifications 'ResourceType=network-acl,Tags=[{Key=Name,Value=netlab-private-acl}]' \
  --query NetworkAcl.NetworkAclId --output text)
aws ec2 create-network-acl-entry --network-acl-id $ACL --ingress --rule-number 100 \
  --protocol 6 --port-range From=5432,To=5432 --cidr-block 10.50.1.0/24 --rule-action allow
aws ec2 create-network-acl-entry --network-acl-id $ACL --egress --rule-number 100 \
  --protocol 6 --port-range From=1024,To=65535 --cidr-block 10.50.1.0/24 --rule-action allow
echo "ACL=$ACL" >> ~/netlab-ids.sh
```

2. Move the private subnet from the default ACL to the new one. A subnet always has exactly one ACL, so you replace its current association:

```bash
OLD_ASSOC=$(aws ec2 describe-network-acls --filters Name=association.subnet-id,Values=$PRIV \
  --query "NetworkAcls[0].Associations[?SubnetId=='$PRIV'].NetworkAclAssociationId" --output text)
aws ec2 replace-network-acl-association --association-id $OLD_ASSOC --network-acl-id $ACL
```

It prints a `NewAssociationId`. Why the egress rule: network ACLs are **stateless**. A web server connects from a random high port (the ephemeral range) to 5432; the database's reply goes back to that high port, and the ACL checks the reply as new traffic. Without rule 100 on egress, the reply would hit the final `*` deny rule and every connection would hang.

## Read it back and draw it

1. List the route tables of the VPC:

```bash
aws ec2 describe-route-tables --filters Name=vpc-id,Values=$VPC_ID \
  --query 'RouteTables[].{Id:RouteTableId,Main:Associations[0].Main,Subnets:Associations[].SubnetId,Routes:Routes[].[DestinationCidrBlock,GatewayId]}'
```

You see two tables. `netlab-public-rt` has `Subnets` with your public subnet ID and two routes: `10.50.0.0/16` to `local` and `0.0.0.0/0` to your `igw-` ID. The main table (`"Main": true`) has only `10.50.0.0/16` to `local`, and that is the table the private subnet uses.

2. Read the `db` group's rules:

```bash
aws ec2 describe-security-groups --group-ids $DB_SG --query 'SecurityGroups[0].IpPermissions'
```

The rule has `FromPort` and `ToPort` `5432`, empty `IpRanges`, and `UserIdGroupPairs` with the `web` group's ID.

3. Check the ACL rules: `aws ec2 describe-network-acls --network-acl-ids $ACL --query 'NetworkAcls[0].Entries'` lists your two rules (100) and the default `32767` deny rules for each direction.

4. Draw the VPC on paper from what the CLI showed: the VPC box, the two subnets, the internet gateway, which route table each subnet uses, the security groups and the ACL. Then compare it with the console: open **VPC > Your VPCs**, select `netlab-vpc` and open the **Resource map** tab. It shows the subnets, route tables and the internet gateway with lines between them.

## Check your work

- `aws ec2 describe-route-tables` shows the public subnet with a `0.0.0.0/0` route to the internet gateway, and the private subnet (on the main table) with only the local route.
- The `db` group's rule references the `web` group.

## Clean up

Delete in this order; each command prints nothing or `"Return": true` when it succeeds. If CloudShell restarted, run `source ~/netlab-ids.sh` first.

1. Security groups (`db` first, because it references `web`):

```bash
aws ec2 delete-security-group --group-id $DB_SG
aws ec2 delete-security-group --group-id $WEB_SG
```

2. Network ACL: move the private subnet back to the default ACL, then delete yours:

```bash
DEFAULT_ACL=$(aws ec2 describe-network-acls --filters Name=vpc-id,Values=$VPC_ID Name=default,Values=true \
  --query 'NetworkAcls[0].NetworkAclId' --output text)
ASSOC_NOW=$(aws ec2 describe-network-acls --network-acl-ids $ACL \
  --query 'NetworkAcls[0].Associations[0].NetworkAclAssociationId' --output text)
aws ec2 replace-network-acl-association --association-id $ASSOC_NOW --network-acl-id $DEFAULT_ACL
aws ec2 delete-network-acl --network-acl-id $ACL
```

3. Subnets, route table, internet gateway and VPC:

```bash
aws ec2 delete-subnet --subnet-id $PUB
aws ec2 delete-subnet --subnet-id $PRIV
aws ec2 delete-route-table --route-table-id $RT
aws ec2 detach-internet-gateway --internet-gateway-id $IGW --vpc-id $VPC_ID
aws ec2 delete-internet-gateway --internet-gateway-id $IGW
aws ec2 delete-vpc --vpc-id $VPC_ID
rm ~/netlab-ids.sh
```

Deleting the VPC also removes its main route table, default ACL and default security group. Check in **VPC > Your VPCs** that `netlab-vpc` is gone.
