# Lab: Back up and restore with AWS Backup and DynamoDB point-in-time recovery

**Goal:** protect a DynamoDB table two ways, with an AWS Backup plan that selects it by tag and with point-in-time recovery, then undo an accidental delete by restoring to a point before it.

**Where and cost:** your own AWS account, us-east-1, in the console and AWS CloudShell. About 25 minutes. A tiny on-demand table, a few seconds of point-in-time recovery and one small backup cost well under one US cent. Delete everything at the end.

**Before you start:** sign in as your admin identity and check the Region is **US East (N. Virginia)**. Open **AWS Backup > Settings > Service opt-in** and check that **DynamoDB** is turned on; turn it on if it isn't.

## 1. Create the table and some items

1. Open **DynamoDB > Tables > Create table**.
2. **Table name:** `lab-orders`. **Partition key:** `orderId` (String).
3. **Table settings:** Customize settings. **Capacity mode:** On-demand.
4. Under **Tags**, add **Key** `backup`, **Value** `daily`.
5. Choose **Create table** and wait until it is **Active**.
6. In CloudShell, add three items:

```bash
for id in A100 A101 A102; do
  aws dynamodb put-item --table-name lab-orders \
    --item "{\"orderId\":{\"S\":\"$id\"},\"status\":{\"S\":\"paid\"}}"
done
aws dynamodb scan --table-name lab-orders --query 'Items[].orderId.S'
```

## 2. Turn on point-in-time recovery

1. Open the table and its **Backups** tab.
2. Under **Point-in-time recovery (PITR)**, choose **Edit**, turn it on, keep the default recovery period, and save.

From now on you can restore the table to any second since PITR was turned on.

## 3. Create a backup plan that selects by tag

1. Open **AWS Backup > Backup plans > Create backup plan**.
2. Choose **Build a new plan**. **Backup plan name:** `lab-daily`.
3. **Backup rule name:** `daily-7d`. **Backup vault:** Default. **Backup frequency:** Daily. **Retention period:** 7 days. Keep the default backup window.
4. Choose **Create plan**.
5. On the plan page, choose **Assign resources**. **Resource assignment name:** `tag-backup-daily`. **IAM role:** Default role.
6. **Define resource selection:** Include specific resource types, choose **DynamoDB** (all tables). Under **Refine selection using tags**, add **Key** `backup`, **Condition** Equals, **Value** `daily`.
7. Choose **Assign resources**.

Any table tagged `backup=daily` is now in the plan, including ones created later.

## 4. Take an on-demand backup now

You don't need to wait for the daily window:

1. Open **AWS Backup > Protected resources > Create on-demand backup**.
2. **Resource type:** DynamoDB. **Table name:** `lab-orders`. **Backup vault:** Default. **Retention:** 7 days. **IAM role:** Default role.
3. Choose **Create on-demand backup**, then watch **Jobs**. When the job is **Completed**, open **Backup vaults > Default** and find the recovery point for `lab-orders`.

## 5. Make the mistake

1. Note the time, then wait at least a minute.
2. In CloudShell, delete an item:

```bash
date -u
sleep 60
aws dynamodb delete-item --table-name lab-orders --key '{"orderId":{"S":"A101"}}'
aws dynamodb scan --table-name lab-orders --query 'Items[].orderId.S'
```

`A101` is gone. Keep the time printed by `date -u`: it's before the delete.

## 6. Restore to a point before the delete

1. Open the table's **Backups** tab and choose **Restore** under point-in-time recovery.
2. **Name of restored table:** `lab-orders-restored`.
3. **Restore date and time:** Specify date and time, and enter a time between the `date -u` output and the delete (times are shown in UTC or your local time; check which the console uses).
4. Keep the other defaults and choose **Restore**. The restore creates a **new table**; it takes a few minutes.
5. When `lab-orders-restored` is **Active**, check it:

```bash
aws dynamodb scan --table-name lab-orders-restored --query 'Items[].orderId.S'
```

`A101` is back. Note what the restore didn't copy: open the new table's **Additional settings** and **Backups** tabs and you'll see PITR is off and the tag isn't there. In a real recovery you'd turn those on again, and copy the item back or switch the application to the new table.

## Check your work

- The **Default** vault holds a **Completed** recovery point for `lab-orders`.
- `lab-orders-restored` contains `A100`, `A101` and `A102`.

## Clean up

1. **DynamoDB:** delete `lab-orders` and `lab-orders-restored`. When asked, don't create a final backup.
2. **AWS Backup > Backup vaults > Default:** select every `lab-orders` recovery point (the daily rule may have added one) and delete them.
3. **AWS Backup > Backup plans:** open `lab-daily`, delete the resource assignment, then delete the plan.
