# Amazon GuardDuty: threat detection, protection plans and runtime monitoring

At two in the morning, an access key that normally calls a handful of APIs from one office starts listing every bucket in the account from an address it has never used before. Ten minutes later, an EC2 instance begins talking to a known cryptocurrency mining pool. Nobody wrote a rule for either event. Amazon GuardDuty is the service that notices this kind of behaviour for you.

## What GuardDuty is

GuardDuty is a managed threat detection service. It reads logs and events from your account, compares them with threat intelligence (lists of known bad IP addresses and domains) and with machine learning models of normal behaviour, and raises a **finding** when something looks malicious.

You turn it on per account and per Region, with nothing to install.

## The foundational data sources

When you enable GuardDuty, it starts analysing three sources straight away:

- **AWS CloudTrail management events**: API calls such as `RunInstances` or `PutBucketPolicy`.
- **VPC Flow Logs**: network traffic metadata for your EC2 instances.
- **DNS query logs**: the DNS lookups your instances make through the Amazon-provided resolver.

You do **not** need to turn on a trail, flow logs or DNS query logging yourself. GuardDuty reads its own independent copy of these streams. It doesn't change your own logging, and it doesn't keep the raw logs for you to search. If you want the logs for your own investigations, you still configure CloudTrail and flow logs separately.

## Protection plans

On top of the foundation, you can turn on **protection plans** for more data:

| Plan | What it watches |
|---|---|
| S3 Protection | CloudTrail data events for S3, such as unusual `GetObject` patterns |
| EKS Protection | Amazon EKS audit logs (Kubernetes API activity) |
| Runtime Monitoring | Operating system activity (processes, files, network) on EKS, ECS (including AWS Fargate) and EC2, through a GuardDuty security agent |
| Malware Protection for EC2 | Scans the EBS volumes of an instance when a finding suggests malware, or on demand, without an agent |
| Malware Protection for S3 | Scans newly uploaded objects in the buckets you choose |
| RDS Protection | Login activity on supported Amazon Aurora and Amazon RDS databases |
| Lambda Protection | Network activity from your Lambda functions |

Runtime Monitoring is the one that sees *inside* a workload: a reverse shell, a process that changes its own permissions, a miner started in a container. EKS Protection sees only the Kubernetes API, not what runs inside the pods.

## Extended Threat Detection

Single findings can look harmless on their own. **Extended Threat Detection** correlates events and findings across data sources and over time, and raises an **attack sequence** finding when they form a multi-stage attack, for example credential theft followed by data exfiltration from S3. These findings are usually rated **Critical**. It is on by default when GuardDuty is enabled; check the documentation for which resource types it currently covers.

## Reading a finding

A finding type follows the pattern `ThreatPurpose:ResourceType/ThreatFamily.DetectionMechanism`. The first part, the **threat purpose**, tells you what the attacker is trying to do:

- `Recon:EC2/PortProbeUnprotectedPort`: someone is probing an open port.
- `UnauthorizedAccess:IAMUser/InstanceCredentialExfiltration.OutsideAWS`: instance role credentials are being used from outside AWS.
- `CryptoCurrency:EC2/BitcoinTool.B`: an instance is talking to a known mining pool.

Severity is a number from 1 to 10, shown as **Low**, **Medium**, **High** or **Critical**. Each finding includes the resource, the actor and the evidence. GuardDuty keeps findings for 90 days, so export them to S3 or send them to AWS Security Hub if you need them longer.

## Tuning: lists, suppression and samples

- **Trusted IP lists**: addresses you trust, such as your office range. GuardDuty doesn't generate findings for traffic from them.
- **Threat lists**: your own lists of known bad addresses. Traffic to or from them generates findings.
- **Suppression rules**: filter criteria that archive matching findings automatically, for example a known vulnerability scanner. You can't switch off a finding type, so suppression is how you remove expected noise. Suppressed findings are not sent on to EventBridge or Security Hub.
- **Sample findings**: one click creates an example of each finding type, marked `[SAMPLE]`, so you can test dashboards and alerts.

## Many accounts and cost

In AWS Organizations, the management account names a **delegated administrator** account for GuardDuty. That account can enable GuardDuty and protection plans for every member account automatically, and sees all findings in one place.

Each account gets a **30-day free trial** per Region, and each protection plan has its own trial when you first turn it on. After that, you pay by volume: events and log gigabytes analysed, plus each plan's own unit (for example, scanned data). The **Usage** page estimates your monthly cost during the trial. Check the current pricing page for rates.

## Worked example

Find high-severity findings in one Region from AWS CloudShell:

```bash
DETECTOR=$(aws guardduty list-detectors --query 'DetectorIds[0]' --output text)

aws guardduty list-findings --detector-id "$DETECTOR" \
  --finding-criteria '{"Criterion":{"severity":{"Gte":7}}}'
```

The first command returns the detector ID for the Region. The second returns the IDs of findings with severity 7 or more. Pass them to `aws guardduty get-findings` to see the details.

## Try it

GuardDuty starts a 30-day free trial in a new account. Note the end date on the **Usage** page.

1. Open the GuardDuty console in US East (N. Virginia) and choose **Get started**, then **Enable GuardDuty**.
2. Go to **Settings** and choose **Generate sample findings**.
3. Open **Findings**, and filter by **Severity: High**. Open one and read the threat purpose, the resource and the actor.
4. Clean up: to stop charges, go to **Settings** and choose **Suspend GuardDuty** (keeps findings) or **Disable GuardDuty** (deletes findings and settings).

## Exam tips

- "Detect compromised instances or credentials with the least effort" usually means GuardDuty. You don't enable flow logs or a trail first.
- Malware inside a running container or instance: Runtime Monitoring or Malware Protection, not EKS Protection.
- To quiet expected findings, use a suppression rule or a trusted IP list; you can't disable a finding type.
- Multi-account: a delegated administrator with auto-enable, in every Region in use.
- GuardDuty detects; it does not block. Pair it with EventBridge for automated response.

## Key terms

- **Finding**: a record of a potential threat, with type, severity, resource and evidence.
- **Protection plan**: an optional GuardDuty feature that adds a data source or scanning.
- **Attack sequence**: an Extended Threat Detection finding that links several steps of one attack.
- **Suppression rule**: a filter that auto-archives matching findings.
- **Delegated administrator**: the member account that manages GuardDuty for an organization.
