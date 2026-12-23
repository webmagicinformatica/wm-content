# The root user at scale: centralized root access, MFA and break-glass

Every AWS account has a root user: the email address and password that created it. With 200 member accounts, that is 200 root passwords and 200 sets of MFA devices to store, protect and test. Most of them are never used. Each one is still a way in that can do anything in its account. This lesson covers how to shrink that risk and how to plan for the day your normal sign-in stops working.

## Tasks that need the root user

Root can do everything, but a few tasks need it. Examples:

- Change the account's root email address or close the account.
- Unlock an Amazon S3 bucket policy or an Amazon SQS queue policy that denies everyone, including administrators.
- Restore permissions when every administrator has been locked out.
- Turn on MFA delete for an S3 bucket.

Check the AWS documentation for the full, current list. Everything else should be done with IAM roles.

## Centralized root access for member accounts

Since November 2024, IAM offers **centralized root access** for accounts in AWS Organizations. You turn it on in the IAM console (**Root access management**) from the management account or from a delegated administrator for IAM. It has two parts:

1. **Root credentials management**: delete the root password, access keys, signing certificates and MFA devices of member accounts, and stop anyone recovering the password. New accounts you create in the organization start **without root credentials**.
2. **Privileged root actions**: when you really need root in a member account, an authorised principal in the central account calls **`sts:AssumeRoot`** with a **task policy** that allows only one task. The session is short (at most 15 minutes).

The AWS-managed task policies cover tasks such as auditing or deleting root credentials, allowing password recovery again, unlocking an S3 bucket policy (`S3UnlockBucketPolicy`) and unlocking an SQS queue policy.

### Worked example: a locked bucket

A developer applied a bucket policy that denies `s3:*` to everyone. No role in the account can fix it. Before, someone needed that account's root password. Now, from the central account:

```bash
aws iam enable-organizations-root-credentials-management
aws iam enable-organizations-root-sessions

aws sts assume-root \
  --target-principal 111122223333 \
  --task-policy-arn arn=arn:aws:iam::aws:policy/root-task/S3UnlockBucketPolicy \
  --duration-seconds 900
```

The first two commands are one-time setup (IAM also needs trusted access in Organizations). The third returns short-term credentials that can only unlock the bucket policy in account `111122223333`. You export them, run `aws s3api delete-bucket-policy --bucket <bucket-name>`, and the session expires. CloudTrail records the `AssumeRoot` call.

## MFA for the root user

For the root users you keep (the management account, and any standalone accounts):

- Turn on MFA, and register **more than one device**, so losing one key doesn't lock you out.
- Prefer **phishing-resistant FIDO2 security keys or passkeys** over codes typed from an app.
- Decide **who holds** each device and where it is stored. Keep devices with different people or in different safes.
- Use a group email address (a distribution list) for the root email, not one person's mailbox.

## Break-glass access

Your people normally sign in through IAM Identity Center or another identity provider (IdP). If that provider fails, or is misconfigured, you need another way in. That is **break-glass** access. A good procedure has:

- **Emergency IAM users or roles outside the IdP**, in a small number of accounts, with the permissions needed to recover.
- **Sealed credentials**: passwords and hardware MFA keys stored securely, ideally split so two people are needed.
- **Alarms on every use**, so a break-glass sign-in is never silent.
- **Regular tests**, for example twice a year, and new credentials after every use.
- A written runbook: who may break the glass, when, and what to record.

## Alarms on root and break-glass sign-in

CloudTrail records console sign-ins. An Amazon EventBridge rule can match them and send an alert to Amazon SNS. This pattern matches any root user sign-in:

```json
{
  "detail-type": ["AWS Console Sign In via CloudTrail"],
  "detail": { "userIdentity": { "type": ["Root"] } }
}
```

Use the same idea with the break-glass user's name. EventBridge only sees events in the Region where CloudTrail records them, and CloudTrail records a root sign-in in us-east-1, us-east-2 or us-west-2, so create the rule in those Regions as well as in the other Regions you use.

## Try it

In CloudShell in your organization's management account, us-east-1:

1. Check which centralized root features are on:
   ```bash
   aws iam list-organizations-features
   ```
2. Save the pattern above as `root.json` and create a rule:
   ```bash
   aws events put-rule --name root-signin-alert --event-pattern file://root.json
   ```
   In the EventBridge console, you could add an SNS topic as its target.
3. Clean up: `aws events delete-rule --name root-signin-alert`.

## Exam tips

- "Remove root credentials from all member accounts and still be able to unlock a bucket policy" points to **centralized root access** and `sts:AssumeRoot` with a task policy.
- `AssumeRoot` sessions are short and limited to one task. It does not give general root access.
- Break-glass access must work **when the IdP is down**, so it can't depend on Identity Center. It needs alarms and regular tests.
- An alert on root sign-in is an EventBridge rule on the CloudTrail sign-in event, sent to SNS.
- SCPs do limit the root user of member accounts, but never the management account.

## Key terms

- **Root user**: the identity that created the account, with full access.
- **Centralized root access**: IAM features to remove member account root credentials and run root tasks centrally.
- **`sts:AssumeRoot`**: the call that gives a short, task-scoped root session in a member account.
- **Task policy**: an AWS-managed policy that limits an `AssumeRoot` session to one task.
- **Break-glass**: a tested emergency access path for when normal sign-in fails.
