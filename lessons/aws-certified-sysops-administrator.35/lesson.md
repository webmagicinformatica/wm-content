# Final review: deployment, security and networking (Domains 3 to 5)

Deployment and automation (Domain 3), security and compliance (Domain 4) and networking and content delivery (Domain 5) make up the other 56 percent of the scored exam. Here is one board per area with the facts to recall in seconds, followed by the traps that appear again and again. Go back to the full topic for anything that feels unfamiliar.

## Deployment and provisioning

- **AMIs**: copy across Regions (AMIs are Regional); share with accounts or an organization; an **encrypted** AMI needs its customer managed KMS key shared too. **EC2 Image Builder** pipelines build, test and distribute golden images on a schedule.
- **Amazon ECR**: lifecycle policies, basic or enhanced scanning (with Amazon Inspector), cross-Region and cross-account replication.
- **CloudFormation**: **change sets** preview updates and show which resources will be **replaced**; **drift detection** finds manual changes; **stack policies** protect resources from updates; **DeletionPolicy** `Retain` or `Snapshot` keeps data when a stack is deleted.
- **Rollback**: read stack events for the first failed resource. `UPDATE_ROLLBACK_FAILED` needs the cause fixed, then **continue update rollback**, optionally skipping resources.
- **StackSets** deploy one template to many accounts and Regions; **service-managed permissions** with AWS Organizations deploy automatically to new accounts in an OU.
- **AWS RAM** shares subnets, Transit Gateways, Resolver rules and more with accounts or OUs.
- **AWS CDK**: `cdk bootstrap` once per account and Region creates the resources CDK deployments need; `cdk synth` produces CloudFormation; `cdk diff` and `cdk deploy`.
- **Terraform**: state in S3 with **locking** so two applies never run at once.
- **Deployment failures**: subnets out of IP addresses (five reserved per subnet), Service Quotas, `InsufficientInstanceCapacity`, missing `iam:PassRole` or KMS permissions, wrong AMI for the Region or architecture.

## Identity and governance

- **Roles** with temporary credentials instead of access keys; **federation** with SAML or OIDC.
- Enforce **MFA** with a Deny and `BoolIfExists` on `aws:MultiFactorAuthPresent`.
- An **explicit deny** always wins; with no allow, the result is an **implicit deny**. The **IAM policy simulator** explains a decision; **CloudTrail** records the `errorCode`.
- **IAM Access Analyzer** finds resources shared outside your zone of trust and unused access, and validates policies.
- **SCPs** set maximum permissions for accounts in an OU, **never grant**, and do not affect the management account. Restrict Regions with `aws:RequestedRegion`, exempting global services.
- **IAM Identity Center**: permission sets become roles in each assigned account.
- **Trusted Advisor**: core checks for everyone; the full set needs Business Support+ or higher. **AWS Health** events reach EventBridge.
- **Config conformance packs** give continuous compliance checks.

## Data protection and findings

- **KMS**: key policies are the primary control; grants let services act for you; cross-account use needs the key policy and an IAM policy. Deletion waits 7 to 30 days.
- **EBS encryption by default** is per Region; encrypt an existing volume through a snapshot and an encrypted copy. **RDS** encryption is chosen at creation. S3 encrypts new objects with **SSE-S3** by default; **S3 Bucket Keys** cut SSE-KMS request costs.
- **ACM**: DNS validation renews automatically; imported certificates never renew; **CloudFront certificates must be in us-east-1**.
- **Secrets Manager** for rotation; **Parameter Store** SecureString for static values.
- **Macie**: sensitive data in S3. **GuardDuty**: threats. **Inspector**: vulnerabilities in EC2, ECR and Lambda. **Security Hub**: one view of findings. **AWS Security Agent**: AI security reviews and penetration testing.

## Networking

- A **public subnet** routes `0.0.0.0/0` to an internet gateway, and instances need public or Elastic IP addresses. Private subnets use a **NAT gateway per Availability Zone**. IPv6 outbound-only uses an **egress-only internet gateway**.
- **Security groups** are stateful and allow only; **network ACLs** are stateless, ordered, allow and deny, and need **ephemeral ports** for responses.
- **Gateway endpoints** (S3, DynamoDB) are free route table entries; **interface endpoints** are ENIs with private DNS and security groups, charged by the hour.
- **VPC peering** is **not transitive** and needs non-overlapping CIDRs and routes on both sides. **Transit Gateway** connects many VPCs: associations and propagations.
- **Site-to-Site VPN** has two tunnels; alarm on `TunnelState`. **Direct Connect** is private but not encrypted.
- Network protection: **DNS Firewall** (associated per VPC), **Network Firewall** (only traffic routed through its endpoints), **WAF** (Count mode never blocks), **Shield Standard** free, **Shield Advanced** with the response team and cost protection.
- Cost: gateway endpoints instead of NAT for S3; public IPv4 is charged by the hour.

## DNS, content delivery and troubleshooting

- **Route 53**: alias records at the zone apex; failover routing with health checks; latency for the fastest Region; geolocation by user location; public query logs to CloudWatch Logs in **us-east-1**.
- **Resolver endpoints**: outbound with forwarding rules for on-premises names; inbound for on-premises servers resolving private zones.
- **CloudFront**: origin access control for private S3 origins; a smaller cache key gives a higher hit ratio; versioned file names over invalidations.
- **Global Accelerator**: static anycast IPs, TCP and UDP, fast failover; no caching.
- **Flow logs** record ACCEPT and REJECT, but skip DNS to the Amazon resolver, instance metadata and DHCP. **Reachability Analyzer** names the blocking component.
- Timeout means filtering or routing; connection refused means nothing listening.

## The traps

- SCPs never grant permissions.
- CloudFront only uses ACM certificates from us-east-1.
- Peering is not transitive.
- Network ACLs are stateless: allow the return traffic.
- Flow logs do not record every kind of traffic.
- Imported certificates are never renewed by ACM.

## Try it

1. Without looking, list five things that make a CloudFormation update fail, and how you would find each one.
2. Explain in one sentence each: SCP, permission set, gateway endpoint, alias record.
3. Nothing to clean up.

## Exam tips

- Change sets preview replacements; DeletionPolicy protects data.
- An explicit deny wins; SCPs only limit.
- Encrypted snapshots and AMIs need a shared customer managed key.
- Gateway endpoint for S3; Transit Gateway for many VPCs; Global Accelerator for static IPs.
- Accepted request with rejected response in flow logs: a network ACL.

## Key terms

- **StackSet**: one template deployed to many accounts and Regions.
- **Permission set**: an Identity Center template that becomes a role in each account.
- **Zone of trust**: the account or organization Access Analyzer treats as trusted.
- **Egress-only internet gateway**: outbound-only IPv6 access.
- **Blocking component**: the resource Reachability Analyzer says stops a path.
