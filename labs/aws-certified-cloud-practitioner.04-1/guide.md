# Lab: Find compliance reports, audit events and an access report

**Goal:** find AWS's own compliance evidence in AWS Artifact, see who signed in and what they did in AWS CloudTrail, and check MFA status for every user in the IAM credential report.

**Where and cost:** your own AWS account, in the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 20 minutes. Viewing Artifact, CloudTrail event history and the credential report is free.

**Before you start:** sign in as your admin identity from the first lab. You'll need a spreadsheet app or text editor to open a CSV file.

## 1. Find a SOC report in AWS Artifact

1. In the console search bar, type `Artifact` and open **AWS Artifact**.
2. Choose **Reports** in the left menu.
3. In the search box, type `SOC` and open **SOC 2 Type 2 Report** (the exact name may include a period such as a year).
4. Read the report details: what it covers (controls for security, availability and confidentiality) and the period.
5. To download it you must accept the terms. Do that only if you want to read the PDF; it's not needed for this lab.

These are **AWS's** reports about **AWS's** controls. They help your auditors, but they don't prove your own workload is compliant.

## 2. Read about agreements

1. Choose **Agreements** in the left menu.
2. Find the **Business Associate Addendum (BAA)** and read its description: it's an agreement needed when you store protected health information under United States HIPAA rules.
3. Don't accept it. Accepting an agreement is a legal decision for an organisation, not a lab step.

## 3. Find a sign-in event in CloudTrail

1. Open **CloudTrail** and choose **Event history** in the left menu. Event history shows the last 90 days of management events at no charge, with no setup.
2. In the filter, choose **Event name**, and type `ConsoleLogin`.
3. Open one event. Read the **User name**, **Event time**, **Source IP address** and **AWS region**.
4. Choose **View event** (or expand **Event record**) to see the JSON, including whether MFA was used (`MFAUsed`).

If no event appears, switch the Region selector to the Region your console opened in after sign-in and look again: sign-in events are recorded in the Region of the sign-in endpoint.

## 4. Filter by service

1. Clear the filter. Choose **Event source** and type `s3.amazonaws.com`.
2. Look at the **Event name** column. If you've used Amazon S3 in earlier labs you'll see calls such as `CreateBucket` or `PutBucketVersioning`; if not, the list may be empty.
3. Try `iam.amazonaws.com` instead to see `CreateUser` and `AttachUserPolicy` from the first lab.

CloudTrail answers **who did what, when and from where**.

## 5. Download the credential report

1. Open **IAM** and choose **Credential report** in the left menu.
2. Choose **Download credentials report**. A CSV file downloads.
3. Open it. Find the row where `user` is `<root_account>`.
4. Find the `mfa_active` column: it should say `true` from the first lab. Look at your admin user's row too.

The report lists every user with password age, access key age and MFA status: a quick access review.

## 6. Look at AWS Config without turning it on

1. Open **AWS Config**. If you see **Get started** or **1-click setup**, **don't** finish setup: recording is charged per configuration item.
2. Read the landing page: AWS Config records resource **configurations over time** and checks them against **rules**, such as "every EBS volume is encrypted".
3. Note the difference: CloudTrail records **actions**; AWS Config records **settings**.

## Check your work

- You've opened the details of a SOC report in AWS Artifact.
- You've opened a `ConsoleLogin` event in CloudTrail event history and read its user, time, IP and Region.
- The credential report shows `mfa_active` `true` for the root user.

## Clean up

Nothing to delete: nothing was created. Delete the downloaded credential report and any report PDF from your computer if you like, because they contain details about your account.
