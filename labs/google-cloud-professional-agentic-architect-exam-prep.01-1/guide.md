# Lab: Create your agent lab project with a budget alert

**Goal:** Create one Google Cloud project for every lab in this exam prep. You will add a budget alert to it, set it as your Cloud Shell default, enable the API that Gemini calls need, and prove that a Gemini model answers you.

**Where and cost:** Your own Google Cloud account, using the console and Cloud Shell. It takes about 12 minutes. Creating a project, setting a budget and using Cloud Shell cost nothing. The single test prompt is a billable Gemini call, but it is very small, and free trial credits cover it. For current rates, check the Vertex AI generative AI pricing page.

## Before you start

- You need a Google account with a Cloud Billing account or an active free trial.
- You need permission to manage that billing account. If you created it, you are its Billing Account Administrator.
- Choose your initials in lowercase, for example `ak`. Your project will be called `agent-lab-ak`.

## Create the project and link billing

1. Open the Google Cloud console at `console.cloud.google.com`.
2. Click the **project picker** at the top of the page, next to the Google Cloud logo. Then click **New project**.
3. Fill in the form:
   - **Project name:** `agent-lab-<your initials>`, for example `agent-lab-ak`.
   - **Project ID:** look at the ID shown under the name. It must be unique across Google Cloud, so the console may add digits to it. Click **Edit** if you want to change it. Write the final ID down, because you will type it later.
   - **Billing account:** if this field appears, choose your billing account or free trial account.
   - **Location:** keep the default. On a personal account this is **No organization**.
4. Click **Create**. When the notification says the project is ready, click **Select project**.
5. Check the billing link. Open the **Navigation menu (☰) > Billing**.
   - If the page shows your billing account, the link is done.
   - If it says the project has no billing account, click **Link a billing account**, choose yours and click **Set account**.

## Create a budget with three alert thresholds

6. In **Billing**, open **Budgets & alerts** in the left menu. Then click **Create budget**.
7. On the **Scope** step, enter:
   - **Name:** `agent-lab-budget`
   - **Time range:** `Monthly`
   - **Projects:** select only your `agent-lab-…` project
   - **Services:** keep **All services**
   - **Credits:** on a free trial, untick the promotions and credits options. The budget then tracks the real usage cost instead of the cost after credits, which would stay close to zero.

   Click **Next**.
8. On the **Amount** step, set **Budget type** to `Specified amount`. Enter a small **Target amount** in your billing currency, for example `10`. Click **Next**.
9. On the **Actions** step, make sure the thresholds are `50%`, `90%` and `100%` of **Actual** cost. These are usually the defaults. Add a row with **Add threshold** if one is missing. Keep **Email alerts to billing admins and users** ticked.
10. Click **Finish**. `agent-lab-budget` now appears in the list.

Remember from the lesson on lab setup that a budget alert only sends an email. It does not stop spending. You still need to clean up what you create.

## Set defaults in Cloud Shell and enable the API

11. Click the **Activate Cloud Shell** icon (`>_`) at the top right of the console. A terminal opens at the bottom of the page. If you are asked, click **Continue** and then **Authorize**.
12. Set your project and region. Replace `PROJECT_ID` with the ID you wrote down. The labs use `us-central1` for regional services such as Cloud Run, BigQuery and Cloud Storage. Gemini model calls go to the `global` location instead, because current Gemini Flash models are offered there and not in `us-central1`.

```bash
gcloud config set project PROJECT_ID
gcloud config set compute/region us-central1
gcloud config set ai/region us-central1
```

   Each command prints `Updated property [...]`.

13. Enable the Vertex AI API. The console may show it under the Agent Platform name.

```bash
gcloud services enable aiplatform.googleapis.com
gcloud services list --enabled --filter="name:aiplatform.googleapis.com"
```

   The first command finishes with a line saying the operation finished successfully. The second command lists `aiplatform.googleapis.com`.

   **UI alternative:** open **Navigation menu > APIs & Services > Library**, search for `Vertex AI API`, open it and click **Enable**.

## Send a test prompt to Gemini

14. Find a current model ID. Model names change, so look this up rather than copying one from older material. Open **Model Garden** in the console (it is under Vertex AI or Agent Platform in the navigation menu), search for `Gemini`, and open a **Flash** model. Copy its model ID, for example `gemini-3.8-flash`. You can also copy it from the Google models page in the Vertex AI documentation.
15. The next command makes one small billable model call. In Cloud Shell, replace `REPLACE_WITH_MODEL_ID` with the ID you copied, then run the whole block:

```bash
PROJECT_ID=$(gcloud config get-value project)
MODEL_ID="REPLACE_WITH_MODEL_ID"

curl -s -X POST \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "Content-Type: application/json" \
  "https://aiplatform.googleapis.com/v1/projects/${PROJECT_ID}/locations/global/publishers/google/models/${MODEL_ID}:generateContent" \
  -d '{"contents":[{"role":"user","parts":[{"text":"In one sentence, what is an AI agent?"}]}]}' \
  | jq -r '.candidates[0].content.parts[0].text'
```

   You should see one sentence that explains what an AI agent is.

   If you see `null`, run the command again without the final `| jq ...` line to read the full JSON response:
   - A `NOT_FOUND` error usually means the model ID is wrong, or the model is not offered at the location you call. Check the model ID, then check the locations listed on the model's page. Current Gemini Flash models are offered at `global`, so keep the command as it is unless the model page says otherwise.
   - A billing error means the project is not linked to a billing account. Go back to step 5.

## Check your work

- `gcloud config list` shows `project = agent-lab-…` (your ID) and `region = us-central1`.
- **Billing > Budgets & alerts** lists `agent-lab-budget` with thresholds at 50%, 90% and 100%.
- The `curl` command returned a sentence of text from the Gemini model.

## Clean up

Nothing to delete: keep the project, the budget and the enabled API for the rest of the course. Every later lab starts from this project.

When you finish the course, delete the whole project in one go. You can use **Navigation menu > IAM & Admin > Settings > Shut down**, or run:

```bash
gcloud projects delete PROJECT_ID
```

A shut-down project stops billing and can be restored for 30 days. After that, it is deleted permanently.
