# Lab: Prepare your lab account: MFA, a budget, an anomaly monitor and CloudShell

## Goal

Make your AWS account safe for every DOP-C02 lab: the root user is protected, you work as an admin identity, and you get an email before spending surprises you.

## Where and cost

- Your own AWS account, in the AWS console and AWS CloudShell in your browser.
- About 15 minutes.
- Cost: nothing. Budgets (the first two are free), Cost Anomaly Detection and CloudShell have no charge.

## Before you start

- An AWS account you own, and access to the root user's email address.
- An authenticator app on your phone, or a security key.
- Watch the lesson "A safe AWS account for security labs: root MFA, an admin user, a budget and CloudShell".
- A new account can start on the **AWS Free plan**, whose credits pay for most lab costs in this course. A few services are not available on the Free plan; if a lab says a service is unavailable, upgrade the account to the Paid plan (remaining credits still apply). Every lab states its cost either way.

## Step 1: Protect the root user and stop using it

1. Sign in as the root user. Open the account menu (your account name, top right) > **Security credentials**.
2. Under **Multi-factor authentication (MFA)**, check that a device is listed. If not, choose **Assign MFA device**, name it `root-mfa`, choose **Authenticator app** or **Passkey or security key**, and follow the prompts.
3. Make sure you have an everyday admin identity. If your account uses **IAM Identity Center**, sign in through its access portal with a permission set such as `AdministratorAccess`. If not, open **IAM > Users > Create user**, name it `lab-admin`, allow console access, attach `AdministratorAccess`, and turn on MFA for it too.
4. Sign out of root and sign in with the admin identity. Use it for the rest of the course.

## Step 2: Create a budget with three alerts

1. Open **Billing and Cost Management > Budgets > Create budget**.
2. Choose **Customize (advanced)**, then **Cost budget**, and choose **Next**.
3. Budget name: `lab-monthly`. Period: **Monthly**. Budgeting method: **Fixed**. Amount: `15` (US dollars).
4. Choose **Next**, then **Add an alert threshold** three times:
   - `50` % of budgeted amount, trigger **Actual**, your email address.
   - `80` %, **Actual**, your email.
   - `100` %, **Actual**, your email.
5. Choose **Next** twice, then **Create budget**.

A budget sends emails; it does not stop resources. You still clean up after every lab.

## Step 3: Check the cost anomaly monitor

1. Open **Billing and Cost Management > Cost Anomaly Detection**.
2. On the **Cost monitors** tab, look for a monitor of type **AWS services**. Many accounts have a default one.
3. If there is none, choose **Create monitor**, choose **AWS services**, name it `lab-services`, and choose **Next**.
4. Add an alert subscription: name `lab-daily`, frequency **Daily summaries**, your email, and a threshold such as **$5 above expected spend**. Choose **Create monitor**.

## Step 4: Open CloudShell in us-east-1

1. In the Region selector at the top right, choose **US East (N. Virginia) us-east-1**.
2. Choose the CloudShell icon (a terminal symbol) in the top bar. Wait for the prompt.
3. Run:

```bash
aws sts get-caller-identity
```

The output is JSON with `UserId`, `Account` and `Arn`. The `Arn` should name your admin user or an `AWSReservedSSO_...` role, not `root`.

4. Run:

```bash
aws organizations describe-organization
```

If your account belongs to an organization, you see its ID and management account. An `AWSOrganizationsNotInUseException` error simply means the account is not in an organization yet. Note which one you got; later labs work either way.

## Check your work

- The root user's **Security credentials** page lists an MFA device.
- **Budgets** shows `lab-monthly` with three alerts.
- **Cost Anomaly Detection** lists an AWS services monitor.
- `aws sts get-caller-identity` shows your admin identity.

## Clean up

Nothing to delete: keep the budget, the anomaly monitor and MFA for the rest of the course. They cost nothing.

## Troubleshooting

- **You cannot see Billing pages as the admin user:** sign in as root once, open the account menu > **Account**, and under **IAM user and role access to Billing information** choose **Edit** and activate it.
- **CloudShell does not open:** CloudShell is not offered in every Region; switch to us-east-1.
- **No MFA option for root:** you are signed in as an IAM user; root sign-in uses the account email address.
