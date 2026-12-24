# Understanding your bill: reports, billing export to BigQuery and labels for cost

The monthly bill arrives and it is higher than expected. Your manager asks three questions: which service grew, which team caused it, and will it happen again? The total on the invoice can't answer any of them. Cloud Billing's reports, its export to BigQuery and a few well-chosen labels can.

## The billing pages in the console

Open **Billing** and choose your billing account. The pages you use most:

- **Overview**: this month's cost so far, the forecast for the month, and top projects and services.
- **Reports**: a chart of cost over time that you can group by project, service, SKU (the individual priced item, such as "E2 instance core"), location or label, and filter by date range, project or service. This is where you answer "what grew?".
- **Cost table** and **Cost breakdown**: the invoice in detail, and how usage, credits and discounts add up to what you pay.
- **Pricing**: the prices your account pays for each SKU.
- **Anomalies**: Cloud Billing watches for unusual jumps in cost and can alert you.

## Billing export to BigQuery

Reports are good for a look; for analysis you want the raw data. **Cloud Billing export to BigQuery** writes your billing data into tables in a BigQuery dataset you choose, and keeps them updated through the day.

There are three kinds of export:

| Export | What it contains |
|---|---|
| Standard usage cost | Cost per day, project, service, SKU, location and label |
| Detailed usage cost | The same, plus resource-level detail such as individual VMs |
| Pricing | The prices for your billing account |

Turn the export on early. It doesn't fill in your full history, so data from before you enabled it may be missing. You need the Billing Account Administrator role (or Costs Manager) on the billing account and permission to write to the dataset's project. Set it up under **Billing > Billing export**.

## Labels make costs meaningful

A **label** is a `key=value` pair on a resource, for example `team=payments` or `env=prod`. Labels on projects, VMs, buckets, clusters and most other resources are copied into the billing export. That turns "the Compute Engine bill went up" into "the payments team's staging VMs went up".

Good labelling habits:

- Agree a small set of keys for everyone, such as `team`, `env`, `app` and `cost-centre`.
- Apply them automatically in Terraform or scripts, not by hand.
- Label projects as well. The export records each project's labels in their own column (`project.labels`), so you can group cost by project label even for resources that have no labels of their own.

Labels are not the same as **tags**. Tags are a separate IAM-governed resource used for policies, such as firewall rules and organization policy conditions. Both can appear in billing data; labels are the everyday tool for cost.

Commands that set labels (project labels are set with the `alpha` command group, which Cloud Shell includes, or in the console at **IAM & Admin > Labels**):

```bash
gcloud alpha projects update my-project --update-labels=team=payments,env=staging
gcloud compute instances update web-1 --zone=us-central1-a --update-labels=team=payments
gcloud storage buckets update gs://my-bucket --update-labels=team=payments
```

## Worked example: cost by team

With the standard export in a dataset called `billing_export`, this query gives the last 30 days' cost per `team` label. Replace the table name with the one in your dataset; it starts with `gcp_billing_export_v1_`.

```sql
SELECT l.value AS team, ROUND(SUM(cost), 2) AS cost
FROM `my-project.billing_export.gcp_billing_export_v1_XXXXXX`,
  UNNEST(labels) AS l
WHERE l.key = 'team'
  AND usage_start_time >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY team
ORDER BY cost DESC
```

Run it in the BigQuery console or with `bq query --use_legacy_sql=false`, and save it as a view if you want a weekly report. The `cost` column is before credits; the `credits` column holds discounts and promotions, which you subtract for net cost.

## Budgets close the loop

A **budget** watches actual or forecast cost for the whole billing account, or for chosen projects, services or labels, and emails billing administrators at thresholds you set. It can also publish to a **Pub/Sub** topic so that code can react, for example by notifying a chat channel. A budget never stops spending on its own.

## Try it

1. Open **Billing > Reports**, group by **Service**, then by **Project**, and change the date range to the last 30 days.
2. Open **Cost breakdown** and find any credits.
3. Add the labels `team=learning` and `env=lab` to your practice project with `gcloud alpha projects update PROJECT_ID --update-labels=team=learning,env=lab`, or in the console at **IAM & Admin > Labels**.
4. Look at **Billing > Billing export** to see whether an export is set up.
5. Clean up: remove the labels if you don't want them, with `gcloud alpha projects update PROJECT_ID --remove-labels=team,env`.

## Exam tips

- "Analyse cost by team or application" points to labels plus billing export to BigQuery.
- Billing export must be enabled before you need the data: it doesn't cover your full history.
- Budgets alert; to act automatically, use budget notifications to Pub/Sub and your own code.
- Reports grouped by SKU explain which exact item grew.

## Key terms

- **Reports**: the console chart of cost, grouped and filtered as you choose.
- **SKU**: a single priced item, such as a vCPU hour of one machine series.
- **Billing export**: Cloud Billing data written to BigQuery tables.
- **Label**: a `key=value` pair on a resource, copied into billing data.
- **Budget**: a cost threshold that sends alerts and optional Pub/Sub notifications.
