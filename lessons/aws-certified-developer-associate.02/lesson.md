# A developer lab account: budget, admin access, us-east-1 and AWS CloudShell

The fastest way to learn AWS development is to build, break and fix things in a real account. The fastest way to get a surprise bill is to do that carelessly. A few minutes of setup gives you a safe place to practise: the right identity, a budget alert, one Region, and a shell in your browser with every tool the labs need.

## Use the right account and identity

- Use a **personal or sandbox account**, never one that runs production systems or holds real customer data.
- Turn on **MFA for the root user**, then stop using root for daily work.
- Sign in as an **administrator** through **IAM Identity Center** (recommended) or an IAM user with MFA. Labs create roles and policies, so you need broad permissions in a sandbox; in real projects you'd use least privilege.
- Never create **access keys** for the lab. CloudShell is already signed in as you, with short-lived credentials.

## Set a budget alert

In **Billing and Cost Management → Budgets**, create a **monthly cost budget** with a small amount and email alerts at, for example, 50%, 80% and 100% of actual spend, plus a forecast alert.

A budget is an **alert, not a spending cap**. It tells you when spending crosses a line; it doesn't stop anything. You still have to delete resources. Billing data can also lag by several hours.

Many lab steps fit in the **AWS Free Tier**, which has changed over time and differs between older and newer accounts, so check the current Free Tier page for what your account includes.

## One Region: us-east-1

Most AWS resources are **Regional**: a function in one Region is invisible from another. Forgetting which Region you used is the most common reason for "my resource disappeared" and for forgotten charges. Every lab uses **US East (N. Virginia), us-east-1**, which also has the widest choice of services and AI models.

- Check the **Region picker** at the top right of the console before every lab.
- In CloudShell, `echo $AWS_REGION` (or `aws configure list`) shows the Region, which follows the console's Region.

## AWS CloudShell

**AWS CloudShell** is a browser-based terminal opened from the icon in the console's top bar. It's already authenticated as you, and includes:

- the **AWS CLI v2**, **Python 3** with **boto3**, Node.js and npm, git, and the **AWS SAM CLI**;
- **1 GB of persistent storage** in your home directory per Region; files outside it are lost when the session ends;
- an upload and download option in the Actions menu.

The labs don't rely on **Docker**: anything that needs containers (`sam local`, image builds) is optional or done with AWS CodeBuild instead.

Your first command:

```bash
aws sts get-caller-identity
```

It returns your account ID, your user or role ARN, and confirms the CLI works.

## Name, tag and clean up

- Start every lab resource name with **`dva-`** (`dva-orders`, `dva-sam-app`), so you can find leftovers by name.
- Add a tag such as `project=dva` where the console offers it; **Tag Editor** in Resource Groups can then list everything with that tag across services.
- Every lab ends with **Clean up** steps. Do them the same day, and check the Billing console for anything unexpected once a week.

## Worked example

A learner finishes a lab late at night and closes the tab. With a US$1 practice budget, the 50% alert arrives two days later: a test API Gateway cache was left on. They open Tag Editor, search for `project=dva`, find the stage, turn caching off and delete the stack. Total cost: under a dollar, because the alert came early.

## Try it

1. Turn on MFA for the root user if it's off, and sign in as an admin identity.
2. Create a monthly cost budget with email alerts.
3. Switch the console to us-east-1, open CloudShell and run `aws sts get-caller-identity`.
4. Nothing billable was created; the budget itself is free for the first budgets in an account (check the current pricing page).

## Exam tips

- Applications on AWS use **roles and temporary credentials**, not long-term access keys.
- The CLI and SDKs find credentials through the **credential provider chain**; CloudShell supplies them automatically.
- Most resources are **Regional**: when something "disappears", check the Region first.

## Key terms

- **IAM Identity Center**: central sign-in for people across AWS accounts.
- **AWS Budgets**: alerts when costs cross a threshold.
- **Region**: a geographic area with its own copy of most AWS services.
- **AWS CloudShell**: a browser terminal already signed in to your account.
