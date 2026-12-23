# Your AWS account for operations labs: MFA, a budget, one Region, CloudShell and the AWS CLI

You launch an instance to test an alarm, finish for the day, and forget it. A month later a bill arrives for something you no longer remember. Operations practice means creating real resources, so before the first lab it is worth ten minutes to make your account safe and predictable.

## Use a lab account, never production

Practise in a personal AWS account you use only for learning, or in a sandbox account your organization gives you. Never use an account that runs real workloads: labs change settings, turn on services and delete things.

## Protect the root user

The root user is the email address that created the account. It can do anything, including closing the account.

1. Sign in as root once and add **multi-factor authentication (MFA)** under **Security credentials**.
2. Create an identity for daily work: an **IAM Identity Center** user with administrator access, or an IAM user with the `AdministratorAccess` policy if Identity Center is not available to you.
3. Sign out of root and use that identity for every lab.

## Set a budget alert

Open **Billing and Cost Management > Budgets** and create a monthly **cost budget** of a small amount, for example US$10, with email alerts at 50%, 80% and 100% of actual spend.

A budget alert tells you about spending. It does not stop it. AWS keeps billing running resources whatever the budget says, so the real protection is cleaning up after every lab.

## One Region for everything

Every lab uses **US East (N. Virginia), us-east-1**. Check the Region picker in the console's top bar before each lab. Most resources are Regional, so an instance you started in another Region is easy to forget, and it keeps running.

## AWS CloudShell and the AWS CLI

**AWS CloudShell** is a browser-based shell you open from the console's top bar. It already has the **AWS CLI v2** installed and signed in as the identity you used for the console, so there are no access keys to create or store. Files in your CloudShell home directory persist per Region.

A few CLI habits you will use all the time:

```bash
# Who am I signed in as?
aws sts get-caller-identity

# Table output, and only the fields you want, with --query (JMESPath)
aws ec2 describe-availability-zones \
  --query 'AvailabilityZones[].ZoneName' --output table

# Find the default VPC id as plain text
aws ec2 describe-vpcs --filters Name=is-default,Values=true \
  --query 'Vpcs[0].VpcId' --output text
```

- `--output` chooses `json`, `table`, `text` or `yaml`.
- `--query` filters and reshapes the result on your side, using JMESPath expressions.
- `--region` overrides the default Region for one command.
- `--filters` asks the service to return only matching resources.

## How the labs are costed

Most labs cost cents. A few resources bill **by the hour** while they exist: EC2 instances, load balancers, NAT gateways and interface VPC endpoints. The labs avoid NAT gateways, use small instance types such as t3.micro or t4g.micro, and end with a **Clean up** section. Do the clean-up straight away, then check the Billing console the next day.

## Finding what you left running

- **EC2 Global View** (EC2 console) lists instances, volumes and VPCs across every Region on one page.
- The **Bills** page in Billing and Cost Management shows charges by service and by Region.
- **Tag** what you create, for example `Project=lab`, and use resource search to find everything with that tag.
- Charges can take a few hours to appear, so check again the next day.

## Try it

1. Turn on MFA for the root user and sign in as your admin identity.
2. Create the cost budget with three alerts.
3. Switch the Region to us-east-1 and open CloudShell.
4. Run `aws sts get-caller-identity` and confirm the ARN is your admin identity, not `root`.
5. Clean up: nothing to delete; keep the budget and MFA for the labs ahead.

## Common mistakes

- Doing labs as the root user, or in a work account.
- Treating a budget as a spending limit.
- Starting a lab in the wrong Region and losing track of what you created.
- Leaving hourly resources running overnight.

## Key terms

- **Root user**: the account owner identity with full access; protect it and don't use it daily.
- **AWS Budgets**: alerts when spending or forecast spending passes an amount you set.
- **AWS CloudShell**: a browser shell with the AWS CLI already signed in.
- **JMESPath**: the query language behind the CLI's `--query` option.
