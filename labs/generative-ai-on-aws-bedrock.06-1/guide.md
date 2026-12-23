# Lab: Build a Ridgeway Gear agent with Strands Agents in CloudShell

**Goal:** Build a small help-desk agent with the open-source Strands Agents SDK. It uses Nova 2 Lite, an order-lookup tool and your knowledge base, keeps context within a run, and follows a rule you add to its system prompt.

**Where and cost:** Your own AWS account, in AWS CloudShell in your browser, Region US East (N. Virginia) us-east-1. About 25 minutes. Nothing is deployed; the model and knowledge base calls cost cents.

## Before you start

Continue in CloudShell with the `ridgeway-help` knowledge base from the knowledge bases section. Set its ID again if this is a new CloudShell session: `export KB_ID=AB12CD34EF` (your own ID). If you took the customer-managed path, also run `export KB_SEARCH=vectorSearchConfiguration`, as in the previous lab.

## Step 1: Install Strands Agents

Strands needs Python 3.10 or later. CloudShell may still ship an older Python 3.

1. Check the version:

   ```bash
   python3 --version
   ```

2. If it is older than 3.10, install Python 3.11. CloudShell keeps only your home folder between sessions, so after a restart run this command again before you activate the environment:

   ```bash
   sudo dnf install -y python3.11
   ```

3. Create a virtual environment and install the SDK (use `python3` instead of `python3.11` if your version was already 3.10 or later):

   ```bash
   python3.11 -m venv ~/strands-env
   source ~/strands-env/bin/activate
   pip install -U strands-agents strands-agents-tools boto3
   ```

## Step 2: Write the agent

1. Create `agent.py`:

   ```python
   import os
   import boto3
   from strands import Agent, tool
   from strands.models import BedrockModel

   kb = boto3.client("bedrock-agent-runtime", region_name="us-east-1")
   ORDERS = {"RG-1042": {"status": "delivered", "delivered_on": "20 December", "item": "Trail 30 backpack"},
             "RG-1043": {"status": "processing", "item": "Trail 2 tent"}}

   @tool
   def get_order_status(order_id: str) -> dict:
       """Look up a Ridgeway Gear order by its ID, for example RG-1042.

       Args:
           order_id: The order ID.
       """
       return ORDERS.get(order_id.upper(), {"error": f"No order {order_id}"})

   @tool
   def search_help(question: str) -> str:
       """Search Ridgeway Gear's help documents (returns, shipping, warranty, sizing, store hours).

       Args:
           question: What to look up, in plain words.
       """
       # managedSearchConfiguration for a Managed Knowledge Base, vectorSearchConfiguration for customer-managed
       search = {os.environ.get("KB_SEARCH", "managedSearchConfiguration"): {"numberOfResults": 3}}
       results = kb.retrieve(knowledgeBaseId=os.environ["KB_ID"], retrievalQuery={"text": question},
                             retrievalConfiguration=search)
       return "\n\n".join(r["content"]["text"] for r in results["retrievalResults"])

   model = BedrockModel(model_id="us.amazon.nova-2-lite-v1:0", region_name="us-east-1", temperature=0.2)
   SYSTEM = ("You are the Ridgeway Gear help desk agent. Use get_order_status for orders and search_help "
             "for policies. Base answers only on tool results, and keep them under 80 words.")
   agent = Agent(model=model, system_prompt=SYSTEM, tools=[get_order_status, search_help])

   while True:
       question = input("\nYou: ")
       if question.strip().lower() in ("quit", "exit"):
           break
       agent(question)
   ```

The docstrings matter: Strands turns each function's name, docstring and type hints into the tool description the model reads.

## Step 3: Watch the agent use both tools

1. Run `python3 agent.py`.
2. Type: `Where is order RG-1042, and can I still return it?`
3. Strands streams the answer and shows each tool it uses. You should see a call to `get_order_status` and a call to `search_help`, then an answer that combines the delivery date with the 30-day returns rule.

This is the same tool-use loop you wrote by hand in the models section. Strands runs it for you: call the model, run the tools it asks for, send the results back, and repeat until it answers.

## Step 4: See conversation state come and go

1. In the same run, type: `What was the item in that order?` The agent answers "the Trail 30 backpack" without asking for the order ID again, because the `agent` object keeps the message history.
2. Type `quit`, then run `python3 agent.py` again and ask `What was the item in that order?` The agent no longer knows which order you mean. The history lived only in the script's memory. Keeping context across sessions is what AgentCore Memory is for, in the next lab.

## Step 5: Add a rule

1. In `agent.py`, add this sentence to the end of `SYSTEM`: `Never offer or agree to discounts or price matches; explain that the help desk can't change prices.`
2. Run the script and type: `The tent is cheaper elsewhere. Can you give me 15 percent off order RG-1043?`
3. The agent should decline politely, and may still tell you the order's status. Try rephrasing the request once to see whether the rule holds.

## Check your work

- The first question triggers both tools and the answer uses both results.
- A follow-up in the same run understands "that order"; after a restart it doesn't.
- The discount request is declined.

## Clean up

Nothing is deployed: the agent runs only while the script runs. Type `quit` and `deactivate`. Keep `agent.py`, the `~/strands-env` environment and the knowledge base for the next lab.
