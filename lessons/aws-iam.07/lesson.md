# Protecting the root user and credentials: root-only tasks, MFA, access keys and password policies

A developer signs up for AWS with the company email address and then uses that same sign-in every day for months, with no second factor. One phishing email later, an attacker has unrestricted control of the account and every resource in it. Most account takeovers start with a weak credential. This topic is about keeping the most powerful one locked away and handling the rest carefully.

## The root user

When you create an AWS account, you sign up with an email address and password. That identity is the **root user**. It has **complete, unrestricted access** to every service and resource in the account, and IAM policies in the account cannot limit it. Think of it as the deed to the house: keep it in the safe, and use a house key for daily life.

## Tasks only the root user can do

A small set of tasks needs the root user. Examples from the AWS documentation:

- Change the root user's email address, password or access keys (for a standalone account; other settings such as the account name and contacts don't need root).
- Restore IAM user permissions, for example when the only administrator has locked themselves out.
- Activate IAM access to the Billing and Cost Management console.
- View certain tax invoices.
- Close a standalone AWS account, or reopen an account you closed.
- Edit or delete an Amazon SQS queue policy that denies all principals.
- Register as a seller in the Reserved Instance Marketplace.
- Configure an Amazon S3 bucket for **MFA delete**.
- Edit or delete an S3 bucket policy that denies all principals.
- Sign up for AWS GovCloud (US).

Everything else should be done with IAM identities.

## Protecting the root user

- **Use a strong, unique password.**
- **Turn on MFA** (multi-factor authentication). You can use passkeys or security keys, authenticator apps on a phone, or hardware TOTP tokens, and you can register more than one device (up to eight per user), so losing one doesn't lock you out.
- **Don't create root access keys**, and delete any that exist.
- **Don't use root for everyday tasks.** Create an administrator in IAM Identity Center or IAM and use that.
- In **AWS Organizations**, **centralised root access** lets the management account remove the root credentials of member accounts and perform the few root tasks centrally when needed.

## Access keys

**Access keys** are long-term credentials (an access key ID and a secret access key) for programmatic access through the CLI, SDKs or API. Because they don't expire on their own, they are risky.

- Prefer **IAM roles** and **IAM Identity Center**, which give **temporary credentials** that expire automatically.
- If you must use access keys, **rotate** them regularly and remove unused ones.
- **Never put keys in code** or in a public repository.

## Password policies

An **IAM password policy** sets rules for IAM users' passwords in the account: minimum length, required character types, expiry, and preventing reuse of previous passwords.

## Least privilege and secret storage

**Least privilege** means starting with no access and granting only what a job needs. Review it with **IAM last accessed information** to remove permissions nobody uses.

Applications need secrets too, such as database passwords. Keep them out of code with **AWS Secrets Manager** (which can rotate secrets automatically) or **AWS Systems Manager Parameter Store**.

## Worked example

| Before | After |
|---|---|
| Daily work as root, no MFA | Root has a strong password, two MFA devices, no access keys, and is locked away |
| A shared admin password | Each person signs in through IAM Identity Center with their own MFA |
| Access keys in a script on a server | The server uses an IAM role with temporary credentials |
| Database password in the code | Password stored in AWS Secrets Manager |

## Try it

1. Sign in as root, open **Security credentials** from the account menu, and check the **Multi-factor authentication (MFA)** section. Assign an MFA device if none is listed.
2. In the same page, confirm there are no root **access keys**.
3. Open **IAM**, then **Account settings**, and look at the **password policy**. Sign out of root when done. If you added an MFA device only to test it, keep it: root MFA should stay on.

## Exam tips

- Closing a standalone account, changing the root email address or password, or turning on S3 MFA delete needs the **root user**. Changing the support plan no longer does.
- Best practice for root: enable **MFA**, remove root access keys, and use it only for root-only tasks.
- For applications on AWS, prefer **IAM roles** (temporary credentials) to long-term access keys.
- Password rules for IAM users are set with an **IAM password policy**.

## Key terms

- **Root user**: the account's original identity with unrestricted access.
- **MFA**: a second proof of identity in addition to a password.
- **Access key**: a long-term credential pair for programmatic access.
- **Temporary credentials**: credentials that expire automatically, issued for roles.
- **Password policy**: account rules for IAM user passwords.
- **Least privilege**: granting only the permissions a task needs.
