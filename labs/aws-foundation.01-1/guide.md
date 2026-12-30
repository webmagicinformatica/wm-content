# Lab: Secure a new AWS account with root MFA, an admin sign-in and a budget alert

## Goal

A new AWS account starts with one very powerful sign-in: the root user. In this lab you lock the root user down with MFA, set a small budget that emails you before spending gets out of hand, and create an everyday admin sign-in through IAM Identity Center. From now on you use that sign-in, not root.

## Where and cost

- **Where:** your own AWS account (on the Free plan, see the note at the end of Step 3), in the AWS Management Console and AWS CloudShell in your browser.
- **Time:** about 30 minutes.
- **Cost:** nothing. MFA, IAM Identity Center and CloudShell have no charge, and your first two budgets are free.

## Before you start

- You need the email address and password you used to create the account, and a phone with an authenticator app (for example Google Authenticator or Microsoft Authenticator) or a passkey on your phone or computer.
- Pick a **home Region** close to you, for example Asia Pacific (Mumbai) `ap-south-1` or US East (N. Virginia) `us-east-1`, and use it throughout. The Region selector is at the top right of the console.

## Step 1: Add MFA to the root user and check for access keys

1. Go to the AWS sign-in page, choose **Root user**, enter the account email address and password, and sign in.
2. Open the account menu at the top right (your account name) and choose **Security credentials**.
3. Under **Multi-factor authentication (MFA)**, choose **Assign MFA device**. If AWS already asked you to register a device when you signed in, you will see it listed here; you can skip to step 7.
4. **Device name:** `root-mfa`. **MFA device:** choose **Passkey or security key** or **Authenticator app**. Choose **Next**.
5. For a passkey, follow your browser's prompts to save it on your phone or computer. For an authenticator app, choose **Show QR code**, scan it with the app, then type two consecutive codes into **MFA code 1** and **MFA code 2**.
6. Choose **Add MFA**. The device now appears in the MFA list.
7. Scroll to **Access keys**. It should say you have no access keys. If any key is listed, choose **Actions > Deactivate**, then **Actions > Delete**. Root access keys are never needed for day-to-day work.

## Step 2: Create a monthly budget with two alerts

1. In the console search bar type `Budgets` and open **Budgets** (part of Billing and Cost Management).
2. Choose **Create budget**. Under **Budget setup** choose **Customize (advanced)**, under **Budget types** choose **Cost budget**, then **Next**.
3. **Budget name:** `monthly-5-usd`. **Period:** Monthly. **Renewal type:** Recurring budget. **Budgeting method:** Fixed. **Enter your budgeted amount:** `5.00`. Leave the scope as **All AWS services**. Choose **Next**.
4. Choose **Add an alert threshold**. **Threshold:** `80`, **% of budgeted amount**. **Trigger:** Actual. **Email recipients:** your email address.
5. Choose **Add an alert threshold** again. **Threshold:** `100`, **% of budgeted amount**. **Trigger:** Forecasted. **Email recipients:** your email address.
6. Choose **Next**, skip **Attach actions** with **Next**, review, and choose **Create budget**.
7. While you are in billing: open the account menu > **Account**, find **IAM user and role access to Billing information**, choose **Edit**, select **Activate IAM Access** and **Update**. This lets your new admin sign-in see the budget later.

## Step 3: Turn on IAM Identity Center and create your admin user

1. Check the Region selector shows your home Region. Search for `IAM Identity Center` and open it.
2. **Free plan accounts, read the note at the end of this step first.** Choose **Enable**. When asked, choose to enable it **with AWS Organizations** (the recommended option); this creates an organization with your account as the management account.
3. In the left menu choose **Users > Add user**.
   - **Username:** for example `asha.admin`.
   - **Password:** Send an email to this user with password setup instructions.
   - **Email address** and **Confirm email address:** your email address.
   - **First name**, **Last name** and **Display name:** your name.
   Choose **Next**, skip groups with **Next**, then **Add user**.
4. Choose **Permission sets > Create permission set**. Select **Predefined permission set**, choose **AdministratorAccess**, then **Next**. Keep the name `AdministratorAccess` and a **Session duration** of 1 hour. Choose **Next**, then **Create**.
5. Choose **AWS accounts** (under Multi-account permissions). Tick your account and choose **Assign users or groups**. On the **Users** tab tick your user, choose **Next**, tick **AdministratorAccess**, choose **Next**, then **Submit**.
6. Open **Dashboard** and copy the **AWS access portal URL**. It looks like `https://d-1234567890.awsapps.com/start`. Bookmark it.

Note for the Free plan: creating or joining an organization **automatically upgrades a Free plan account to the Paid plan**. You can then no longer use or earn Free Tier credits, so usage is billed at normal rates instead of the account simply stopping (your budget from Step 2 will warn you). Without an organization, IAM Identity Center can only make an account instance, which cannot give access to AWS accounts. If you want to stay on the Free plan, skip Step 3 and use this fallback instead:

- Open **IAM > Users > Create user**. **User name:** for example `asha.admin`. Tick **Provide user access to the AWS Management Console**, choose **I want to create an IAM user**, set a **Custom password**, and untick **Users must create a new password at next sign-in** if you like. Choose **Next**.
- Choose **Attach policies directly**, tick **AdministratorAccess**, choose **Next**, then **Create user**. Copy the **Console sign-in URL** (it looks like `https://111122223333.signin.aws.amazon.com/console`) and bookmark it.
- Open the user, go to **Security credentials > Assign MFA device** and add MFA the same way as for root.
- In Step 4, sign in at that sign-in URL as the IAM user instead of using the access portal. In Step 5, the ARN shows `arn:aws:iam::111122223333:user/asha.admin` instead of an assumed role. Wherever later labs say "sign in through your IAM Identity Center access portal", use this IAM user.

## Step 4: Sign in as your admin user

1. Open the invitation email from AWS and choose **Accept invitation**. Set a password for your user.
2. If you are asked to register an MFA device for this user, do it, the same way as for root.
3. In the console, open the account menu and choose **Sign out**.
4. Open your access portal URL and sign in as your new user. On the **Accounts** tab, expand your account and choose **AdministratorAccess** (the role name link) to open the console.
5. At the top right you now see something like `AdministratorAccess/asha.admin`. Open **CloudShell** with the terminal icon in the top bar (or search for `CloudShell`). The first start takes a minute.

## Step 5: Check who you are

In CloudShell run:

```bash
aws sts get-caller-identity
```

You get JSON with three fields. **Account** is your 12-digit account ID. **Arn** looks like `arn:aws:sts::111122223333:assumed-role/AWSReservedSSO_AdministratorAccess_0a1b2c3d4e5f6789/asha.admin`. That `assumed-role` part is the point: you are not root and not a long-lived IAM user. You are using temporary credentials from a role that IAM Identity Center created for the AdministratorAccess permission set.

## Check your work

- Root user: **Security credentials** lists one MFA device and no access keys.
- **Budgets** shows `monthly-5-usd` with two alerts: 80% actual and 100% forecasted.
- You signed in through the access portal, and `aws sts get-caller-identity` in CloudShell shows an `assumed-role/AWSReservedSSO_AdministratorAccess_...` ARN.

## Clean up

Keep everything: the root MFA, the budget and the Identity Center user are used in later labs. Nothing here costs money. Store the root password and MFA device somewhere safe, and only sign in as root for the few tasks that need it.
