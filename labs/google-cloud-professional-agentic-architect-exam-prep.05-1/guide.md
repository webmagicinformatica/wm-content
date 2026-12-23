# Lab: Add document retrieval to the support-desk agent with BigQuery vector search

**Goal:** Give your support-desk agent a way to look up help-centre articles. You store ten articles in BigQuery, turn each one into an embedding with a Gemini embedding model, find the closest articles to a question with `VECTOR_SEARCH`, and wrap that query in an ADK function tool.

**Where and cost:** Your Google Cloud lab project, using BigQuery Studio in the console and Cloud Shell. About 15 minutes. The queries and storage here are tiny and normally fall inside the BigQuery free tier. Each embedding call is billed as a model call, and a few dozen calls cost very little. Check the current BigQuery and Agent Platform pricing pages. Your budget alert from the first lab is still in place.

**Before you start:**

- You need the support-desk agent folder from the ADK labs, with `get_ticket_status`, sessions and memory. Like the ADK labs, this lab calls it `support_desk`, in `~/agent-lab`. Use your own folder name wherever you see it.
- These steps use the region `us-central1` for BigQuery. If you set a different region for your lab project, use it everywhere in this lab instead. The dataset, the connection and the retrieval code must all use the same region. The agent's own Gemini calls are separate: they keep using `GOOGLE_CLOUD_LOCATION=global` from `support_desk/.env`, so don't change that file.

## Enable the APIs and create the dataset

1. Open Cloud Shell and run the following. It enables BigQuery, the BigQuery Connection API and Agent Platform (Vertex AI). If an API is already on, the command does nothing for it.

   ```bash
   gcloud services enable bigquery.googleapis.com bigqueryconnection.googleapis.com aiplatform.googleapis.com
   ```

2. In the console, go to **Navigation menu > BigQuery > Studio**.
3. In the **Explorer** pane, click **View actions** (the three dots) next to your project ID, then click **Create dataset**.
4. Fill in the form:
   - Dataset ID: `helpdesk`
   - Location type: **Region**
   - Region: `us-central1`
5. Click **Create dataset**.

## Load the ten articles

6. In BigQuery Studio, click **+** (Create SQL query) to open a new query tab.
7. Paste the following SQL and click **Run**:

   ```sql
   CREATE OR REPLACE TABLE `helpdesk.articles` (
     article_id STRING,
     title STRING,
     body STRING
   );

   INSERT INTO `helpdesk.articles` (article_id, title, body) VALUES
   ('KB-001', 'Reset your password', 'Open the sign-in page, choose Forgot password and enter your account email. We send a reset link that works for 30 minutes.'),
   ('KB-002', 'Refund timing', 'Approved refunds go back to the original card. Most banks show the money within 5 to 7 business days.'),
   ('KB-003', 'Change your billing email', 'Go to Settings, then Billing, and edit the Billing email field. Invoices go to the new address from the next cycle.'),
   ('KB-004', 'Cancel a subscription', 'Go to Settings, then Plan, and choose Cancel plan. You keep access until the end of the paid period.'),
   ('KB-005', 'Turn on two-step verification', 'Go to Settings, then Security, and choose Turn on two-step verification. You can use an authenticator app or a text message.'),
   ('KB-006', 'Export your data', 'Go to Settings, then Data, and choose Export. We email a download link when the export file is ready.'),
   ('KB-007', 'Update your payment card', 'Go to Settings, then Billing, and choose Replace card. The new card is charged from the next invoice.'),
   ('KB-008', 'Download an invoice', 'Go to Settings, then Billing, then Invoices, and choose Download next to the invoice you need.'),
   ('KB-009', 'Support hours', 'Chat support is open Monday to Friday, 09:00 to 18:00 in your account time zone. Email support answers within one business day.'),
   ('KB-010', 'Locked account', 'After five failed sign-in attempts the account locks for 15 minutes. Wait, then reset your password if you still cannot sign in.');
   ```

   The **Query results** pane should report that 10 rows were added. The policies in these articles are made up for the lab.

## Connect BigQuery to the embedding model

8. In the **Explorer** pane, click **+ Add data**. Search for `Vertex AI` and choose **Vertex AI Models: BigQuery Federation**. The console may show the newer Agent Platform name.
9. Fill in the form:
   - Connection type: the **Cloud Resource** type (for Vertex AI remote models)
   - Connection ID: `vertex-conn`
   - Location type: **Region**
   - Region: `us-central1`
10. Click **Create connection**, then **Go to connection**. Copy the **Service account id** from **Connection info**. It ends in `gcp-sa-bigquery-condel.iam.gserviceaccount.com`.
11. Go to **IAM & Admin > IAM** and click **Grant access**:
    - New principals: the service account id you copied
    - Role: search for `aiplatform.user` and choose **Vertex AI User**
12. Click **Save**. Wait about a minute so the new permission can take effect.

**CLI fallback for steps 8 to 12.** Use this if the console labels differ from the steps above:

```bash
PROJECT_ID=$(gcloud config get-value project)
bq mk --connection --location=us-central1 --project_id="$PROJECT_ID" --connection_type=CLOUD_RESOURCE vertex-conn
CONN_SA=$(bq show --format=json --connection "$PROJECT_ID.us-central1.vertex-conn" | jq -r '.cloudResource.serviceAccountId')
echo "$CONN_SA"
gcloud projects add-iam-policy-binding "$PROJECT_ID" --member="serviceAccount:$CONN_SA" --role="roles/aiplatform.user" --condition=None
```

The `echo` command prints the connection's service account. The last command prints the updated IAM policy.

## Create the remote model and store embeddings

13. In a new query tab, run the following to create the remote model:

    ```sql
    CREATE OR REPLACE MODEL `helpdesk.embedding_model`
      REMOTE WITH CONNECTION `us-central1.vertex-conn`
      OPTIONS (ENDPOINT = 'gemini-embedding-001');
    ```

    The model appears under **helpdesk** in the Explorer pane. If BigQuery reports that the endpoint is not supported, open the current `ML.GENERATE_EMBEDDING` documentation and use the Gemini embedding model listed there.

14. Run the following to embed every article. `ML.GENERATE_EMBEDDING` reads the text from a column named `content`.

    ```sql
    CREATE OR REPLACE TABLE `helpdesk.article_embeddings` AS
    SELECT article_id, title, content,
           ml_generate_embedding_result AS embedding,
           ml_generate_embedding_status AS status
    FROM ML.GENERATE_EMBEDDING(
      MODEL `helpdesk.embedding_model`,
      (SELECT article_id, title, body AS content FROM `helpdesk.articles`),
      STRUCT('RETRIEVAL_DOCUMENT' AS task_type)
    );

    SELECT article_id, status FROM `helpdesk.article_embeddings` ORDER BY article_id;
    ```

    You should see ten rows, and the `status` column should be empty for each one. If the status shows a permission error, wait another minute after step 12 and run the query again.

## Search by meaning

15. Run the following query. It embeds the question with the **same model** you used for the articles, then finds the three nearest articles.

    ```sql
    SELECT base.article_id, base.title, distance
    FROM VECTOR_SEARCH(
      TABLE `helpdesk.article_embeddings`, 'embedding',
      (
        SELECT ml_generate_embedding_result AS embedding
        FROM ML.GENERATE_EMBEDDING(
          MODEL `helpdesk.embedding_model`,
          (SELECT 'I forgot my password, how do I get back in?' AS content),
          STRUCT('RETRIEVAL_QUERY' AS task_type))
      ),
      'embedding',
      top_k => 3,
      distance_type => 'COSINE')
    ORDER BY distance;
    ```

    `KB-001` should come first. `KB-010` is likely to come next. Cosine distance is lower when two texts are closer in meaning. With only ten rows, BigQuery compares the question with every row, so you don't need a vector index.

## Wrap the query in a function tool

16. In Cloud Shell, go to the folder that contains `support_desk`, activate your virtual environment (`source ~/adk-venv/bin/activate`), and run `pip install google-cloud-bigquery`.
17. Create `support_desk/retrieval.py` with the following content. It runs a fixed query with a parameter, so the model never writes SQL. It also returns errors as data that the model can act on.

    ```python
    import os

    from google.cloud import bigquery

    _SEARCH_SQL = """
    SELECT base.article_id, base.title, base.content, distance
    FROM VECTOR_SEARCH(
      TABLE `helpdesk.article_embeddings`, 'embedding',
      (
        SELECT ml_generate_embedding_result AS embedding
        FROM ML.GENERATE_EMBEDDING(
          MODEL `helpdesk.embedding_model`,
          (SELECT @question AS content),
          STRUCT('RETRIEVAL_QUERY' AS task_type))
      ),
      'embedding',
      top_k => 3,
      distance_type => 'COSINE')
    ORDER BY distance
    """


    def search_help_articles(question: str) -> dict:
        """Finds help-centre articles that answer a customer's how-to or policy question.

        Use this for questions about passwords, accounts, billing, refunds, data and
        support hours. Do not use it for the status of a specific ticket.

        Args:
            question: The customer's question in their own words.

        Returns:
            A dict with "status". On success, "articles" lists the closest articles,
            each with article_id, title, content and distance (lower is closer).
        """
        try:
            client = bigquery.Client(
                project=os.environ.get("GOOGLE_CLOUD_PROJECT"), location="us-central1"
            )
            job_config = bigquery.QueryJobConfig(
                query_parameters=[bigquery.ScalarQueryParameter("question", "STRING", question)]
            )
            rows = client.query(_SEARCH_SQL, job_config=job_config).result()
            articles = [
                {
                    "article_id": row.article_id,
                    "title": row.title,
                    "content": row.content,
                    "distance": round(row.distance, 4),
                }
                for row in rows
            ]
            return {"status": "success", "articles": articles}
        except Exception as exc:
            return {"status": "error", "error_message": f"Article search failed: {exc}"}
    ```

18. Make three changes in `support_desk/agent.py`:
    - Add `from .retrieval import search_help_articles` below the other imports.
    - Change the tools list to `tools=[get_ticket_status, search_help_articles]`, keeping any other tools you already have.
    - Add this sentence to the instruction: `For how-to and policy questions, call search_help_articles and answer only from the returned articles. Mention the article_id you used. If no article answers the question, say so.`
19. From the folder above `support_desk`, run `adk web`. Then click **Web preview > Change port**, enter `8000` and click **Change and Preview** and select your agent.
20. Ask: `How long does a refund take to reach my card?`
21. In the events panel, click the `search_help_articles` function call, then its response. Check which article ids came back.

## Check your work

- The agent's answer uses `KB-002` (5 to 7 business days) and names that article.
- The `search_help_articles` response in the events panel lists the retrieved article ids, with `KB-002` first.

## Clean up

- Stop `adk web` with **Ctrl+C**.
- Keep the `helpdesk` dataset and the `vertex-conn` connection. The next lab, on giving the agent its own identity, grants access to this dataset.
- At the end of the course, delete them from Cloud Shell. Both commands ask you to confirm.

  ```bash
  bq rm -r -d helpdesk
  bq rm --connection "$(gcloud config get-value project).us-central1.vertex-conn"
  ```
