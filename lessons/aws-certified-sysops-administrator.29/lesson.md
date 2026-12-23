# Optimizing network cost: NAT gateways, endpoints, data transfer and public IPv4

The monthly bill shows a line nobody expected: NAT gateway data processing, larger than the instances behind it. A batch job copies terabytes from Amazon S3 every night, through a NAT gateway, across Availability Zones. The network worked perfectly; it was just routed the expensive way. Network cost is mostly about which path the bytes take.

## What costs money in a network

Exact prices vary by Region and change over time, so check the current pricing pages. The items that usually matter:

| Item | How it is charged |
|---|---|
| NAT gateway | Per hour, plus **per gigabyte processed** |
| Data transfer between Availability Zones | Per gigabyte, in each direction |
| Data transfer between Regions | Per gigabyte |
| Data transfer out to the internet | Per gigabyte |
| Public IPv4 addresses | Per hour for each address, in use or idle (since February 2024) |
| Interface VPC endpoints | Per hour per Availability Zone, plus per gigabyte |
| Transit Gateway | Per attachment per hour, plus per gigabyte processed |
| Gateway VPC endpoints (S3, DynamoDB) | No charge |

Data moving inside one Availability Zone over private IP addresses is generally free.

## Gateway endpoints first

Traffic from private subnets to Amazon S3 or Amazon DynamoDB often goes through a NAT gateway by default, and every gigabyte pays the NAT processing charge. A **gateway endpoint** sends that traffic on a private route instead, at no charge. Add it to every private route table. It is usually the single biggest and easiest saving in a VPC.

For other AWS services that a private subnet calls heavily, compare the NAT gateway processing cost with an **interface endpoint**'s hourly and per-gigabyte charges. For a few services with low traffic, the NAT gateway may still be cheaper; for heavy traffic such as pulling container images from Amazon ECR, an endpoint often wins.

## Availability Zones: resilience versus cost

- **One NAT gateway per Availability Zone**, with each private subnet using the one in its own zone, avoids cross-zone charges and keeps working if a zone fails. One shared NAT gateway saves hourly charges but adds cross-zone traffic and a single point of failure. The exam expects you to name this trade-off.
- **Chatty tiers**: when an application and its cache or database talk constantly, keeping them in the same zone avoids inter-zone charges, but losing that zone then takes both down. Production systems usually accept some cross-zone cost for resilience; batch and test systems may not need to.
- Load balancers with **cross-zone load balancing** spread traffic across zones, which can add data transfer; check how your load balancer type charges for it.

## Public IPv4 addresses

Every public IPv4 address is charged by the hour, including Elastic IP addresses that are allocated but not attached. To cut this:

- Release idle Elastic IP addresses.
- Turn off "Auto-assign public IPv4 address" on subnets that do not need it.
- Put instances in private subnets behind a load balancer.
- Use IPv6 with an egress-only internet gateway where clients support it.
- Use **Amazon VPC IP Address Manager (IPAM)** public IP insights to find every public IPv4 address in your accounts and what uses it.

## Internet egress and CloudFront

Serving large files or popular pages straight from instances or S3 pays internet data transfer for every request. **Amazon CloudFront** caches content at edge locations, so repeated requests never reach the origin, and data transfer from AWS origins to CloudFront has no charge. Higher cache hit ratios mean lower origin load and lower cost.

## Transit Gateway or peering

Transit Gateway charges per attachment hour and per gigabyte processed. VPC peering has no hourly charge, and data transfer over peering within one Availability Zone is free. For a few VPCs exchanging a lot of data, peering can be much cheaper; for many VPCs, Transit Gateway is simpler to operate. Choose based on the number of VPCs and the traffic volume.

## Finding the charges

- **AWS Cost Explorer**: filter by service (EC2-Other holds NAT gateway and data transfer costs) and group by **usage type**. Usage types such as `NatGateway-Bytes`, `DataTransfer-Regional-Bytes` (between zones) and `PublicIPv4:IdleAddress`, prefixed with a Region code, show exactly which path costs money.
- **AWS Cost and Usage Reports** (through Data Exports) give line items per resource for detailed analysis in Amazon Athena.
- **VPC Flow Logs** on the NAT gateway's network interface show which instances and destinations send the most bytes.

## Worked example

A private subnet's nightly job reads S3 through a NAT gateway in another zone. Cost Explorer shows high `NatGateway-Bytes` and `DataTransfer-Regional-Bytes`. You add an S3 gateway endpoint to the private route tables and a second NAT gateway so each zone uses its own. The S3 traffic now costs nothing to route, and the remaining internet traffic stays in its own zone.

```bash
aws ec2 describe-addresses --query 'Addresses[?AssociationId==null].[PublicIp,AllocationId]' --output table
aws ec2 create-vpc-endpoint --vpc-id vpc-0abc123example \
  --service-name com.amazonaws.us-east-1.s3 --route-table-ids rtb-0abc123example
```

The first command lists Elastic IP addresses that are not attached to anything.

## Try it

1. Open **AWS Cost Explorer**, set the service filter to **EC2-Other** and group by **Usage type**.
2. Look for NAT gateway, data transfer and public IPv4 usage types.
3. In CloudShell, run the `describe-addresses` command above to find idle Elastic IP addresses.
4. Clean up: release any idle Elastic IP address you do not need with `aws ec2 release-address --allocation-id <id>`.

## Exam tips

- Gateway endpoints move S3 and DynamoDB traffic off NAT gateways at no charge.
- One NAT gateway per zone: more hourly cost, but no cross-zone charges and no single point of failure.
- Public IPv4 addresses are charged by the hour, even idle Elastic IPs.
- CloudFront reduces internet egress and origin load.
- Group Cost Explorer by usage type to find data transfer charges.

## Key terms

- **Data processing charge**: the per-gigabyte fee for traffic through a NAT gateway or Transit Gateway.
- **Inter-AZ data transfer**: traffic between Availability Zones, charged per gigabyte.
- **Usage type**: the billing code that names exactly what was charged.
- **Idle Elastic IP**: an allocated address not attached to a running resource.
- **Public IP insights**: the IPAM view of public IPv4 addresses in use.
