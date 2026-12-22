# Lab: Build a help-desk agent that answers from your knowledge base

**Goal:** Create an Amazon Bedrock agent called `helpdesk-agent` that uses Amazon Nova Lite and your help-desk knowledge base. Ask it a VPN question, then read the trace to see how it reasoned, searched the knowledge base and answered.

**Where and cost:** You work in your own AWS account, in the AWS console in your browser, in US East (N. Virginia) us-east-1. The lab takes about 15 minutes. Bedrock Agents has no separate charge for building an agent. You pay for the model tokens and knowledge base queries from your few test questions, which should cost cents at most. Check the current Amazon Bedrock pricing page to confirm. Your vector store also keeps billing while it exists. If you chose Amazon OpenSearch Serverless in the knowledge base lab instead of Amazon S3 Vectors, it bills by the hour, so finish this lab in one sitting.

## Before you start

- Continue from the knowledge base lab. You need the help-desk knowledge base (password reset, VPN and laptop request documents), and its data source must show as synced.
- Sign in as your admin user, not the root user.
- Check that the Region in the console's top bar is **US East (N. Virginia)**.
- You need access to Amazon Nova Lite, which you already used in earlier labs. If the console asks you to request access, do that first.

## Create the agent

1. Open the **Amazon Bedrock** console.
2. In the left navigation, choose **Agents**. It usually sits under a **Build** or **Builder tools** heading, and the layout changes over time. If you can't find it, check the current Bedrock documentation.
3. Choose **Create agent**.
4. Fill in the dialog:
   - **Name:** `helpdesk-agent`
   - **Description:** `IT help-desk assistant that answers from company documents`
   - Leave multi-agent collaboration turned off.
5. Choose **Create**. The **Agent builder** page opens.
6. Under **Agent details**, set the following:
   - **Agent resource role:** choose **Create and use a new service role**. This role lets the agent call the model and your knowledge base.
   - **Select model:** choose **Amazon**, then **Nova Lite**. If Nova Lite is offered through a cross-Region inference profile (for example a "US" profile), choose that profile.
   - **Instructions for the Agent:** paste this text. The field has a minimum length, and this text is long enough.

   ```text
   You are an IT help-desk assistant for company employees. Answer only from the company help-desk documents in your knowledge base. If the documents do not contain the answer, say that you don't know and suggest contacting the IT help desk. Keep answers short and give numbered steps where they help.
   ```

7. Leave **Additional settings** at their defaults.

## Add the knowledge base

8. Scroll to the **Knowledge bases** section and choose **Add**.
9. Fill in the form:
   - **Select knowledge base:** choose `helpdesk-kb`, the knowledge base you created in the knowledge base lab.
   - **Knowledge base instructions for Agent:** paste the text below. The agent reads this description to decide when it should search the knowledge base, so be clear about what is in it.

   ```text
   Use this knowledge base for any employee IT question about password resets, VPN connection problems or laptop requests.
   ```

10. Choose **Add**.

## Save, prepare and test

11. At the top of the Agent builder page, choose **Save**. Wait for the success message.
12. In the **Test** panel on the right, choose **Prepare**. Preparing packages your latest draft so it can be tested. Run Prepare again after every change you make.
13. In the test message box, type `My VPN won't connect, what should I do?` and press Enter.
14. Read the answer. It should repeat the steps from your VPN document, not generic VPN advice.

## Follow the trace

15. Under the agent's answer, choose **Show trace**.
16. Open the **Orchestration and knowledge base** part of the trace. Pre-processing and post-processing are turned off by default, so those parts may be empty. Step through the trace steps in order:
    - **Rationale:** the agent's reasoning. It should mention searching the knowledge base for VPN steps.
    - **Invocation input:** the knowledge base lookup and the search text the agent sent.
    - **Observation:** the knowledge base output. The retrieved references should point to your VPN document.
    - **Final response:** the answer you saw in the chat.

    Field names in the trace may differ slightly from these labels. The order is what matters: reason, then look up, then observe, then answer.
17. Optionally, ask a question your documents don't cover, such as `How do I book a meeting room?`. Check that the agent says it doesn't know, as its instructions tell it to.

## CLI fallback (optional)

If you have the AWS CLI configured on your own computer, you can check the agent from the command line. First copy the agent ID from the **Agent overview** section in the console. Then replace the example value below and run the commands:

```bash
AGENT_ID=ABCDE12345

aws bedrock-agent get-agent --agent-id "$AGENT_ID" --region us-east-1 --query "agent.agentStatus"

aws bedrock-agent list-agent-knowledge-bases --agent-id "$AGENT_ID" --agent-version DRAFT --region us-east-1
```

What to expect:

- The first command prints `"PREPARED"`.
- The second command lists one knowledge base, with your description and a state of `ENABLED`.

If you change the agent and need to prepare it again from the CLI, run:

```bash
aws bedrock-agent prepare-agent --agent-id "$AGENT_ID" --region us-east-1
```

## Check your work

The lab is done when both of these are true:

- `helpdesk-agent` answers "My VPN won't connect, what should I do?" with the steps from **your** VPN document.
- The trace shows a **knowledge base lookup**, and its retrieved references point to that document.

## Clean up

- **Keep** `helpdesk-agent`, `helpdesk-kb`, its vector store and the `helpdesk-docs-...` bucket. The guardrail lab attaches a guardrail to this agent.
- **If you stop the course here**, delete everything in this order:
  1. **Bedrock > Agents:** select `helpdesk-agent`, choose **Delete** and confirm.
  2. **Bedrock > Knowledge Bases:** select `helpdesk-kb`, choose **Delete** and confirm.
  3. **The vector store:**
     - For S3 Vectors: in the S3 console, open **Vector buckets**, delete the index, then delete the vector bucket.
     - If you used OpenSearch Serverless: delete the collection. It bills by the hour.
  4. **S3 > General purpose buckets:** select your `helpdesk-docs-...` bucket, choose **Empty**, then **Delete**.
  5. **Optional, in IAM > Roles:** delete the service roles the console created. Their names usually start with `AmazonBedrockExecutionRoleForAgents` and `AmazonBedrockExecutionRoleForKnowledgeBase`.
