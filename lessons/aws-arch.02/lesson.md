# Compliance by design: data residency, sovereignty, audit trails and evidence

A bank asks you three questions about a new platform: *Can customer data ever leave the country? Who controls the encryption keys? And when the auditor arrives, how do we prove all of it?* If the answers depend on everyone remembering the rules, they will fail. Compliance by design means the architecture enforces the rules with **preventive controls** and proves them with **detective controls** and **evidence**.

## Start with the risks: threat modeling

Before you choose controls, find what can go wrong. **Threat modeling** works on a data-flow diagram of the system: where data enters, where it is stored, which trust boundaries it crosses. A common method is **STRIDE**: spoofing, tampering, repudiation, information disclosure, denial of service and elevation of privilege. For each threat you record a mitigation and the control that implements it. AWS publishes an open-source tool, **Threat Composer**, to capture threats and mitigations in a structured way. The output is a list of risks that the rest of the design must answer.

## Data residency: keep data in approved Regions

Residency rules say where data may be stored and processed.

- **Deploy only to approved Regions.** An SCP denies requests when `aws:RequestedRegion` is not in the approved list. Global services such as IAM, AWS Organizations, Amazon Route 53 and Amazon CloudFront are exempted with `NotAction`, because their requests are recorded in us-east-1.
- **AWS Control Tower** offers a Region deny control that does the same for a whole landing zone.
- **Control replication.** Amazon S3 replication rules, AWS Backup copy rules, Amazon DynamoDB global tables and Amazon Aurora Global Database can all copy data to other Regions. Allow them only between approved Regions, and deny the APIs that create cross-border copies.
- **AI services too.** Cross-Region inference in Amazon Bedrock can process a request in another Region within a geography. If processing must stay in one Region, call models in that Region without a cross-Region inference profile.

```json
{
  "Effect": "Deny",
  "NotAction": ["iam:*", "organizations:*", "route53:*", "cloudfront:*", "sts:*", "support:*"],
  "Resource": "*",
  "Condition": {"StringNotEquals": {"aws:RequestedRegion": ["eu-central-1", "eu-west-1"]}}
}
```

## Sovereignty: control over access to the data

Sovereignty goes further than location: the customer must control who can read the data. On AWS the main lever is encryption with keys you control.

- **AWS KMS customer managed keys** with key policies that only your roles can use.
- **External key stores** keep the key material in a key manager outside AWS. If you withdraw access, AWS can't decrypt the data.
- **AWS CloudHSM** when a regulation requires a dedicated, single-tenant hardware security module.

## Audit trails that can't be quietly changed

- An **organization trail** in AWS CloudTrail records API activity from every account into a **log archive account** that workload teams can't modify.
- Turn on **log file integrity validation**, and store the logs in Amazon S3 with **Object Lock** so nobody can delete them during the retention period.
- Use **CloudTrail Lake** or Amazon Athena to query who did what.
- For AI workloads, CloudTrail records control-plane calls, and **Amazon Bedrock model invocation logging** records the prompts and responses to Amazon CloudWatch Logs or Amazon S3. Treat those logs as sensitive data: they can contain personal information.

## Evidence for the auditor

| Need | Service |
|---|---|
| AWS's own compliance reports and agreements (for example ISO and SOC reports) | **AWS Artifact** |
| Continuous collection of evidence from your accounts against a framework | **AWS Audit Manager** |
| Rules that check configuration continuously, grouped by standard | **AWS Config** conformance packs |
| Security posture against standards | **AWS Security Hub CSPM** |

## A worked example

A health insurer must keep member data in two EU Regions, control its own keys and prove both every quarter. The design: an SCP with the Region list on every OU; customer managed KMS keys per data domain; S3 replication only from eu-central-1 to eu-west-1; an organization trail to a locked log archive; a Config conformance pack that flags unencrypted storage; and Audit Manager collecting the evidence, with AWS Artifact supplying AWS's own reports.

## Try it

1. In the AWS Artifact console, open **Reports** and search for an AWS SOC report. Read its description (downloading may require accepting terms).
2. In the CloudTrail console, open your trail (or create one) and check that **Log file validation** is enabled.
3. Nothing to clean up if you only looked; if you created a trail for this, delete it and its bucket afterwards.

## Exam tips

- "Data must never be stored outside approved Regions": an **SCP on `aws:RequestedRegion`** or the Control Tower Region deny control, with exceptions for global services.
- "We must control the keys, even against the provider": customer managed keys, **external key stores**, or CloudHSM.
- Tamper-proof logs: organization trail, separate log archive account, **Object Lock**, integrity validation.
- "Download AWS's compliance report": **AWS Artifact**. "Collect our evidence continuously": **AWS Audit Manager**.

## Key terms

- **Data residency:** where data is stored and processed.
- **Data sovereignty:** control over who can access data, under which laws.
- **Preventive control:** stops a non-compliant action; **detective control:** finds it afterwards.
- **STRIDE:** a threat modeling checklist of six threat types.
