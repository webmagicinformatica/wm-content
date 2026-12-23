# Lab: Prepare your account and run your first AWS CLI and SDK calls

**Goal:** protect your account with a small budget and three email alerts, then make your first AWS CLI and Python (boto3) calls from AWS CloudShell and practise shaping CLI output with `--query` and `--output`.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell (us-east-1). About 15 minutes. AWS CloudShell, AWS STS calls and the S3 bucket list have no charge. Your first two budgets are normally free; check the current AWS Budgets pricing page if you already have several.

**Before you start:**

- Sign in as an administrator user or role (an IAM user, or a user in IAM Identity Center), not the root user. If you only have the root user, create an admin identity first and sign in with it.
- To create a budget as an IAM user, IAM access to billing must be turned on. If the Budgets page says you don't have permission, sign in as root once, open **Account** and turn on **IAM user and role access to Billing information**, then sign back in as your admin.
- Have an email address ready for the alerts.

## 1. Create a monthly cost budget with three alerts

1. In the console search bar, type **Budgets** and open **Billing and Cost Management > Budgets**.
2. Choose **Create budget**.
3. Budget setup: **Customize (advanced)**. Budget type: **Cost budget**. Choose **Next**.
4. Budget name: `dva-lab-budget`. Period: **Monthly**. Budget renewal type: **Recurring budget**. Budgeting method: **Fixed**. Enter your budgeted amount: `10` (US$10, or a small amount that suits you). Leave **Budget scope** as **All AWS services**. Choose **Next**.
5. Choose **Add an alert threshold**. Threshold: `50`, **% of budgeted amount**. Trigger: **Actual**. Email recipients: your email address.
6. Choose **Add an alert threshold** again and repeat with `80`, then once more with `100`. All three use **Actual**.
7. Choose **Next**, skip **Attach actions**, choose **Next**, review and choose **Create budget**.

The budget list now shows `dva-lab-budget`. Open it and check the **Alerts** tab: three thresholds, 50%, 80% and 100% of actual cost.

A budget only warns you. It does not stop resources, so you still clean up after every lab.

## 2. Open CloudShell in us-east-1

1. In the Region selector at the top right, choose **US East (N. Virginia) us-east-1**.
2. Choose the CloudShell icon (a small terminal) in the console toolbar, or search for **CloudShell**.
3. Wait for the prompt that ends in `$`. CloudShell runs with the same identity you used to sign in, so you don't need access keys.

## 3. Check who you are

Run:

```bash
aws sts get-caller-identity
```

You see JSON with three fields: `UserId`, `Account` (your 12-digit account ID) and `Arn`. The ARN should look like one of these:

- `arn:aws:iam::<account>:user/<your-user>` for an IAM user;
- `arn:aws:sts::<account>:assumed-role/AWSReservedSSO_.../<your-user>` for IAM Identity Center.

If it ends in `:root`, stop: sign out and sign back in as your admin identity. `GetCallerIdentity` needs no permissions, so it works for any valid credentials. That makes it the first call to try when you are unsure which identity your code is using.

## 4. See the tools CloudShell already has

```bash
aws --version
python3 --version
sam --version
```

Expected: `aws-cli/2.x.x Python/...`, `Python 3.x.x` and `SAM CLI, version 1.x.x`. The exact versions change as AWS updates CloudShell. You will use all three in later labs.

## 5. Call STS from Python with boto3

1. Create a five-line script:

```bash
cat > whoami.py <<'EOF2'
import boto3
sts = boto3.client("sts", region_name="us-east-1")
me = sts.get_caller_identity()
print("Account:", me["Account"])
print("ARN:    ", me["Arn"])
EOF2
```

2. Run it:

```bash
python3 whoami.py
```

Expected: two lines with the same account ID and ARN that the CLI showed. The CLI and boto3 find credentials the same way, through the credential provider chain. In CloudShell they come from the console session.

## 6. Shape CLI output with --query and --output

1. List only your bucket names as a table:

```bash
aws s3api list-buckets --query 'Buckets[].Name' --output table
```

Expected: a table titled `ListBuckets` with one name per row. If you have no buckets yet, the table is empty, which is fine.

2. Try the same data in other formats:

```bash
aws s3api list-buckets --query 'Buckets[].Name' --output text
aws s3api list-buckets --query 'length(Buckets)'
```

The first prints the names on one line separated by tabs, which is useful in shell scripts. The second prints a single number. `--query` is a JMESPath expression that the CLI applies on your side after the response arrives; it does not reduce what the service returns.

## Check your work

- **Budgets** shows `dva-lab-budget` with three alerts at 50%, 80% and 100% of actual spend.
- `aws sts get-caller-identity` shows an IAM user or assumed-role ARN, not `:root`.
- `python3 whoami.py` prints the same account ID and ARN as the CLI.

## Clean up

Nothing to delete in AWS: keep `dva-lab-budget` for the rest of your labs. The STS and S3 calls are free. You can remove the script if you like:

```bash
rm -f whoami.py
```
