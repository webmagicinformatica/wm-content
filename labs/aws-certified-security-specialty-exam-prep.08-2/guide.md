# Lab: Respond to a leaked access key

**Goal:** play both sides of a leaked key incident. As the "attacker", use a leaked key from CloudShell; as the responder, deactivate it, prove it no longer works, find its activity in CloudTrail and write a short incident note.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region US East (N. Virginia) us-east-1. About 15 minutes. IAM, CloudTrail Event history and the two read-only calls cost nothing.

**Before you start:** sign in as your admin user and check that the Region selector shows **N. Virginia**. You will create a real access key. Never paste it anywhere except CloudShell, and delete it at the end. The previous lab's resources should already be cleaned up; nothing from it is needed here.

## 1. Create the "leaky" user and key

1. Open **IAM > Users > Create user**.
   - User name: `scs-lab-leaky`. Leave **Provide user access to the AWS Management Console** unticked. Choose **Next**.
   - Permissions options: **Attach policies directly**. Search for and tick `AmazonS3ReadOnlyAccess`. Choose **Next**, then **Create user**.
2. Open the user, then the **Security credentials** tab. Under **Access keys**, choose **Create access key**.
   - Use case: **Other**. Choose **Next**, then **Create access key**.
   - Keep this page open. You need the **Access key** and the **Secret access key** in the next step. Choose **Done** only after you have used them.

CLI fallback:

```bash
aws iam create-user --user-name scs-lab-leaky
aws iam attach-user-policy --user-name scs-lab-leaky \
  --policy-arn arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess
aws iam create-access-key --user-name scs-lab-leaky
```

The last command prints `AccessKeyId` and `SecretAccessKey`.

## 2. Act as the attacker

1. Open **CloudShell** from the icon in the top bar.
2. Configure a separate profile with the leaked key:

```bash
aws configure --profile attacker
```

Answer the four prompts: the access key ID, the secret access key, `us-east-1` and `json`.

3. Run two read calls as the attacker:

```bash
aws sts get-caller-identity --profile attacker
aws s3 ls --profile attacker
```

The first prints your account ID and an `Arn` ending in `user/scs-lab-leaky`, which shows whose key it is. The second lists your buckets (or prints nothing if you have none). Note the time.

## 3. Respond: deactivate the key

1. Back in the console, open **IAM > Users > scs-lab-leaky > Security credentials**.
2. Under **Access keys**, select the key, choose **Actions > Deactivate**, and confirm. The status changes to **Inactive**.

CLI fallback (replace the example key ID with yours):

```bash
aws iam update-access-key --user-name scs-lab-leaky \
  --access-key-id AKIAIOSFODNN7EXAMPLE --status Inactive
```

3. Confirm the attacker is refused:

```bash
aws sts get-caller-identity --profile attacker
```

You should see an error such as `An error occurred (InvalidClientTokenId)` saying the security token is invalid. If the call still works, wait a few seconds and try again; the change can take a moment to apply everywhere.

## 4. Investigate in CloudTrail Event history

1. Open **CloudTrail > Event history**.
2. In the lookup attribute list, choose **AWS access key** (the exact label can vary between console versions) and paste the key ID.
3. Events can take a few minutes to appear. You should see at least `ListBuckets` (event source `s3.amazonaws.com`) from the attacker step. Open an event and note:
   - **Event time** and **Event name**;
   - **Source IP address** (here, an AWS address used by CloudShell; in a real incident, the attacker's);
   - **AWS Region**.

CLI fallback:

```bash
aws cloudtrail lookup-events \
  --lookup-attributes AttributeKey=AccessKeyId,AttributeValue=AKIAIOSFODNN7EXAMPLE \
  --query 'Events[].[EventTime,EventName,EventSource]' --output table
```

Remember: Event history covers 90 days of management events and only the Region you are looking at. In a real case you would also check every Region you use, or query an organization trail with Athena (or CloudTrail Lake, if your account already used it before AWS closed it to new customers in May 2026), and look for persistence such as new users or keys.

You can also ask IAM when the key was last used:

```bash
aws iam get-access-key-last-used --access-key-id AKIAIOSFODNN7EXAMPLE
```

## 5. Write the incident note

In a text file or your notes, write three lines, for example:

1. **What happened:** an access key for `scs-lab-leaky` was exposed and used at 10:42 UTC from 203.0.113.10 to call ListBuckets and GetCallerIdentity.
2. **What we did:** deactivated the key at 10:47, confirmed it was refused, reviewed Event history (no write actions, no new users or keys), and deleted the key and user.
3. **What would have prevented it:** no long-term keys for this workload (an IAM role instead), and secret scanning on the repository.

## Check your work

You are done when:

- the key shows **Inactive** in the user's **Security credentials** tab;
- `aws sts get-caller-identity --profile attacker` returns an `InvalidClientTokenId` error;
- you found the key's calls in **Event history** and noted what they were and the source IP address.

## Clean up

1. **IAM > Users > scs-lab-leaky > Security credentials**: select the key, **Actions > Delete**, type the key ID to confirm.
2. **IAM > Users**: select `scs-lab-leaky`, choose **Delete**, and confirm.
3. In CloudShell, remove the attacker profile from `~/.aws`:

```bash
sed -i '/^\[attacker\]/,+2d' ~/.aws/credentials
sed -i '/^\[profile attacker\]/,+2d' ~/.aws/config
cat ~/.aws/credentials ~/.aws/config
```

The `cat` output should no longer show any `attacker` section. CLI fallback for steps 1 and 2:

```bash
aws iam delete-access-key --user-name scs-lab-leaky --access-key-id AKIAIOSFODNN7EXAMPLE
aws iam detach-user-policy --user-name scs-lab-leaky \
  --policy-arn arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess
aws iam delete-user --user-name scs-lab-leaky
```
