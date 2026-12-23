# Lab: Secure your lab account and use the AWS CLI in CloudShell

**Goal:** protect your AWS account for the labs ahead and run your first AWS CLI commands in AWS CloudShell.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell in your browser. About 15 minutes. Nothing here costs money: MFA, a cost budget with alerts and CloudShell have no charge.

**Before you start:** you need the root user's email address and password, and an authenticator app on your phone (or a security key).

## 1. Protect the root user with MFA

1. Sign in to the AWS console as the **root user**.
2. Open the account menu (your account name, top right) and choose **Security credentials**.
3. Under **Multi-factor authentication (MFA)**, choose **Assign MFA device**.
4. **Device name:** `root-mfa`. **MFA device:** Authenticator app (or Passkey or security key). Choose **Next**.
5. Scan the QR code with your app, enter two consecutive codes, and choose **Add MFA**.

## 2. Create an admin identity for daily work

Use IAM Identity Center if your account can turn it on; otherwise an IAM user.

**IAM Identity Center:**

1. Open **IAM Identity Center** and choose **Enable** (with AWS Organizations, if asked).
2. **Users > Add user**: username `lab-admin`, your email address. Finish and accept the invitation email.
3. **Permission sets > Create permission set > Predefined permission set > AdministratorAccess**.
4. **AWS accounts**: select your account, **Assign users or groups**, choose `lab-admin` and the `AdministratorAccess` permission set.
5. Sign out of root and sign in through the **AWS access portal** URL shown on the Identity Center dashboard.

**IAM user (fallback):** **IAM > Users > Create user**, name `lab-admin`, tick **Provide user access to the AWS Management Console**, attach the `AdministratorAccess` policy directly, then add MFA to this user as in step 1. Sign in with the account's IAM sign-in URL.

From now on, do every lab as `lab-admin`, never as root.

## 3. Create a cost budget with alerts

1. Open **Billing and Cost Management > Budgets > Create budget**.
2. Choose **Customize (advanced)**, then **Cost budget**. Choose **Next**.
3. **Budget name:** `lab-monthly`. **Period:** Monthly. **Budgeting method:** Fixed. **Budgeted amount:** `10` (US dollars).
4. Choose **Add an alert threshold** three times: **50%**, **80%** and **100%**, each of **Actual** spend, with your email address as the recipient.
5. Choose **Next**, then **Create budget**.

Remember: the budget only sends emails. It does not stop anything from running.

## 4. Pick the Region and open CloudShell

1. In the top bar, open the Region picker and choose **US East (N. Virginia) us-east-1**.
2. Choose the **CloudShell** icon (a terminal symbol) in the top bar. Wait for the prompt.

## 5. Run your first CLI commands

Check which identity you are using:

```bash
aws sts get-caller-identity
```

The `Arn` should end in your admin identity (for Identity Center it contains `AWSReservedSSO_AdministratorAccess`), not `:root`.

List the Availability Zones in the Region as a table, using `--query` to keep only their names:

```bash
aws ec2 describe-availability-zones \
  --query 'AvailabilityZones[].ZoneName' --output table
```

You should see six zone names such as `us-east-1a` to `us-east-1f`.

Find the default VPC, which later labs use:

```bash
aws ec2 describe-vpcs --filters Name=is-default,Values=true \
  --query 'Vpcs[0].VpcId' --output text
```

It prints one ID that starts with `vpc-`. If it prints `None`, your account has no default VPC: in the VPC console choose **Actions > Create default VPC**.

## Check your work

- The root user's **Security credentials** page lists an MFA device.
- **Budgets** shows `lab-monthly` with three alerts.
- `aws sts get-caller-identity` shows your admin identity, not root.
- The default VPC ID prints in CloudShell.

## Clean up

Nothing to delete. Keep the MFA device, the admin identity and the budget for the rest of the labs: none of them costs anything.
