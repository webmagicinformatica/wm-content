# Lab: Secure your lab account and open CloudShell

**Goal:** protect your AWS account before any other lab: MFA on the root user, a daily admin identity, a monthly budget with three email alerts, the console set to us-east-1, and a first look at AWS CloudShell and the Availability Zones behind your account.

**Where and cost:** your own AWS account, in the AWS Management Console and AWS CloudShell in your browser. About 15 minutes. Nothing in this lab is charged: MFA, a simple cost budget with email alerts, and CloudShell use add nothing to your bill.

**Before you start:**

- A personal or sandbox AWS account that you can sign in to as the root user (the email address you signed up with). Never use a production account for labs.
- An MFA method ready: a passkey or security key, or an authenticator app on your phone.
- If your organization already gave you an admin identity (an IAM Identity Center user or an IAM user), have its sign-in details ready.

## Part 1: Turn on MFA for the root user

1. Sign in to the console at `https://console.aws.amazon.com/` as the **Root user**.
2. Choose your account name in the top-right corner, then **Security credentials**.
3. In the **Multi-factor authentication (MFA)** section, choose **Assign MFA device**.
4. **Device name:** `root-mfa`. **MFA device:** choose **Passkey or security key** or **Authenticator app**, then **Next**.
5. Follow the prompts: touch your key or use your passkey, or scan the QR code with your authenticator app and enter two consecutive codes.
6. Choose **Add MFA**. The MFA section now lists `root-mfa`.

## Part 2: Sign in as your admin identity

From now on, use an admin identity, not root.

7. If you already have an IAM Identity Center user with administrator access, sign out and sign in through your **AWS access portal** URL, then open your account with the administrator permission set.
8. If you do not, create an IAM admin user while you are still signed in as root:
   1. Open **IAM > Users > Create user**. **User name:** `lab-admin`. Tick **Provide user access to the AWS Management Console**, choose **I want to create an IAM user**, set a strong custom password and untick **Users must create a new password at next sign-in** if you prefer. Choose **Next**.
   2. Choose **Attach policies directly**, tick **AdministratorAccess**, then **Next** and **Create user**. Copy the **Console sign-in URL**.
   3. Open the new user, go to the **Security credentials** tab and choose **Assign MFA device** to protect it too.
9. Sign out of root, open the console sign-in URL, and sign in as `lab-admin` (or your Identity Center user). Use this identity for the rest of the labs.

## Part 3: Create a monthly cost budget with three alerts

10. In the console search bar, open **Billing and Cost Management**, then choose **Budgets** in the left menu and **Create budget**. (If you see a message that you lack billing access, sign in as root once, open **Account**, and under **IAM user and role access to Billing information** choose **Edit** and activate it.)
11. **Budget setup:** choose **Customize (advanced)**. **Budget types:** **Cost budget**. Choose **Next**.
12. **Budget name:** `lab-monthly-10`. **Period:** **Monthly**. **Budget renewal type:** **Recurring budget**. **Budgeting method:** **Fixed**. **Enter your budgeted amount:** `10`. Leave the scope as **All AWS services**. Choose **Next**.
13. Choose **Add an alert threshold**. **Threshold:** `50`, **% of budgeted amount**. **Trigger:** **Actual**. **Email recipients:** your email address.
14. Choose **Add an alert threshold** twice more and set thresholds of `80` and `100`, both **Actual**, with the same email address.
15. Choose **Next**, skip **Attach actions** with **Next**, review, and choose **Create budget**.

Remember: these alerts warn you; they never stop or delete anything.

CLI fallback (run in CloudShell after Part 4 opens it; replace the email address):

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
aws budgets create-budget --account-id "$ACCOUNT_ID" \
  --budget '{"BudgetName":"lab-monthly-10","BudgetLimit":{"Amount":"10","Unit":"USD"},"TimeUnit":"MONTHLY","BudgetType":"COST"}' \
  --notifications-with-subscribers \
  '[{"Notification":{"NotificationType":"ACTUAL","ComparisonOperator":"GREATER_THAN","Threshold":50,"ThresholdType":"PERCENTAGE"},"Subscribers":[{"SubscriptionType":"EMAIL","Address":"you@example.com"}]},
    {"Notification":{"NotificationType":"ACTUAL","ComparisonOperator":"GREATER_THAN","Threshold":80,"ThresholdType":"PERCENTAGE"},"Subscribers":[{"SubscriptionType":"EMAIL","Address":"you@example.com"}]},
    {"Notification":{"NotificationType":"ACTUAL","ComparisonOperator":"GREATER_THAN","Threshold":100,"ThresholdType":"PERCENTAGE"},"Subscribers":[{"SubscriptionType":"EMAIL","Address":"you@example.com"}]}]'
```

The command prints nothing when it succeeds. Use either the console or the CLI, not both, or you will get an error that the budget already exists.

## Part 4: Switch to us-east-1 and open CloudShell

16. In the console's top bar, open the **Region selector** (next to your account name) and choose **US East (N. Virginia) us-east-1**.
17. Choose the **CloudShell** icon (a terminal symbol) in the top bar. Wait for the prompt to appear.
18. Check which identity you are using:

    ```bash
    aws sts get-caller-identity
    ```

    You should see your 12-digit `Account` and an `Arn` ending in `user/lab-admin`, or an `assumed-role/AWSReservedSSO_...` ARN for an Identity Center user. If the ARN ends in `:root`, sign out and sign in as your admin identity.

19. List the Availability Zones with their names and IDs:

    ```bash
    aws ec2 describe-availability-zones --query 'AvailabilityZones[].[ZoneName,ZoneId]' --output table
    ```

    You should see a table with one row per zone, such as `us-east-1a` next to an ID like `use1-az4`.

20. Write down how many Availability Zones us-east-1 has, and which AZ ID sits behind each name in your account. Names are mapped per account, so your `us-east-1a` may not be the same physical zone as someone else's; the AZ IDs are the same everywhere.

## Check your work

- **Security credentials** for the root user lists an MFA device.
- **Budgets** shows `lab-monthly-10` with three alerts (50%, 80% and 100% of actual cost).
- `aws sts get-caller-identity` in CloudShell shows your admin user or Identity Center role, not root.
- You have a table of AZ names and AZ IDs for us-east-1.

## Clean up

Nothing to delete. Keep the budget, the root MFA and your admin identity for the rest of the labs; a budget like this costs nothing. Close the CloudShell tab when you are done.
