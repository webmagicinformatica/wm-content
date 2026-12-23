# Private access to AWS services: VPC endpoints, PrivateLink and endpoint policies

Your application servers sit in private subnets with no internet access. Yet they need to read objects from Amazon S3 and decrypt data with AWS KMS. One option is a NAT gateway, which sends that traffic out towards the public service endpoints. A security reviewer asks two questions: can the traffic stay inside the AWS network instead, and can the bucket refuse any request that doesn't come from your VPC? VPC endpoints answer both.

## Two kinds of VPC endpoint

| | Gateway endpoint | Interface endpoint |
|---|---|---|
| Services | Amazon S3 and Amazon DynamoDB only | Most AWS services (KMS, Secrets Manager, STS, SQS, S3 and many more) and partner services |
| How it works | A route in your route tables to the service's prefix list | An elastic network interface (ENI) with a private IP address in your subnets, powered by **AWS PrivateLink** |
| Security groups | No | Yes, on the endpoint's network interfaces |
| Reachable from on premises or peered VPCs | No | Yes, over VPN or AWS Direct Connect |
| Cost | No charge | Charged per hour and per GB processed; check the pricing page |

For S3 traffic from inside the VPC, a gateway endpoint is usually the cheapest choice. Use an S3 interface endpoint when on-premises networks must reach S3 privately.

## Private DNS for interface endpoints

With **private DNS** enabled on an interface endpoint, the service's normal name, such as `kms.us-east-1.amazonaws.com`, resolves to the endpoint's private IP addresses inside your VPC. Your code and SDKs don't change. The VPC needs the `enableDnsSupport` and `enableDnsHostnames` attributes turned on.

## Endpoint policies

An **endpoint policy** is a resource-based policy attached to the endpoint. It limits what can be done *through* that endpoint: which principals, actions and resources. The default policy allows full access.

Example: allow only reads and writes to your own bucket through the S3 gateway endpoint, so a compromised instance can't copy data to an attacker's bucket:

```json
{
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": "*",
      "Action": ["s3:GetObject", "s3:PutObject"],
      "Resource": "arn:aws:s3:::amzn-s3-demo-app-data/*"
    }
  ]
}
```

An endpoint policy never grants permissions on its own. The caller still needs IAM permissions, and the bucket policy must still allow it.

## Requiring access through an endpoint

The other direction is to make the **resource** refuse traffic that didn't come through your endpoint or VPC. Two condition keys appear on requests that pass through a VPC endpoint:

- **`aws:SourceVpce`**: the ID of the endpoint, for example `vpce-1a2b3c4d`.
- **`aws:SourceVpc`**: the ID of the VPC, for example `vpc-111bbb22`.

A bucket policy statement that denies object reads unless the request came through one endpoint:

```json
{
  "Sid": "DenyUnlessFromEndpoint",
  "Effect": "Deny",
  "Principal": "*",
  "Action": "s3:GetObject",
  "Resource": "arn:aws:s3:::amzn-s3-demo-app-data/*",
  "Condition": { "StringNotEquals": { "aws:SourceVpce": "vpce-1a2b3c4d" } }
}
```

Be careful: this also denies the console, CloudShell and your administrators, because their requests don't pass through that endpoint. Add an exception, for example `aws:PrincipalArn` for an administrator role, before you use such a policy on a real bucket. Also, `aws:SourceIp` doesn't work for endpoint traffic, because the requests use private addresses; use `aws:SourceVpce`, `aws:SourceVpc` or `aws:VpcSourceIp` instead.

## Endpoint policy or resource policy

- **Endpoint policy**: controls what your network can reach through the endpoint. It protects against data leaving to resources you don't own.
- **Resource policy with `aws:SourceVpce`**: controls where requests to your resource may come from. It protects against access from outside your network, even with valid credentials.

Strong designs use both: a data perimeter.

## Exposing your own service with PrivateLink

PrivateLink also works for your own services. You put a **Network Load Balancer** in front of your application and create a **VPC endpoint service**. Consumers in other VPCs and accounts create **interface endpoints** to it.

- Traffic is one-way: consumers can reach your service, but you can't reach into their VPC.
- VPC CIDR ranges can overlap, because no routing between the VPCs is needed.
- You control who can connect with **allowed principals**, and you can require **acceptance** of each connection request.

## Private access for people

Endpoints connect workloads to services. For people:

- **AWS Client VPN** gives users a managed VPN connection into the VPC.
- **AWS Verified Access** gives users access to specific internal applications without a VPN, checking their identity and device on every request against policies you write.

## Worked example

Private application servers need S3 and KMS without internet access.

1. Create an S3 **gateway endpoint** for the private route tables, with an endpoint policy that allows only the app bucket.
2. Create a KMS **interface endpoint** in two private subnets, with private DNS and a security group allowing HTTPS from the app servers.
3. Add a bucket policy that denies `s3:GetObject` unless `aws:SourceVpce` is the gateway endpoint, with an exception for the administrator role.
4. Remove the NAT gateway route if nothing else needs it.

```bash
aws ec2 create-vpc-endpoint --vpc-id vpc-111bbb22 \
  --service-name com.amazonaws.us-east-1.s3 \
  --route-table-ids rtb-0a1b2c3d4e5f60789
```

## Try it

1. In AWS CloudShell (us-east-1), run `aws ec2 describe-vpc-endpoint-services --query 'ServiceNames' --output text | tr '\t' '\n' | grep -E 's3|kms'` to see the endpoint service names for S3 and KMS.
2. Run `aws ec2 describe-vpc-endpoints --query 'VpcEndpoints[].{id:VpcEndpointId,type:VpcEndpointType,service:ServiceName}'` to list any endpoints you have.
3. Nothing to clean up; these commands only read.

## Exam tips

- Private S3 or DynamoDB access from the VPC at the lowest cost: a **gateway endpoint**. From on premises: an **interface endpoint**.
- "Prevent instances from copying data to other buckets": an **endpoint policy**. "Bucket only reachable from our VPC": a bucket policy with **`aws:SourceVpce`** or **`aws:SourceVpc`**.
- `aws:SourceIp` doesn't match traffic through a VPC endpoint.
- Sharing a service with many VPCs that have overlapping CIDRs: **PrivateLink** with an NLB, not peering.
- Interface endpoints need a **security group** that allows HTTPS from the clients.

## Key terms

- **Gateway endpoint**: a route-table target for S3 or DynamoDB.
- **Interface endpoint**: a network interface with a private IP that reaches a service through PrivateLink.
- **Endpoint policy**: a policy that limits what can be done through an endpoint.
- **Endpoint service**: your own service published through PrivateLink.
