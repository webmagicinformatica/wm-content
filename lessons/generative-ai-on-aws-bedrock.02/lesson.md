# Your AWS account for Bedrock labs: Region, budget, IAM and model access

Picture this: you finish a lab late at night, close the browser and forget about it. A month later the bill shows a resource you never deleted. Or worse, someone finds an access key for your root user. A few minutes of setup before the first lab prevents both. This page walks through the account setup the Bedrock labs assume: a protected root user, an admin identity for daily work, a budget alert, one Region, working model access and AWS CloudShell.

## Protect the root user

The root user is the email address you used to create the account. It can do everything, including closing the account, and IAM policies can't limit it.

- Turn on **multi-factor authentication (MFA)** for the root user: account menu > **Security credentials** > **Assign MFA device**. An authenticator app or a security key works.
- Never create access keys for the root user.
- For daily work, sign in as an admin identity instead: a user in **IAM Identity Center** (preferred, because it gives you short-lived credentials) or an IAM user with administrator rights for the labs.

Use the root user only for the rare tasks that need it, such as changing the account's root email address or closing the account.

## Set a budget alert

**AWS Budgets** watches what you spend and emails you when you cross a threshold. For the labs, create a monthly cost budget of a small amount, for example US$10, with alerts at 50%, 80% and 100% of actual spend.

Path: **Billing and Cost Management > Budgets > Create budget**, then choose a cost budget, a monthly period, the amount and three alert thresholds with your email address.

A budget alert is a smoke alarm, not a sprinkler. It tells you about the fire; you still have to put it out. AWS does not stop or delete anything when an alert fires, so when you get one, open the bill, find the resource and delete it.

## Use one Region: us-east-1

Every lab runs in **US East (N. Virginia)**, `us-east-1`. It has the widest choice of models, and keeping everything in one Region makes clean-up simple: you look in one place.

Some models are not called directly in that Region. Instead you call them through a **cross-Region inference profile**, an ID that starts with `us.` or `global.`. For example, Amazon Nova 2 Lite is called in `us-east-1` as `us.amazon.nova-2-lite-v1:0`. The model card lists which IDs a model supports. Inference profiles are covered in more depth when we look at inference options.

## Model access today

You no longer request access to each model on a separate page. Serverless models are enabled by default.

| Model group | What you do |
|---|---|
| Amazon Nova models | Nothing. They work straight away. |
| Anthropic Claude models | Fill in a one-time first-time-use form describing your use case. |
| Some third-party models | Accept an AWS Marketplace subscription, which the console offers the first time you use the model. |

The labs use Amazon Nova models, so you can start without forms. If a later step uses a model that needs a form or a subscription, the console tells you.

## AWS CloudShell

**AWS CloudShell** is a terminal in your browser. Open it from the icon in the console's top bar. It is already signed in with your console session's credentials, so you never paste access keys. It comes with the AWS CLI, Python 3 and boto3 (the AWS SDK for Python) installed, and files in your home folder persist between sessions, so scripts you write in one lab are still there for the next.

A quick check that everything works:

```bash
aws sts get-caller-identity
aws bedrock list-foundation-models --by-provider amazon --query 'modelSummaries[].modelId'
```

The first command prints your account ID and the identity you are signed in as. The second prints a list of Amazon model IDs, such as `amazon.nova-micro-v1:0`.

## What the labs cost

The AWS Free Tier for new accounts changed in 2025 and now uses credits and a free plan. Don't assume a free allowance covers Bedrock: check the current Free Tier page for your account. The labs are designed to cost cents if you clean up as each guide says, and the final lab deletes everything.

## Try it

1. Sign in as the root user and confirm MFA is assigned, then sign out and sign in as your admin identity.
2. Create the monthly cost budget with alerts at 50%, 80% and 100%.
3. Switch the Region to US East (N. Virginia).
4. Open AWS CloudShell and run the two commands above.

Keep the budget, MFA and CloudShell: later labs rely on them. Nothing needs cleaning up.

## Common mistakes

- Doing lab work as the root user, or creating root access keys.
- Treating a budget alert as a spending cap. It only sends an email.
- Creating resources in several Regions and missing some at clean-up time.
- Calling a model by its plain ID when the model card says to use a `us.` or `global.` profile in your Region.

## Key terms

- **Root user**: the account owner identity with unlimited power; protect it with MFA and avoid using it.
- **IAM Identity Center**: the AWS service for workforce sign-in with short-lived credentials.
- **AWS Budgets**: alerts when actual or forecast cost crosses a threshold.
- **Cross-Region inference profile**: a model ID with a prefix such as `us.` or `global.` that lets Bedrock process your request in other Regions.
- **AWS CloudShell**: a browser terminal signed in as you, with the AWS CLI and Python ready.
