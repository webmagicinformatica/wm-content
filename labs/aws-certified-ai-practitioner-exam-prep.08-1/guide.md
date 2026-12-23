# Lab: Build a help-desk agent that answers from your knowledge base

**Goal:** Build a help-desk agent called `helpdesk-agent` with Strands Agents, AWS's open-source agent SDK. It uses Amazon Nova Lite and a tool that searches your help-desk knowledge base. Ask it a VPN question, then read the agent's trace to see how it reasoned, searched the knowledge base and answered.

**Where and cost:** You work in your own AWS account, in AWS CloudShell in the console, in US East (N. Virginia) us-east-1. The lab takes about 15 minutes. Strands Agents is free and open source. You pay for the model tokens and knowledge base queries from your few test questions, which should cost cents at most. Check the current Amazon Bedrock pricing page to confirm. Your vector store also keeps billing while it exists. If you chose Amazon OpenSearch Serverless in the knowledge base lab instead of Amazon S3 Vectors, it bills by the hour, so finish this lab in one sitting.

**Why not the Bedrock Agents console?** Amazon Bedrock Agents is now Bedrock Agents Classic and has been closed to new accounts since 30 July 2026. The ideas in this lab are the same: instructions, a model, a knowledge base the agent decides to search, and a trace of each step.

## Before you start

- Continue from the knowledge base lab. You need the help-desk knowledge base `helpdesk-kb` (password reset, VPN and laptop request documents), and its data source must show as synced.
- Sign in as your admin user, not the root user.
- Check that the Region in the console's top bar is **US East (N. Virginia)**.
- You need access to Amazon Nova Lite, which you already used in earlier labs.

## Copy your knowledge base ID

1. Open the **Amazon Bedrock** console, choose **Knowledge Bases**, then `helpdesk-kb`.
2. Copy the **Knowledge base ID** from the overview, a 10-character value such as `ABCDE12345`.

## Set up CloudShell

3. Choose the **CloudShell** icon in the console's top bar and wait for the prompt.
4. Strands Agents needs Python 3.10 or later. Install Python 3.11 and create an environment for the course:

   ```bash
   sudo dnf install -y python3.11
   python3.11 -m venv ~/helpdesk-env
   source ~/helpdesk-env/bin/activate
   pip install --quiet strands-agents boto3
   mkdir -p ~/helpdesk-agent && cd ~/helpdesk-agent
   ```

   CloudShell keeps your home folder between sessions, but not the Python install. If you come back later and `python agent.py` says python isn't found, run `sudo dnf install -y python3.11` again.

5. Save your knowledge base ID (replace the example value):

   ```bash
   export KB_ID=ABCDE12345
   ```

## Write the agent

6. Create the file with `nano agent.py`, paste the code below, then save with **Ctrl+O**, **Enter** and **Ctrl+X**.

   ```python
   import os, sys
   import boto3
   from strands import Agent, tool
   from strands.models import BedrockModel

   KB_ID = os.environ["KB_ID"]
   kb = boto3.client("bedrock-agent-runtime", region_name="us-east-1")

   @tool
   def search_helpdesk(query: str) -> str:
       """Search the company IT help-desk documents about password resets,
       VPN connection problems and laptop requests."""
       resp = kb.retrieve(
           knowledgeBaseId=KB_ID,
           retrievalQuery={"text": query},
           retrievalConfiguration={"vectorSearchConfiguration": {"numberOfResults": 3}},
       )
       chunks = []
       for r in resp["retrievalResults"]:
           source = r.get("location", {}).get("s3Location", {}).get("uri", "unknown")
           chunks.append(f"[{source}]\n{r['content']['text']}")
       return "\n\n".join(chunks) or "No matching documents."

   model = BedrockModel(
       model_id=os.environ.get("MODEL_ID", "us.amazon.nova-lite-v1:0"),
       region_name="us-east-1",
       temperature=0.2,
   )

   INSTRUCTIONS = (
       "You are an IT help-desk assistant for company employees. Answer only from the "
       "company help-desk documents, which you search with the search_helpdesk tool. If the "
       "documents do not contain the answer, say that you don't know and suggest contacting "
       "the IT help desk. Keep answers short and give numbered steps where they help."
   )

   agent = Agent(model=model, system_prompt=INSTRUCTIONS, tools=[search_helpdesk],
                 callback_handler=None)

   question = " ".join(sys.argv[1:]) or "My VPN won't connect, what should I do?"
   result = agent(question)

   print("=== Trace ===")
   for msg in agent.messages:
       for block in msg["content"]:
           if "text" in block and msg["role"] == "assistant":
               print(f"[model] {block['text'][:200]}")
           if "toolUse" in block:
               print(f"[tool call] {block['toolUse']['name']} {block['toolUse']['input']}")
           if "toolResult" in block:
               text = block["toolResult"]["content"][0].get("text", "")
               print(f"[observation] {text[:200]}")
   print("=== Answer ===")
   print(result)
   ```

   The `search_helpdesk` docstring does the job of the old "knowledge base instructions for the agent". The model reads it to decide when to search.

## Test the agent

7. Run it:

   ```bash
   python agent.py "My VPN won't connect, what should I do?"
   ```

8. Read the **Answer**. It should repeat the steps from your VPN document, not generic VPN advice.

## Follow the trace

9. Read the **Trace** section from the top. It shows the agent loop in order:
   - **[model]:** the model's text before it acts. Nova Lite may show short reasoning here, or nothing before the tool call.
   - **[tool call]:** `search_helpdesk` and the search text the agent chose, for example `{'query': 'VPN not connecting'}`.
   - **[observation]:** what the knowledge base returned. The source should be your VPN document's S3 URI.
   - **[model]:** the final answer, written from that observation.

   The order is what matters: reason, then look up, then observe, then answer. This is the same loop a Bedrock Agents trace shows.
10. Optionally, ask a question your documents don't cover:

    ```bash
    python agent.py "How do I book a meeting room?"
    ```

    Check that the agent says it doesn't know, as its instructions tell it to.

## Check your work

The lab is done when both of these are true:

- `python agent.py "My VPN won't connect, what should I do?"` answers with the steps from **your** VPN document.
- The trace shows a **`search_helpdesk` tool call**, and its observation points to that document.

## Clean up

- **Keep** `~/helpdesk-agent`, `~/helpdesk-env`, `helpdesk-kb`, its vector store and the `helpdesk-docs-...` bucket. The guardrail lab adds a guardrail to this agent. The files in CloudShell cost nothing.
- **If you stop the course here**, delete everything in this order:
  1. **CloudShell:** run `deactivate; rm -rf ~/helpdesk-agent ~/helpdesk-env`.
  2. **Bedrock > Knowledge Bases:** select `helpdesk-kb`, choose **Delete** and confirm.
  3. **The vector store:**
     - For S3 Vectors: in the S3 console, open **Vector buckets**, delete the index, then delete the vector bucket.
     - If you used OpenSearch Serverless: delete the collection. It bills by the hour.
  4. **S3 > General purpose buckets:** select your `helpdesk-docs-...` bucket, choose **Empty**, then **Delete**.
  5. **Optional, in IAM > Roles:** delete the knowledge base service role the console created. Its name usually starts with `AmazonBedrockExecutionRoleForKnowledgeBase`.
