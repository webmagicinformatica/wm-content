# Lab: Build a RAG Engine corpus and measure the effect of reranking

**Goal:** Build a managed retrieval pipeline with RAG Engine and see what a reranker changes. You load nine help-centre articles into a RAG Engine corpus, ask three tricky questions with plain vector search, then ask them again with a reranker, and compare the top results side by side.

**Where and cost:** Cloud Shell in your lab project. Allow about 25 minutes. Be aware of how RAG Engine bills before you start:

- RAG Engine stores corpora in a managed database. In the default **Spanner mode**, the cheapest tier, **Basic**, runs a small Spanner instance (100 processing units). It bills **by the hour for as long as it is provisioned**, even when you are not querying. A lab of an hour or two costs little, but left running it costs tens of dollars a month. The clean-up step sets the tier to **Unprovisioned**, which stops that charge.
- RAG Engine also has a **Serverless mode** with no RAG Engine management charge. At the time of writing it is in Preview, only in `us-central1`, and it stores vectors in a managed Vector Search back end that is billed separately, so its cost is harder to predict for a lab. The RAG Engine region table also lists `us-central1` as allowlist-only for new projects. So this lab uses Spanner mode on the Basic tier in `us-east5`, a region open to every project, with a known hourly cost that you stop at the end.
- Embedding the nine articles and the queries bills as small embedding model calls. The reranker (the ranking API) bills per request.

Check the RAG Engine billing page, the Spanner pricing page, the Ranking API section of the Agent Search (Generative AI App Builder) pricing page and the Agent Platform pricing page for current rates.

## Before you start

- Read the lessons "RAG for agents: embeddings, similarity scoring and reranking" and "Choosing a retrieval service: Vector Search, Agent Retrieval and RAG Engine".
- Do the BigQuery vector search lab first. This lab reuses the same kind of help-centre articles, so you can compare a pipeline you built yourself with a managed one.
- You need the lab project with its budget alert. You only need Cloud Shell for this lab, no Python environment.
- The course uses `us-central1` for regional services. The RAG Engine region table marks `us-central1` (and `us-east1`, `us-east4` and `europe-west1`) as allowlist-only for new projects, so this lab uses `us-east5` for the corpus and its bucket. RAG Engine is in Preview in `us-east5`. The RAG Engine documentation lists the supported regions; pick another one there (for example `europe-west4`, which is GA) if `us-east5` does not work for you.

## Step 1: Set up variables, APIs and the articles

1. Open Cloud Shell and set some variables. `rag` is a small helper that adds your access token to each request:

   ```bash
   export PROJECT_ID=$(gcloud config get-value project)
   export RAG_REGION=us-east5
   export BUCKET="gs://${PROJECT_ID}-rag-lab"
   export API="https://${RAG_REGION}-aiplatform.googleapis.com/v1/projects/${PROJECT_ID}/locations/${RAG_REGION}"
   export API_BETA="https://${RAG_REGION}-aiplatform.googleapis.com/v1beta1/projects/${PROJECT_ID}/locations/${RAG_REGION}"
   rag() { curl -s -H "Authorization: Bearer $(gcloud auth print-access-token)" -H "Content-Type: application/json" "$@"; }
   echo "$PROJECT_ID $RAG_REGION $BUCKET"
   ```

   The last line prints your project ID, `us-east5` and the bucket name.

2. Enable the APIs. The Discovery Engine API serves the ranking model that you use as a reranker:

   ```bash
   gcloud services enable aiplatform.googleapis.com discoveryengine.googleapis.com storage.googleapis.com
   ```

3. Write nine short articles. Some are deliberately close to each other, such as refund timing, refund eligibility and cancelling a plan, because near-misses are where reranking helps. The policies are made up for the lab.

   ```bash
   mkdir -p ~/rag-lab/helpcentre && cd ~/rag-lab/helpcentre
   echo "Refund timing. Once a refund is approved, the money goes back to the card you paid with. Most banks show it within 5 to 7 business days. We cannot make the bank go faster." > refund-timing.txt
   echo "Refund eligibility. Annual plans can be refunded within 30 days of purchase. Monthly plans are not refundable, but you can cancel at any time so that you are not charged again." > refund-eligibility.txt
   echo "Cancel your plan. Go to Settings, then Plan, and choose Cancel plan. You keep access until the end of the period you paid for. Cancelling does not issue a refund by itself." > cancel-plan.txt
   echo "Download an invoice. Go to Settings, then Billing, then Invoices, and choose Download next to the invoice you need." > invoice-download.txt
   echo "Change your billing email. Go to Settings, then Billing, and edit the Billing email field. Invoices go to the new address from the next billing cycle." > billing-email.txt
   echo "Reset your password. On the sign-in page, choose Forgot password and enter your account email. The reset link works for 30 minutes." > password-reset.txt
   echo "Locked account. After five failed sign-in attempts, the account locks for 15 minutes. Wait for the lock to end, then sign in again or reset your password." > locked-account.txt
   echo "Turn on two-step verification. Go to Settings, then Security, and choose Turn on two-step verification. You can use an authenticator app or a text message." > two-step.txt
   echo "Support hours. Chat support is open Monday to Friday, 09:00 to 18:00 in your account time zone. Email support answers within one business day." > support-hours.txt
   ls
   ```

   The listing shows nine `.txt` files.

4. Create a bucket in the RAG region and upload the articles:

   ```bash
   gcloud storage buckets create "$BUCKET" --location="$RAG_REGION" --uniform-bucket-level-access
   gcloud storage cp ~/rag-lab/helpcentre/*.txt "$BUCKET/helpcentre/"
   gcloud storage ls "$BUCKET/helpcentre/"
   ```

   The last command lists nine `gs://` paths.

## Step 2: Choose the cheapest tier and create the corpus

1. Read the project's current RAG Engine configuration for this region:

   ```bash
   rag "$API_BETA/ragEngineConfig" | jq .
   ```

   The output shows `ragManagedDbConfig`. It may show a Spanner tier, or be nearly empty on a project that has never used RAG Engine. New projects get Spanner mode by default.

2. Set Spanner mode with the **Basic** tier explicitly, so you know you are on the smallest database:

   ```bash
   rag -X PATCH "$API_BETA/ragEngineConfig" -d '{"ragManagedDbConfig": {"spanner": {"basic": {}}}}' | jq .
   ```

   The response is a long-running operation (a JSON object with a `name` that contains `operations`). Run the command from substep 1 again after a minute: it now shows the Basic tier.

3. Create the corpus. With no other settings, RAG Engine uses its default embedding model and the managed database:

   ```bash
   rag -X POST "$API/ragCorpora" -d '{"display_name": "helpcentre-lab"}' | jq .
   ```

   The response is another operation. Creating the first corpus can take a minute or two while the database is provisioned.

4. Find the corpus resource name and keep it in a variable:

   ```bash
   export CORPUS=$(rag "$API/ragCorpora" | jq -r '.ragCorpora[]? | select(.displayName=="helpcentre-lab") | .name')
   echo "$CORPUS"
   ```

   The output looks like `projects/<number>/locations/us-east5/ragCorpora/<id>`. If it is empty, wait 30 seconds and run both lines again.

   **UI alternative:** open **RAG Engine** in the console (under Agent Platform or Vertex AI), select the region `us-east5`, and you see the `helpcentre-lab` corpus.

## Step 3: Import the articles

1. Import every file under the `helpcentre/` folder. RAG Engine splits each file into chunks, embeds them and stores the vectors. These articles are short, so each one becomes a single chunk.

   ```bash
   rag -X POST "https://${RAG_REGION}-aiplatform.googleapis.com/v1/${CORPUS}/ragFiles:import" \
     -d '{"import_rag_files_config": {"gcs_source": {"uris": ["'"$BUCKET"'/helpcentre/"]}}}' | jq .
   ```

   The response is an operation.

2. Wait a minute, then list the imported files:

   ```bash
   rag "https://${RAG_REGION}-aiplatform.googleapis.com/v1/${CORPUS}/ragFiles" | jq -r '.ragFiles[]?.displayName'
   ```

   When the import has finished, you see all nine file names. If you see fewer, wait and run it again.

## Step 4: Compare retrieval with and without a reranker

Plain retrieval compares the question's embedding with each chunk's embedding and returns the nearest ones. A reranker then reads the question and each candidate passage together and re-orders them by relevance. Here the reranker is the ranking API's `semantic-ranker-default@latest` model, set in the `rank_service` part of the retrieval config.

1. Create a small function that asks one question and prints the top five results as score and file name:

   ```bash
   ask() {
     local question="$1" ranking="$2"
     rag -X POST "${API}:retrieveContexts" -d '{
       "vertex_rag_store": {"rag_resources": {"rag_corpus": "'"$CORPUS"'"}},
       "query": {"text": "'"$question"'", "rag_retrieval_config": {"top_k": 5'"$ranking"'}}
     }' | jq -r '.contexts.contexts[]? | "\(.score)\t\(.sourceUri | split("/") | last)"'
   }
   export RERANK=',"ranking": {"rank_service": {"model_name": "semantic-ranker-default@latest"}}'
   ```

2. Try one question both ways:

   ```bash
   ask "I cancelled yesterday. When will the money be back on my card?"
   echo "---- with reranker"
   ask "I cancelled yesterday. When will the money be back on my card?" "$RERANK"
   ```

   Each call prints up to five lines, such as a number, a tab and `refund-timing.txt`. The best answer to this question is `refund-timing.txt`. Note where it appears in each list.

   The score means different things in the two lists. Without a reranker it comes from vector similarity; with the reranker it is the ranking model's relevance score. Compare the **order** of the files, not the numbers across lists.

3. Run all three questions:

   ```bash
   for q in \
     "I cancelled yesterday. When will the money be back on my card?" \
     "Can I get my money back on a monthly plan?" \
     "I typed my password wrong too many times and now I am stuck"; do
     echo "== $q"
     echo "-- plain retrieval";  ask "$q"
     echo "-- with reranker";    ask "$q" "$RERANK"
   done
   ```

4. Fill in a table with the top three files for each question. The best article for each question is: `refund-timing.txt`, `refund-eligibility.txt` and `locked-account.txt`.

   | Question | Plain: top 3 | Reranked: top 3 | Best article ranked first? (plain / reranked) |
   |---|---|---|---|
   | Money back after cancelling | | | |
   | Refund on a monthly plan | | | |
   | Too many wrong passwords | | | |

5. Write two sentences about what you saw. With only nine articles, plain retrieval may already get some questions right, and that is a useful result too. Think about these points:
   - Did the reranker move the best article up, or push a near-miss (such as `cancel-plan.txt`) down?
   - The reranker adds one ranking API call per query and a little latency. When is that worth it? (Usually when the agent only reads the top one or two passages, or when many passages look alike.)
   - RAG Engine also offers an **LLM ranker** (`llm_ranker` with a Gemini model name). It asks a Gemini model to judge relevance, which is slower and bills by tokens, and the model must be offered in the corpus region. This lab does not use it.

## Check your work

- `ragFiles` listed all nine articles.
- Each of the three questions printed results both without and with the reranker.
- Your table shows the top three files for each question, both ways, and whether the best article came first.

## Clean up

Do all of these steps today. The Basic tier bills by the hour until you unprovision it.

1. Delete the corpus and its files:

   ```bash
   rag -X DELETE "https://${RAG_REGION}-aiplatform.googleapis.com/v1/${CORPUS}?force=true" | jq .
   ```

   The response is an operation. After a minute, `rag "$API/ragCorpora" | jq .` no longer lists `helpcentre-lab`.

2. Stop the managed database charge by setting the tier to **Unprovisioned**. This permanently deletes **all** RAG Engine data in this project and region, which in a lab project is only what you created here:

   ```bash
   rag -X PATCH "$API_BETA/ragEngineConfig" -d '{"ragManagedDbConfig": {"spanner": {"unprovisioned": {}}}}' | jq .
   ```

   After a minute, check it:

   ```bash
   rag "$API_BETA/ragEngineConfig" | jq .
   ```

   The output shows the `unprovisioned` tier. To use RAG Engine again later, set the Basic tier as in Step 2.

3. Delete the bucket and the local files:

   ```bash
   gcloud storage rm -r "$BUCKET"
   rm -rf ~/rag-lab
   ```

4. You can leave the Discovery Engine API enabled. An enabled API costs nothing by itself.

## Troubleshooting

- **An error that the location is not allowed, or that the project is not allowlisted.** RAG Engine limits some regions, including `us-central1`, to allowlisted projects. Keep `RAG_REGION=us-east5`, or choose another region from the supported regions list in the RAG Engine documentation, and create the bucket there too.
- **The import finishes but `ragFiles` stays empty, or the operation reports a permission error on the bucket.** RAG Engine reads the bucket through its service agent. Grant it read access, then import again:

  ```bash
  PROJECT_NUMBER=$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)')
  gcloud storage buckets add-iam-policy-binding "$BUCKET" \
    --member="serviceAccount:service-${PROJECT_NUMBER}@gcp-sa-vertex-rag.iam.gserviceaccount.com" \
    --role="roles/storage.objectViewer"
  ```

- **The reranked query fails with an error about the ranking API or Discovery Engine.** Enable `discoveryengine.googleapis.com`, wait a minute or two and try again. Check the model name `semantic-ranker-default@latest` against the RAG Engine reranking page. If `retrieveContexts` still rejects the `rank_service` block in your region, write that down as your finding, run the cleanup, and read the reranking examples on the RAG Engine "Retrieval and ranking" page instead.
- **`ask` prints nothing.** Run the `rag -X POST ...` part without `| jq ...` to see the raw response. An empty `contexts` usually means the import has not finished. An error mentioning `CORPUS` means the variable is empty: set it again as in Step 2.
- **`401` errors after a while.** Each `rag` call fetches a fresh access token, so this usually means your Cloud Shell session restarted and the variables are gone. Run the commands in Step 1, substep 1 again, then set `CORPUS` again.
