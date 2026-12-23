# Responding to compromised credentials and exposed data

A developer pushes a test script to a public repository. It contains an access key. Within minutes, automated scanners run by attackers can find it and start calling AWS APIs. Credential incidents move fast, and most of the response is the same few steps done in the right order: **stop the credential, find out what it did, remove anything it left behind, then fix the cause**.

## A leaked access key

1. **Find the owner**: `aws iam get-access-key-last-used --access-key-id <key-id>` returns the user name and the last service and Region used.
2. **Deactivate the key** at once. Deactivation is reversible if it breaks a real workload; deletion is not.

```bash
aws iam update-access-key --user-name scs-app \
  --access-key-id AKIAIOSFODNN7EXAMPLE --status Inactive
```

3. **Review what it did** in CloudTrail: every call made with that access key ID, the source IP addresses and the Regions. Look for **persistence**: new IAM users, access keys, login profiles, roles that trust outside accounts, policy changes, Lambda functions, and EC2 instances in Regions you don't use.
4. **Remember sessions**: temporary credentials the attacker already created with the key (for example with `AssumeRole`) stay valid until they expire. Revoke those roles' sessions too.
5. **Delete the key**, give the workload a better credential (ideally a role, not a key) and remove anything the attacker created.

If AWS finds your key exposed publicly, it may attach the **AWSCompromisedKeyQuarantine** managed policy (the name has a version suffix, such as V3) to the user and contact you. That policy denies some high-risk actions only. It is a safety net, not a fix: you still rotate the key and investigate.

## A compromised role

You can't delete an issued session token, but you can make it useless. In the IAM console, open the role and choose **Revoke active sessions**. IAM adds an inline policy called `AWSRevokeOlderSessions`:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Deny",
    "Action": ["*"],
    "Resource": ["*"],
    "Condition": {"DateLessThan": {"aws:TokenIssueTime": "2026-12-22T10:00:00Z"}}
  }]
}
```

Every session issued before that time is denied everything; new sessions still work. Then find **how** the role was assumed (the `AssumeRole` events in CloudTrail) and **fix the trust policy** so that path is closed. If the role is used by EC2, remember the instance can request new credentials, so contain the instance too.

## A compromised root user

1. **Regain control**: reset the password through the sign-in page; if the account email is also lost, contact AWS Support.
2. **Reset MFA**: remove devices you don't recognise and register your own.
3. **Delete any root access keys** (root should have none).
4. **Check for changes**: new IAM users, keys, roles and policies, changed contact or billing details, resources in unused Regions, changes to CloudTrail and GuardDuty.

In an organization that uses **centralized root access**, member accounts can have no root credentials at all, and privileged root tasks are run for a short time from a central account with `sts:AssumeRoot`. That removes most of this risk.

## A public S3 bucket

1. **Turn on Block Public Access** for the bucket (and the account):

```bash
aws s3api put-public-access-block --bucket scs-reports-example \
  --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
```

2. **Find out how it became public**: `PutBucketPolicy`, `PutBucketAcl` or `DeletePublicAccessBlock` events in CloudTrail.
3. **Find out what was read**: S3 server access logs or CloudTrail **data events** show `GetObject` requests and their source IPs. If neither was turned on, you can't prove what left, and legal decisions must assume the worst.
4. **Find out what was in it**: **Amazon Macie** findings tell you whether the bucket held personal data or credentials, which drives notification duties.

## Searching for everything a principal did

- **CloudTrail Event history** is free and quick, but holds 90 days of management events and is **per Region**: search every Region you use.
- **CloudTrail Lake** runs SQL over an event data store across Regions and accounts:

```sql
SELECT eventTime, eventSource, eventName, awsRegion, sourceIPAddress
FROM <event-data-store-id>
WHERE userIdentity.accessKeyId = 'AKIAIOSFODNN7EXAMPLE'
ORDER BY eventTime
```

- **Athena** runs the same kind of query over the trail's log files in S3.

CloudTrail Lake is still in the exam guide, but AWS closed it to new customers on 31 May 2026: accounts that already use it keep it, and new accounts use Athena over the trail, or CloudWatch, which AWS names as its replacement.

## Worked example

The leaked key above belongs to `scs-app`. The responder deactivates it, then queries CloudTrail Lake. The results show `ListBuckets`, then `CreateUser` for a user named `backup-admin` and `CreateAccessKey` for it, all from one unfamiliar IP address. The responder deactivates and deletes the new user's key and the user, deletes the original key, moves the application to an IAM role, and adds secret scanning to the repository.

## Try it

The lab that follows practises the leaked key response end to end. As a preview, run `aws cloudtrail lookup-events --max-results 5 --query "Events[].EventName"` in CloudShell to see recent management events. Nothing is created.

## Exam tips

- Leaked key: **deactivate first**, then investigate, then delete. Deleting first loses the easy link between the key and its activity.
- Role compromise: **Revoke active sessions** (a deny on `aws:TokenIssueTime`) plus a fixed trust policy. Deactivating a key doesn't end sessions created from it.
- Event history is **per Region** and **90 days**; for a full search use **CloudTrail Lake** or **Athena** over an organization trail.
- Public bucket: **Block Public Access** stops it; **data events or access logs** show what was read; **Macie** shows what was there.

## Key terms

- **Persistence**: anything an attacker creates to keep access, such as a new user or key.
- **AWSRevokeOlderSessions**: the inline policy IAM adds when you revoke a role's sessions.
- **AWSCompromisedKeyQuarantine**: a managed policy AWS may attach to a user whose key was exposed.
- **CloudTrail Lake**: SQL queries over CloudTrail events stored in an event data store.
