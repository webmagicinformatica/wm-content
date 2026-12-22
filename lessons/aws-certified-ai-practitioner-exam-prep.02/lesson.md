# Your AWS account for AI labs: budgets, MFA, one Region and Bedrock access

Imagine you build a knowledge base for a lab, close the browser tab and forget about it. A few weeks later a bill arrives for something that was still running. A few minutes of setup before your first lab protects you from that, and from someone taking over your account.

This page covers four things: a protected root user, a budget with email alerts, one Region for every lab, and access to the Amazon Bedrock models the labs use.

## What the labs cost

The AWS Free Tier and the free credits offered to new accounts have changed over time. Check the AWS Free Tier page to see what your account gets today, and don't assume a specific free allowance.

- Most labs cost a few cents, mainly for the tokens you send to a model and the tokens it sends back.
- Every lab ends with a clean-up step. Forgotten resources are the usual cause of surprise bills.
- Where a lab uses something that bills by the hour, the lab warns you before that step.

## Protect the root user

The **root user** is the identity created with the account. It can do anything, including closing the account and changing billing details. Protect it with **multi-factor authentication (MFA)**: a second proof of identity on top of the password.

1. Sign in as the root user.
2. Open the account menu (your account name, top right of the console) and choose **Security credentials**.
3. Under **Multi-factor authentication (MFA)**, choose **Assign MFA device** and follow the steps. A passkey or security key, or an authenticator app on your phone, all work.

## Work as an admin user, not root

For daily work, create a separate user with administrator rights and keep the root user for the rare tasks that need it.

- **IAM Identity Center** is the recommended way: create a user and give it the `AdministratorAccess` permission set for your account.
- An **IAM user** with the `AdministratorAccess` policy also works for a personal lab account.

Check the current IAM documentation for the exact steps. From now on, sign in as this admin user for every lab.

If you already have the AWS CLI configured on your computer, you can confirm who you are (optional, the labs don't need it):

```bash
aws sts get-caller-identity
```

The output is a small JSON document with `UserId`, `Account` and `Arn`. If the `Arn` ends in `:root`, you are using the root user. For an IAM Identity Center user it contains `assumed-role/AWSReservedSSO_AdministratorAccess`.

## AWS Budgets: a smoke alarm, not a sprinkler

**AWS Budgets** watches your spending and emails you when it crosses a threshold you set. For the labs, use a monthly cost budget of a small amount, for example US$10, with three alerts on actual spend:

| Alert | Fires when actual spend reaches | What you do |
|---|---|---|
| 1 | 50% (US$5) | Glance at Cost Explorer or the bill |
| 2 | 80% (US$8) | Find what is running and why |
| 3 | 100% (US$10) | Delete anything you no longer need |

The key idea: **a budget alert is not a spending cap.** AWS does not stop or delete your resources when you cross the amount. The alert is a smoke alarm: it tells you about the fire, and you still have to put it out.

Two more points:

- Billing data is not real time. It can take some hours to update, so an alert may arrive after the money is spent.
- A plain budget with email alerts like this one costs nothing. Budget actions are a separate feature; check the current AWS Budgets pricing page if you use them.

## One Region for every lab

A **Region** is a group of AWS data centres in one geographic area, such as US East (N. Virginia). Most resources live in exactly one Region, and the console shows only the resources of the Region you have selected.

Every lab uses **US East (N. Virginia), `us-east-1`**, because it has the widest choice of Amazon Bedrock models. Check the Region name in the console's top bar before each lab. If a resource seems to have disappeared, you are usually looking in a different Region. A few services, such as IAM and Budgets, are global, and the top bar shows that.

## Amazon Bedrock model access

**Amazon Bedrock** gives you foundation models through one managed service. The labs use **Amazon Nova** models (Micro, Lite and Pro) and **Amazon Titan Text Embeddings V2**.

How access works has changed over time. If the console asks you to request access or accept terms for a model, do it once; after that, the model is ready when a lab needs it. Models also retire over time: if a model a lab names is marked **Legacy** or is missing from the catalog, use the newest Amazon Nova model of a similar size (for example Nova 2 Lite) and follow the same steps. Check the current Bedrock documentation for the details.

## Worked example

Asha sets up her lab account in about ten minutes:

1. She adds a passkey to the root user, then creates `asha-admin` in IAM Identity Center with `AdministratorAccess`.
2. Signed in as `asha-admin`, she creates the budget `ai-labs-monthly`: US$10 a month, alerts at 50%, 80% and 100% of actual spend, sent to her email.
3. She switches the top bar to US East (N. Virginia).
4. In Amazon Bedrock she opens the model catalog, finds Amazon Nova Lite and sends "Say hello in one sentence" in the chat playground. The answer appears, so her account, Region and model access all work. The prompt cost a tiny amount; the current Bedrock pricing page shows the rate per token.

## Try it

1. Sign in as root, go to the account menu > **Security credentials** and assign an MFA device.
2. Create an admin user in IAM Identity Center (or IAM), sign out of root and sign in as that user.
3. Open **Billing and Cost Management > Budgets > Create budget**. Choose **Customize (advanced)** and **Cost budget**. Set period **Monthly**, a recurring fixed amount (for example `10`), then add alert thresholds of `50`, `80` and `100` percent of the budgeted amount, triggered on **Actual** spend, with your email address.
4. Select **US East (N. Virginia)** in the top bar.
5. Open **Amazon Bedrock**, find **Amazon Nova Lite** in the model catalog and send one test prompt in the chat playground. Accept terms or request access if the console asks.
6. Clean up: nothing to delete. Keep the MFA device, the admin user and the budget for later labs. If you stop using the account, delete the budget from the Budgets page.

## Common mistakes

- Doing lab work as the root user instead of an admin user.
- Treating a budget as a hard limit and leaving resources running after an alert.
- Creating a resource in one Region and looking for it in another.
- Skipping a lab's clean-up step because "it only costs cents".
- Assuming a free allowance without checking the current Free Tier page.

## Key terms

- **Root user**: the identity created with the account; it has full control.
- **MFA**: a second proof of identity, such as a passkey or an authenticator app code.
- **IAM Identity Center**: the AWS service for managing users and their access to accounts.
- **AWS Budgets**: a service that tracks spending against an amount and sends alerts.
- **Region**: a geographic area with its own AWS data centres, such as `us-east-1`.
- **Amazon Bedrock**: a managed service for using foundation models through one API.
- **Amazon Nova**: Amazon's own family of foundation models.
