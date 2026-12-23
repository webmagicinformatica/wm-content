# Lab: Save a prompt template with variables and versions in Prompt Management

**Goal:** Store a help-desk ticket classifier as a managed prompt in Amazon Bedrock. You'll give it a `{{ticket}}` variable, test it, save two immutable versions (zero-shot and few-shot), and decide which one should go live.

**Where and cost:** Your own AWS account, in the AWS console in your browser, Region US East (N. Virginia) us-east-1. It takes about 12 minutes. Storing a prompt costs nothing. Each test run is a short Amazon Nova Micro call, so the total is a fraction of a cent. Check the current Amazon Bedrock pricing page if you want exact rates.

**Before you start:**

- Sign in as your admin user, not the root user, and check that the Region in the top bar is **US East (N. Virginia)**.
- Keep your three labelled example tickets from the few-shot lab nearby. Step 3 also gives you a set to use.
- If Bedrock asks you to request access to Amazon Nova Micro, do that first.

## 1. Create the prompt

1. Open the **Amazon Bedrock** console.
2. In the left navigation, choose **Prompt management**. It sits under a builder or build group, and the group name changes from time to time. If you can't find it, check the current Bedrock documentation.
3. Choose **Create prompt**.
4. Fill in the fields:
   - **Name:** `ticket-classifier`
   - **Description:** `Classifies help-desk tickets as Access, Hardware or Network`
5. Leave encryption at its default and choose **Create**. The prompt builder opens on the prompt's **draft**.
6. Choose **Select model**, pick **Amazon Nova Micro**, and apply it.
7. In the prompt text area, paste this template:

```text
You are an IT help-desk triage assistant.
Classify the ticket below into exactly one category: Access, Hardware or Network.
Reply with the category name only. Do not include greetings or explanations.

Ticket: {{ticket}}
Category:
```

   If the builder shows separate **System instructions** and **User message** boxes, do this instead:
   - Put the first three lines in **System instructions**.
   - Put the last two lines in **User message**.

8. In the inference settings panel, set:
   - **Temperature:** `0`, so you get consistent answers.
   - **Maximum length** (maximum output tokens): `20`, because a category name is short.

The builder detects `{{ticket}}` and lists **ticket** as a variable, usually in a test variables panel next to the template.

## 2. Test the draft and create version 1

1. In the test variables panel, set **ticket** to:
   `Please give me access to the finance shared folder.`
   Then choose **Run**. You should see `Access`.
2. Change **ticket** to:
   `My mouse stopped working after I spilled coffee on it.`
   Choose **Run** again. You should see `Hardware`.
3. Choose **Save draft**.
4. Choose **Create version**. A version is a frozen snapshot: you can't edit it later. You can only edit the draft.
5. Confirm that **Version 1** now appears in the prompt's version list.

## 3. Add few-shot examples and create version 2

1. Open the prompt again and edit the **draft** in the prompt builder. Version 1 stays unchanged.
2. Replace the template with this one. You can swap in your own examples from the few-shot lab if you prefer.

```text
You are an IT help-desk triage assistant.
Classify the ticket into exactly one category: Access, Hardware or Network.
Reply with the category name only. Do not include greetings or explanations.

Ticket: I can't log in to the HR portal after changing my password.
Category: Access

Ticket: My laptop screen flickers and then goes black.
Category: Hardware

Ticket: The office Wi-Fi keeps dropping every few minutes.
Category: Network

Ticket: {{ticket}}
Category:
```

3. Run the same two test tickets from step 2. You should get the same two categories as before.
4. Choose **Save draft**, then **Create version**.
5. Confirm that **Version 2** appears in the version list.

## 4. Compare the versions

1. Use this harder ticket for both versions. It mixes signals from more than one category:
   `From home I can't reach the VPN login page, and now it says my account is locked.`
2. Open **Version 1** and look at its template. Then return to the draft and test the ticket with the version 1 wording. Alternatively, use the builder's compare option if your console offers one: it runs two variants side by side.
3. Run the same ticket with the version 2 template (the current draft).
4. Note for each version:
   - the category it chose
   - whether it replied with the category name only
5. Write a two-line note, for example:
   *"Put version 2 live. Its examples keep the output to one word and show where borderline cases go. Version 1 stays available for a rollback."*

Your results may differ from this example. Models can give different answers on borderline tickets, and that difference is the reason to keep versions.

## Fallback: the same steps with the AWS CLI

Use this only if you already have the AWS CLI configured on your own computer for us-east-1. It creates the version 1 prompt, then a version.

```bash
cat > variant.json <<'EOF'
[{
  "name": "zero-shot",
  "templateType": "TEXT",
  "modelId": "amazon.nova-micro-v1:0",
  "templateConfiguration": { "text": {
    "text": "You are an IT help-desk triage assistant.\nClassify the ticket below into exactly one category: Access, Hardware or Network.\nReply with the category name only. Do not include greetings or explanations.\n\nTicket: {{ticket}}\nCategory:",
    "inputVariables": [ { "name": "ticket" } ] } },
  "inferenceConfiguration": { "text": { "temperature": 0, "maxTokens": 20 } }
}]
EOF

aws bedrock-agent create-prompt --region us-east-1 \
  --name ticket-classifier --default-variant zero-shot \
  --variants file://variant.json
```

The output is JSON that includes an `id`, which is the prompt identifier. Use it to create a version:

```bash
aws bedrock-agent create-prompt-version --region us-east-1 --prompt-identifier <prompt-id>
```

The response shows `"version": "1"`.

## Check your work

- The `ticket-classifier` prompt lists **Version 1** and **Version 2**.
- Your note names the version you would put live and says why.

## Clean up

1. In **Prompt management**, select `ticket-classifier` and choose **Delete**.
2. Type the confirmation text the console asks for and confirm. Deleting the prompt removes the draft and both versions.

   With the CLI, run:

   ```bash
   aws bedrock-agent delete-prompt --region us-east-1 --prompt-identifier <prompt-id>
   ```

3. Delete `variant.json` if you created it.

Keep the `helpdesk-agent` files in CloudShell, the knowledge base, its vector store and the S3 bucket from the earlier labs. The guardrail lab later in the course uses them.
