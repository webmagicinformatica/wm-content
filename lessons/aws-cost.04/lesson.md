# Estimating and paying for AWS: Pricing Calculator, the Free Tier, the Billing console and consolidated billing

A manager asks a simple question before approving a new project: "What will this cost each month?" Later, finance asks a harder one: "We have twelve AWS accounts. Why do we get twelve bills, and which team spent what?" AWS has tools for both: one for estimating before you build, and several for paying and splitting the bill afterwards.

## AWS Pricing Calculator

The **AWS Pricing Calculator** is a free web tool for estimating the monthly cost of a planned architecture.

- Add services one by one (for example Amazon EC2, Amazon S3, Amazon RDS), choose the Region, and enter sizes and usage.
- **Group** services, for example by application or team, to see each group's cost.
- **Share** an estimate with a link, or export it.
- You **don't need an AWS account** to use it.

An estimate is only as good as the usage you enter, so revisit it once real usage is known.

## The AWS Free Tier

The **AWS Free Tier** lets you try AWS at no or low cost.

- Since **15 July 2025**, a new account chooses a **free plan** or a **paid plan** at sign-up. The free plan lasts up to **six months** and comes with **credits** (up to US$200 at the time of writing: about US$100 at sign-up and up to US$100 more for completing activities). You can upgrade to a paid plan at any time.
- Some services have **always-free** offers that don't expire.
- Accounts created before that date may still have the earlier 12-month free offers.

The details change, so check the **AWS Free Tier page** before you rely on them.

## The AWS Billing and Cost Management console

The **Billing and Cost Management console** is where you see and manage what you owe:

- **Bills**: charges by service and Region for each month.
- **Payments** and **invoices**.
- **Credits** applied to your account.
- **Free Tier** usage, so you can see when you are close to a limit.
- **Billing support cases**: account and billing support is **free for every account**, whatever its support plan.

## Consolidated billing in AWS Organizations

**AWS Organizations** groups many AWS accounts. Its **consolidated billing** feature gives:

- **One bill** for all accounts, paid by the **management account**.
- **Combined usage**: usage from all accounts is added together, so the organization reaches **volume pricing tiers** sooner (for example lower per-GB prices for Amazon S3 storage at higher volumes).
- **Shared discounts**: Reserved Instance and Savings Plans discounts can apply across accounts.
- Each account's charges are still listed separately, so you can see who spent what.

## Allocating costs

| Tool | What it does |
|---|---|
| **Cost allocation tags** | Key-value labels (user-defined or AWS-generated) that, once activated, split costs in reports, for example by `team` or `project` |
| **AWS Cost Categories** | Rules that group costs into your own categories, such as business units |
| **AWS Cost and Usage Report** | The most detailed record of your usage and costs, delivered to Amazon S3 |

## Where to find prices

Each service has a **pricing page** on the AWS website, and the **AWS Price List API** lets programs query current prices.

## Worked example

1. Before approving the project, the manager gets an estimate from the **Pricing Calculator**, grouped into "web", "database" and "storage", and shared as a link.
2. Finance joins the twelve accounts into **AWS Organizations**. Now there is one bill, paid by the management account. Combined Amazon S3 usage reaches a lower-price tier.
3. Every resource gets a `team` tag; finance **activates it as a cost allocation tag** and sees costs per team.

## Try it

1. Open the **AWS Pricing Calculator** in a browser (no sign-in needed). Create an estimate with one Amazon EC2 instance and one Amazon S3 bucket in a Region near you.
2. Put them in a group, then use **Share** to get a link.
3. In your account, open **Billing and Cost Management** and look at **Bills** and **Free Tier**. Nothing was created in your account, so there is nothing to clean up.

## Exam tips

- Estimating cost **before** you build points to the **AWS Pricing Calculator**.
- One bill for many accounts, combined volume discounts and shared RIs point to **consolidated billing** in AWS Organizations.
- Splitting costs by team or project points to **cost allocation tags** (they must be activated).
- Account and billing support cases are free on every support plan.

## Key terms

- **Estimate**: a forecast of monthly cost from the usage you enter.
- **Free plan**: the new-account option with credits for up to six months.
- **Management account**: the account that creates the organization and pays its bill.
- **Volume pricing tier**: a lower unit price that applies above a usage threshold.
- **Cost allocation tag**: a tag activated for use in cost reports.
