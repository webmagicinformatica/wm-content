# Troubleshooting deployments: subnet sizing, IP addresses, quotas and permissions

Most failed deployments on AWS come from a short list of causes: not enough IP addresses, a service quota, missing permissions, or a resource that doesn't exist where you asked for it. The error message almost always says which. This lesson gives you the list and a calm method.

## Subnet sizing and IP addresses

Every subnet loses **five addresses** to AWS: the network address, the VPC router (+1), the DNS server (+2), one reserved for future use (+3), and the last address. So:

| Subnet | Total | Usable |
|---|---|---|
| /28 | 16 | 11 |
| /26 | 64 | 59 |
| /24 | 256 | 251 |

What consumes addresses:

- **EC2 instances**, one per network interface (more with secondary IPs).
- **Auto Scaling** during an instance refresh or scale-out, when old and new instances run together.
- **Load balancers**, which need free addresses in each subnet to scale (at least 8 free for an ALB).
- **Lambda functions in a VPC** use Hyperplane network interfaces, shared per subnet and security group combination, which still take addresses.
- **Amazon EKS** with the VPC CNI gives **every pod** a VPC address, so pods exhaust subnets quickly; prefix delegation or extra CIDR ranges help.
- Interface VPC endpoints, NAT gateways, RDS instances and more.

Signs of exhaustion: `InsufficientFreeAddressesInSubnet`, Auto Scaling activities that fail in one subnet, pods stuck pending. Fixes: launch into more or larger subnets, add a **secondary CIDR** to the VPC and create new subnets (existing subnets can't be resized), or clean up unused interfaces.

**Amazon VPC IP Address Manager (IPAM)** plans, allocates and monitors IP space across accounts and Regions, and can alert when a pool or subnet is running out.

## Service Quotas

Every account has quotas (limits) per Region, such as the number of vCPUs for running On-Demand instances of a family, Elastic IP addresses, VPCs or load balancers.

- **Service Quotas** console shows applied quotas and current usage for many services, and lets you **request increases**.
- Many quotas publish **usage metrics** to CloudWatch, so you can **alarm** at, say, 80% of a quota before it blocks a deployment.
- In AWS Organizations, **quota request templates** apply increases to new accounts automatically.
- Trusted Advisor also flags quotas close to their limit.

Don't confuse two errors:

| Error | Meaning | Fix |
|---|---|---|
| `VcpuLimitExceeded`, `LimitExceeded` | **your account's quota** is reached | request a quota increase, or clean up |
| `InsufficientInstanceCapacity` | **AWS** has no capacity for that type in that Availability Zone right now | try another type or zone, retry later, or use a Capacity Reservation |

## Permissions

- The **deploying identity** (a user, a pipeline role, or a CloudFormation service role) needs permission for every API call the deployment makes.
- **iam:PassRole**: attaching a role to a service (an instance profile, a Lambda execution role, an ECS task role) requires permission to pass that role.
- **Service-linked roles** must exist (for example for Auto Scaling or Elastic Load Balancing); they are usually created automatically on first use, if the caller may create them.
- **KMS key policies**: launching instances with EBS volumes encrypted by a customer managed key needs the key policy (or a grant) to allow the user or the **Auto Scaling service-linked role**. Without it, instances terminate right after launch with a key-related error.
- Read **AccessDenied** messages closely: they name the action and often whether an SCP, permissions boundary or resource policy denied it. **CloudTrail** shows the failed call's `errorCode` and identity.

## Launch failures

- **AMI not found**: AMI IDs are per Region; use the right ID or a Parameter Store public parameter.
- **Architecture mismatch**: an `arm64` AMI on an x86 instance type (or the reverse).
- **Instance type not offered** in that Availability Zone: check with `aws ec2 describe-instance-type-offerings --location-type availability-zone`.
- **Security group or subnet in a different VPC** from the one the template expects.

## CloudFormation and other tools

Stack events give the first failing resource and its status reason; CloudTrail gives the underlying API error. For CDK and Terraform, the same causes apply: the error text usually names the quota, permission or resource.

## A calm method

1. **Read the error** in full: the code and message usually name the cause.
2. **Find the resource** and Region it was trying to create.
3. Check **identity**: who made the call, and do they (and any role they pass) have the permissions? Check CloudTrail.
4. Check **network**: are there free IP addresses, are the subnets and security groups in the right VPC, and is there a route to what it needs?
5. Check **quota**: is the account at a Service Quotas limit, or is it AWS capacity?
6. Fix, retry, and add an alarm or check so it doesn't happen again.

## Try it

1. In **VPC > Subnets**, add the **Available IPv4 addresses** column and look for small numbers.
2. In **Service Quotas > AWS services > Amazon EC2**, find **Running On-Demand Standard instances** and compare the quota with usage.
3. Create a CloudWatch alarm on that quota's usage at 80%.

## Exam tips

- Five reserved addresses per subnet; a /28 has 11 usable.
- Subnets can't grow: add a secondary CIDR and new subnets.
- Quota error: request an increase. `InsufficientInstanceCapacity`: change type or zone.
- Encrypted EBS with a customer managed key in Auto Scaling: the service-linked role needs key access.
- Attaching a role: `iam:PassRole`.

## Key terms

- **Service quota**: a per-account, per-Region limit.
- **Secondary CIDR**: an extra IP range added to a VPC.
- **IPAM**: AWS's IP address planning and monitoring service.
- **iam:PassRole**: permission to hand a role to a service.
