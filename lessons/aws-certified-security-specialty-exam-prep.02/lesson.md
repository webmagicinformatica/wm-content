# A safe AWS account for security labs: root MFA, an admin user, a budget and CloudShell

Security labs ask you to do things you would never do casually at work: create roles that trust other identities, turn on threat detection, leak a test key on purpose, isolate an instance. You want a place where a mistake costs a few cents and harms nobody. That place is a dedicated lab account, set up with a few protections before you start.

## Use a separate account

Never run security labs in a production account or a shared team account. Use one of these instead:

- A **new AWS account** that only you use for learning.
- A **sandbox account** inside an AWS Organizations organization, if your employer gives you one.

A separate account limits the **blast radius**: anything you break, open up or forget to delete stays inside an account that holds nothing important.

## Protect the root user, then stop using it

The **root user** is the identity created with the account. It signs in with the account's email address and has full access to everything, including billing and closing the account. You can't limit it with IAM policies inside the account.

1. Sign in as the root user once.
2. Open the account menu (your account name, top right) and choose **Security credentials**.
3. Under **Multi-factor authentication (MFA)**, choose **Assign MFA device**. A passkey or security key, or an authenticator app, all work.
4. Create an admin identity for daily work (below), sign out, and keep the root credentials somewhere safe.

After that, use the root user only for the few tasks that need it, such as changing some account settings or closing the account.

## An admin identity for daily work

Do your lab work as an administrator who is not the root user. There are two common ways:

| Option | How | When |
|---|---|---|
| IAM Identity Center user | Enable IAM Identity Center, create a user, assign the `AdministratorAccess` permission set to your account | The way AWS recommends for people, and it gives you short-term credentials |
| IAM user | Create an IAM user with console access in a group that has the `AdministratorAccess` policy, and turn on MFA for it | Quick for a single lab account |

Either way, turn on MFA for that identity too.

## A budget alert is a smoke alarm, not a sprinkler

**AWS Budgets** lets you set an amount, such as US$10 a month, and get an email when actual or forecasted cost passes a percentage of it. Open **Billing and Cost Management > Budgets > Create budget** and choose a monthly **cost budget**.

A budget alert is a smoke alarm, not a sprinkler. It tells you about the fire. You still have to put it out. AWS keeps running your resources and keeps billing for them. Billing data also arrives with some delay, so an alert can come after the money is spent. Budgets can also run **budget actions**, such as applying a restrictive policy, but you still need to clean up yourself.

## Free trials end

Many security services start with a free trial and then bill automatically. Amazon GuardDuty has a 30-day free trial and Amazon Inspector a 15-day trial, and AWS Security Hub and Amazon Macie also offer trials. If you forget a detector running in several Regions, the trial ends and charges start. Good labs say what they cost and end with clean-up steps. Follow them every time.

## One Region for every lab

Most AWS resources live in a Region, and the console shows one Region at a time. A resource created in the wrong Region looks "missing", and keeps costing money where you can't see it. Use **US East (N. Virginia) us-east-1** for every lab. Check the Region selector in the console's top bar before each lab.

## AWS CloudShell

**AWS CloudShell** is a browser-based shell that you open from the icon in the console's top bar (or the bottom left). It has the AWS CLI already installed and **signed in as you**: it uses the same identity and permissions as your console session. There are no access keys to create or store.

Files you save in your home directory persist between sessions, separately for each Region. Check the CloudShell documentation for storage limits and how long unused storage is kept.

## Worked example: a quick check before every lab

Ravi opens CloudShell and runs:

```bash
aws sts get-caller-identity
aws configure get region
```

The first command returns his account ID, a user ID and an ARN. The ARN ends in his admin user name, or contains `assumed-role/AWSReservedSSO_AdministratorAccess` when he signs in through IAM Identity Center. It does **not** end in `:root`, so he is not using the root user. The second command prints `us-east-1`, so his commands go to the right Region.

## Try it

1. Sign in with your admin identity, not the root user.
2. In the console's top bar, set the Region to **US East (N. Virginia)**.
3. Open **CloudShell** and run `aws sts get-caller-identity`. Check the ARN.
4. Open **Billing and Cost Management > Budgets** and look at the **Create budget** options without saving.

Nothing is created, so there is nothing to clean up. To set up MFA and the budget for real, follow the same steps in your own account.

## Exam tips

- Root user questions: the answer is MFA on root, no root access keys, and daily work through other identities.
- A budget alert is not a spending cap. If a question asks how to stop spending, an alert alone is the wrong answer.
- CloudShell runs with the permissions of the signed-in console identity. It doesn't need stored access keys.
- Prefer temporary credentials from IAM Identity Center or roles over long-term IAM user access keys.

## Key terms

- **Root user**: the identity created with the account, with full access that IAM can't limit.
- **MFA**: multi-factor authentication, a second check such as a passkey or a code from an app.
- **AWS Budgets**: a service that alerts you when cost or usage passes a threshold you set.
- **AWS CloudShell**: a browser shell with the AWS CLI, signed in as your console identity.
- **Blast radius**: how much can be harmed when something goes wrong.
