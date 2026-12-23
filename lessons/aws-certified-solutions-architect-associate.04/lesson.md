# A multi-account security strategy: AWS Control Tower, guardrails and AWS RAM

A developer runs a clean-up script in the account that also holds production, and a production table disappears. Keeping everything in one account made that possible. A multi-account strategy limits that kind of damage, and AWS Control Tower, its controls (guardrails) and AWS Resource Access Manager keep many accounts governed and connected.

## Why use many accounts

- **Blast radius.** An account is a strong isolation boundary. A mistake or a leaked credential in one account cannot reach another unless you allow it.
- **Billing separation.** Each team or workload has its own costs, which makes ownership and chargeback simple.
- **Per-account quotas.** Service quotas apply per account, so one team's load test cannot use up another team's limits.
- **Different rules per environment.** Production can have stricter controls than a sandbox.

## AWS Control Tower: a landing zone

AWS Control Tower sets up and governs a multi-account environment, called a **landing zone**, on top of AWS Organizations. You launch it from the **management account**. It creates:

| Part | Purpose |
|---|---|
| Security OU | An organizational unit for the core security accounts |
| **Log Archive account** | Central, protected storage for AWS CloudTrail and AWS Config logs from all enrolled accounts |
| **Audit account** | Cross-account access for the security team to review and automate |
| **Account Factory** | Creates new accounts with the same baseline, already enrolled in governance |
| IAM Identity Center | Sign-in to the accounts (set up by default unless you choose otherwise) |

### Controls (guardrails)

| Kind | Built with | Effect |
|---|---|---|
| **Preventive** | Service control policies (SCPs) | Stop the action, for example disabling CloudTrail in an account |
| **Detective** | AWS Config rules | Report resources that break the rule, for example an S3 bucket that allows public reads |
| **Proactive** | AWS CloudFormation hooks | Check resources before CloudFormation creates them |

Controls are applied to OUs, so every account in the OU gets them. Some are mandatory; others you turn on as needed.

## Service control policies: limits, not permissions

- An SCP sets the **maximum** permissions for the accounts in the OU or account it is attached to. Even an administrator in a member account cannot exceed it.
- An SCP **never grants** anything. An action is allowed only if an identity-based (or resource-based) policy allows it **and** every applicable SCP allows it.
- SCPs **do not apply to the management account**. Keep workloads out of the management account for that reason.

Example: an SCP on the Production OU that denies any action outside `us-east-1` and `eu-west-1` (with exceptions for global services) stops workloads being created in other Regions, whatever IAM permissions users have.

## Sharing resources with AWS RAM

Separate accounts still need shared infrastructure. **AWS Resource Access Manager (RAM)** shares resources with specific accounts, with an OU or with the whole organization, without copying them.

- **Subnets (VPC sharing)**: a central network account owns the VPC and shares subnets. Application accounts launch instances, databases and load balancers into those subnets but cannot change the VPC, its route tables or its NACLs.
- **Transit Gateways**: share one hub so other accounts can attach their VPCs.
- Other shareable resources include Route 53 Resolver rules and prefix lists; check the RAM documentation for the current list.

Sharing avoids duplicated networks, saves IP address space and keeps network control with the network team.

## Consolidated billing

AWS Organizations gives **one bill** for all accounts. Usage is combined across accounts for **volume pricing tiers**, and Reserved Instance and Savings Plans discounts can be shared across accounts. Cost Explorer still shows each account's costs.

## Worked example

A company creates a landing zone with Control Tower. OUs: Security (Log Archive, Audit), Infrastructure (Network), Workloads/Prod and Workloads/Dev. The Network account owns a VPC and shares its private subnets with the Prod OU through AWS RAM. A preventive control stops anyone disabling CloudTrail; a detective control reports public buckets. New product teams get accounts from Account Factory in minutes, already governed.

## Try it

Control Tower needs an AWS Organizations management account and creates real accounts, so explore without launching it:

1. In the console, open **AWS Control Tower** and read the landing zone setup page without starting it.
2. Open **Control Tower > Controls library** (or the controls reference in the documentation) and find one preventive, one detective and one proactive control.
3. Open **AWS RAM > Shared by me** and **Shared with me** to see the views a network account would use.
4. Nothing is created, so there is nothing to clean up.

## Exam tips

- "Central governance of many accounts with the least operational overhead" points to AWS Control Tower.
- SCPs cap permissions; they never grant them and do not affect the management account.
- To let several accounts use one VPC's subnets, share the subnets with AWS RAM rather than peering many VPCs.
- Central, tamper-resistant logs belong in a separate log archive account.

## Key terms

- **Landing zone**: a governed multi-account environment with a security and logging baseline.
- **Control (guardrail)**: a rule that prevents, detects or proactively checks a configuration.
- **SCP**: a service control policy that sets the maximum permissions for member accounts.
- **Account Factory**: Control Tower's way to create governed accounts.
- **AWS RAM**: the service that shares resources across accounts.
