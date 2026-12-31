# Lab: See threat findings and security checks

**Goal:** turn on Amazon GuardDuty and read sample threat findings, read AWS Trusted Advisor's security checks, find a security product in AWS Marketplace, and see what AWS Shield Standard already does for you.

**Where and cost:** your own AWS account, in the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 20 minutes. GuardDuty has a 30-day free trial for accounts that haven't used it, and the Trusted Advisor core checks and Shield Standard are free. Disable GuardDuty at the end so it doesn't start charging after the trial.

**Before you start:** sign in as your admin identity, and make sure the Region selector shows `us-east-1`. GuardDuty works per Region.

## 1. Turn on GuardDuty

1. Open **Amazon GuardDuty** and choose **Get started**.
2. Read the page: GuardDuty analyses sources such as CloudTrail management events, VPC Flow Logs and DNS logs to find threats. You don't install agents or send it logs yourself.
3. Choose **Enable GuardDuty** (on some pages it's **Try threat detection with GuardDuty**, then **Enable GuardDuty**).
4. Open **Usage** in the left menu (or **Settings**) to see your free trial days remaining for this account.

## 2. Read a sample finding

1. Choose **Settings** in the left menu, scroll to **Sample findings**, and choose **Generate sample findings**.
2. Choose **Findings** in the left menu. Dozens of findings appear, each marked **[SAMPLE]**.
3. Sort or filter by **Severity** and open a **High** finding, for example one whose type starts with `UnauthorizedAccess:` or `CryptoCurrency:`.
4. In the details panel, read:
   - the **finding type** (what GuardDuty thinks happened),
   - the **resource** affected (an instance, access key or bucket),
   - the **actor** or remote IP, if shown,
   - the remediation guidance linked from the finding.

GuardDuty **detects**; it doesn't fix. You (or an automated response) act on the finding.

## 3. Read Trusted Advisor security checks

1. Open **AWS Trusted Advisor** and choose **Security** in the left menu.
2. Find the core checks available to every account, such as **MFA on Root Account**, **Security Groups – Specific Ports Unrestricted**, **Amazon S3 Bucket Permissions** and **Amazon EBS Public Snapshots**.
3. Open **MFA on Root Account**. After the first lab, it should show no problem.
4. Note that the full set of checks, including cost optimisation, needs AWS Business Support+ or a higher support plan.

## 4. Find a product in AWS Marketplace

1. In the console search bar, type `Marketplace` and open **AWS Marketplace** (or open **Discover products** from it).
2. Search for `web application firewall`.
3. Open one product and note:
   - **who sells it** (the seller, often a security company, not AWS),
   - **how it's priced** (hourly, per year, or bring your own licence),
   - how it's delivered (for example as an AMI or SaaS).
4. Don't subscribe.

## 5. See what Shield Standard protects

1. Open **AWS Shield** (or **AWS WAF & Shield**, then **Shield**).
2. Read the overview: **AWS Shield Standard** is turned on automatically for every account at no extra cost, and protects against common network and transport layer DDoS attacks on services such as Amazon CloudFront and Amazon Route 53.
3. Note what **Shield Advanced** adds: protection for more resource types, the Shield Response Team, and cost protection for scaling during an attack, for a monthly fee. Don't subscribe.

## 6. Find a security blog post

1. Open the **AWS Security Blog** in a new tab (search for "AWS Security Blog").
2. Find one recent post about GuardDuty, Inspector, Macie, Security Hub, Shield or WAF, and read its summary.

## Check your work

- GuardDuty's **Findings** page lists sample findings.
- Trusted Advisor's **Security** page shows the core check results, including **MFA on Root Account**.
- You can say in one sentence what Shield Standard protects and that it costs nothing extra.

## Clean up

1. Open **Amazon GuardDuty**, choose **Settings**, scroll to **Disable GuardDuty** (or **Suspend GuardDuty**) and choose **Disable**. Confirm. Disabling also deletes the sample findings.
2. Nothing else to delete: Trusted Advisor, Marketplace browsing and Shield Standard create nothing.
