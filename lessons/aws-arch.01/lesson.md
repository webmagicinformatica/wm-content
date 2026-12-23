# Data perimeters on AWS: trusted identities, trusted resources and expected networks

A developer copies a production dataset to an S3 bucket in their personal AWS account "just for a test". Another team's role can read a bucket in your organization from a laptop at home. Both requests can succeed even when every IAM policy looks reasonable, because each policy only answers *who may do what*. A **data perimeter** answers a different question: *may this request cross the boundary of my organization at all?*

## The three perimeter questions

A data perimeter is a set of coarse, preventive guardrails that allow access only when three conditions hold:

| Perimeter | The question | Typical control |
|---|---|---|
| **Identity** | Is the caller one of *my* principals (or an AWS service acting for me)? | Resource control policies (RCPs) and resource-based policies |
| **Resource** | Is the target one of *my* resources? | Service control policies (SCPs) |
| **Network** | Does the request come from *my* networks? | SCPs, RCPs and VPC endpoint policies |

Combine them and data can only flow between your identities and your resources, over your networks.

## The condition keys that make it work

- `aws:PrincipalOrgID`: the organization of the caller.
- `aws:ResourceOrgID`: the organization that owns the resource.
- `aws:SourceVpc` and `aws:SourceVpce`: the VPC or VPC endpoint the request came through.
- `aws:SourceIp`: the public IP address range of the caller.
- `aws:PrincipalIsAWSService` and `aws:ViaAWSService`: true when an AWS service makes the call, or makes it on your behalf. These keys create the **exceptions** a perimeter needs, so that services such as AWS CloudTrail or AWS Backup keep working.

## Where each control lives

- **Service control policies** limit what *your principals* can do. A resource perimeter is an SCP that denies actions on resources whose `aws:ResourceOrgID` is not your organization, so your roles can't write to someone else's bucket.
- **Resource control policies** limit what anyone can do *to your resources*. An identity perimeter is an RCP that denies access to your Amazon S3 buckets, AWS KMS keys, Amazon SQS queues, AWS Secrets Manager secrets and AWS STS role assumptions when the caller's `aws:PrincipalOrgID` is not yours. RCPs support a growing list of services; check the documentation for the current list.
- **VPC endpoint policies** limit what can travel through an endpoint, for example only requests to buckets in your organization.

SCPs and RCPs don't apply to the management account, and they don't restrict service-linked roles. Both only ever take permissions away: you still need allow statements in IAM or resource policies.

## A worked example: an identity perimeter as an RCP

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "EnforceOrgIdentities",
    "Effect": "Deny",
    "Principal": "*",
    "Action": ["s3:*", "sqs:*", "kms:*", "secretsmanager:*", "sts:AssumeRole"],
    "Resource": "*",
    "Condition": {
      "StringNotEqualsIfExists": { "aws:PrincipalOrgID": "o-exampleorgid" },
      "BoolIfExists": { "aws:PrincipalIsAWSService": "false" }
    }
  }]
}
```

Read it as: deny any caller from outside the organization, unless the caller is an AWS service principal. Attach it to an OU and every S3 bucket in those accounts gets the same protection, even if someone writes a careless bucket policy. A partner who genuinely needs access gets a narrow, reviewed exception, for example their account ID added with `aws:PrincipalAccount`.

## Finding what would break, and what is already open

**IAM Access Analyzer** is how you test and monitor a perimeter:

- **External access findings** list resources (buckets, roles, keys, queues and more) that are shared outside your zone of trust, which can be your account or your whole organization.
- **Unused access findings** list unused roles, access keys and permissions, so you can shrink policies before you tighten the perimeter.
- **Policy checks** validate a policy before you deploy it.

## Application access without a VPN

The network perimeter also covers people. **AWS Verified Access** gives users access to internal applications without a VPN. Each request is evaluated against policies that use the user's identity (from IAM Identity Center or another identity provider) and the device's security posture.

## Rolling out safely

1. Start in a sandbox OU and run the policy in a test account.
2. Use CloudTrail and Access Analyzer to find legitimate access the policy would block.
3. Add narrow exceptions with conditions, not long allow lists.
4. Widen the OU scope one step at a time.

## Try it

1. In the IAM console, open **Access Analyzer** and create an analyzer for external access with your account as the zone of trust (this analyzer type has no charge).
2. Create a test S3 bucket and add a bucket policy that allows `s3:GetObject` to the example account `111122223333`.
3. Wait a few minutes and find the new **active** finding for the bucket.
4. Clean up: delete the bucket policy and the bucket, and archive or wait for the finding to resolve.

## Exam tips

- "Only principals from our organization may access our data, whatever the bucket policy says": an **RCP** with `aws:PrincipalOrgID`.
- "Our roles must never write to buckets outside the organization": an **SCP** with `aws:ResourceOrgID`.
- "Access only through our VPC endpoints": `aws:SourceVpce` or `aws:SourceVpc` conditions, plus **VPC endpoint policies**.
- Remember the AWS service exceptions (`aws:PrincipalIsAWSService`, `aws:ViaAWSService`), or you break logging and backups.
- Access without a VPN, based on identity and device: **AWS Verified Access**.

## Key terms

- **Data perimeter:** preventive guardrails that keep data flowing only between trusted identities, trusted resources and expected networks.
- **Resource control policy (RCP):** an AWS Organizations policy that sets the maximum permissions on resources in member accounts.
- **Zone of trust:** the account or organization that IAM Access Analyzer treats as internal.
