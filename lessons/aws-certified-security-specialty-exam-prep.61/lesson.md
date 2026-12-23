# Final review: identity, data protection and governance (Domains 4 to 6)

Identity and Access Management (20%), Data Protection (18%) and Security Foundations and Governance (14%) make up just over half of the scored content, and IAM is the single largest domain. This review continues the cheat sheet, weighted by exam share: most space for identity, then data, then governance.

## Domain 4: Identity and Access Management (20%)

**How a request is evaluated**

- Everything starts as **deny**. An **explicit deny** anywhere wins.
- **SCPs**, **RCPs**, **permissions boundaries** and **session policies** only limit. They never grant.
- Inside one account, an identity policy **or** a resource policy can allow. **Cross-account**, both sides must allow: the caller's identity policy and the resource policy (or a role trust policy plus the role's permissions).
- **KMS keys** are special: the **key policy** must allow access, directly or by delegating to IAM in the account. An IAM policy alone isn't enough.

**Tools and patterns**

- **Permissions boundaries** for safe delegation, with an `iam:PermissionsBoundary` condition so new roles must carry the boundary.
- **ABAC**: one policy that matches `aws:PrincipalTag` to `aws:ResourceTag`; **RBAC**: a role or permission set per job.
- **Cross-account**: trust policies, `sts:ExternalId` against the confused deputy, `aws:PrincipalOrgID` for the whole organization.
- **IAM Identity Center**: workforce sign-in; a permission set becomes a role in each assigned account.
- **Amazon Cognito**: user pools sign app users in and issue tokens; identity pools exchange a sign-in for temporary AWS credentials.
- **AWS STS**: temporary credentials; role chaining limits a session to one hour; a presigned URL can't do more than its signer.
- **IAM Roles Anywhere** for workloads outside AWS, with X.509 certificates instead of access keys.
- **IAM Access Analyzer**: external access findings, unused access, policy validation and custom policy checks.
- Troubleshooting: the access denied message often names the policy type; the Policy Simulator and CloudTrail `errorCode` help.

## Domain 5: Data Protection (18%)

**In transit**

- Deny non-TLS requests with `aws:SecureTransport` set to `false` in a bucket or resource policy; set TLS versions with ELB security policies.
- **VPC endpoints**: gateway endpoints for S3 and DynamoDB, interface endpoints (PrivateLink) for most services; restrict them with endpoint policies and `aws:SourceVpce` conditions.
- Direct Connect needs MACsec or a VPN for encryption.

**At rest and keys**

- **AWS KMS**: the key policy is the primary control; grants for services; deletion waits 7 to 30 days; every use is logged in CloudTrail.
- **Imported key material**: you generate it, keep a copy, may set an expiry, and are responsible for its durability.
- **External key store (XKS)**: keys stay outside AWS; **CloudHSM key store**: keys in your own cluster.
- **Multi-Region keys**: the same key material in several Regions, for cross-Region recovery.
- **AWS CloudHSM**: single-tenant HSMs you control, FIPS 140-3 Level 3, standard APIs.
- **Amazon S3**: SSE-S3 by default, SSE-KMS with S3 Bucket Keys to cut KMS cost, Block Public Access, **Object Lock** (governance can be bypassed with permission; compliance can't).
- **AWS Backup**: cross-account copies and **Backup Vault Lock** against ransomware.
- **Secrets Manager** rotates automatically; **Parameter Store** SecureString is cheaper with no built-in rotation.
- **Masking**: CloudWatch Logs data protection policies (unmasking needs `logs:Unmask`) and SNS message data protection.

## Domain 6: Security Foundations and Governance (14%)

- **AWS Organizations**: OUs and **SCPs**. SCPs **never affect the management account**.
- **RCPs** cap what can be done to your resources, whoever calls; **declarative policies** keep service settings, such as IMDSv2 defaults, across the organization; AI services opt-out policies stop AWS AI services using your content to improve services.
- **AWS Control Tower**: a landing zone with preventive, detective and proactive controls, and Account Factory.
- **Delegated administrators**: run GuardDuty, Security Hub and others from a security tooling account, not the management account.
- **Centralized root access**: remove member-account root credentials and run root tasks briefly with `sts:AssumeRoot`.
- **IaC guardrails**: StackSets to OUs, cfn-lint, CloudFormation Guard and Hooks.
- **Tags** and tag policies for grouping; **AWS Firewall Manager** for central WAF, Shield Advanced, security group and Network Firewall policies (it needs Organizations and AWS Config); **AWS RAM** to share resources inside the organization.
- **AWS Config** rules, conformance packs, aggregators and remediation.
- **AWS Artifact** gives AWS's own compliance reports; **AWS Audit Manager** collects evidence about your side.

## Three traps

1. **An SCP never grants anything and never affects the management account.**
2. **An IAM policy alone can't open a KMS key**: the key policy must allow it.
3. **Artifact is AWS's evidence; Audit Manager is yours.**

## Worked example

"A developer team must create roles for their Lambda functions without being able to give themselves more access. What should the security team do with the least overhead?" The clue is delegation. The answer is a **permissions boundary**, plus a policy that lets the team create roles only if the new role carries that same boundary. An SCP would limit the whole account, not just the roles this team creates.

## Try it

1. Continue the one-page cheat sheet from the review of Domains 1 to 3 with headings for Domains 4, 5 and 6.
2. Give Domain 4 the most space, as it carries the largest share.
3. From memory, write the request evaluation order and the three traps above, then check them here.
4. Mark anything you got wrong and revisit that topic before your next mock test.

## Exam tips

- "Allow cross-account access" needs **both** sides to allow, unless a role is assumed.
- Guardrails (SCP, RCP, boundary, session policy) **limit**; only identity and resource policies **grant**.
- "Keys outside AWS" points to an **external key store**; "single-tenant HSM" points to **CloudHSM**.
- "Collect audit evidence about our resources" is **Audit Manager**; "download AWS's SOC report" is **Artifact**.

## Key terms

- **Explicit deny**: a Deny statement that overrides any Allow.
- **Permissions boundary**: the most a user or role can ever be allowed.
- **Key policy**: the resource policy on a KMS key, and its primary control.
- **Delegated administrator**: a member account that manages a security service for the organization.
