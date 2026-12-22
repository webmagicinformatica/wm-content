# Lab: Secure your AWS account and set a budget for the labs

**Goal:** Prepare your AWS account so the rest of the labs are safe to run. You will protect the root user with multi-factor authentication (MFA), work as an admin user, set a small monthly budget with three email alerts, fix your Region to us-east-1, and send one test prompt to Amazon Nova Lite in Amazon Bedrock.

**Where and cost:** Your own AWS account, in the AWS console in your browser. About 12 minutes. MFA, the Region setting and a budget with email alerts cost nothing. The one Bedrock prompt costs a fraction of a cent. Free Tier offers for new accounts change over time, so check the AWS Free Tier page for what your account includes.

## Before you start

- An AWS account you own, with its root email address and password.
- An authenticator app on your phone, or a passkey or security key.
- An email address you check, for budget alerts.

## Part 1: Protect the root user and switch to an admin user

1. Sign in to the AWS console as the **root user**. This means you use the account's email address and password.
2. Choose your account name in the top-right corner, then **Security credentials**.
3. In **Multi-factor authentication (MFA)**, choose **Assign MFA device**.
4. **Device name:** `root-mfa`. Choose a device type, for example **Authenticator app**, then **Next**.
5. Follow the on-screen steps. For an app, scan the QR code and enter two codes in a row. For a passkey or security key, follow your browser's prompts. Then choose **Add MFA**. The device now appears in the MFA list.
6. Check that the account has an admin user for daily work. If you already have one in IAM Identity Center or IAM, skip to step 7. If not, create one in IAM Identity Center:
   - Open **IAM Identity Center** and choose **Enable** if it isn't enabled yet.
   - **Users > Add user**. Username: `lab-admin`. Use your own email address. Complete the wizard.
   - **Permission sets > Create permission set > Predefined permission set > AdministratorAccess**, then complete the wizard.
   - **AWS accounts**, select your account, choose **Assign users or groups**, then select `lab-admin` and the `AdministratorAccess` permission set.
   - Accept the invitation email and set a password.
   - Screens in IAM Identity Center can change. If yours look different, follow the "Getting started" page in the current IAM Identity Center documentation.
7. Sign out. Sign in as your admin user, for example through the AWS access portal URL shown on the IAM Identity Center **Dashboard**. Use this user for every lab from now on.

## Part 2: Create a monthly budget with three alerts

1. Open **Billing and Cost Management** using the console search bar, then choose **Budgets > Create budget**.
2. Choose **Customize (advanced)** and **Cost budget**, then **Next**. The simplified template uses different alert levels, so it does not suit this lab.
3. Fill in the budget details:
   - **Budget name:** `ai-labs-monthly`
   - **Period:** Monthly
   - **Budget renewal type:** Recurring budget
   - **Budgeting method:** Fixed
   - **Enter your budgeted amount:** `10.00`
   
   Leave the scope as all AWS services, then choose **Next**.
4. Choose **Add an alert threshold** and fill in:
   - **Threshold:** `50`, set to **% of budgeted amount**
   - **Trigger:** Actual
   - **Email recipients:** your email address
5. Repeat step 4 twice more, with thresholds `80` and `100`. Choose **Next**.
6. Skip budget actions. Choose **Next**, then **Create budget**.

If Budgets shows an access-denied message for your admin user, billing access for IAM users and roles has not been turned on yet. To fix it:

1. Sign in as root.
2. Open the account menu and choose **Account**.
3. In **IAM user and role access to Billing information**, choose **Edit**, select **Activate IAM Access** and choose **Update**.
4. Sign in as your admin user again and repeat Part 2.

Remember that a budget alert only tells you about spending. It does not stop it. When an alert arrives, find the resource that is costing money and delete it.

**CLI fallback.** Use this only if you have the AWS CLI on your own computer, signed in as your admin user. Replace `111122223333` with your 12-digit account ID and `you@example.com` with your email address.

Save this as `budget.json`:

```json
{
  "BudgetName": "ai-labs-monthly",
  "BudgetLimit": { "Amount": "10", "Unit": "USD" },
  "TimeUnit": "MONTHLY",
  "BudgetType": "COST"
}
```

Save this as `notifications.json`:

```json
[
  { "Notification": { "NotificationType": "ACTUAL", "ComparisonOperator": "GREATER_THAN", "Threshold": 50, "ThresholdType": "PERCENTAGE" },
    "Subscribers": [ { "SubscriptionType": "EMAIL", "Address": "you@example.com" } ] },
  { "Notification": { "NotificationType": "ACTUAL", "ComparisonOperator": "GREATER_THAN", "Threshold": 80, "ThresholdType": "PERCENTAGE" },
    "Subscribers": [ { "SubscriptionType": "EMAIL", "Address": "you@example.com" } ] },
  { "Notification": { "NotificationType": "ACTUAL", "ComparisonOperator": "GREATER_THAN", "Threshold": 100, "ThresholdType": "PERCENTAGE" },
    "Subscribers": [ { "SubscriptionType": "EMAIL", "Address": "you@example.com" } ] }
]
```

Then run:

```bash
aws budgets create-budget --account-id 111122223333 --budget file://budget.json --notifications-with-subscribers file://notifications.json
aws budgets describe-budgets --account-id 111122223333
```

The first command prints nothing when it succeeds. The second lists `ai-labs-monthly` with a limit of 10 USD.

## Part 3: Set your Region to us-east-1

1. In the console's top bar, open the **Region** selector and choose **US East (N. Virginia) us-east-1**.
2. Write down the Region. Every lab uses it.
3. Some services, such as IAM and Billing, show **Global** instead of a Region. That is normal. When you open a service like Bedrock, check that the top bar says N. Virginia again.

## Part 4: Send a test prompt to Amazon Nova Lite

This step makes one small paid model call, which costs a fraction of a cent.

1. Search for **Amazon Bedrock** and open it. Confirm the Region is us-east-1.
2. In the left menu, open **Model catalog**. Filter **Provider** to **Amazon** and choose **Amazon Nova Lite**.
3. If the console asks you to request access or accept terms, do it now. Wait until the model shows as available. If Nova Lite is marked **Legacy** or isn't listed, use the newest Amazon Nova Lite version the catalog offers (for example Nova 2 Lite), here and in later labs.
4. Choose **Open in playground**, or open **Playgrounds > Chat / Text**, choose **Select model > Amazon > Nova Lite**, then **Apply**. Menu names in the Bedrock console change from time to time. If yours differ, check the current Amazon Bedrock documentation for the playground.
5. Type the prompt `In two sentences, what is a foundation model?` and choose **Run**.
6. Read the answer. Below it, look at the model metrics: input tokens, output tokens and latency.

**CLI fallback.** This requires the AWS CLI on your own computer:

```bash
aws bedrock-runtime converse --region us-east-1 --model-id amazon.nova-lite-v1:0 --messages '[{"role":"user","content":[{"text":"In two sentences, what is a foundation model?"}]}]'
```

The output is JSON. Your answer is inside `output.message.content`, and the `usage` field shows the token counts.

## Check your work

You are done when all three are true:

- **Security credentials** for the root user shows an MFA device.
- **Budgets** lists `ai-labs-monthly` with three alerts, at 50%, 80% and 100% of actual spend.
- The Nova Lite playground answered your test prompt.

## Clean up

Nothing to delete. Keep the budget and the MFA device for the rest of the course. Budget alerts of this kind cost nothing, and the playground chat keeps no resources.
