# IAM building blocks: the root user, IAM users, groups and roles

A developer needs to read logs, a nightly job on a server needs to write to a bucket, and a partner company needs to upload files once a week. Each of them needs an identity in AWS. If you give all three a long-term access key, you now have three secrets that never expire and can leak. AWS Identity and Access Management (IAM) offers better choices, and picking the right one is most of the battle.

## The root user

Every AWS account starts with one identity: the **root user**. It signs in with the email address used to create the account, and it has complete access to every resource and every setting. IAM policies inside the account can't limit it.

A few tasks need the root user, for example:

- changing the root email address or root password of a standalone account;
- closing a standalone account, or reopening a closed one;
- restoring IAM permissions when the only administrator has locked themselves out;
- restoring access when an S3 bucket policy wrongly denies everyone.

Protect it with **multi-factor authentication (MFA)**, don't create access keys for it, and don't use it for daily work. In an organization, member accounts can have their root credentials removed and managed centrally.

## IAM users

An **IAM user** is a long-term identity inside one account. It can have a console password, **access keys** (an access key ID and a secret access key) for the CLI and SDKs, or both.

Access keys are **long-term credentials**: they work until someone rotates or deletes them. That makes them a common cause of incidents, for example when a key is committed to a public repository. AWS recommends:

- **people** sign in through federation, such as IAM Identity Center or another identity provider, and get temporary credentials;
- **workloads** use roles, which also give temporary credentials.

IAM users still have a place, for example for a third-party tool that can't use roles. Then keep the permissions narrow, rotate keys and require MFA for console sign-in.

## Groups

An **IAM group** is a collection of IAM users. You attach policies to the group, and every member gets those permissions. Groups let you grant permissions by **job function** ("Developers", "Auditors") instead of user by user. When someone changes team, you move them between groups.

Two limits to remember: groups can't contain other groups, and a group is not a principal. You can't name a group in a resource policy or sign in as a group.

## Roles

A **role** is an identity with permissions but no long-term credentials. Anyone or anything that the role **trusts** can **assume** it and receive **temporary credentials** that expire.

Think of a role as a visitor badge from reception. Anyone who is allowed can pick it up, and it stops working at the end of the day.

A role has two policies:

- a **trust policy**: who may assume the role (the principal);
- a **permissions policy**: what the role can do once assumed.

## Who assumes roles

| Who | How | Name you'll see |
|---|---|---|
| People | Federation through an identity provider or IAM Identity Center | Federated role |
| AWS services | The service assumes a role to act for you | Service role |
| Code on EC2 | The role is attached through an **instance profile** | Instance role |
| Lambda functions | The function runs with the role | Execution role |
| Another AWS account | Its principals assume your role | Cross-account role |

## Principals and ARNs

A **principal** is the identity making a request. Each one has an **Amazon Resource Name (ARN)**:

```text
arn:aws:iam::111122223333:root
arn:aws:iam::111122223333:user/asha
arn:aws:iam::111122223333:role/app-reader
arn:aws:sts::111122223333:assumed-role/app-reader/session-1
```

The last line is a role **session**: what you see in logs when someone is using the role. In a resource policy, the `:root` form names the whole account, not only the root user.

## Worked example: the nightly job

A job on an EC2 instance writes a report to a bucket each night. Instead of storing an access key on the server, you create a role `report-writer` whose trust policy allows the EC2 service:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "Service": "ec2.amazonaws.com" },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

You attach a permissions policy that allows `s3:PutObject` on that one bucket, and attach the role to the instance through an instance profile. The SDK on the instance fetches temporary credentials automatically and refreshes them before they expire. There's no secret on disk to steal.

## Try it

1. Open **IAM > Roles > Create role**.
2. Choose **AWS service**, then **EC2**, then **Next**.
3. Search for and select `AmazonS3ReadOnlyAccess`, then **Next**.
4. Name it `lab-ec2-reader`, review the generated trust policy, and choose **Create role**.
5. Open the role and look at the **Trust relationships** tab.
6. Clean up: select the role, choose **Delete**, and type the role name to confirm.

## Exam tips

- "A workload needs AWS access" almost always means a role, not an IAM user with access keys.
- An application on EC2 gets a role through an instance profile, never through keys in code or config files.
- Groups simplify permissions but are not principals: they can't appear in a trust or resource policy.
- Lock the root user with MFA and no access keys; use it only for root-only tasks.

## Key terms

- **Root user**: the account's original identity, with full access.
- **IAM user**: a long-term identity with a password, access keys or both.
- **Access key**: a long-term credential pair for programmatic access.
- **Group**: a set of IAM users that share attached policies.
- **Role**: an identity that trusted principals assume for temporary credentials.
- **Trust policy**: the policy on a role that says who may assume it.
- **Instance profile**: the container that passes a role to an EC2 instance.
- **Principal**: the identity that makes a request.
