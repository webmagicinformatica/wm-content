# AWS Control Tower: landing zone, controls and Account Factory

You could build a multi-account setup by hand: create the organization, the OUs, a log archive account, an organization trail, AWS Config in every account, single sign-on and a set of SCPs. Then you would have to keep all of it consistent as new accounts arrive every week. AWS Control Tower builds that baseline for you, keeps it in place, and gives you a standard way to add accounts.

## What a landing zone is

A **landing zone** is a well-architected, multi-account starting point. When you set one up, Control Tower:

- Creates or uses **AWS Organizations** in your management account.
- Creates a **Security OU** with two shared accounts: a **log archive** account, which stores CloudTrail and Config logs centrally, and an **audit** account, which gives your security team cross-account read and response access.
- Turns on an **organization-level CloudTrail trail** and **AWS Config** in enrolled accounts, with logs sent to the log archive account.
- Can set up **IAM Identity Center** for sign-in (you can also choose to manage identity yourself).
- Can create an extra OU for workloads or a sandbox.

Control Tower runs in your chosen home Region and governs the Regions you select. It has no charge of its own, but the services it turns on (Config, CloudTrail, and others) do. Check the current pricing pages before you set it up in a personal account.

## Controls

A **control** (older documents call them guardrails) is a rule applied to an OU. Controls have a **behaviour**:

| Behaviour | How it works | Built with |
|---|---|---|
| **Preventive** | Stops the action from happening | SCPs, and RCPs or declarative policies for some controls |
| **Detective** | Finds non-compliant resources after they exist | AWS Config rules |
| **Proactive** | Checks resources **before** they are provisioned | CloudFormation Hooks |

And a **guidance** level:

- **Mandatory**: always on and can't be turned off (for example, protecting the log archive and the CloudTrail configuration Control Tower set up).
- **Strongly recommended**: best practice for most accounts (for example, detect public S3 buckets).
- **Elective**: for specific needs (for example, disallow deleting S3 buckets without MFA).

The **Control Catalog** lists every available control, grouped by domain and objective, so you can find the ones that match a requirement.

## Adding accounts

- **Account Factory** creates new accounts from the console (or as an AWS Service Catalog product) with your standard network and settings, already enrolled and governed.
- **Account Factory for Terraform (AFT)** does the same through a Terraform pipeline, for teams that already work in Terraform.
- **Existing accounts** can be enrolled one at a time, or you can **register an existing OU**, which enrolls the accounts in it. An existing account needs the `AWSControlTowerExecution` role so Control Tower can manage it.

## Drift and updates

**Drift** happens when someone changes resources Control Tower manages outside Control Tower: moving an account between OUs in the Organizations console, editing a Control Tower SCP, or deleting a shared account's role. The Control Tower console shows the drift. You fix it by **repairing** the landing zone (or re-registering the OU, for OU-level drift). When AWS releases a new **landing zone version**, you update from the landing zone settings page.

## Custom controls

The built-in controls may not cover everything. **Customizations for Control Tower (CfCT)** is an AWS solution that deploys your own CloudFormation templates and SCPs through a pipeline, and applies them again when new accounts are created. Use it for things such as a standard IAM role or a custom Config rule in every account.

## Worked example

A company has 40 accounts that were created by hand. Security wants a central log archive, detection of public buckets everywhere and no way for developers to turn off CloudTrail.

1. Set up a landing zone in the management account. Control Tower creates the Security OU with the log archive and audit accounts, and enables the mandatory controls.
2. Create Workloads and Sandbox OUs in Control Tower, then register the existing OUs so their accounts are enrolled (after the execution role is in place).
3. Turn on the strongly recommended detective control that finds public S3 buckets for the Workloads OU.
4. New accounts now come only from Account Factory, so they arrive governed.

## Try it

Browse the Control Catalog from CloudShell (read-only, nothing is created):

1. List the control domains:
   ```bash
   aws controlcatalog list-domains --query 'Domains[].Name'
   ```
   You should see names such as data protection and identity and access management.
2. List a few controls with their behaviour:
   ```bash
   aws controlcatalog list-controls --max-results 5 --query 'Controls[].[Name,Behavior]' --output table
   ```
3. Nothing to clean up. If you open the Control Tower console without a landing zone, don't start the setup in a personal account unless you want the Config and CloudTrail charges.

## Exam tips

- Preventive = SCPs (and RCPs or declarative policies); detective = Config rules; proactive = CloudFormation Hooks. "Stop a non-compliant resource before CloudFormation creates it" is proactive.
- "Bring existing accounts under governance with least effort" points to enrolling accounts or registering their OU, not to recreating accounts.
- Changes made outside Control Tower cause drift; the fix is to repair the landing zone or re-register the OU.
- Mandatory controls can't be turned off.
- Need the same custom resources in every new account? CfCT or AFT customizations, not manual StackSets per account.

## Key terms

- **Landing zone**: Control Tower's governed multi-account baseline.
- **Log archive account**: the account that stores logs from all accounts.
- **Audit account**: the security team's account with cross-account access.
- **Control**: a preventive, detective or proactive rule applied to an OU.
- **Account Factory**: Control Tower's way to create governed accounts.
- **Drift**: a difference between the landing zone and what Control Tower expects.
