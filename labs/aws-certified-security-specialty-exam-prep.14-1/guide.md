# Lab: Final clean-up check of your lab account

**Goal:** make sure nothing from the labs is still running or still billing, keep only your budget and MFA, and finish with your own one-page "which service for which domain" summary.

**Where and cost:** your own AWS account, in the AWS console in your browser (CloudShell for the optional checks), Region US East (N. Virginia) us-east-1, where every lab ran. About 15 minutes. Looking at bills, Cost Explorer and Resource Explorer costs nothing; this lab removes costs rather than adding them.

**Before you start:** sign in as your admin user and check that the Region selector shows **N. Virginia**. Keep a note open: you will list each service, what you found and what you did.

## 1. See what is charging this month

1. Open **Billing and Cost Management > Bills**. Under **Charges by service**, expand each service with a charge and note it.
2. Open **Billing and Cost Management > Cost Explorer**. Set the date range to **Month to date**, **Granularity: Daily**, and **Group by: Service**. Look for any service whose daily cost is still rising.
3. Write the list in your note. Cost data can lag by up to a day, so check again tomorrow.

## 2. Check each service the labs used

Work down this list. For each one, open the console page shown and switch off or delete what the labs created. If you want to keep a security service running, note when its free trial ends (shown on its usage or settings page).

1. **GuardDuty > Settings**: choose **Disable GuardDuty** (or **Suspend** to keep the configuration). Also remove any **Malware Protection for S3** plan you created.
2. **Amazon Inspector > General settings > Account management**: select the account and choose **Deactivate** for all scan types.
3. **Security Hub > Settings > General**: choose **Disable AWS Security Hub**. (Console names for the Security Hub CSPM part may differ.)
4. **Amazon Macie > Settings**: choose **Disable Macie**.
5. **Amazon Detective > Settings > General**: choose **Disable Amazon Detective** if you turned it on.
6. **AWS Config > Settings**: stop the configuration recorder (or delete it), and delete lab rules and conformance packs.
7. **CloudTrail > Trails**: delete the lab trail. Event history stays and is free.
8. **Key Management Service > Customer managed keys**: each lab key should show **Pending deletion**. If one doesn't, choose **Key actions > Schedule key deletion**, waiting period `7` days.
9. **WAF & Shield > Web ACLs**: check both **Global (CloudFront)** and **US East (N. Virginia)**. Remove each web ACL's associations, then delete it.
10. **CloudFront > Distributions**: **Disable** each lab distribution, wait until it shows as disabled, then **Delete** it.
11. **EC2 > Instances**: terminate anything left (turn off termination protection first). Then check **Snapshots**, **Volumes**, **AMIs** (deregister lab images) and **Elastic IPs** (release unused ones).
12. **VPC > Your VPCs**: delete lab VPCs (not the default VPC). Deleting a VPC asks you to delete its subnets, gateways and endpoints too. Check **NAT gateways** and **Network Firewall > Firewalls** first: both bill by the hour.
13. **Elastic Container Registry > Repositories**: delete lab repositories.
14. **S3 > Buckets**: empty and delete lab buckets. A bucket with Object Lock in governance mode needs versions deleted with the bypass option; one in compliance mode can only be emptied when the retention ends.
15. **CloudWatch > Log groups**: delete lab log groups; also check **Alarms** and **Dashboards**.

Optional CLI checks in CloudShell. Each command prints an empty list (or a not-enabled error) when the service is clean:

```bash
aws guardduty list-detectors
aws inspector2 batch-get-account-status --query 'accounts[].state.status'
aws securityhub describe-hub
aws macie2 get-macie-session --query status
aws configservice describe-configuration-recorder-status
aws cloudtrail describe-trails --query 'trailList[].Name'
aws ec2 describe-instances --filters Name=instance-state-name,Values=running,stopped --query 'Reservations[].Instances[].InstanceId'
aws ec2 describe-snapshots --owner-ids self --query 'Snapshots[].SnapshotId'
aws wafv2 list-web-acls --scope REGIONAL --query 'WebACLs[].Name'
aws wafv2 list-web-acls --scope CLOUDFRONT --region us-east-1 --query 'WebACLs[].Name'
aws cloudfront list-distributions --query 'DistributionList.Items[].Id'
aws ecr describe-repositories --query 'repositories[].repositoryName'
aws s3 ls
aws logs describe-log-groups --query 'logGroups[].logGroupName'
```

`describe-hub` and `get-macie-session` return an error saying the service is not enabled or not subscribed when it is switched off; that is the result you want.

## 3. Search for anything named scs-lab

1. Open **AWS Resource Explorer**. If it isn't turned on, choose **Turn on Resource Explorer**, keep **Quick setup**, and confirm. The index takes a little while to build.
2. In **Resource search**, type `scs-lab` and press Enter. Delete anything the list shows that you no longer need.
3. As a second check, open **Resource Groups & Tag Editor > Tag Editor**, set **Regions** to `us-east-1`, **Resource types** to **All supported resource types**, and choose **Search resources**. Sort by name and look for `scs-lab`.

CLI fallback once Resource Explorer is on:

```bash
aws resource-explorer-2 search --query-string scs-lab --query 'Resources[].Arn'
```

An empty list means nothing named `scs-lab` remains in the indexed Regions.

## 4. Confirm what you keep

1. Open **Billing and Cost Management > Budgets** and check that your monthly cost budget and its email alert are still there.
2. Open **IAM > Dashboard** and check that **MFA for root user** shows as set up.

## 5. Write your one-page summary

On one page, write each of the six domains as a heading, and under each the service or services you would choose first, with the clue word that points to them. For example: Detection: GuardDuty (suspicious behaviour), Security Lake (one schema for all logs). Keep it next to the cheat sheet from the final review lessons.

## Check your work

You are done when no lab resources remain except your budget and MFA, and nothing in Cost Explorer is growing. Check Cost Explorer again in a day or two to confirm the daily cost has fallen to zero, or close to it.

## Clean up

This lab is the clean-up: delete anything it finds. If you turned on Resource Explorer only for this check, you can leave it on (it doesn't charge) or turn it off under **Resource Explorer > Settings**.
