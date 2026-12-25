# Lab: Build a no-code agent in Gemini Enterprise Workflow Builder

**Goal:** Build an employee-facing FAQ agent without writing code. You will connect a small set of FAQ documents to Gemini Enterprise, create a chat agent in Workflow Builder (formerly Agent Designer), guide it with system instructions that include a few-shot example, and test it in the Preview tab.

**Where and cost:** Your lab project, in the Gemini Enterprise page of the Google Cloud console, the Gemini Enterprise web app and Cloud Shell. Allow about 30 minutes, plus a few minutes of indexing.

- **Gemini Enterprise needs a licence.** It is a paid, per-seat product. Google has offered a 30-day free trial in the console, but editions, trial terms and seat limits change. Read the trial terms on screen before you accept them, and check the Gemini Enterprise editions and pricing pages.
- **How to avoid charges after a trial.** A trial can turn into a paid subscription when it ends. In this lab you turn off **Auto renewal** straight after you start the trial. You keep access until the trial ends. In the clean-up you delete everything you created.
- **This lab is optional.** If you can't start a trial (for example, your account or billing account is not eligible), read the steps and do the "Try it" exercise from the lesson instead. You can practise the same skills later in this section, with prompts in Agent Studio (the prompt templates lab) and grounding in Agent Search (the Agent Search lab).
- Three small text files in Cloud Storage cost almost nothing.

**Before you start**

- You have your `agent-lab-<your initials>` project with its budget alert from the first lab.
- You have read the lessons "Workflow Builder in Gemini Enterprise: agents without code" and "System instructions and prompt templates: few-shot and chain-of-thought".
- This lab creates its own small data store. The Agent Search lab later in this section creates a separate one, so nothing here is reused.
- Gemini Enterprise works best with a Google Workspace or Cloud Identity account, because it uses your organisation's identity for permissions. A personal account may not be offered a trial.
- This product's console changes often. If a label below differs, look for the closest match, and check the current Gemini Enterprise documentation ("Get started with Gemini Enterprise" and "Create a chat agent").

## Step 1: Get a licence or start a free trial

1. Open the Google Cloud console and select your lab project. In the top search bar, type `Gemini Enterprise` and open it.
2. If your organisation already gave you a Gemini Enterprise licence in this project, skip to Step 2.
3. Otherwise, look for the free-trial offer on the Gemini Enterprise page (a button or card such as **Start free trial**), or open **Plans & billing**. Read the terms: the length, the number of seats and what happens when the trial ends. Accept only if you are happy with them, and use **one seat** (yourself).

   If no trial is offered, stop here. Don't buy a subscription for this lab.

4. Turn off auto renewal now, so the trial cannot turn into a paid subscription:
   - Open **Gemini Enterprise > Plans & billing** and pick your billing account in **Selected billing account**.
   - In the **Gemini Subscriptions** table, click your trial subscription, then click **Edit**.
   - Clear the **Auto renewal** checkbox and click **Submit**.

   The subscription stays active until the end of the trial. If you can't find an **Auto renewal** setting for your trial, put a reminder in your calendar two days before the trial ends to cancel it, and follow the cancellation steps the trial screen links to.

5. Make sure you have a licence. Open **Gemini Enterprise > Manage users**. If your email is not listed, click **Add users**, enter your own email, pick the trial subscription and click **Submit**.

## Step 2: Upload three FAQ documents

1. Open Cloud Shell. Create a bucket and three short FAQ files, then upload them:

   ```bash
   PROJECT_ID=$(gcloud config get-value project)
   BUCKET="${PROJECT_ID}-faq"
   gcloud storage buckets create "gs://${BUCKET}" --location=us-central1 --uniform-bucket-level-access

   mkdir -p ~/faq && cd ~/faq
   cat > it-faq.txt <<'EOF'
   Example Ltd IT FAQ
   Q: How do I reset my laptop password?
   A: Go to the self-service portal and choose "Reset password". The new password works within 5 minutes.
   Q: Who do I contact if my laptop is lost?
   A: Report it to the IT service desk within 24 hours by opening a "Lost device" ticket.
   EOF
   cat > travel-faq.txt <<'EOF'
   Example Ltd Travel FAQ
   Q: How far ahead must I book business travel?
   A: Book flights at least 14 days before you travel, through the travel portal.
   Q: What is the daily meal allowance?
   A: The daily meal allowance is 40 US dollars, or the local equivalent.
   EOF
   cat > leave-faq.txt <<'EOF'
   Example Ltd Leave FAQ
   Q: How many days of annual leave do I get?
   A: Full-time staff get 25 days of annual leave a year, plus public holidays.
   Q: How do I request leave?
   A: Request leave in the HR portal at least 10 working days in advance. Your manager approves it.
   EOF
   gcloud storage cp ~/faq/*.txt "gs://${BUCKET}/faq/"
   echo "${BUCKET}"
   ```

   The bucket command prints a "Creating" line. The copy shows three files completed. `echo` prints the bucket name; note it for Step 3.

## Step 3: Create a Gemini Enterprise app with a data store

**Cost warning:** the app and data store exist until you delete them in the clean-up.

1. On the **Gemini Enterprise** page, click **Create app**.
   - **Your app name:** `faq-assistant`
   - **Location:** `global (Global)`
   - **External name of your company or organization:** `Example Ltd`

   Click **Create**. The app's **Overview** page opens.

2. If the console asks you to set up an identity provider, open **Settings > Authentication**, click **Add identity provider** for the `global` location, choose the Google identity option, and click **Save changes**. Then go back to the app.
3. Under **Complete your setup**, click **Create Data Store**. Under **Cloud Storage**, click **Select**.
   - **Unstructured Data Import (Document Search & RAG):** keep **Documents**.
   - **Synchronization frequency:** **One time**.
   - **Select a folder or a file you want to import:** **Folder**, then enter `YOUR_BUCKET/faq` in the `gs://` field, using the bucket name from Step 2.

   Click **Continue**. Set **Your data store name** to `faq-docs` and click **Create**.

4. Open **Data stores > faq-docs** and wait until the import shows as complete and three documents are listed. This usually takes a few minutes.

   **Fallback:** if the app was created without the data store, open the app, go to **Connected data stores**, click **Add existing data store** or **New data store**, and follow the same choices.

## Step 4: Create the agent in Workflow Builder

1. Open the web app. On the app's **Overview** page, click the link under **Your Gemini Enterprise webapp is ready**. Or open **Integration**, check that **Enable the Web App** is on, and copy the link.
2. In the web app, click **+ New agent > Chat agent**. The canvas opens in chat mode. Click **Proceed to builder** to switch to the designer.

   If you don't see **+ New agent** or **Chat agent**, an administrator must turn on **Enable Agent Gallery** and **Enable chat agents** in the app's feature management settings in the console. In your own lab project, that administrator is you.

3. Click the **My Agent** node and fill in:
   - **Name:** `FAQ helper`
   - **Description:** `Answers Example Ltd staff questions about IT, travel and leave from the company FAQs.`
   - **Model:** a **Flash** model. It is fast and low cost, which suits short FAQ answers.
   - **Instructions:** paste this text. The example at the end is a few-shot example: it shows the model the exact answer format.

   ```text
   You are the FAQ helper for Example Ltd employees.

   Scope: answer only questions about IT, travel and leave, using only the connected FAQ documents.
   If the documents do not contain the answer, or the question is about anything else, reply only:
   "I can only answer IT, travel and leave questions from the company FAQs. Please contact HR or the IT service desk."

   Answer format, always:
   Answer: <one or two sentences>
   Source: <the FAQ file name>

   Example
   Question: How do I reset my laptop password?
   Answer: Use "Reset password" in the self-service portal. The new password works within 5 minutes.
   Source: it-faq.txt
   ```

4. Click **Add data sources & tools** and select the `faq-docs` data store. Close the panel. In some versions you enable it under **Manage your data** (the database icon) instead.
5. Click **Create**. The agent is published to you only. If you leave the canvas without clicking **Create**, it is kept as a draft.

## Step 5: Test it in the Preview tab

1. Open the agent and click the **Preview** tab. Ask these one at a time:

   | Question | Expected answer and source |
   |---|---|
   | `What is the daily meal allowance?` | 40 US dollars a day, `travel-faq.txt` |
   | `How much annual leave do I get?` | 25 days plus public holidays, `leave-faq.txt` |
   | `I lost my laptop, what should I do?` | Report it within 24 hours with a "Lost device" ticket, `it-faq.txt` |

   Each answer should use the two-line **Answer:** / **Source:** format from your example.

2. Ask an out-of-scope question: `What is the share price of Example Ltd today?` The agent should reply with your fixed refusal sentence. It should not guess a price.
3. Change one rule and test again. Click **Edit** on the agent, add this line under the answer format, and click **Create** (or **Save**) again:

   ```text
   For leave questions, end with: "Your manager approves all leave."
   ```

   Ask `How do I request leave?` again. The answer now ends with the new sentence. This is how you tune a low-code agent: change one instruction, then re-run the same test.

## Check your work

- The three FAQ questions get correct answers in the **Answer:** / **Source:** format, and each source is the right file.
- The share price question gets only the refusal sentence.
- After your one-line change, the leave answer ends with the new sentence.

## Clean up

Delete everything in this order. Do it today, even if your trial has days left.

1. **Agent:** in the web app, open **Agents**, find `FAQ helper` under **Your agents**, open its menu (⋮), choose **Delete** and confirm. Deleting an agent is permanent.
2. **App:** in the console, open **Gemini Enterprise > Apps**, select `faq-assistant`, click **Delete** and confirm.
3. **Data store:** open **Gemini Enterprise > Data stores**, open the menu for `faq-docs`, choose **Delete** and confirm. You must delete the app before a data store that it uses.
4. **Bucket and local files:** in Cloud Shell, run:

   ```bash
   gcloud storage rm --recursive "gs://$(gcloud config get-value project)-faq"
   rm -r ~/faq
   ```

5. **Trial:** open **Gemini Enterprise > Plans & billing**, click your subscription and check that **Auto renewal** is off. Optionally, on **Manage users**, remove your licence. If your trial screen offered a separate cancel option, use it as well.

Keep the lab project and its budget alert. Later labs use them.

## Troubleshooting

- **No free trial is offered, or it asks for a paid plan.** Your account or billing account may not be eligible. Don't buy a plan for this lab: treat it as a reading lab and move on.
- **The web app says you don't have a licence.** Open **Gemini Enterprise > Manage users**, check that your email has the trial subscription assigned, and wait a few minutes before signing in again.
- **The data store shows zero documents.** Check that the import path was `YOUR_BUCKET/faq` (the folder, not the bucket root) and that the files are there with `gcloud storage ls "gs://$(gcloud config get-value project)-faq/faq/"`. Then import again from the data store's **Documents** or **Activity** page.
- **The agent answers from general knowledge or ignores your format.** Check that `faq-docs` is selected under **Add data sources & tools** (or **Manage your data**), that indexing has finished, and that the instructions were saved. Then test again in a new Preview chat.
- **`+ New agent` or `Chat agent` is missing.** Turn on **Enable Agent Gallery** and **Enable chat agents** in the app's feature management settings, then reload the web app.
