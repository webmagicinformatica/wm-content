# Lab: Make your AWS account safe for learning

**Goal:** protect the root user with MFA, work as a separate admin identity, set a budget that warns you before costs grow, and check who you are signed in as from AWS CloudShell.

**Where and cost:** your own AWS account, in the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 20 minutes. Everything here is free.

**Before you start:** have your root user email address and password ready, and an authenticator app on your phone (or a passkey or security key).

## 1. Add MFA to the root user

1. Sign in at the AWS console with **Root user** and your account email address.
2. Choose your account name at the top right, then **Security credentials**.
3. Under **Multi-factor authentication (MFA)**, choose **Assign MFA device**. If a device is already listed (AWS now asks root users to register one at sign-in), skip to section 2.
4. Device name: `root-mfa`. Choose **Authenticator app** (or **Passkey or security key**) and choose **Next**.
5. For an authenticator app, scan the QR code, then type two codes in a row into **MFA code 1** and **MFA code 2**. Choose **Add MFA**.

The **Multi-factor authentication (MFA)** list now shows your device.

## 2. Create an admin identity for daily work

Pick one route.

**Route A, an IAM user (simplest, and keeps a free-plan account on the free plan):**

1. Open **IAM**, choose **Users**, then **Create user**.
2. User name: `clf-admin`. Select **Provide user access to the AWS Management Console**, choose **I want to create an IAM user**, set a **Custom password**, and clear **Users must create a new password at next sign-in**. Choose **Next**.
3. Choose **Attach policies directly**, search for `AdministratorAccess`, select it, choose **Next**, then **Create user**.
4. Copy the **Console sign-in URL** shown on the last page.
5. Open the user, choose the **Security credentials** tab, and assign an MFA device to this user too.

**Route B, IAM Identity Center:** enable it, create a user, create a permission set from `AdministratorAccess` and assign it to your account. Enabling it creates an organization; on the free plan that upgrades the account to a paid plan, so use Route A if you want to stay on the free plan.

Sign out of the root user, and sign back in with the console sign-in URL (or the access portal URL) as your admin identity. Use this identity for every later lab.

## 3. Create a budget with two alerts

1. Open **Billing and Cost Management**, then **Budgets**, and choose **Create budget**.
2. Choose **Customize (advanced)**, then **Cost budget**, and choose **Next**.
3. Budget name: `clf-monthly`. Period: **Monthly**. Budgeting method: **Fixed**. Amount: `10` (US$10). Choose **Next**.
4. Choose **Add an alert threshold**: Threshold `80`, **% of budgeted amount**, Trigger **Actual**, and your email address.
5. Add a second alert: Threshold `100`, **% of budgeted amount**, Trigger **Forecasted**, same email address.
6. Choose **Next**, skip actions, and choose **Create budget**.

If you see an access message in Billing as the IAM user, sign in as root once, open **Account**, and turn on **IAM user and role access to Billing information**.

## 4. Look at Regions and global services

1. In the top bar, open the Region selector and choose **US East (N. Virginia) us-east-1**.
2. Open **IAM**: the Region selector shows **Global**. Do the same for **Route 53** and **CloudFront**.
3. Open **Amazon EC2**: the selector shows a Region again, because EC2 resources live in one Region.

## 5. Check who you are in CloudShell

1. Choose the **CloudShell** icon in the top bar (a terminal symbol) and wait for the prompt.
2. Run:

```bash
aws sts get-caller-identity
```

The output is JSON with `UserId`, `Account` and `Arn`. For Route A the `Arn` ends in `:user/clf-admin`; for Route B it contains `assumed-role/AWSReservedSSO_`. If it ends in `:root`, you're still the root user: sign out and sign in as your admin identity.

## 6. See your Free Tier plan

1. Open **Billing and Cost Management** and choose **Free Tier** in the left menu.
2. Note whether your account is on the **free plan** or the **paid plan**, how many credits remain, and when the free plan ends. Plan terms change, so read the page rather than relying on memory.

## Check your work

- **Security credentials** for the root user lists an assigned MFA device.
- You are signed in as `clf-admin` (or your Identity Center user), not root.
- **Budgets** shows `clf-monthly` with two alerts: 80% actual and 100% forecasted.
- `aws sts get-caller-identity` shows a non-root ARN.

## Clean up

Nothing to delete. Keep the budget and the admin identity: you'll use them for the rest of the labs.
