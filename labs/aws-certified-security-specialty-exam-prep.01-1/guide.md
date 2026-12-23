# Lab: Secure your lab account and open CloudShell

**Goal:** protect the root user with MFA, switch to an admin identity for daily work, set a small monthly budget with three email alerts, and confirm from AWS CloudShell and CloudTrail who you are signed in as.

**Where and cost:** your own AWS account, in the AWS Management Console and AWS CloudShell in your browser, Region US East (N. Virginia) `us-east-1`. About 15 minutes. MFA, IAM, CloudShell and CloudTrail Event history have no charge, and a simple cost budget with email alerts like this one costs nothing.

**Before you start:**

- Use an account for learning only, never a production or shared team account.
- Have the root user's email address and password ready, plus a phone with an authenticator app or a security key or passkey.
- Use an email address you read for the budget alerts.

## Step 1: Turn on MFA for the root user

1. Go to `https://console.aws.amazon.com/`, choose **Root user**, and sign in with the account's email address and password.
2. In the top right, open the account menu (your account name) and choose **Security credentials**.
3. Under **Multi-factor authentication (MFA)**, choose **Assign MFA device**.
4. **Device name:** `root-mfa`. Choose the type you have:
   - **Passkey or security key**: follow the browser prompts.
   - **Authenticator app**: choose **Show QR code**, scan it with the app, then type two codes in a row into **MFA code 1** and **MFA code 2**.
5. Choose **Add MFA**. The **Multi-factor authentication (MFA)** list now shows your device.

While you are still signed in as root, let IAM identities see billing pages, which you need for the budget:

6. Open the account menu and choose **Account**.
7. Scroll to **IAM user and role access to Billing information**, choose **Edit**, select **Activate IAM Access** and choose **Update**.

## Step 2: Create an admin identity and stop using root

If you already sign in through IAM Identity Center with an `AdministratorAccess` permission set, use that and skip to step 2.8. Otherwise create an IAM admin user:

1. Open **IAM > Users > Create user**.
2. **User name:** `admin-<your-initials>`. Select **Provide user access to the AWS Management Console** and, if asked, **I want to create an IAM user**.
3. **Console password:** **Custom password**, type a strong password. Choose **Next**.
4. **Permissions options:** **Add user to group > Create group**. **User group name:** `Admins`. Select the policy `AdministratorAccess` and choose **Create user group**.
5. Select the `Admins` group, choose **Next**, then **Create user**.
6. Copy the **Console sign-in URL** shown (it looks like `https://111122223333.signin.aws.amazon.com/console`).
7. Open the new user, go to the **Security credentials** tab and choose **Assign MFA device**. Add a device as you did for root.
8. Sign out of the root user. Sign in again with the sign-in URL (or your access portal), your admin user name and password, and your MFA code.

From now on, use this identity for every lab. Keep the root password and MFA device somewhere safe.

## Step 3: Create a monthly cost budget with three alerts

1. In the console search bar, type **Budgets** and open **Billing and Cost Management > Budgets**.
2. Choose **Create budget**.
3. **Budget setup:** **Customize (advanced)**. **Budget types:** **Cost budget**. Choose **Next**.
4. **Budget name:** `lab-monthly-budget`. **Period:** **Monthly**. **Budget renewal type:** **Recurring budget**. **Budgeting method:** **Fixed**. **Enter your budgeted amount:** `10.00`.
5. **Budget scope:** **All AWS services**. Choose **Next**.
6. Choose **Add an alert threshold**: **Threshold** `50`, **% of budgeted amount**, **Trigger** **Actual**, and type your email address under **Email recipients**.
7. Choose **Add an alert threshold** twice more, for `80` and `100`, with the same trigger and email.
8. Choose **Next**, skip **Attach actions** with **Next**, review, and choose **Create budget**.

**CLI fallback.** In CloudShell (step 5 opens it), replace `you@example.com` and run:

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
EMAIL=you@example.com

cat > budget.json <<'EOF'
{"BudgetName":"lab-monthly-budget","BudgetLimit":{"Amount":"10","Unit":"USD"},"TimeUnit":"MONTHLY","BudgetType":"COST"}
EOF

cat > notifications.json <<EOF
[
 {"Notification":{"NotificationType":"ACTUAL","ComparisonOperator":"GREATER_THAN","Threshold":50,"ThresholdType":"PERCENTAGE"},"Subscribers":[{"SubscriptionType":"EMAIL","Address":"$EMAIL"}]},
 {"Notification":{"NotificationType":"ACTUAL","ComparisonOperator":"GREATER_THAN","Threshold":80,"ThresholdType":"PERCENTAGE"},"Subscribers":[{"SubscriptionType":"EMAIL","Address":"$EMAIL"}]},
 {"Notification":{"NotificationType":"ACTUAL","ComparisonOperator":"GREATER_THAN","Threshold":100,"ThresholdType":"PERCENTAGE"},"Subscribers":[{"SubscriptionType":"EMAIL","Address":"$EMAIL"}]}
]
EOF

aws budgets create-budget --account-id "$ACCOUNT_ID" \
  --budget file://budget.json \
  --notifications-with-subscribers file://notifications.json
```

The command prints nothing when it succeeds. To list the alerts:

```bash
aws budgets describe-notifications-for-budget \
  --account-id "$ACCOUNT_ID" --budget-name lab-monthly-budget \
  --query 'Notifications[].Threshold'
```

You should see `50.0`, `80.0` and `100.0`. Remember that these alerts only send email. They don't stop anything from running.

## Step 4: Switch to US East (N. Virginia)

1. In the console's top bar, open the Region selector, to the left of your account name.
2. Choose **US East (N. Virginia) us-east-1**. The selector now shows **N. Virginia**.

Check this selector at the start of every lab.

## Step 5: Open CloudShell and check who you are

1. Choose the **CloudShell** icon in the top bar (a small terminal symbol), or search for **CloudShell**. The first start takes a minute.
2. Run:

```bash
aws sts get-caller-identity
```

You should see JSON with `UserId`, `Account` and `Arn`. The ARN ends in `user/admin-<your-initials>`, or contains `assumed-role/AWSReservedSSO_AdministratorAccess` if you use IAM Identity Center. It must **not** end in `:root`.

3. Confirm that the root user has MFA:

```bash
aws iam get-account-summary --query 'SummaryMap.AccountMFAEnabled'
```

The output is `1`. A `0` means the root user has no MFA device: go back to step 1.

## Step 6: Find your events in CloudTrail

1. Open **CloudTrail > Event history** (keep the Region on us-east-1).
2. Under **Lookup attributes**, choose **Event name**, type `ConsoleLogin` and press Enter. Open the newest event and check **User name** and, in the event record, `"ConsoleLogin": "Success"` and `"MFAUsed": "Yes"`.
3. Change the value to `CreateBudget`. You should see the event from step 3, with event source `budgets.amazonaws.com`.

Events can take several minutes to appear, so refresh if the list is empty. Sign-in events are not always recorded in us-east-1: CloudTrail records a root user sign-in in us-east-1, us-east-2 or us-west-2, and an IAM user sign-in through the global sign-in page in us-east-1 or, when the browser remembers your account, in us-east-2, eu-north-1 or ap-southeast-2. If you can't find a sign-in here, switch the Region and look again.

## Check your work

- **Security credentials** for the root user lists an MFA device, and `AccountMFAEnabled` is `1`.
- **Budgets** shows `lab-monthly-budget` with three alerts, at 50%, 80% and 100% of actual spend.
- `aws sts get-caller-identity` shows your admin user or Identity Center role, not root.
- **Event history** shows your `ConsoleLogin` (and your `CreateBudget`).

## Clean up

Nothing to delete: keep the budget and MFA for the rest of the course (budgets of this kind cost nothing). The files `budget.json` and `notifications.json` in your CloudShell home directory, if you used the CLI fallback, are harmless; you can remove them with `rm budget.json notifications.json`.
