# Amazon Macie: discovering sensitive data in S3

An auditor asks a simple question: "Which of your S3 buckets hold customer card numbers or personal data, and are any of them public?" You have three hundred buckets, most created by teams that have since moved on. Opening files by hand is not an answer. Amazon Macie is.

## What Macie does

Amazon Macie is a data security service for Amazon S3. It does two things:

1. **Bucket inventory and posture**: as soon as you enable it, Macie lists your general purpose S3 buckets and evaluates their security and access settings.
2. **Sensitive data discovery**: it inspects objects inside buckets with machine learning and pattern matching to find sensitive data such as credentials, financial data and personal information.

Macie works per account and per Region. In AWS Organizations, a **delegated administrator** account can enable and manage it for every member account.

## The S3 bucket inventory

The inventory shows, for each bucket:

- whether it is **publicly** accessible (through its policy or ACLs, and whether Block Public Access is on);
- whether it is **shared** with other AWS accounts, and whether those accounts are inside or outside your organization;
- its default **encryption** settings, and whether objects are unencrypted;
- whether it is **replicated** to other accounts.

When a bucket's settings become risky, Macie creates a **policy finding**, for example `Policy:IAMUser/S3BucketPublic`, `Policy:IAMUser/S3BlockPublicAccessDisabled` or `Policy:IAMUser/S3BucketSharedExternally`.

## Two ways to discover sensitive data

| | Automated sensitive data discovery | Sensitive data discovery job |
|---|---|---|
| What it does | Samples objects across all your buckets, every day | Inspects the buckets and objects you choose |
| Scope | Broad, the whole estate | Targeted and detailed |
| Schedule | Continuous, managed by Macie | One time, or daily, weekly or monthly |
| Output | A **sensitivity score** per bucket and a data map | Findings for each object with sensitive data |
| Best for | "Where is my sensitive data?" | "Prove what is in this bucket" |

A common pattern is to run automated discovery everywhere, then point a targeted job at the buckets it scores as sensitive.

Jobs can be scoped tightly, which controls both time and cost:

- choose buckets explicitly, or by criteria such as tags;
- include or exclude objects by prefix, file extension, size, tags or last-modified date;
- set a **sampling depth**, the percentage of eligible objects to inspect.

## Data identifiers and allow lists

Macie decides what is sensitive with **data identifiers**:

- **Managed data identifiers** are built in. They cover credentials (for example AWS secret access keys and private keys), financial data (credit card and bank account numbers) and personal data (passport numbers, national ID numbers, health identifiers and more, depending on country).
- **Custom data identifiers** are yours. You write a **regular expression**, and optionally **keywords** that must appear near the match, **ignore words** and a maximum match distance. Example: an employee ID like `EMP-123456`, counted only near the word "employee".
- **Allow lists** name text or patterns Macie should ignore, such as your own company's public phone number or test card numbers used in sample data.

## Findings and where they go

Macie produces two kinds of findings:

- **Policy findings**: risky bucket settings, from the inventory.
- **Sensitive data findings**: an object contains sensitive data. Types include `SensitiveData:S3Object/Credentials`, `/Financial`, `/Personal`, `/CustomIdentifier` and `/Multiple`. Each shows the bucket, the object, the data types and the number of occurrences.

Findings go to **Amazon EventBridge** automatically, so you can alert or remediate. They can also be published to **AWS Security Hub**; in Macie's publication settings you choose whether sensitive data findings are published as well as policy findings. Macie keeps findings for 90 days. For a longer record of every object it analysed, configure a **discovery results repository**: an S3 bucket plus a KMS key that Macie writes detailed results to.

## Cost

Macie charges per bucket evaluated for the inventory each month, per object monitored for automated discovery, and per gigabyte inspected by discovery jobs. Scoping, sampling depth and excluding file types you don't care about (such as large media files) keep the bill predictable. There is a 30-day free trial for the inventory and automated discovery. Check the current pricing page for rates.

## Worked example

A finance team stores exports in `amzn-s3-demo-finance`. You run a one-time job on that bucket only:

```bash
aws macie2 create-classification-job \
  --job-type ONE_TIME \
  --name finance-exports-check \
  --s3-job-definition '{"bucketDefinitions":[{"accountId":"111122223333","buckets":["amzn-s3-demo-finance"]}]}'
```

When it finishes, a `SensitiveData:S3Object/Financial` finding shows that `exports/march.csv` contains credit card numbers. An EventBridge rule on Macie findings notifies the data owner, who removes the file and adds a lifecycle rule.

## Try it

Macie starts a 30-day free trial in a new account.

1. In AWS CloudShell (us-east-1), enable Macie: `aws macie2 enable-macie`.
2. Create sample findings: `aws macie2 create-sample-findings`. Then open the Macie console, choose **Findings**, and open a sample sensitive data finding.
3. Choose **S3 buckets** to see the inventory: public access, sharing and encryption for each bucket.
4. Clean up: disable Macie if you don't want to keep it: `aws macie2 disable-macie`. This deletes its findings and settings.

## Exam tips

- "Find PII or card numbers in S3" is **Macie**. GuardDuty S3 Protection finds suspicious access, not sensitive content.
- A company-specific format needs a **custom data identifier** (regex plus keywords); false positives on known values need an **allow list**.
- Broad, low-effort visibility across all buckets is **automated sensitive data discovery**; a detailed, scheduled check of chosen buckets is a **job**.
- To act on findings, use **EventBridge**; for one view with other services, use **Security Hub**.
- Keep detailed results beyond 90 days with a **discovery results repository** (S3 plus KMS).

## Key terms

- **Policy finding**: a risky bucket setting, such as public access.
- **Sensitive data finding**: an object that contains sensitive data.
- **Managed data identifier**: a built-in detector for a type of sensitive data.
- **Custom data identifier**: your own regex, keywords and rules.
- **Sensitivity score**: automated discovery's rating of a bucket.
