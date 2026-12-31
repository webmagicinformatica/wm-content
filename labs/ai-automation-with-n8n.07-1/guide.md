# Lab: Answer policy questions from your own documents

**Goal:** Give the `Desk assistant` agent a small knowledge base. You write a one-page support policy, load it into a Simple Vector Store with a separate `Load policy` workflow, and connect the store to the agent as a tool. Then you check that the agent answers a refund question from your policy, not from a guess.

**Where and cost:** Your own n8n: self-hosted in Docker on your computer, or the n8n Cloud free trial, in your browser. It takes about 15 minutes. It needs your AI model credential from the earlier labs, used for both the chat model and an embeddings model. A Google Gemini free-tier key works for both; on the free tier, don't load real personal or confidential data. A paid OpenAI key also works and costs very little for a test this size; check the provider's current pricing page.

## Before you start

- Continue from the memory lab: `Desk assistant` has a Chat Trigger, an AI Agent with your chat model, Simple Memory and two Data table tools.
- Have this made-up policy ready to paste. Change the details if you like, but keep the refund window:

```text
Support policy

Refunds: customers can ask for a full refund within 14 days of purchase. After 14 days we offer store credit instead of a refund. Refunds go back to the original payment method within 5 working days.

Support hours: the support team answers email and chat from 9:00 to 18:00, Monday to Friday, India time. Messages that arrive outside these hours are answered the next working day.

Passwords: to reset a password, customers open the sign-in page, choose "Forgot password" and follow the link sent to their email. The link expires after one hour. The support team never asks for a customer's password.
```

## Step 1: Build the loading workflow

1. Create a new workflow and name it `Load policy`.
2. Add a **Manual Trigger**.
3. Add an **Edit Fields (Set)** node. Add one field: **Name** `policy`, **Type** String, and paste the whole policy text as the value.
4. Add a **Simple Vector Store** node after Edit Fields. Set:
   - **Operation Mode**: `Insert Documents`
   - **Memory Key**: `support_policy`
   - **Clear Store**: on, so a re-run replaces the old chunks instead of adding copies.
5. On the store's **Document** connector, add a **Default Data Loader**:
   - **Type of Data**: `JSON`
   - **Mode**: `Load Specific Data`
   - **Data**: `{{ $json.policy }}`
   - **Text Splitting**: `Custom`
   - Under **Options**, add **Metadata** with name `source` and value `Support policy`.
6. On the loader's **Text Splitter** connector, add a **Recursive Character Text Splitter**: **Chunk Size** `500`, **Chunk Overlap** `50`.
7. On the store's **Embedding** connector, add an embeddings sub-node from your provider, for example **Embeddings Google Gemini**. Select your credential and an embedding model from the list. Write down the model name: the agent must use the same one.
8. Select **Execute workflow**. The Simple Vector Store should show several output items, one per chunk.

## Step 2: Connect the policy to the agent

1. Open `Desk assistant`. On the AI Agent's **Tool** connector, add a **Simple Vector Store** and rename the node `support_policy` (the agent sees the node's name as the tool's name). Set:
   - **Operation Mode**: `Retrieve Documents (As Tool for AI Agent)`
   - **Description**: `Company support policy: refunds, support hours, passwords`
   - **Memory Key**: `support_policy`
   - **Limit**: `3`
2. On this store's **Embedding** connector, add the same embeddings sub-node with the **same model** you wrote down.
3. Open the AI Agent and add this to the end of the system message:

```text
For questions about refunds, support hours or passwords, search the support policy and answer only from what it returns. Say which document the answer came from. If the policy doesn't cover the question, say so.
```

## Step 3: Ask a policy question

1. Select **Open chat** and send: `Can a customer get a refund after 20 days?`
2. Read the answer. It should say no, mention the 14-day window and store credit, and name the support policy.
3. Open the logs under the chat. Select the Simple Vector Store tool call and read the chunks it returned.
4. Optional: ask `Do you offer phone support on Sundays?` The policy doesn't say, so the agent should say it can't find this rather than invent an answer.

If the agent says it found nothing, check that you ran `Load policy` after n8n last started, that both stores use the key `support_policy`, and that both embeddings sub-nodes use the same model.

## Check your work

You are done when:

- The agent's answer about a refund after 20 days matches your policy text.
- The logs show a Simple Vector Store tool call for that question.

## Clean up

The Simple Vector Store lives in n8n's memory. After n8n restarts, or if the store is cleared, run `Load policy` again before you ask policy questions. Keep both workflows: later labs use `Desk assistant`.
