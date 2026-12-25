# Lab: Look around Agent Platform in a Google Cloud trial project

**Goal:** set up a Google Cloud project safely with a budget alert, enable Gemini Enterprise Agent Platform, explore Model Garden, send one prompt in Agent Studio, and match three pre-built AI APIs to business tasks.

**Where and cost:** your own Google Cloud project with the free trial or billing, in the Google Cloud console (console.cloud.google.com). About 30 minutes. Enabling an API is free; you pay only for use. The one prompt in Agent Studio costs a few cents at most, and new customers' free trial credit covers it (check the current offer). Steps that can cost money are marked **Cost warning**.

**Before you start:**

- Use a personal Google account. Start the Google Cloud free trial if you haven't already; it asks for a payment method to verify your identity.
- Use only public material. You will need the text of one public press release, the same kind you used in Google AI Studio.
- The console changes often. If a page or button has moved, use the search bar at the top of the console.

## Create a project and a budget alert

1. In the console, open the project picker at the top of the page and select **New project**.
2. **Project name**: `genai-leader-lab`. Note the **Project ID** shown under the name (Google may add numbers to make it unique). Select **Create**, then switch to the new project in the project picker.
3. Open the navigation menu and go to **Billing**. Check that the project is linked to your billing account (the free trial account). If it is not, link it from **Billing > Account management** or the project's billing page.
4. Go to **Billing > Budgets & alerts** and select **Create budget**.
5. **Name**: `genai-leader-lab-budget`. Under **Scope**, choose **Projects** and select only `genai-leader-lab`. Select **Next**.
6. **Budget type**: Specified amount. **Target amount**: a small amount in your billing currency, for example 5. Select **Next**.
7. Under **Actions**, set threshold rules at **50%**, **90%** and **100%** of actual spend. Keep **Email alerts to billing admins and users** ticked. Select **Finish**.

A budget alert only emails you. It does not stop spending. Clean-up at the end is what stops costs.

Fallback in Cloud Shell (replace the IDs; find your billing account ID under **Billing > Account management**; the currency must match your billing account):

```bash
gcloud billing budgets create \
  --billing-account=BILLING_ACCOUNT_ID \
  --display-name="genai-leader-lab-budget" \
  --budget-amount=5USD \
  --filter-projects=projects/PROJECT_ID \
  --threshold-rule=percent=0.5 \
  --threshold-rule=percent=0.9 \
  --threshold-rule=percent=1.0
```

The command prints the new budget's details when it succeeds.

## Open Agent Platform and enable the API

1. In the console search bar, type `Agent Platform` and open **Gemini Enterprise Agent Platform**.
2. If you see a prompt such as **Enable all recommended APIs** or **Enable API**, select it. This enables the Agent Platform API, which still uses the older name `aiplatform.googleapis.com`. Enabling it is free.

Fallback: `gcloud services enable aiplatform.googleapis.com --project=PROJECT_ID` (it prints a short "Operation finished successfully" message when done).

## Explore Model Garden

1. In Agent Platform's menu, open **Model Garden**.
2. Use its search box to find **Gemini**, **Gemma**, **Imagen** and **Veo** one at a time. Open each model card.
3. For each, note in a table: one business use case, and the deployment options the card offers (for example, use through the managed API, open in Agent Studio, tune, or deploy to your own endpoint).
4. **Cost warning:** do not select **Deploy** on any model, especially Gemma. Deploying a model to an endpoint runs machines that are charged for as long as they run, even when nobody uses them.

## Send one prompt in Agent Studio

1. In Agent Platform's menu, open **Agent Studio** and start a new prompt (for example **Create prompt** or a chat option).
2. In the model settings, choose a fast, low-cost Gemini model.
3. **Cost warning:** each prompt is charged by tokens; one short prompt costs a few cents at most. Send just one or two.
4. Paste: `Summarise the press release below in three bullet points for an executive.` and then the press release text. Run it.
5. Compare with Google AI Studio: the model and prompt are the same kind, but here the request runs inside your Google Cloud project, under its IAM permissions, billing and budget. Note one difference you notice on the page, such as region, project or access settings.

## Find three pre-built AI APIs

1. Open **APIs & Services > Library**.
2. Search for three APIs, for example **Document AI**, **Cloud Translation API** and **Cloud Natural Language API** (or **Cloud Vision API** or **Cloud Speech-to-Text API**).
3. Open each page and read what it does. You don't need to enable them.
4. For each, write one line on what it would do for a business you know, for example: `Document AI: extract supplier, date and total from a café chain's supplier invoices.`

## Check your work

Your project has a budget with three alerts (50%, 90%, 100%), your notes list four models from Model Garden with a use case and deployment options, an Agent Studio prompt answered, and three APIs are matched to business tasks.

## Clean up

Shut down the project (**IAM & Admin > Settings > Shut down**, then type the project ID to confirm) if you made it only for this lab. Later labs (08-4, 12-2 and 13-2) reuse this project, so keep it if you plan to do them. The project is scheduled for deletion and all its resources stop. Or keep it with the budget for later practice. A few prompts cost a few cents at most.

Fallback: `gcloud projects delete PROJECT_ID`
