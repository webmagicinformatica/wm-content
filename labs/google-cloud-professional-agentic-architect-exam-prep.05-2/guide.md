# Lab: Give the agent its own identity with least-privilege roles

**Goal:** Run the support-desk agent as its own service account. The account can read only the help-centre dataset and call Gemini models. You will then prove that anything else is denied and recorded in Cloud Audit Logs.

**Where and cost:** Your Google Cloud lab project, using the console and Cloud Shell. About 12 minutes. Service accounts and IAM grants are free. The queries run on tiny tables and the agent makes a few short Gemini calls, so the cost should be very small. Check the current pricing pages for BigQuery and Gemini on Agent Platform.

**Before you start:** Continue in your ADK agent folder in Cloud Shell from the BigQuery vector search lab. This lab uses the `helpdesk` dataset and its `article_embeddings` table from that lab. If you used different names, use yours. Agent Identity may also be available in your project as a dedicated agent principal (check the current documentation). If it is, you can grant the same roles to it instead. This lab uses a service account because it works in every project.

## 1. Create the agent's identity with no roles

1. In the console, go to **IAM & Admin > Service accounts** and click **Create service account**.
2. Fill in **Service account name:** `Support desk agent`, **Service account ID:** `support-agent`, **Description:** `Runs the support-desk ADK agent`.
3. Click **Create and continue**. In the **Permissions (optional)** step, add no roles. Click **Continue**, then **Done**.
4. Copy the email it shows: `support-agent@<your-project-id>.iam.gserviceaccount.com`.

## 2. Grant only what the tools need

1. Open **BigQuery > BigQuery Studio**. In **Explorer**, select the `helpdesk` dataset.
2. Open the dataset's sharing permissions. Depending on the console version, this is **Sharing > Permissions** or **Share > Manage permissions**.
3. Click **Add principal**. Paste the service account email and choose **Role:** `BigQuery Data Viewer`. Click **Save**. This grant covers this dataset only.
4. Go to **IAM & Admin > IAM** and click **Grant access**.
5. In **New principals**, paste the service account email. Add **BigQuery Job User** (lets it run queries) and **Vertex AI User** (lets it call Gemini models). Click **Save**.
6. Go back to **IAM & Admin > Service accounts** and select `support-agent`. On the **Principals with access** tab, click **Grant access**. Enter your own user email and give it **Service Account Token Creator**. This lets you run code as the agent without a key file.

CLI fallback. Run this in Cloud Shell; it does the same as the steps above:

```bash
PROJECT_ID=$(gcloud config get-value project)
SA="support-agent@${PROJECT_ID}.iam.gserviceaccount.com"
ME=$(gcloud config get-value account)

gcloud iam service-accounts create support-agent \
  --display-name="Support desk agent"

bq query --use_legacy_sql=false \
  "GRANT \`roles/bigquery.dataViewer\` ON SCHEMA \`${PROJECT_ID}.helpdesk\` TO \"serviceAccount:${SA}\""

gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:${SA}" --role="roles/bigquery.jobUser" --condition=None
gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:${SA}" --role="roles/aiplatform.user" --condition=None

gcloud iam service-accounts add-iam-policy-binding "$SA" \
  --member="user:${ME}" --role="roles/iam.serviceAccountTokenCreator"
```

Each command prints the updated policy or a short confirmation. None of them should print an error.

## 3. Run the agent as its identity

1. Create a table outside the help-centre dataset to test with later. In BigQuery Studio, open a new query tab and run:

   ```sql
   CREATE SCHEMA finance_private;
   CREATE TABLE finance_private.refunds AS
   SELECT 'T-1001' AS ticket_id, 120.50 AS amount;
   ```

   You run this as yourself, and the results panel shows both statements succeeded.

2. In Cloud Shell, enable the API that issues short-lived tokens, then switch Application Default Credentials (ADC) to the agent:

   ```bash
   gcloud services enable iamcredentials.googleapis.com
   gcloud auth application-default login \
     --impersonate-service-account="support-agent@$(gcloud config get-value project).iam.gserviceaccount.com"
   ```

   Open the link it prints, sign in, and paste the code back. It reports that credentials were saved to a file. From now on, local code uses short-lived tokens for `support-agent`. You have no key file.

3. In your agent folder, with the virtual environment active, run `adk web`. Open **Web preview > Change port** (port `8000`, then **Change and Preview**).
4. Ask a question the help-centre articles answer. The agent should answer from the right article. In the events panel, the retrieval tool call shows the article ids, as it did before.

If the retrieval tool fails with a permission error that names the BigQuery connection, the remote embedding model needs one more role. Grant the service account **BigQuery Connection User** on that connection (**BigQuery > Connections**, select the connection, **Share**). Then try again. Grant only roles that an error shows the tool really needs.

## 4. Try to read outside the boundary

1. Stop `adk web` with Ctrl+C. Create `check_denied.py` in the agent folder:

   ```python
   import os
   from google.cloud import bigquery

   client = bigquery.Client(project=os.environ["GOOGLE_CLOUD_PROJECT"])
   rows = client.query("SELECT * FROM finance_private.refunds").result()
   print(list(rows))
   ```

2. Run it:

   ```bash
   export GOOGLE_CLOUD_PROJECT=$(gcloud config get-value project)
   python check_denied.py
   ```

   It should fail with a `403 Access Denied` error. The error says the user does not have permission to query the `finance_private.refunds` table. The agent can run queries, but it cannot read data outside `helpdesk`.

3. In the console, go to **Logging > Logs Explorer**. Paste this query, replacing the project id, and click **Run query**:

   ```
   protoPayload.authenticationInfo.principalEmail="support-agent@<your-project-id>.iam.gserviceaccount.com"
   protoPayload.status.code=7
   ```

   Status code 7 means permission denied. Expand the entry and check `protoPayload.status.message` for the access-denied text and the table name. Logs can take a minute or two to appear. If you see nothing, widen the time range, remove the second line, and look for the entry with an error status.

## Check your work

- **IAM & Admin > IAM** shows `support-agent` with only **BigQuery Job User** and **Vertex AI User**, plus **BigQuery Connection User** if you needed it. The dataset permissions on `helpdesk` show **BigQuery Data Viewer**.
- The agent answered a help-centre question while running as `support-agent`.
- The query on `finance_private.refunds` was refused, and the denial appears in Cloud Audit Logs under the agent's email.

## Clean up

1. Switch Cloud Shell back to your own credentials:

   ```bash
   gcloud auth application-default revoke
   ```

   Confirm with `Y`. Your code now uses your user account again.

2. Delete the test dataset. You don't need it again:

   ```bash
   bq rm -r -f -d finance_private
   ```

3. Keep the `support-agent` service account and its roles. Later labs run and deploy the agent with this identity.
4. You created no key files. If you created one anyway, delete it under **Service accounts > support-agent > Keys** and remove the file from Cloud Shell.
