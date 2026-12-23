# Data classification on AWS: tags, Amazon Macie and data perimeters

A team exports customer records to an S3 bucket "just for a day" to test a report. Six months later the bucket is still there, and nobody remembers it holds names and phone numbers. Data classification stops this: every piece of data gets a sensitivity label, the label decides the controls, and a service checks for data that slipped through.

## A classification scheme

Start with a short scheme that people can apply without a meeting. Four levels are common:

| Level | Example | Typical controls |
|---|---|---|
| Public | Marketing images | Can be shared openly |
| Internal | Runbooks, internal reports | Organization only, encrypted |
| Confidential | Customer records | Named roles, SSE-KMS, access logging |
| Restricted | Payment or health data | Strictest access, customer managed keys, monitoring |

On AWS the label is usually a **tag**, for example `data-classification=confidential`, on the bucket, table, volume or database. Tags are useful because IAM, AWS Organizations and AWS Config can all read them.

## Enforcing the scheme

A tag nobody checks is only a suggestion. Four tools turn it into a rule:

- **Tag policies** (AWS Organizations) define allowed keys and values, such as `data-classification` with only the four levels, and can prevent non-compliant tagging operations for the resource types you list.
- **Service control policies** can require a tag when a resource is created. This statement denies launching instances without the tag:

```json
{
  "Effect": "Deny",
  "Action": "ec2:RunInstances",
  "Resource": "arn:aws:ec2:*:*:instance/*",
  "Condition": {"Null": {"aws:RequestTag/data-classification": "true"}}
}
```

- **Attribute-based access control (ABAC)** compares tags on the caller and the resource, for example allow access only when `aws:ResourceTag/data-classification` matches a tag the role carries.
- **AWS Config rules** such as `required-tags` report resources that are missing the tag, continuously and across accounts.

## Amazon Macie

Labels depend on people, and people forget. **Amazon Macie** checks Amazon S3 for you. It uses machine learning and pattern matching to find **sensitive data** such as names, addresses, credit card numbers, passport numbers and credentials.

- **Managed data identifiers** are built-in detectors for common types of personal and financial data and credentials. **Custom data identifiers** use your own regular expressions, such as an employee ID format.
- **Automated sensitive data discovery** samples objects across your buckets continuously and builds a sensitivity score for each bucket.
- **Sensitive data discovery jobs** scan chosen buckets in depth, once or on a schedule.
- Macie also reports bucket **posture**: buckets that are public, shared with other accounts or unencrypted.

Macie produces **policy findings** (a bucket setting became less secure) and **sensitive data findings** (an object contains sensitive data). Findings go to **Amazon EventBridge** and **AWS Security Hub**. Enable Macie across an organization with a delegated administrator account. Macie scans S3 only.

## S3 Block Public Access

**S3 Block Public Access** overrides any bucket policy or ACL that would make data public. It has four settings and can be set for the whole account or per bucket; S3 applies the most restrictive combination of the two. New buckets have it turned on by default. Keep it on at account level unless a specific bucket must serve public content, and prefer Amazon CloudFront with origin access control for that.

## Data perimeters

A **data perimeter** says: only trusted identities, from trusted networks, reach trusted resources. Condition keys build it:

- `aws:PrincipalOrgID` in bucket policies: only principals from your organization.
- `aws:ResourceOrgID` in identity policies or SCPs: your people can only write to buckets your organization owns.
- `aws:SourceVpce` or `aws:SourceVpc`: only through your VPC endpoints.
- **Resource control policies (RCPs)** in AWS Organizations apply such rules to resources across accounts.

## Acting on a Macie finding

A Macie finding reports `SensitiveData:S3Object/Personal` in a bucket tagged `internal`. A good response:

1. Confirm the finding and identify the owner from tags or CloudTrail.
2. Restrict access straight away: check Block Public Access and the bucket policy.
3. Move the data to a bucket with the right controls, or delete it if it should not exist.
4. Correct the tag to `confidential` so the right controls apply from now on.
5. Automate: an EventBridge rule on Macie findings of high severity notifies the data owner through Amazon SNS.

Classification is not a one-time project. Data changes, so keep automated discovery running and review findings regularly.

## Try it

1. In the S3 console, open **Block Public Access settings for this account** and confirm all four settings are on.
2. Open **Amazon Macie** and choose **Get started** to see the free trial terms (check the current pricing page), or read the **Summary** if Macie is already on.
3. Add the tag `data-classification=internal` to a test bucket under **Properties > Tags**.
4. Clean up: remove the test tag, and disable Macie under **Settings** if you enabled it only to look.

## Exam tips

- Macie finds sensitive data (PII, financial data, credentials) in S3 only.
- Enforce tags with tag policies, SCP conditions on `aws:RequestTag`, and Config rules such as `required-tags`.
- Macie findings flow to EventBridge and Security Hub for automation.
- S3 Block Public Access at account level overrides bucket policies and ACLs.
- `aws:PrincipalOrgID` keeps a bucket inside your organization.

## Key terms

- **Data classification**: labelling data by sensitivity so the right controls apply.
- **Managed data identifier**: a built-in Macie detector for a type of sensitive data.
- **ABAC**: access decisions based on tags of the caller and the resource.
- **Data perimeter**: controls that keep data among trusted identities, networks and resources.
- **Policy finding**: a Macie report that a bucket became less secure.
