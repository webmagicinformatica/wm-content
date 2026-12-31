# Lab: Connect a chat model and get a first AI answer

**Goal:** Get an API key for a chat model, store it safely in an n8n credential, and get a first answer from a model with the Basic LLM Chain in a new workflow called `AI sandbox`.

**Where and cost:** Your own n8n, self-hosted in Docker on your computer or on the n8n Cloud free trial, in your browser. It takes about 12 minutes. With a Google AI Studio key on the free tier (free at the time of writing, with rate limits) this lab costs nothing. With a paid OpenAI or Anthropic key, a few short test runs cost very little; set a small spending limit first and check the provider's current pricing page.

## Before you start

- Open the same n8n you used in the earlier labs and sign in.
- Decide which provider you will use. This guide uses Google Gemini; the OpenAI and Anthropic steps are the same apart from the credential type.
- The Gemini free tier's terms allow Google to use what you send to improve its products. Only send made-up or public text on it, never real customer or personal data.

## Step 1: Get an API key

**Google Gemini (free tier):**

1. Open Google AI Studio at `https://aistudio.google.com/apikey` and sign in with a Google account.
2. Choose **Create API key**. Pick **Create API key in new project**, or choose an existing Google Cloud project.
3. Copy the key. Don't paste it into a document, chat or note; you will paste it straight into n8n in the next step.

**OpenAI or Anthropic (paid):** create a key in the OpenAI platform or the Anthropic Console, add a small amount of credit, and set a monthly spending limit in the billing settings before you continue.

## Step 2: Create the credential in n8n

1. In n8n, open the create menu (the **+** button) and choose **Credential**, or open the **Credentials** tab of your project and choose to add one.
2. Search for **Google Gemini(PaLM) Api** and select it. (For a paid key, choose **OpenAI** or **Anthropic** instead.)
3. Leave **Host** at its default value, `https://generativelanguage.googleapis.com`.
4. Paste your key into **API Key**.
5. Name the credential `Gemini sandbox` and save it. n8n tests the connection; you should see a message that the connection was tested successfully. If the test fails, check that you copied the whole key.

The key now lives only inside this credential, stored encrypted. Nodes will refer to it by its name.

## Step 3: Build the AI sandbox workflow

1. Create a new workflow and name it `AI sandbox`.
2. Add a **Manual Trigger** node.
3. After it, add a **Basic LLM Chain** node.
4. In the Basic LLM Chain, set **Source for Prompt (User Message)** to **Define below**. In **Prompt (User Message)**, type:

   ```text
   Explain in two sentences what a webhook is, for someone who doesn't code.
   ```

5. Under the Basic LLM Chain, click the **Model** connector and choose **Google Gemini Chat Model** (or the OpenAI or Anthropic chat model if you used a paid key).
6. In the chat model sub-node, select the `Gemini sandbox` credential. In **Model**, pick a small, fast model, such as a Flash model. The list shows only the models your key can use.
7. Optional: under the sub-node's options, add **Sampling Temperature** and set a low value for steady answers.

## Step 4: Run it and read the answer

1. Choose **Execute workflow**.
2. Open the Basic LLM Chain's output. The answer is in the `text` field. It should be two plain sentences about a webhook.
3. Open the chat model sub-node and look at its output or the logs panel. If your n8n shows token usage, note how many tokens the prompt and the answer used. You'll use numbers like these to estimate cost later.
4. Run it once more and compare. The wording may change a little between runs; that is normal.

If you see a rate limit error on the free tier, wait a minute and run again.

## Check your work

You are done when:

- The Basic LLM Chain's `text` output holds a two-sentence answer about webhooks.
- The key appears only inside the `Gemini sandbox` credential. Open the Basic LLM Chain and the chat model sub-node: neither shows the key, and the sub-node shows only the credential's name.

## Clean up

Keep the `Gemini sandbox` credential and the `AI sandbox` workflow: the next labs use them. If you ever share a screenshot or export the workflow, check that the key is not visible anywhere. If you think the key has leaked, delete it in Google AI Studio (or your provider's console), create a new one and update the credential.
