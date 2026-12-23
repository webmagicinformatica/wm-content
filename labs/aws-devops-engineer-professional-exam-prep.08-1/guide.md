# Lab: Enforce desired state and collect inventory with Systems Manager State Manager

**Goal:** Use AWS Systems Manager State Manager to keep nginx installed and running on tagged instances, collect software inventory, watch compliance change, and export inventory to Amazon S3 with a resource data sync.

**Where and cost:** Your own AWS account, the AWS console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 35 minutes. Under US$0.05 for an hour of a t3.micro; State Manager and Inventory on EC2 have no extra charge.

## Before you start

- Sign in as an administrator and select **US East (N. Virginia)**.
- Pick a suffix such as `ab-4821`.

## Step 1: Launch a managed instance

1. Open **IAM > Roles > Create role**. Trusted entity **AWS service**, use case **EC2**. Attach `AmazonSSMManagedInstanceCore`. Role name `dop-ssm-ec2`.
2. Open **EC2 > Instances > Launch instances**. Name `dop-web`, then **Add additional tags**: Key `Role`, Value `web`.
3. AMI **Amazon Linux 2023**, Instance type `t3.micro`, Key pair **Proceed without a key pair**.
4. Network settings: default VPC, **Create security group** with no inbound rules (remove the SSH rule). Session Manager needs no inbound ports.
5. **Advanced details > IAM instance profile**: `dop-ssm-ec2`. **Launch instance**.
6. After two or three minutes, open **Systems Manager > Fleet Manager**. The instance appears with ping status **Online**.

## Step 2: Create the nginx association

1. Open **Systems Manager > State Manager > Create association**.
2. Name `dop-nginx`. Document **AWS-RunShellScript**.
3. Parameters > Commands:

```bash
dnf install -y nginx
systemctl enable --now nginx
systemctl is-active nginx
```

4. Targets: **Specify instance tags**, Key `Role`, Value `web`, **Add**.
5. Specify schedule: **On Schedule**, **Rate schedule builder**, every `30` **Minute(s)**.
6. Compliance severity: **High**. **Create association**.

The association runs at once on the instance and then every 30 minutes. The last command exits non-zero if nginx is not running, so the association reports failure when the desired state is not reached.

CLI fallback:

```bash
aws ssm create-association --association-name dop-nginx --name AWS-RunShellScript \
  --targets Key=tag:Role,Values=web --schedule-expression "rate(30 minutes)" --compliance-severity HIGH \
  --parameters '{"commands":["dnf install -y nginx","systemctl enable --now nginx","systemctl is-active nginx"]}'
```

## Step 3: Set up Inventory

1. Open **Systems Manager > Inventory**. If the account already collects inventory (for example through Quick Setup), skip to step 5. Otherwise choose **Setup Inventory**.
2. Name `dop-inventory`. Targets: **Manually selecting instances**, select `dop-web`.
3. Schedule: every 30 minutes. Parameters: keep **Applications** and **Network configurations** enabled; you can disable the others.
4. **Setup Inventory**. This creates an association with the `AWS-GatherSoftwareInventory` document.
5. After a few minutes, open **Fleet Manager**, select the instance, then **Inventory**. Choose the `AWS:Application` type and find `nginx` in the list.

## Step 4: Break the state and restore it

1. In **Fleet Manager**, select the instance and choose **Node actions > Connect > Start terminal session**.
2. Run:

```bash
sudo systemctl stop nginx
systemctl is-active nginx
```

The second command prints `inactive`.

3. In **State Manager**, select `dop-nginx` and choose **Apply association now**.
4. When the execution shows **Success**, run `systemctl is-active nginx` in the session again: it prints `active`. State Manager restored the desired state.

## Step 5: Watch compliance change

1. Open **Systems Manager > Compliance**. Under **Compliance resources summary** and the resource details, the instance shows **Association** compliance as **Compliant**.
2. Break the script: in **State Manager**, select `dop-nginx`, **Edit**, change the first command to `dnf install -y ngnix` (a typo), and save. Editing creates a new association version and runs it.
3. The run fails because the package is not found. Refresh **Compliance**: the association compliance for the instance shows **Non-compliant** with severity **High**.
4. Edit the association again, fix the typo and save. Compliance returns to **Compliant** after the run.

## Step 6: Export inventory with a resource data sync

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
B=dop-inventory-ab-4821   # use your suffix
aws s3 mb s3://$B
cat > sync-policy.json <<JSON
{
  "Version": "2012-10-17",
  "Statement": [
    { "Sid": "SSMBucketPermissionsCheck", "Effect": "Allow", "Principal": { "Service": "ssm.amazonaws.com" },
      "Action": "s3:GetBucketAcl", "Resource": "arn:aws:s3:::$B" },
    { "Sid": "SSMBucketDelivery", "Effect": "Allow", "Principal": { "Service": "ssm.amazonaws.com" },
      "Action": "s3:PutObject", "Resource": "arn:aws:s3:::$B/*",
      "Condition": { "StringEquals": { "s3:x-amz-acl": "bucket-owner-full-control", "aws:SourceAccount": "$ACCOUNT" } } }
  ]
}
JSON
aws s3api put-bucket-policy --bucket $B --policy file://sync-policy.json
aws ssm create-resource-data-sync --sync-name dop-sync --s3-destination "BucketName=$B,SyncFormat=JsonSerDe,Region=us-east-1"
```

In the console, the same sync is under **Inventory > Resource data syncs > Create resource data sync**. After a few minutes:

```bash
aws s3 ls s3://$B --recursive | head -20
```

You see JSON files under prefixes such as `AWS:Application/accountid=.../region=us-east-1/resourcetype=ManagedInstanceInventory/`. Tools such as Amazon Athena can query them across many accounts.

## Check your work

- After you stopped nginx, **Apply association now** brought it back to `active`.
- Inventory lists `nginx` under applications for the instance.
- Compliance went to **Non-compliant** with the broken script and back to **Compliant** after the fix.
- The bucket holds inventory files from `dop-sync`.

## Clean up

```bash
aws ssm delete-resource-data-sync --sync-name dop-sync
for n in dop-nginx dop-inventory; do
  id=$(aws ssm list-associations --association-filter-list key=AssociationName,value=$n --query 'Associations[0].AssociationId' --output text)
  aws ssm delete-association --association-id "$id"
done
aws s3 rb s3://$B --force
```

The loop deletes the two lab associations by name. Then terminate `dop-web` in **EC2 > Instances**, delete its security group, and delete the `dop-ssm-ec2` role in IAM.
