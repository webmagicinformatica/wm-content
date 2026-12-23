# VPC endpoints and AWS PrivateLink: reach services without the internet

A server in a private subnet reads files from Amazon S3. Without an endpoint, the traffic goes through a NAT gateway to the service's public endpoint, and you pay NAT processing charges for every gigabyte. **VPC endpoints** give private resources a short, private path to AWS services, and **AWS PrivateLink** lets you publish your own services to other VPCs the same way.

## Gateway endpoints

- Support only **Amazon S3** and **Amazon DynamoDB**.
- You attach the endpoint to one or more **route tables**. AWS adds a route whose destination is the service's **prefix list** (a managed list of its address ranges) and whose target is the endpoint (`vpce-...`).
- **No hourly charge and no data processing charge.**
- Work for traffic from the VPC to the service **in the same Region**. They cannot be used from on premises, from a peered VPC or through a Transit Gateway.

## Interface endpoints

- Place an **elastic network interface** with a **private IP address** in each subnet you select (one per AZ for resilience).
- Powered by **AWS PrivateLink**: traffic stays on the AWS network.
- Support many AWS services (for example AWS Systems Manager, AWS Secrets Manager, Amazon SQS, Amazon ECR, and S3), plus services published by other accounts.
- Protected by a **security group** on the endpoint's network interfaces.
- Reachable from on premises over AWS Site-to-Site VPN or AWS Direct Connect, and from peered or Transit Gateway-connected VPCs.
- Charged **per hour for each endpoint in each AZ**, plus **per GB** processed. Check the current AWS PrivateLink pricing page.

## Private DNS

When **private DNS** is enabled on an interface endpoint, the service's normal DNS name (for example `ssm.us-east-1.amazonaws.com`) resolves inside the VPC to the endpoint's private IP addresses. SDKs and the CLI need no changes. The VPC's DNS hostnames and DNS resolution settings must be turned on. Without private DNS, each application must be pointed at the endpoint's own DNS name.

## Controlling access

Endpoints give you control on both sides:

- **Endpoint policy**: a resource policy on the endpoint that limits which principals, actions and resources can be reached through it. For example, allow access only to your organization's buckets, which helps stop data being copied to an outside bucket.
- **Bucket policy with `aws:SourceVpce`**: deny any request that does not arrive through your endpoint.

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "OnlyThroughOurEndpoint",
    "Effect": "Deny",
    "Principal": "*",
    "Action": "s3:*",
    "Resource": ["arn:aws:s3:::example-reports", "arn:aws:s3:::example-reports/*"],
    "Condition": { "StringNotEquals": { "aws:SourceVpce": "vpce-0abc1234def567890" } }
  }]
}
```

Be careful: a deny like this also blocks console access and administrators who are not using the endpoint. Test it on a lab bucket first.

## Publishing your own service with PrivateLink

1. The **provider** puts the service behind a **Network Load Balancer** and creates an **endpoint service**.
2. The provider allows specific accounts or principals, and can require acceptance of each connection request.
3. A **consumer** in another VPC or account creates an **interface endpoint** for the endpoint service name.

Benefits: no VPC peering, no route tables to merge, consumers reach only that service (not the whole provider network), traffic flows only from consumer to provider, and **overlapping CIDR ranges are fine**. This is how many SaaS vendors offer private connectivity.

## Gateway or interface endpoint?

| | Gateway endpoint | Interface endpoint |
|---|---|---|
| Services | S3 and DynamoDB | Many AWS services, partner and your own services |
| How | Route table entry | Network interface with a private IP |
| Cost | No charge | Hourly per AZ, plus per GB |
| From on premises | No | Yes, over VPN or Direct Connect |
| Access control | Endpoint policy | Endpoint policy and security group |

## Worked example

A data team runs batch jobs in private subnets with no NAT gateway. They add an S3 gateway endpoint to the private route tables for bulk data, with an endpoint policy that allows only the company's buckets. The jobs also need AWS Secrets Manager, so they add an interface endpoint for it with private DNS, in two AZs, with a security group allowing HTTPS from the job subnets. The jobs now run with no internet path at all.

## Try it

In the VPC console in `us-east-1`, using a lab VPC:

1. Choose **Endpoints > Create endpoint**, select **AWS services**, search for `s3`, and pick the service of type **Gateway**.
2. Select your lab VPC and a private route table, keep **Full access**, and create it.
3. Open the route table and find the new route to a `pl-...` prefix list.
4. Clean up: select the endpoint and choose **Actions > Delete VPC endpoints**.

## Exam tips

- "Without traversing the internet" or "no NAT gateway" for S3 or DynamoDB points to a gateway endpoint.
- Other AWS services privately, or S3 from on premises, points to an interface endpoint.
- Sharing one service with many VPCs or accounts, especially with overlapping CIDRs, points to a PrivateLink endpoint service behind a Network Load Balancer.
- Restrict a bucket to one VPC endpoint with `aws:SourceVpce` in the bucket policy.

## Key terms

- **Gateway endpoint**: a route-table target for private access to S3 or DynamoDB.
- **Interface endpoint**: a network interface with a private IP that reaches a service through PrivateLink.
- **AWS PrivateLink**: the technology that provides private connectivity to services across VPCs.
- **Endpoint service**: a provider's service exposed through PrivateLink.
- **Prefix list**: a named set of CIDR blocks used in route tables and rules.
