# Final review: detection, incident response and infrastructure security (Domains 1 to 3)

Detection (16%), Incident Response (14%) and Infrastructure Security (18%) together make up almost half of the scored content. This review is a one-page cheat sheet: the facts that come up again and again, and the traps that catch people who know the services but read too fast.

## Domain 1: Detection

**Logging sources and where they go**

- **CloudTrail**: Event history keeps 90 days of management events per Region, free. For more, use a **trail** (an organization trail, multi-Region, to an S3 bucket in a log archive account) queried with Athena. **CloudTrail Lake** is still in the exam guide but closed to new customers since 31 May 2026. Data events (such as S3 object reads) are off by default. Protect logs with log file validation, SSE-KMS, a tight bucket policy and Object Lock.
- **VPC Flow Logs**: metadata about IP traffic at VPC, subnet or interface level, to CloudWatch Logs, S3 or Firehose. No packet contents.
- **Route 53 Resolver query logs**: which resource looked up which domain.
- **CloudWatch Logs**: the CloudWatch agent on EC2 needs an instance role with `CloudWatchAgentServerPolicy`.
- **Security Lake**: CloudTrail, flow logs, Route 53, Security Hub findings and third-party data in your S3, normalised to **OCSF**.

**Detection services**

- **GuardDuty** reads CloudTrail management events, VPC Flow Logs and DNS logs from its own feeds; you don't turn those logs on for it. Protection plans add S3, EKS, Runtime Monitoring, Malware Protection, RDS and Lambda coverage. Suppression rules archive findings automatically.
- **Security Hub CSPM** runs standards whose controls rely on **AWS Config** recording. A delegated administrator and cross-Region aggregation give one view.
- **Macie**: automated sensitive data discovery samples buckets continuously; discovery jobs inspect what you choose.

**Alerting chains**

- CloudTrail to CloudWatch Logs, **metric filter**, **alarm**, SNS: for example, root sign-in.
- **EventBridge rule** on GuardDuty findings or API calls, to SNS, Lambda or Step Functions. An SNS topic needs a policy that lets EventBridge publish.
- An alarm that never fires: wrong namespace or dimension, a filter pattern that doesn't match, or missing data treated as "not breaching".

## Domain 2: Incident Response

- Phases: **prepare, detect and analyse, contain, eradicate, recover, learn**. Playbooks hold decisions; runbooks hold steps. **OpsCenter** tracks incidents.
- **Preparation**: tested responder roles, a forensics account, an evidence bucket with **Object Lock compliance mode**, logging everywhere, **Shield Advanced** with SRT access.
- **Compromised instance**: don't terminate. Tag it, enable termination protection, quarantine security group, detach from the Auto Scaling group, revoke the role's sessions and remove the instance profile, capture memory, then EBS snapshots.
- **Credentials**: deactivate a leaked key first, then investigate, then delete. Revoke a role's active sessions with a deny on `aws:TokenIssueTime`.
- **Automation**: finding, EventBridge rule, target. **Step Functions** for multi-step flows with human approval.
- **Testing**: **FIS** injects faults with stop conditions; **Resilience Hub** assesses RTO and RPO.
- **Investigation**: **Detective** graphs CloudTrail, flow logs and GuardDuty findings.

## Domain 3: Infrastructure Security

**Edge**

- **AWS WAF** attaches to CloudFront, ALB, API Gateway, AppSync, Cognito user pools, App Runner and Verified Access. It does **not** attach to a Network Load Balancer or directly to an instance. Test new rules in **Count** mode. Rate-based rules limit requests per aggregation key, such as IP address.
- **CloudFront**: **origin access control (OAC)** so the S3 bucket accepts only CloudFront; a custom certificate for CloudFront must be in ACM in **us-east-1**.
- **Shield Advanced**: SRT, health-based detection, cost protection.

**Network**

- **Security groups** are stateful and allow-only; **network ACLs** are stateless, ordered, allow and deny, and need ephemeral ports for return traffic.
- **Network Firewall** works only if route tables send traffic through its endpoints. **DNS Firewall** blocks lookups of bad domains.
- **Direct Connect is not encrypted by default**: use MACsec or a VPN over it.
- **Verified Access** checks identity and device per request, with no VPN.

**Compute**

- Hardened images with **EC2 Image Builder**; roles, never stored keys; require **IMDSv2**.
- **Inspector** scans EC2, ECR images and Lambda; **Patch Manager** fixes; Inspector confirms.
- **Session Manager**: no inbound ports; needs the SSM Agent, an instance profile with `AmazonSSMManagedInstanceCore`, and a route to Systems Manager.
- GenAI: **Bedrock Guardrails**, least privilege for agents, and human approval for risky actions.

## Three traps

1. **Changing a security group doesn't stop already-tracked connections.** A network ACL deny does.
2. **AWS WAF can't protect a Network Load Balancer.** Put CloudFront or an ALB in front, or use Network Firewall or Shield.
3. **Direct Connect isn't encrypted.** "Private" is not "encrypted".

## Worked example

"A company must block SQL injection against an application behind a Network Load Balancer, with the least change." The clue "SQL injection" says AWS WAF, but the NLB is the trap: WAF can't attach there. The answer that works is CloudFront (or an ALB) in front with a WAF web ACL using the SQL database managed rule group.

## Try it

1. On one page, write a heading for each domain.
2. Under each, write the five facts you are least sure of, from memory.
3. Check each against this review, and correct it in a different colour.
4. Add the three traps at the bottom and read the page again the day before the exam.

## Exam tips

- GuardDuty doesn't need you to enable flow logs or DNS logging.
- Security Hub CSPM controls need AWS Config recording.
- Preserve evidence before containment changes destroy it.
- WAF is layer 7 on specific services; check the attachment point in every edge question.

## Key terms

- **Organization trail**: one CloudTrail trail that logs every account in an organization.
- **OCSF**: the open schema Security Lake uses for all its data.
- **OAC**: origin access control, which lets only CloudFront read an S3 origin.
- **Stateful / stateless**: tracks connections and allows return traffic / checks every packet on its own.
