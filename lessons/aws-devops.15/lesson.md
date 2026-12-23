# Automating account vending: Account Factory, AFT, Customizations for Control Tower and Organizations APIs

Most organizations on AWS end up with many accounts: one per workload and environment, so a mistake in one can't spread to the others and costs are easy to separate. That only works if every new account arrives the same way, with logging, security services, access and networking already in place. Creating them by hand doesn't scale, so this lesson looks at the ways to vend accounts automatically.

## Why vend accounts

- **Isolation**: separate accounts for each workload and environment (dev, test, prod) limit the blast radius of mistakes and attacks.
- **Same baseline every time**: every account gets the same logging, guardrails, access and network setup.
- **Speed**: a team asks for an account and gets a ready one in minutes, not weeks.

## Control Tower Account Factory

**AWS Control Tower** sets up a landing zone: an organization with a Security OU, a log archive account, an audit account, CloudTrail and AWS Config in every enrolled account, and controls (guardrails).

- **Account Factory** creates accounts in the Control Tower console, or through its **AWS Service Catalog** product, so it can be scripted.
- New accounts land in a registered OU and get the landing zone baseline.
- **Enroll** existing accounts, or **register** an existing OU, to bring them under Control Tower governance.

## Account Factory for Terraform (AFT)

**AFT** is a GitOps way to vend accounts with Terraform.

- Each **account request** is a Terraform file in a Git repository (account email, name, OU, SSO user, tags).
- A commit starts a pipeline that calls Account Factory to create the account.
- AFT then applies **global customizations** (for every account) and **account customizations** (selected by a name in the request), plus optional **provisioning customizations** as a Step Functions workflow.
- Changes to customizations are applied again by the pipeline, so accounts stay consistent.

## Customizations for AWS Control Tower (CfCT)

**CfCT** applies your own CloudFormation templates and service control policies to accounts.

- A **manifest** file lists resources: CloudFormation templates deployed as **StackSets** to OUs or accounts, and SCPs (or resource control policies) attached to OUs.
- The configuration lives in a Git repository or an S3 package; a pipeline applies it.
- It runs again automatically on **Control Tower lifecycle events**, so a new account gets the customizations without anyone remembering.

## Lifecycle events

Control Tower emits **lifecycle events** to Amazon EventBridge when an action completes, for example **CreateManagedAccount**, **UpdateManagedAccount** and **RegisterOrganizationalUnit**.

- An EventBridge rule on `CreateManagedAccount` can start a Lambda function or Step Functions workflow for extra onboarding: create a budget, add the account to a ticketing system, share a transit gateway, or invite it to a tool.
- The event includes the new account's ID and OU, and whether the action succeeded.

## Doing it with Organizations APIs

Without Control Tower, you can automate with AWS Organizations directly.

- **CreateAccount** is asynchronous: it returns a request ID, and **DescribeCreateAccountStatus** reports when the account is ready.
- The new account gets an **OrganizationAccountAccessRole** that the management account can assume to configure it.
- **MoveAccount** places it in the right OU, so the OU's SCPs apply.
- **CloudFormation StackSets** with **service-managed permissions** and **automatic deployment** deploy baseline stacks to every account that joins a target OU, and remove them when it leaves.

## What goes in the baseline

- CloudTrail and AWS Config (Control Tower sets these up for you)
- **IAM Identity Center** permission sets assigned to the right groups
- **AWS Budgets** alerts
- Networking: a VPC from IPAM, or a share of a central transit gateway through AWS RAM
- Security services (GuardDuty, Security Hub, Inspector) enabled through their **delegated administrator**

## Try it

1. In a test organization, use a StackSet with service-managed permissions and automatic deployment to a test OU, containing a small template such as an SNS topic.
2. Create an account (or move one) into that OU and watch the stack appear.
3. Add an EventBridge rule in the management account for Control Tower `CreateManagedAccount` events that sends to an SNS topic, if you use Control Tower.
4. Clean up: delete the stack instances, the StackSet and the rule. Closing a test account has a waiting period, so prefer reusing one.

## Exam tips

- "Vend accounts from a Git repository with Terraform": **AFT**.
- "Apply custom CloudFormation and SCPs to every new Control Tower account": **CfCT** or **StackSets** with automatic deployment.
- "Run extra onboarding when Control Tower creates an account": an EventBridge rule on the **CreateManagedAccount** lifecycle event.
- "Configure a new account from the management account": assume **OrganizationAccountAccessRole**.

## Key terms

- **Account vending**: creating ready-to-use accounts automatically on request.
- **Landing zone**: the multi-account environment Control Tower sets up.
- **Lifecycle event**: a Control Tower event in EventBridge when an action completes.
- **Automatic deployment**: StackSets deploying to accounts as they join an OU.
