# Lab: Build a VPC and compare security groups with network ACLs

**Goal:** build a small Amazon VPC by hand (subnet, internet gateway and route table), run a web server in it, and prove the difference between a stateful security group and a stateless network ACL by changing rules and watching requests succeed or fail.

**Where and cost:** your own AWS account, in AWS CloudShell and the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 30 minutes. A VPC, subnets, route tables, security groups and network ACLs are free. The one `t3.micro` instance and its public IPv4 address are covered by your Free Tier credits, and otherwise cost a few cents for the half hour. Delete everything at the end.

**Before you start:** sign in as your admin identity, check the Region is `us-east-1`, and open **AWS CloudShell**. Keep the same CloudShell tab open for the whole lab: the commands use variables set in earlier steps.

## 1. Build the network

```bash
VPC=$(aws ec2 create-vpc --cidr-block 10.20.0.0/16 \
  --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=clf-lab-vpc}]' --query Vpc.VpcId --output text)
SUBNET=$(aws ec2 create-subnet --vpc-id $VPC --cidr-block 10.20.1.0/24 --availability-zone us-east-1a \
  --query Subnet.SubnetId --output text)
IGW=$(aws ec2 create-internet-gateway --query InternetGateway.InternetGatewayId --output text)
aws ec2 attach-internet-gateway --internet-gateway-id $IGW --vpc-id $VPC
RT=$(aws ec2 create-route-table --vpc-id $VPC --query RouteTable.RouteTableId --output text)
aws ec2 create-route --route-table-id $RT --destination-cidr-block 0.0.0.0/0 --gateway-id $IGW --query Return --output text
aws ec2 associate-route-table --route-table-id $RT --subnet-id $SUBNET --query AssociationState.State --output text
echo $VPC $SUBNET $IGW $RT
```

What you built:

- a **VPC** with the private address range `10.20.0.0/16`,
- a **subnet** `10.20.1.0/24` in one Availability Zone,
- an **internet gateway**, the VPC's door to the internet,
- a **route table** that sends all non-local traffic (`0.0.0.0/0`) to the internet gateway. A subnet with that route is a **public subnet**.

Open the **VPC** console, choose **Your VPCs**, select `clf-lab-vpc`, and open the **Resource map** tab to see these pieces connected.

## 2. Run a web server

```bash
SG=$(aws ec2 create-security-group --group-name clf-lab-web-sg --description "CLF lab web" \
  --vpc-id $VPC --query GroupId --output text)
aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 80 --cidr 0.0.0.0/0 --query Return --output text
cat > ud.sh <<'EOF2'
#!/bin/bash
dnf install -y httpd
echo "Hello from clf-lab-vpc" > /var/www/html/index.html
systemctl enable --now httpd
EOF2
INST=$(aws ec2 run-instances --image-id resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 \
  --instance-type t3.micro --subnet-id $SUBNET --security-group-ids $SG --associate-public-ip-address \
  --user-data file://ud.sh \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=clf-lab-vpc-web}]' \
  --query 'Instances[0].InstanceId' --output text)
aws ec2 wait instance-status-ok --instance-ids $INST
IP=$(aws ec2 describe-instances --instance-ids $INST --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)
sleep 30; curl -s -m 5 http://$IP
```

The wait takes 2 to 4 minutes. The last line prints `Hello from clf-lab-vpc`.

## 3. Security groups are stateful

A security group remembers connections: if a request is allowed in, the reply is allowed out automatically. Prove it by removing **every** outbound rule:

```bash
aws ec2 revoke-security-group-egress --group-id $SG \
  --ip-permissions '[{"IpProtocol":"-1","IpRanges":[{"CidrIp":"0.0.0.0/0"}]}]' --query Return --output text
curl -s -m 5 http://$IP
```

The page still loads. The security group has no outbound rules at all, but replies to allowed inbound requests go out anyway.

## 4. Network ACLs are stateless

A network ACL works at the subnet boundary, and it checks every packet in each direction on its own, with numbered rules evaluated in order.

1. Create a network ACL that allows web requests in, and nothing out:

```bash
NACL=$(aws ec2 create-network-acl --vpc-id $VPC --query NetworkAcl.NetworkAclId --output text)
aws ec2 create-network-acl-entry --network-acl-id $NACL --ingress --rule-number 100 \
  --protocol tcp --port-range From=80,To=80 --cidr-block 0.0.0.0/0 --rule-action allow
ASSOC=$(aws ec2 describe-network-acls --filters Name=association.subnet-id,Values=$SUBNET \
  --query "NetworkAcls[0].Associations[?SubnetId=='$SUBNET'].NetworkAclAssociationId" --output text)
aws ec2 replace-network-acl-association --association-id $ASSOC --network-acl-id $NACL --query NewAssociationId --output text
sleep 10; curl -s -m 5 http://$IP || echo "request timed out"
```

You see `request timed out`. The request got in on port 80, but the reply leaves from port 80 to a random high port on your side, and the network ACL has no outbound rule for that. Every new network ACL ends with a rule `*` that denies anything not allowed.

2. Allow the replies out, on the ephemeral ports clients use:

```bash
aws ec2 create-network-acl-entry --network-acl-id $NACL --egress --rule-number 100 \
  --protocol tcp --port-range From=1024,To=65535 --cidr-block 0.0.0.0/0 --rule-action allow
sleep 10; curl -s -m 5 http://$IP
```

The page loads again.

## 5. Network ACLs can deny, in rule order

Security groups can only allow. Network ACLs can also deny, which is useful to block one address. Block your CloudShell's address with a rule numbered lower than the allow rule:

```bash
MYIP=$(curl -s https://checkip.amazonaws.com)
aws ec2 create-network-acl-entry --network-acl-id $NACL --ingress --rule-number 90 \
  --protocol tcp --port-range From=80,To=80 --cidr-block $MYIP/32 --rule-action deny
sleep 10; curl -s -m 5 http://$IP || echo "blocked by rule 90"
```

You see `blocked by rule 90`: rule 90 matches first, so rule 100 never applies to you. Anyone else on the internet can still open the page.

In the console, open **Network ACLs**, select the ACL in `clf-lab-vpc`, and read the **Inbound rules** and **Outbound rules** tabs.

| | Security group | Network ACL |
|---|---|---|
| Applies to | an instance's network interface | a whole subnet |
| State | stateful: replies allowed automatically | stateless: replies need their own rule |
| Rules | allow only | allow and deny, evaluated in number order |

## Check your work

- With no outbound security group rules, the page still loaded.
- With the network ACL and no outbound rule, the request timed out; after you added the ephemeral port rule it loaded.
- With rule 90, your address was blocked.

## Clean up

Run these in order (each waits for the one before):

```bash
aws ec2 terminate-instances --instance-ids $INST --query 'TerminatingInstances[0].CurrentState.Name' --output text
aws ec2 wait instance-terminated --instance-ids $INST
aws ec2 delete-security-group --group-id $SG
aws ec2 delete-subnet --subnet-id $SUBNET
aws ec2 delete-network-acl --network-acl-id $NACL
aws ec2 detach-internet-gateway --internet-gateway-id $IGW --vpc-id $VPC
aws ec2 delete-internet-gateway --internet-gateway-id $IGW
aws ec2 delete-route-table --route-table-id $RT
aws ec2 delete-vpc --vpc-id $VPC
rm -f ud.sh
```

The VPC's default security group, default network ACL and main route table are deleted with the VPC. Check **Your VPCs** in the console: `clf-lab-vpc` is gone.

## Troubleshooting

- **The first `curl` prints nothing**: user data may still be installing the web server; wait 30 seconds and try again.
- **Variables are empty after CloudShell restarted**: set them again from the console: copy the IDs of `clf-lab-vpc` and its subnet, internet gateway, route table, network ACL, security group and instance.
- **`DependencyViolation` when deleting**: something still uses the resource; check the instance is **Terminated** and run the commands again in order.
