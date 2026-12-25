# Lab: Security groups vs network ACLs: see stateful and stateless filtering

**Goal:** run a tiny web server on an EC2 instance in a lab VPC, then prove the difference between the two firewalls. A **security group** is stateful (replies are allowed by themselves) and has only allow rules. A **network ACL** is stateless (you must allow the replies too, on ephemeral ports), evaluates numbered rules in order, and can **deny**.

**Where and cost:** your own AWS account, in AWS CloudShell and the VPC console, Region us-east-1. About 30 minutes. One `t3.micro` instance and its public IPv4 address cost about US$0.016 an hour together, covered by your Free Tier credits; the VPC, subnet, security group and network ACL are free. Terminate the instance at the end.

**Before you start:** sign in as your admin identity (not root), switch the console to **US East (N. Virginia) us-east-1**, and open **CloudShell** from the top bar. Use one CloudShell tab for the whole lab: later parts use variables set in earlier ones.

## Part 1: A lab VPC with one public subnet

```bash
VPC=$(aws ec2 create-vpc --cidr-block 10.20.0.0/16 \
  --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=saa-lab-filtering}]' --query Vpc.VpcId --output text)
SUBNET=$(aws ec2 create-subnet --vpc-id $VPC --cidr-block 10.20.1.0/24 --availability-zone us-east-1a \
  --query Subnet.SubnetId --output text)
aws ec2 modify-subnet-attribute --subnet-id $SUBNET --map-public-ip-on-launch
IGW=$(aws ec2 create-internet-gateway --query InternetGateway.InternetGatewayId --output text)
aws ec2 attach-internet-gateway --internet-gateway-id $IGW --vpc-id $VPC
RT=$(aws ec2 create-route-table --vpc-id $VPC --query RouteTable.RouteTableId --output text)
aws ec2 create-route --route-table-id $RT --destination-cidr-block 0.0.0.0/0 --gateway-id $IGW --query Return
aws ec2 associate-route-table --route-table-id $RT --subnet-id $SUBNET --query AssociationId --output text
MYIP=$(curl -s https://checkip.amazonaws.com)
echo "VPC=$VPC SUBNET=$SUBNET MYIP=$MYIP"
```

`MYIP` is the public address your CloudShell traffic comes from. The rules below allow only that address.

## Part 2: A web server behind a security group

```bash
SG=$(aws ec2 create-security-group --group-name saa-lab-web --description "SAA lab web server" --vpc-id $VPC \
  --query GroupId --output text)
aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 80 --cidr $MYIP/32 --query Return
cat > user-data.sh <<'EOF'
#!/bin/bash
mkdir -p /srv/www && echo "hello from the lab web server" > /srv/www/index.html
cd /srv/www && nohup python3 -m http.server 80 > /dev/null 2>&1 &
EOF
AMI=$(aws ssm get-parameter --name /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 \
  --query Parameter.Value --output text)
INSTANCE=$(aws ec2 run-instances --image-id $AMI --instance-type t3.micro --subnet-id $SUBNET \
  --security-group-ids $SG --user-data file://user-data.sh \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=saa-lab-web}]' \
  --query 'Instances[0].InstanceId' --output text)
aws ec2 wait instance-running --instance-ids $INSTANCE
WEB=$(aws ec2 describe-instances --instance-ids $INSTANCE --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)
sleep 60
web() { curl -s --max-time 5 http://$WEB/ || echo "(no answer: timed out)"; }
web
```

Output: `hello from the lab web server`. If you get a timeout, the server is still starting; wait 30 seconds and run `web` again.

## Part 3: Security groups are stateful

Every new security group has an outbound rule that allows all traffic. Remove it, so that the group allows **nothing** out:

```bash
aws ec2 revoke-security-group-egress --group-id $SG \
  --ip-permissions '[{"IpProtocol": "-1", "IpRanges": [{"CidrIp": "0.0.0.0/0"}]}]' --query Return
web
```

The page still loads. The security group remembers the connection your request opened and lets the reply out on its own: it's **stateful**. Outbound rules only matter for connections the instance **starts**.

## Part 4: Network ACLs are stateless

A subnet always has a network ACL. Until now it used the VPC's default ACL, which allows everything. Create your own: a new network ACL **denies all traffic** until you add rules.

```bash
NACL=$(aws ec2 create-network-acl --vpc-id $VPC --query NetworkAcl.NetworkAclId --output text)
OLD_ASSOC=$(aws ec2 describe-network-acls --filters Name=association.subnet-id,Values=$SUBNET \
  --query "NetworkAcls[0].Associations[?SubnetId=='$SUBNET'].NetworkAclAssociationId" --output text)
aws ec2 replace-network-acl-association --association-id $OLD_ASSOC --network-acl-id $NACL --query NewAssociationId --output text
web
```

`(no answer: timed out)`. Allow the request in:

```bash
aws ec2 create-network-acl-entry --network-acl-id $NACL --ingress --rule-number 100 --protocol tcp \
  --port-range From=80,To=80 --cidr-block $MYIP/32 --rule-action allow
web
```

Still a timeout. The request now gets **in**, but the ACL doesn't remember it, so the reply is blocked on the way **out**. The reply goes to the random **ephemeral port** your curl opened (somewhere in 1024 to 65535). Allow it:

```bash
aws ec2 create-network-acl-entry --network-acl-id $NACL --egress --rule-number 100 --protocol tcp \
  --port-range From=1024,To=65535 --cidr-block $MYIP/32 --rule-action allow
web
```

The page loads. A network ACL is **stateless**: each direction is checked on its own.

## Part 5: Network ACLs can deny, and rule order matters

A security group can't block one address; an ACL can. Add a deny rule with a **lower** number than the allow rule:

```bash
aws ec2 create-network-acl-entry --network-acl-id $NACL --ingress --rule-number 90 --protocol tcp \
  --port-range From=80,To=80 --cidr-block $MYIP/32 --rule-action deny
web
```

Timeout. Rules are evaluated from the lowest number up, and the **first match wins**: rule 90 (deny) matches before rule 100 (allow). Delete rule 90 and the page comes back:

```bash
aws ec2 delete-network-acl-entry --network-acl-id $NACL --ingress --rule-number 90
web
```

Open the **VPC console**, **Network ACLs**, select the ACL whose VPC is `saa-lab-filtering`, and read the **Inbound rules** and **Outbound rules** tabs: your rules, then the final `*` rule that denies everything else.

| | Security group | Network ACL |
|---|---|---|
| Applies to | network interfaces (instances) | whole subnets |
| State | stateful: replies allowed automatically | stateless: replies need their own rule |
| Rules | allow only | allow and deny |
| Evaluation | all rules together | in number order, first match wins |

## Check your work

- The page loaded with no outbound security group rules.
- With your own ACL, the page loaded only after you allowed port 80 in **and** ports 1024 to 65535 out.
- A deny rule numbered 90 blocked you in spite of the allow rule numbered 100.

## Clean up

```bash
aws ec2 terminate-instances --instance-ids $INSTANCE --query 'TerminatingInstances[0].CurrentState.Name' --output text
aws ec2 wait instance-terminated --instance-ids $INSTANCE
aws ec2 delete-security-group --group-id $SG
aws ec2 delete-subnet --subnet-id $SUBNET
aws ec2 delete-network-acl --network-acl-id $NACL
aws ec2 delete-route-table --route-table-id $RT
aws ec2 detach-internet-gateway --internet-gateway-id $IGW --vpc-id $VPC
aws ec2 delete-internet-gateway --internet-gateway-id $IGW
aws ec2 delete-vpc --vpc-id $VPC
rm -f user-data.sh
```

Deleting the subnet removes its ACL association, so the ACL can then be deleted.

## Troubleshooting

- **The page never loads in Part 2**: check the instance has a public IP (`echo $WEB`), wait another minute for the server to start, and check the security group allows your `MYIP`.
- **Everything times out after a CloudShell restart**: your CloudShell address may have changed; run `MYIP=$(curl -s https://checkip.amazonaws.com)` and compare it with the rules. If it changed, add the same rules for the new address.
- **Variables are empty after a restart**: find the resources by the name `saa-lab-filtering` (VPC) and `saa-lab-web` (instance and security group) in the console, and delete them in the clean-up order.
- **`DependencyViolation` when deleting the security group or subnet**: the instance is still terminating; run the `wait instance-terminated` command again.
- **`InsufficientInstanceCapacity` or `Unsupported` for t3.micro in us-east-1a**: create the subnet in `us-east-1b` instead.
