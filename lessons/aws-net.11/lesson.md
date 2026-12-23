# Private connectivity: gateway and interface endpoints, AWS PrivateLink and VPC peering

Your private subnet has no internet access, by design. Yet the instances there must read from Amazon S3, register with AWS Systems Manager and call an internal service in another team's VPC. You could add a NAT gateway and send everything over public endpoints, but that costs money and leaves the private network. VPC endpoints and VPC peering keep that traffic on private paths.

## Gateway endpoints

A **gateway endpoint** gives a VPC private access to **Amazon S3** or **Amazon DynamoDB** in the same Region.

- It works through the **route table**: you choose the route tables, and AWS adds a route whose destination is the service's **prefix list** (`pl-...`) and whose target is the endpoint.
- There is **no charge** for gateway endpoints.
- An **endpoint policy** limits what can be done through it, for example only certain buckets.
- It is reachable only from inside that VPC. Traffic from on-premises networks, peered VPCs or a Transit Gateway cannot use it.

## Interface endpoints (AWS PrivateLink)

An **interface endpoint** puts an **elastic network interface** with a private IP address into each subnet you choose. Most AWS services support them: Systems Manager, Secrets Manager, CloudWatch, KMS, Amazon ECR, and S3 as well.

- **Private DNS**: when it is on, the service's normal hostname, such as `ssm.us-east-1.amazonaws.com`, resolves to the endpoint's private addresses inside the VPC, so applications need no change. It needs the VPC's **DNS resolution** and **DNS hostnames** settings turned on.
- A **security group** on the endpoint must allow HTTPS (port 443) from the clients.
- Interface endpoints are charged **per hour per Availability Zone** and **per gigabyte** processed; check the current pricing page.
- Unlike gateway endpoints, they can be reached from on-premises networks over a VPN or AWS Direct Connect, and from peered VPCs.

For Systems Manager Session Manager in a private subnet with no NAT gateway, create interface endpoints for `ssm`, `ssmmessages` and `ec2messages`.

## Exposing your own service with PrivateLink

**AWS PrivateLink** also lets you offer your own service to other VPCs and accounts. The provider places the service behind a **Network Load Balancer** and creates an **endpoint service**. Consumers create interface endpoints to it. Traffic only flows from consumer to provider, the two VPCs can even have **overlapping CIDR blocks**, and the provider controls which principals may connect and whether each connection needs acceptance.

## VPC peering

A **VPC peering connection** joins two VPCs so their resources talk using private IP addresses, within one account, across accounts and across Regions.

- **Not transitive**: if A peers with B and B with C, A cannot reach C through B. A needs its own peering with C. For many VPCs, use AWS Transit Gateway instead.
- **No overlapping CIDR blocks** between the two VPCs.
- **Routes on both sides**: each VPC's route tables need a route to the other's CIDR with the peering connection as target, and security groups must allow the traffic.
- **No edge-to-edge routing**: a VPC cannot use its peer's internet gateway, NAT gateway or gateway endpoint.
- A cross-account peering must be **accepted** by the other account.

There is no hourly charge for a peering connection; data transfer charges apply, which you should check on the pricing page.

## Restricting S3 to your endpoint

A bucket policy can deny any request that does not arrive through your gateway endpoint, using `aws:SourceVpce`:

```json
{
  "Sid": "OnlyThroughMyEndpoint",
  "Effect": "Deny",
  "Principal": "*",
  "Action": "s3:*",
  "Resource": ["arn:aws:s3:::reports-example", "arn:aws:s3:::reports-example/*"],
  "Condition": {"StringNotEquals": {"aws:SourceVpce": "vpce-0abc123example"}}
}
```

Be careful: this also blocks the console and CloudShell, which do not use your endpoint. Add an exception for an admin role if you need one. Requests through an endpoint carry private addresses, so `aws:SourceIp` conditions with public ranges will not match them.

## Worked example

A private subnet holds application instances with no NAT gateway:

| Need | Solution |
|---|---|
| Read and write objects in S3 | Gateway endpoint for S3, added to the private route tables |
| Session Manager and Run Command | Interface endpoints for `ssm`, `ssmmessages`, `ec2messages` with private DNS |
| Call a payments API in another team's VPC | Interface endpoint to their PrivateLink endpoint service |
| Reach a shared database VPC | VPC peering, with routes and security group rules on both sides |

Create the S3 gateway endpoint from AWS CloudShell:

```bash
aws ec2 create-vpc-endpoint \
  --vpc-id vpc-0abc123example \
  --service-name com.amazonaws.us-east-1.s3 \
  --route-table-ids rtb-0abc123example
```

## Troubleshooting

- **Timeouts to an AWS service through an interface endpoint**: the endpoint's security group does not allow 443 from the client, or private DNS is off and the client resolves the public address, which has no route.
- **S3 access fails through a gateway endpoint**: the private subnet's route table is not associated with the endpoint, the endpoint policy denies the bucket, or the bucket is in another Region.
- **Peering does not work**: a route is missing on one side, the security groups do not allow the peer's range, or you expected transitive routing.
- **AccessDenied on S3** after adding `aws:SourceVpce`: the request came from outside the endpoint.

## Try it

1. In the VPC console, choose **Endpoints > Create endpoint**, search for `s3`, and pick the **Gateway** type.
2. Select your VPC and a route table, then create it.
3. Open the route table and find the new prefix list route.
4. Clean up: select the endpoint and choose **Actions > Delete VPC endpoints**.

## Exam tips

- Gateway endpoints are for S3 and DynamoDB only, use route tables and cost nothing.
- Interface endpoints are ENIs with security groups and private DNS, charged by the hour.
- VPC peering is not transitive and needs non-overlapping CIDRs and routes on both sides.
- PrivateLink exposes a service behind a Network Load Balancer and works with overlapping CIDRs.
- `aws:SourceVpce` in a bucket policy restricts access to one endpoint.

## Key terms

- **Prefix list**: a managed set of CIDR blocks for a service, used as a route destination.
- **Private DNS**: makes the public service name resolve to the endpoint's private addresses.
- **Endpoint service**: a provider's service offered through PrivateLink.
- **Transitive routing**: reaching a third network through a second; peering does not allow it.
- **Endpoint policy**: a resource policy that limits what an endpoint can be used for.
