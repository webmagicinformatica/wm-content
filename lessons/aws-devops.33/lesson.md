# Detecting security events: exposed access keys, public buckets, drift and anomalous API activity

A developer pushes a configuration file to a public Git repository, and an AWS access key goes with it. Within minutes, someone starts calling APIs with that key from an unfamiliar network. The same week, another team opens a bucket to the internet, a load balancer still accepts plain HTTP, and someone edits a security group by hand in a stack that CloudFormation manages. Each of these is a common cloud security threat, and each has an AWS service that detects it. Your job is to know which service catches which threat, and to route every detection to an alert or a fix.

## Exposed access keys

When AWS finds an access key exposed in a public place, it acts on your behalf:

- It attaches an AWS managed **quarantine policy** (the `AWSCompromisedKeyQuarantine` family; newer versions carry a version suffix) to the IAM user, which denies the riskiest actions.
- It sends an **AWS Health** event and an email to the account contacts.

**Amazon GuardDuty** also detects credential misuse, for example API calls with an instance's credentials from outside AWS, or calls from known malicious IP addresses.

Respond in this order:

1. **Deactivate** the key (and create a new one for the legitimate user if needed).
2. Check **CloudTrail** for everything the key did since it was exposed, and undo or contain it.
3. **Rotate** any other secrets that might be affected, then delete the old key.
4. Remove the quarantine policy only once you are sure the user is safe.

Prefer short-lived credentials (IAM roles, IAM Identity Center) so there are fewer long-term keys to leak.

## Public or unencrypted S3 buckets

- **S3 Block Public Access** at the **account level** stops buckets from becoming public, whatever their policies say. New buckets have it on by default.
- **AWS Config rules** such as `s3-bucket-public-read-prohibited` and **Security Hub controls** flag buckets that allow public access.
- **IAM Access Analyzer for S3** shows buckets shared publicly or with other accounts.
- **Amazon Macie** finds sensitive data, such as personal information, in buckets and reports buckets that are public or unencrypted.

S3 encrypts new objects by default, so "encryption disabled" findings today usually mean a bucket does not use the encryption your policy requires, such as SSE-KMS with your own key.

## Insecure web traffic

Typical problems are load balancer listeners on plain **HTTP** with no redirect to HTTPS, listeners using **old TLS security policies**, and bucket policies that do not deny requests without TLS (the `aws:SecureTransport` condition). Config rules such as `alb-http-to-https-redirection-check` and `s3-bucket-ssl-requests-only`, and the matching Security Hub controls, flag them.

## Drift from the intended configuration

Manual changes to managed resources are both a reliability and a security risk.

- **CloudFormation drift detection** compares a stack's resources with its template and shows which properties changed.
- **AWS Config configuration history** shows every recorded change to a resource, and CloudTrail shows who made it.

## Anomalous API activity

- **GuardDuty** anomaly findings flag unusual behaviour, such as API calls from a new location or an unusual pattern of discovery calls.
- **CloudTrail Insights** detects unusual **API call volumes** and **error rates** compared with your account's normal baseline, for example a sudden burst of `AccessDenied` errors.
- **Root user activity** should be rare. An EventBridge rule on CloudTrail events from the root user alerts you whenever it signs in or calls an API.

```json
{
  "detail-type": ["AWS Console Sign In via CloudTrail", "AWS API Call via CloudTrail"],
  "detail": {
    "userIdentity": { "type": ["Root"] }
  }
}
```

## Unexpected network traffic

**VPC Flow Logs** record accepted and rejected traffic. Query them with **Amazon Athena** to investigate, or use **CloudWatch Contributor Insights** to rank the top talkers, for example an instance suddenly sending large volumes to an unknown address.

## Alerting paths

GuardDuty, Security Hub, AWS Health and CloudTrail all send events to **Amazon EventBridge**. Rules route them to **Amazon SNS** for email, to chat channels, or to automation such as a Lambda function or Systems Manager runbook.

```json
{
  "source": ["aws.guardduty"],
  "detail-type": ["GuardDuty Finding"],
  "detail": { "severity": [{ "numeric": [">=", 7] }] }
}
```

## A worked example

A security team maps each threat to a detector and an alert. Leaked keys: GuardDuty findings and AWS Health events, routed to the on-call channel and a runbook that deactivates the key. Public buckets: account-level Block Public Access plus a Config rule. HTTP traffic: Security Hub controls. Drift: scheduled drift detection on production stacks. Unusual API activity: CloudTrail Insights and the root user rule. Every path ends in EventBridge.

## Try it

1. In the S3 console, open **Block Public Access settings for this account** and confirm that all four settings are on.
2. In EventBridge, create a rule with the root user pattern above and an SNS topic with your email as the target.
3. Sign in as the root user once (only if your organization allows it) and check for the email.
4. Clean up: delete the rule and the SNS topic.

## Exam tips

- A leaked key: **deactivate it**, check **CloudTrail**, rotate; AWS may already have attached a **quarantine policy**.
- Unusual API call rates or error rates: **CloudTrail Insights**; unusual behaviour and malicious IPs: **GuardDuty**.
- Prevent public buckets across an account: **account-level S3 Block Public Access**.
- Manual changes to stack resources: **CloudFormation drift detection**.
- Alert on root user activity: an **EventBridge rule on CloudTrail events** with `userIdentity.type` of `Root`.

## Key terms

- **Quarantine policy**: an AWS managed policy attached to a user whose key was exposed.
- **CloudTrail Insights**: detection of unusual API call volumes and error rates.
- **Drift**: a difference between a stack's template and its real resources.
- **Block Public Access**: S3 settings that override policies allowing public access.
