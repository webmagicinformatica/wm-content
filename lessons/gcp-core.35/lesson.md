# Help from the platform: Gemini Cloud Assist, Cloud Hub, Personalized Service Health and Active Assist

It's Monday morning. An app is returning errors, you're not sure whether the problem is your code or Google Cloud itself, and finance has asked why last month's bill went up. You could dig through logs, status pages and billing reports one by one. Google Cloud has built-in tools that do much of that digging for you, if you know where they are.

## Gemini Cloud Assist

**Gemini Cloud Assist** is an AI assistant in the Google Cloud console. Open its panel from the console toolbar and ask in plain language.

- **Ask about your resources and costs**: "Which VMs in this project are running in europe-west1?" or "What drove the cost increase last month?"
- **Explain logs and errors**: paste or select an error and ask what it means and how to fix it.
- **Draft commands and code**: ask for a `gcloud` command or a Terraform configuration.
- **Context**: it can see the console page you are on, so "why is this failing?" refers to the resource in front of you.
- **Investigations**: for an incident, an investigation gathers related logs, metrics and changes and suggests likely causes. Since April 2026, creating investigations needs **Premium Support** or access through your Google account team, and the permission `geminicloudassist.agents.invoke`.

**Always check AI output.** A drafted command can name the wrong project or delete more than you meant. Read it, run `terraform plan` or a dry run where one exists, and only then apply.

## Cloud Hub

**Cloud Hub** gives one view of an **application** across its projects: its health, active incidents, recent deployments, quota usage and recommendations. Instead of visiting each project and product page, you start from the application and see what needs attention.

## Personalized Service Health

**Personalized Service Health** shows Google Cloud **incidents** and **planned maintenance** that affect **your** projects and the products and regions you use. You can:

- Set up **alerts** so the right people are told when Google has an incident that touches you.
- Read events as **logs**, so they can be routed and kept like any other log.

The public **Google Cloud Service Health** dashboard shows major incidents for everyone, but it is not specific to your projects. When something breaks, checking Personalized Service Health first tells you quickly whether the cause is on Google's side.

## Active Assist

**Active Assist** is the family of **recommenders** that study your usage and suggest improvements:

| Recommendation | What it suggests |
|---|---|
| Idle resources | Stop or delete idle VMs, unattached disks and unused IP addresses |
| Right-sizing | A smaller or larger machine type that matches actual use |
| IAM recommendations | Remove permissions a principal hasn't used, towards least privilege |
| Committed use discounts | Commitments that would lower the cost of steady usage |

You see recommendations on product pages and together in the **Recommendation Hub**, ranked by impact (cost, security, performance, reliability). Each one explains the evidence and the estimated effect; you choose whether to apply it. It is like a good accountant going through your receipts and pointing out the subscriptions you forgot to cancel.

## Cloud Asset Inventory

**Cloud Asset Inventory** keeps a searchable record of every resource and IAM policy across your projects, folders and organization, including their history.

```bash
gcloud asset search-all-resources --scope=projects/my-project \
    --asset-types=compute.googleapis.com/Instance
gcloud asset search-all-iam-policies --scope=projects/my-project \
    --query="policy:dev@example.com"
```

The first lists every VM in the project; the second finds every IAM policy that mentions a user. You can use an organization or folder as the scope to search more widely, and export the inventory to BigQuery or Cloud Storage.

## Worked example

On Monday morning, you open **Personalized Service Health**: no active incident in your region, so the problem is likely yours. In the failing service's logs, you ask **Gemini Cloud Assist** to explain the error; it points to a missing permission and drafts a `gcloud` command to grant it. You check the role and project before running it. Then, in the **Recommendation Hub**, you find two idle VMs left from a test and a right-sizing suggestion for an oversized database host, which explains part of the bill.

```bash
gcloud recommender recommendations list --project=my-project \
    --location=us-central1-a \
    --recommender=google.compute.instance.IdleResourceRecommender
```

## Try it

1. Open the console and select the **Gemini Cloud Assist** icon in the toolbar. Ask: "What resources are in this project?" (Availability depends on your organization's settings.)
2. Open **Personalized Service Health** and look at recent events for your projects.
3. Open the **Recommendation Hub** and read one recommendation's details and evidence. Don't apply anything yet.
4. In Cloud Shell, run the `gcloud asset search-all-resources` command above with your project ID.
5. Nothing to clean up, as nothing was created.

## Exam tips

- Is the outage Google's or yours, for your projects specifically: Personalized Service Health.
- Idle VMs, right-sizing, unused IPs and unused permissions: Active Assist recommenders and the Recommendation Hub.
- Find every resource or IAM binding across projects: Cloud Asset Inventory.
- AI-generated commands and code must be reviewed before they are applied.

## Key terms

- **Recommender**: a service that analyses usage and suggests changes.
- **Recommendation Hub**: one place for recommendations, ranked by impact.
- **Investigation**: a Gemini Cloud Assist analysis of an incident's likely causes.
- **Cloud Asset Inventory**: searchable history of resources and policies.
