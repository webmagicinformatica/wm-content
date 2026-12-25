# Lab: FinOps basics: label resources, budget a team with Pub/Sub alerts, and export billing to BigQuery

**Goal:** set up the business process that lets teams own their cloud costs. You label resources by team and environment, create a budget filtered to one team's label that also publishes its alerts to Pub/Sub for automation, and turn on the detailed billing export to BigQuery so you can report cost by label. You come back a day later to run the cost query.

**Where and cost:** your `pca-lab` project, in Cloud Shell and the **Billing** pages of the console. About 30 minutes today and 10 minutes on a later day. Budgets, labels and the billing export cost nothing. The exported data uses a little BigQuery storage, normally within the free tier. The two labelled resources are an empty bucket and a Pub/Sub topic, which cost nothing while idle.

**Before you start:** watch the lesson "FinOps on Google Cloud: billing data, labels, budgets and observability costs". You need the **Billing Account Administrator** role (or Billing Account Costs Manager) on the billing account linked to `pca-lab`, which you have if you created the account. Continue in the project from the first lab.

## Step 1: Label resources by team and environment

Labels are key-value pairs that flow into billing data, so cost can be split by team, environment or application.

```bash
export PROJECT_ID=$(gcloud config get-value project)
gcloud storage buckets create gs://${PROJECT_ID}-finops-demo --location=us-central1 \
  --uniform-bucket-level-access
gcloud storage buckets update gs://${PROJECT_ID}-finops-demo --update-labels=team=checkout,env=dev
gcloud pubsub topics create finops-demo --labels=team=checkout,env=dev
gcloud storage buckets describe gs://${PROJECT_ID}-finops-demo --format="value(labels)"
```

The last command prints `env=dev;team=checkout` or the same in another order. Agree a small set of label keys across the organization (for example `team`, `env`, `app`, `cost-centre`) and enforce them in your infrastructure code: a label nobody sets reports nothing.

## Step 2: Create a topic for budget alerts

Budgets can email people, but a Pub/Sub topic lets software react: post in a chat channel, open a ticket, or, for a sandbox, switch off resources.

```bash
gcloud services enable billingbudgets.googleapis.com pubsub.googleapis.com
gcloud pubsub topics create budget-alerts
gcloud pubsub subscriptions create budget-alerts-sub --topic=budget-alerts
```

## Step 3: Create a budget for one team

1. Find the billing account id of your project:

   ```bash
   export BILLING_ID=$(gcloud billing projects describe $PROJECT_ID --format="value(billingAccountName)" | cut -d/ -f2)
   echo $BILLING_ID
   ```

   The output has the form `XXXXXX-XXXXXX-XXXXXX`. Keep it to yourself: it identifies your billing account.

2. Create a monthly budget of 5 units of your billing currency for resources labelled `team=checkout` in this project, with alerts at 50%, 90% and a forecast of 100%, published to the topic:

   ```bash
   gcloud billing budgets create --billing-account=$BILLING_ID \
     --display-name="checkout team - pca-lab" \
     --budget-amount=5 \
     --filter-projects=projects/$PROJECT_ID \
     --filter-labels=team=checkout \
     --threshold-rule=percent=0.5 \
     --threshold-rule=percent=0.9 \
     --threshold-rule=percent=1.0,basis=forecasted-spend \
     --notifications-rule-pubsub-topic=projects/$PROJECT_ID/topics/budget-alerts
   ```

   The command prints the new budget's name, which starts with `billingAccounts/.../budgets/`.

3. Check it in the console: **Billing > Budgets & alerts** lists `checkout team - pca-lab`. Open it: **Scope** shows your project and the label `team: checkout`, and **Manage notifications** shows the Pub/Sub topic.

   A budget alerts; it never stops spending by itself. Stopping resources takes automation listening on the topic.

## Step 4: Read a budget notification

Cloud Billing publishes a message to the topic several times a day with the budget's current spend, even when no threshold is crossed. Within a few hours, pull one:

```bash
gcloud pubsub subscriptions pull budget-alerts-sub --auto-ack --limit=1 \
  --format="value(message.data)" | base64 -d; echo
```

You get JSON with `budgetDisplayName`, `costAmount`, `budgetAmount` and `currencyCode`. A message that crossed a threshold also has `alertThresholdExceeded`. If the pull prints nothing, no message has arrived yet: try again on your next visit.

## Step 5: Turn on the detailed billing export to BigQuery

Billing reports in the console are good for a look; the export lets you join cost with your own data and build dashboards.

1. Create a dataset for the export:

   ```bash
   bq --location=US mk --dataset ${PROJECT_ID}:billing_export
   ```

2. In the console, open **Billing > Billing export**. On the **BigQuery export** tab, under **Detailed usage cost**, select **Edit settings**.
3. Choose project `pca-lab` and dataset `billing_export`. Select **Save**.

   If the page asks to enable the BigQuery Data Transfer Service API, enable it. Detailed usage cost includes resource-level data and labels; standard usage cost has labels too but not resource names.

   Data starts to appear within a day and covers usage from the day you turn it on. It doesn't fill in earlier months.

4. Write down two decisions for your notes: who may read the billing dataset (cost data can reveal business plans), and that the export must be on before you need the data, because history isn't back-filled.

## Step 6: On a later day, report cost by team label

After a day or two, run this query in **BigQuery**. It sums the last 30 days' cost by the `team` label:

```sql
SELECT
  (SELECT value FROM UNNEST(labels) WHERE key = 'team') AS team,
  service.description AS service,
  ROUND(SUM(cost), 4) AS cost,
  currency
FROM `billing_export.gcp_billing_export_resource_v1_*`
WHERE usage_start_time >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY team, service, currency
ORDER BY cost DESC;
```

You get rows per team and service. In a lab project most costs are zero or a fraction of a cent, and unlabelled usage shows `team` as `null`. The `null` row is the FinOps action item: find and label what has no owner.

## Check your work

- The bucket and the topic carry `team=checkout` and `env=dev`.
- **Billing > Budgets & alerts** shows the budget scoped to the project and the `team: checkout` label, with a Pub/Sub topic.
- **Billing > Billing export** shows the detailed usage cost export on, to `billing_export`.
- On a later day, the query returns cost rows grouped by team.

## Clean up

Keep the billing export: it costs almost nothing and later labs and reviews can use it. Delete the rest:

```bash
gcloud billing budgets list --billing-account=$BILLING_ID --format="value(name,displayName)"
```

Copy the name of `checkout team - pca-lab`, then:

```bash
gcloud billing budgets delete BUDGET_NAME --billing-account=$BILLING_ID
gcloud pubsub subscriptions delete budget-alerts-sub
gcloud pubsub topics delete budget-alerts finops-demo
gcloud storage buckets delete gs://${PROJECT_ID}-finops-demo
```

Replace `BUDGET_NAME` with the name you copied. Keep the `pca-lab-budget` from the first lab. To stop the export instead of keeping it, turn it off in **Billing > Billing export** and delete the `billing_export` dataset with `bq rm -r -f billing_export`.

## Troubleshooting

- **`PERMISSION_DENIED` creating the budget.** You need a billing role on the billing account, not only on the project. Ask the billing account's administrator, or use your own trial account.
- **No messages on the topic after a day.** Check the topic name in the budget's notification settings. If you created the topic in another project, Cloud Billing's service account needs the **Pub/Sub Publisher** role on it.
- **The query fails with `Not found: Table`.** The export hasn't written data yet, or the table name differs. Look in the `billing_export` dataset for a table that starts with `gcp_billing_export_resource_v1_` and use it.
