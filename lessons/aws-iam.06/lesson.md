# AWS Organizations: accounts, OUs and service control policies

A developer in a test account turns off CloudTrail "to save money", and nobody notices for a month. Another team leaves its account and takes it outside the company's control. Both problems have the same answer: put your accounts in AWS Organizations and set guardrails that no one in a member account can remove.

## The parts of an organization

- **Management account**: the account that creates the organization. It pays the bill for every account and manages the organization's structure and policies.
- **Member accounts**: every other account. Each is still a separate security boundary with its own IAM users, roles and resources.
- **Root**: the top of the tree (not the same thing as the root user). Policies attached here apply to every account.
- **Organizational units (OUs)**: folders that group accounts. OUs can sit inside other OUs, and a policy attached to an OU applies to everything below it.

## Why use many accounts

An AWS account is the strongest boundary AWS gives you. Separate accounts help you:

- **Limit the blast radius**: a leaked key or a bad change in one account does not touch the others.
- **Separate billing**: costs are reported per account, so each team sees its own spend on one consolidated bill.
- **Protect security data**: logs live in a log archive account and security tools run from a security tooling account, where workload teams cannot change them.

A common layout looks like this:

| OU | What goes in it |
|---|---|
| Security | Log archive account, security tooling (audit) account |
| Infrastructure | Shared networking, shared services |
| Workloads, with Prod and Non-prod OUs | Application accounts |
| Sandbox | Accounts for experiments, with loose rules and tight budgets |
| Suspended | Accounts waiting to be closed, with everything denied |

## Service control policies

A **service control policy (SCP)** sets the maximum permissions for the IAM users and roles in member accounts, including the account's root user. It looks like an IAM policy, but it **never grants anything**. A request must be allowed by IAM *and* not blocked by any SCP on the path from the root down to the account.

Key behaviour:

- **Inheritance**: an SCP on the root or an OU applies to every OU and account below it. A child can never get more than its parent allows.
- **The management account is never affected** by SCPs, which is one reason to run no workloads in it.
- SCPs do not limit service-linked roles, which AWS services use to act on your behalf.
- When you enable SCPs, AWS attaches the managed policy `FullAWSAccess` everywhere, so nothing breaks on day one.

There are two styles:

- **Deny list** (the usual choice): keep `FullAWSAccess` and add SCPs with `Deny` statements for what must never happen.
- **Allow list**: remove `FullAWSAccess` and allow only named services at each level. It is tighter, but every level needs its own allow, so it takes more work to maintain.

## Useful SCPs

- Deny `organizations:LeaveOrganization`, so an account cannot leave.
- Deny `cloudtrail:StopLogging`, `cloudtrail:DeleteTrail` and `guardduty:DeleteDetector`, so no one can switch off your logging and detection.
- Deny actions outside approved Regions, using the `aws:RequestedRegion` condition key.

## Worked example: restrict Regions

Global services such as IAM, Organizations, STS, CloudFront, Route 53 and Support are served from us-east-1 or have no Region at all. If you deny everything outside your Region, you can break them. So you deny with `NotAction` and list the global services as exceptions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyOutsideApprovedRegion",
      "Effect": "Deny",
      "NotAction": [
        "iam:*", "organizations:*", "sts:*", "cloudfront:*",
        "route53:*", "support:*", "budgets:*"
      ],
      "Resource": "*",
      "Condition": {
        "StringNotEquals": { "aws:RequestedRegion": ["us-east-1"] }
      }
    }
  ]
}
```

Attach it to the Workloads OU and someone in a Prod account who tries to start an EC2 instance in another Region gets an access denied error. IAM calls still work. Check the AWS documentation for the current list of global services you may need to exempt.

## Test before you attach widely

An SCP on the root can lock out every account at once. Create a test OU, move one test account into it, attach the new SCP there, and try the actions your teams use every day. Only then attach it to real OUs.

## Try it

You need an account where you can create an organization (it becomes the management account; Organizations itself has no charge). Use CloudShell in us-east-1.

1. Create the organization and read the root ID:
   ```bash
   aws organizations create-organization --feature-set ALL
   aws organizations list-roots --query 'Roots[0].Id' --output text
   ```
2. Enable SCPs and create a test OU (replace `r-abcd` with your root ID):
   ```bash
   aws organizations enable-policy-type --root-id r-abcd --policy-type SERVICE_CONTROL_POLICY
   aws organizations create-organizational-unit --parent-id r-abcd --name Test
   ```
3. Save a policy that denies `organizations:LeaveOrganization` as `deny-leave.json`, then create and attach it (use the IDs the commands return):
   ```bash
   aws organizations create-policy --name deny-leave-org --type SERVICE_CONTROL_POLICY --description "Deny leaving the organization" --content file://deny-leave.json
   aws organizations attach-policy --policy-id p-examplepolicy --target-id ou-abcd-exampleou
   aws organizations list-policies-for-target --target-id ou-abcd-exampleou --filter SERVICE_CONTROL_POLICY
   ```
4. Clean up: `detach-policy`, `delete-policy` and `delete-organizational-unit` with the same IDs. If you don't need the organization, delete it from Organizations > Settings while it has no member accounts.

## Exam tips

- An SCP never grants permissions. If a question asks how to *give* access, the answer is an IAM or resource policy, not an SCP.
- SCPs don't affect the management account. "Restrict the management account with an SCP" is always wrong; keep workloads out of it instead.
- For Region restrictions, look for `aws:RequestedRegion` with `NotAction` exceptions for global services.
- Effective permissions are the overlap of IAM and every SCP from the root down to the account.
- Deny lists are the low-maintenance choice; allow lists need an allow at every level.

## Key terms

- **Management account**: the account that owns the organization and pays the bill.
- **Organizational unit (OU)**: a group of accounts that shares policies.
- **Service control policy (SCP)**: a maximum-permissions guardrail for principals in member accounts.
- **`FullAWSAccess`**: the default SCP that allows everything, so only your deny statements bite.
- **`aws:RequestedRegion`**: the condition key that holds the Region a request is sent to.
