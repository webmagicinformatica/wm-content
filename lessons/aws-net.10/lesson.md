# Building a VPC: CIDR blocks, subnets, route tables, internet and NAT gateways, IPv6

You launch an instance in a new VPC and it cannot download updates. Another instance, meant to be private, turns out to be reachable from the internet. Both problems come from the same few building blocks: the address range, the subnets, and above all the route tables. Once you can read those, a VPC stops being a mystery.

## CIDR blocks and address planning

An **Amazon VPC** is a private network in one AWS Region. You give it an IPv4 **CIDR block** between `/16` (65,536 addresses) and `/28` (16 addresses), usually from the private ranges `10.0.0.0/8`, `172.16.0.0/12` or `192.168.0.0/16`. You can add secondary CIDR blocks later.

Plan before you build. Choose ranges that do not **overlap** with your other VPCs or your on-premises network, because overlapping ranges cannot be routed to each other through peering, Transit Gateway or a VPN. Amazon VPC IP Address Manager (IPAM) helps large organizations allocate ranges without clashes.

## Subnets and reserved addresses

A **subnet** is a slice of the VPC's range in **one Availability Zone**. For resilience, create matching subnets in at least two Availability Zones.

AWS reserves **five addresses in every subnet**. In `10.20.1.0/24`:

| Address | Reserved for |
|---|---|
| `10.20.1.0` | Network address |
| `10.20.1.1` | The VPC router |
| `10.20.1.2` | The Amazon-provided DNS server |
| `10.20.1.3` | Future use |
| `10.20.1.255` | Broadcast (not supported, but reserved) |

So a `/24` gives you 251 usable addresses, and a `/28` only 11. Small subnets run out quickly when Auto Scaling, Lambda functions in a VPC or container tasks each take an address.

## Route tables

Every subnet is associated with exactly one **route table**. Each route says: traffic for this destination goes to this target.

- Every route table has a **local route** for the VPC's CIDR block. It lets all subnets in the VPC reach each other, and you cannot delete it.
- The **main route table** applies to any subnet without an explicit association. Keep it private, and create **custom route tables** for public subnets, so a new subnet is never public by accident.
- The most specific matching route wins: a `/24` route beats `0.0.0.0/0`.

## Public subnets and the internet gateway

A subnet is **public** when its route table sends `0.0.0.0/0` to an **internet gateway**. An instance in it also needs a **public IPv4 address** or an **Elastic IP address**; without one, the route alone is not enough. The subnet setting "Auto-assign public IPv4 address" gives new instances one automatically.

Public IPv4 addresses are charged by the hour (since February 2024), whether they are attached to an instance, a load balancer or a NAT gateway, so assign them only where you need them. Check the current pricing page.

## Private subnets and NAT gateways

A **private subnet** has no route to the internet gateway. Its instances can still reach the internet for updates through a **NAT gateway**:

- A **public NAT gateway** sits in a public subnet with an Elastic IP address. The private subnet's route table sends `0.0.0.0/0` to it. Connections can go out, and replies come back, but nothing on the internet can start a connection inward.
- Create **one NAT gateway per Availability Zone**, and point each private subnet at the NAT gateway in its own zone. If you share one, the loss of that zone cuts every private subnet off, and traffic from other zones pays cross-zone data charges.
- A **private NAT gateway** has no Elastic IP. It translates addresses for traffic to other VPCs or your on-premises network, for example when address ranges overlap.

NAT gateways are charged per hour and per gigabyte processed. Traffic to Amazon S3 and DynamoDB can avoid them through gateway VPC endpoints.

## IPv6

You can add an IPv6 CIDR block (an Amazon-provided `/56`) to the VPC and a `/64` to each subnet, making them **dual-stack**. IPv6 addresses are globally unique, so there is no NAT for IPv6.

- For two-way IPv6 internet access, route `::/0` to the internet gateway.
- For **outbound-only** IPv6, route `::/0` to an **egress-only internet gateway**. It works like NAT for IPv4: connections out, replies back, nothing started from outside.

## DHCP options and DNS settings

A **DHCP option set** tells instances their domain name, DNS servers (by default `AmazonProvidedDNS`) and NTP servers. You cannot edit an option set; create a new one and associate it with the VPC.

Two VPC attributes control DNS:

- **DNS resolution** (`enableDnsSupport`): the Amazon-provided DNS server at the VPC base plus two answers queries.
- **DNS hostnames** (`enableDnsHostnames`): instances with public IP addresses get public DNS names.

Turn both on if you use private hosted zones or interface endpoints with private DNS.

## Worked example

For `10.20.0.0/16` in two Availability Zones:

| Subnet | CIDR | Route table |
|---|---|---|
| public-a, public-b | `10.20.0.0/24`, `10.20.1.0/24` | `10.20.0.0/16` local; `0.0.0.0/0` to the internet gateway |
| private-a | `10.20.10.0/24` | local; `0.0.0.0/0` to NAT gateway in public-a |
| private-b | `10.20.11.0/24` | local; `0.0.0.0/0` to NAT gateway in public-b |

The same with the AWS CLI, for the public part:

```bash
VPC=$(aws ec2 create-vpc --cidr-block 10.20.0.0/16 --query Vpc.VpcId --output text)
SUBNET=$(aws ec2 create-subnet --vpc-id $VPC --cidr-block 10.20.0.0/24 --availability-zone us-east-1a --query Subnet.SubnetId --output text)
IGW=$(aws ec2 create-internet-gateway --query InternetGateway.InternetGatewayId --output text)
aws ec2 attach-internet-gateway --vpc-id $VPC --internet-gateway-id $IGW
RT=$(aws ec2 create-route-table --vpc-id $VPC --query RouteTable.RouteTableId --output text)
aws ec2 create-route --route-table-id $RT --destination-cidr-block 0.0.0.0/0 --gateway-id $IGW
aws ec2 associate-route-table --route-table-id $RT --subnet-id $SUBNET
```

## Try it

1. In the VPC console, choose **Create VPC > VPC and more**, CIDR `10.20.0.0/16`, two Availability Zones, two public and two private subnets, **NAT gateways: None**.
2. Open **Route tables** and compare the public and private tables.
3. Clean up: select the VPC and choose **Actions > Delete VPC**; this removes the subnets, route tables and internet gateway it created.

## Exam tips

- A public subnet has a route to an internet gateway; its instances also need a public or Elastic IP address.
- Use one NAT gateway per Availability Zone for resilience.
- An egress-only internet gateway gives outbound-only IPv6.
- Every subnet loses five addresses; small subnets run out.
- Private hosted zones and interface endpoint private DNS need DNS resolution and DNS hostnames turned on.

## Key terms

- **CIDR block**: an address range written as a base address and prefix length.
- **Route table**: the rules that send traffic to a target by destination.
- **Internet gateway**: the VPC's two-way connection to the internet.
- **NAT gateway**: lets private IPv4 resources start outbound connections.
- **Egress-only internet gateway**: outbound-only internet access for IPv6.
