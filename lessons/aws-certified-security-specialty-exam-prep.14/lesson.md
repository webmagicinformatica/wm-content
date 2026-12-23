# Delegated administrators: running security services centrally

Your organization has 60 accounts in four Regions. The security team wants one place to see every GuardDuty finding, every Inspector vulnerability and every Security Hub control result. The easy answer is "run it all from the management account". It's also the wrong one. AWS gives you a better pattern: a **delegated administrator**.

## Why not the management account

The management account is the most powerful account you have. It controls the organization, the policies and the bill, and **SCPs don't apply to it**. So:

- Keep it for billing and organization tasks only.
- Give as few people as possible access to it.
- Run no workloads and no day-to-day security tooling in it.

If the security team works in the management account every day, you increase the number of people and tools that can touch the most sensitive account.

## What a delegated administrator is

A **delegated administrator** is a member account that you allow to manage a service for the whole organization. In most landing zones this is the **security tooling account** (Control Tower calls it the **audit** account).

From that account, the security team can:

- See and manage the service in every member account.
- **Auto-enable** the service in new accounts as they join the organization.
- Use **central configuration** to apply the same settings to accounts and OUs.
- **Aggregate findings** from every account (and, for some services, every Region) in one view.

Services that support this include Amazon GuardDuty, AWS Security Hub (its posture part is now called Security Hub CSPM; console names may differ), Amazon Inspector, Amazon Macie, AWS Config, IAM Access Analyzer, Amazon Detective, AWS Firewall Manager and others. Check each service's documentation for its current support.

## How it's set up

Two settings in AWS Organizations work together:

1. **Trusted access**: lets the service work across the organization, for example to create service-linked roles in member accounts. You can enable it from the service's console or with `aws organizations enable-aws-service-access`.
2. **Delegated administrator registration**: names the account. Many security services have their own command for this, run from the management account. Others use the general Organizations command.

Remember that many security services are **Regional**. For GuardDuty, for example, you designate the delegated administrator in each Region you use, and AWS recommends the same account everywhere. Security Hub can then aggregate findings from linked Regions into one home Region.

## Worked example

The security tooling account is `111122223333`. In CloudShell in the management account (us-east-1):

```bash
# GuardDuty: name the delegated administrator for this Region
aws guardduty enable-organization-admin-account --admin-account-id 111122223333

# Security Hub
aws securityhub enable-organization-admin-account --admin-account-id 111122223333

# Inspector
aws inspector2 enable-delegated-admin-account --delegated-admin-account-id 111122223333

# IAM Access Analyzer uses the general Organizations command
aws organizations register-delegated-administrator --account-id 111122223333 --service-principal access-analyzer.amazonaws.com
```

Then, signed in to the security tooling account, turn on auto-enable so every current and new account is covered. For GuardDuty:

```bash
DETECTOR=$(aws guardduty list-detectors --query 'DetectorIds[0]' --output text)
aws guardduty update-organization-configuration --detector-id $DETECTOR --auto-enable-organization-members ALL
```

Repeat the GuardDuty steps in each Region you use, and set up Security Hub's cross-Region aggregation and central configuration from its home Region. Now the security team works from one account, sees findings from every account, and never needs the management account for daily work.

## Try it

This is read-only. Run it in CloudShell in your organization's management account:

1. List the delegated administrators and the services they manage:
   ```bash
   aws organizations list-delegated-administrators
   aws organizations list-delegated-services-for-account --account-id 111122223333
   ```
   Replace the account ID with one from the first command. If you have none yet, the list is empty.
2. List the services with trusted access:
   ```bash
   aws organizations list-aws-service-access-for-organization --query 'EnabledServicePrincipals[].ServicePrincipal'
   ```
3. Check the GuardDuty administrator for this Region:
   ```bash
   aws guardduty list-organization-admin-accounts
   ```
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- "Manage GuardDuty, Security Hub or Inspector for all accounts **without using the management account**" points to a **delegated administrator** in a security tooling account.
- "New accounts must be covered automatically" points to **auto-enable** for organization members, set from the delegated administrator.
- Many services are Regional: a question that mentions several Regions may need the delegated administrator set in each Region, plus Security Hub cross-Region aggregation.
- Trusted access lets a service work across the organization; delegated administration chooses which account runs it. A service often needs both.
- The management account isn't limited by SCPs, which is why you keep daily work out of it.

## Key terms

- **Delegated administrator**: a member account allowed to manage a service for the organization.
- **Security tooling (audit) account**: the account where security services are administered.
- **Trusted access**: an Organizations setting that lets a service work across all accounts.
- **Auto-enable**: turns a service on automatically in new member accounts.
- **Central configuration**: one set of service settings applied to accounts and OUs from the administrator.
- **Finding aggregation**: collecting findings from many accounts and Regions into one view.
