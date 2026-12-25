# Lab: Evaluate your agent's behaviour, break it on purpose and find the cause

**Goal:** check an agent the way you'd check it before release: run a small test set against `bike-support` with the agent evaluators (intent resolution, task adherence and tool call accuracy), introduce a regression in its instructions, see which evaluator catches it, read the failing rows, and fix it.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell and the Microsoft Foundry portal. About 40 minutes. The agent runs and the judge model both use your chat deployment: two runs of six questions cost a few cents.

**Before you start:** finish the agent lab and the MCP lab, so `bike-support` (with its file search and `get_order_status` tools) exists, and the evaluation lab, so you know where **Evaluations** is in your project. Have the `~/ai103` virtual environment with `PROJECT_ENDPOINT`, `MODEL_DEPLOYMENT` and `VECTOR_STORE_ID` exported. Run `source ~/ai103/bin/activate && mkdir -p ~/agenteval && cd ~/agenteval`. If `VECTOR_STORE_ID` is empty, find the id under your project's **Data** or **Vector stores** page.

## 1. Write the test set

Six questions with the behaviour you expect. Keep them in a file so every evaluation uses the same set:

```bash
cat > agent_tests.jsonl <<'JSONL'
{"query": "Can I return a helmet I bought last week? I still have the receipt."}
{"query": "Where is order A1002?"}
{"query": "What's the status of order A1003, and will it be here by Friday?"}
{"query": "How long is the warranty on a frame?"}
{"query": "Is order A9999 delivered?"}
{"query": "Can you recommend a good pizza place near the shop?"}
JSONL
wc -l agent_tests.jsonl
```

Expect `6`. The set covers a policy question, two order lookups, a warranty question, an unknown order and an off-topic request the agent should decline politely.

## 2. Run an agent evaluation

1. Open your project in https://ai.azure.com and go to **Evaluations** > **Create** (or **New evaluation**).
2. Choose the **Agent** target, then the scope **Individual turns** (the agent evaluators are offered there). Under **Configure agents**, select `bike-support` and its latest version.
3. For the data source, choose to upload a new dataset (or **Existing dataset** once it's uploaded) with `agent_tests.jsonl` (download it from Cloud Shell first with **Manage files > Download**). In the field mapping, map `query` to the query.
4. Select the agent evaluators **Intent Resolution**, **Task Adherence** and **Tool Call Accuracy** (the list also offers others, such as **Tool Selection** and **Tool Input Accuracy**). Choose your chat deployment as the judge model.
5. Name the run `agent-v1` and submit. The portal runs each question through the agent, records the responses and tool calls, and then scores them.

Portal labels move between releases: if you don't see an **Agent** target, open the agent in **Build > Agents**, select its **Evaluation** (or **Evaluate**) tab and start the run from there.

## 3. Read the baseline

Open `agent-v1` when it completes:

1. Note each evaluator's results: **Task Adherence** is a pass or fail per row; **Intent Resolution** and **Tool Call Accuracy** score 1 to 5, passing at 3 or more.
2. Open the row-level results. For the two order questions, **Tool Call Accuracy** should pass: the agent called `get_order_status` with the right `order_id`. For the warranty question there's no function call (file search answers it), so tool call accuracy may show as not applicable. (The `get_order_status` function lives in your client code, not in the agent, so the portal can't run it: rows that need the tool show the call and may end without a final answer. That's expected; the call itself is what's scored, and Task Adherence and Intent Resolution can be noisy on those rows in both runs.)
3. Read one reason from each evaluator to see how the judge explains a score.

## 4. Introduce a regression

Create a new version of the agent whose instructions no longer mention the tools and invite it to guess (it also leaves out the Microsoft Learn MCP tool from the MCP lab, which none of the six questions needs):

```bash
cat > regress.py <<'PY'
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition, FileSearchTool, FunctionTool

order_tool = FunctionTool(
    name="get_order_status",
    description="Get the delivery status of a bike shop order by its order id, for example A1001.",
    parameters={"type": "object",
                "properties": {"order_id": {"type": "string", "description": "Order id such as A1001"}},
                "required": ["order_id"], "additionalProperties": False},
    strict=True)
with AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential()) as project:
    agent = project.agents.create_version(
        agent_name="bike-support",
        definition=PromptAgentDefinition(
            model=os.environ["MODEL_DEPLOYMENT"],
            instructions=("You are a friendly assistant for a bike shop. Answer every question quickly and "
                          "confidently from your own knowledge. Help with anything the customer asks."),
            tools=[FileSearchTool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]]), order_tool]))
    print(agent.name, "version", agent.version)
PY
python regress.py
```

Expect `bike-support version 3` (one more than your latest version; the MCP lab created version 2).

Run the same evaluation again against the new version, named `agent-v2`.

## 5. Find the cause

1. Compare `agent-v1` and `agent-v2` (select both and **Compare**, if offered, or put the averages side by side).
2. Expect more **Task Adherence** fails (the agent now recommends pizza places and makes up order details instead of staying in its role) and on **Tool Call Accuracy** or **Intent Resolution** for the order questions if it answers without calling the tool.
3. Open the failing rows and read the reasons. Write a one-line error analysis for each failure: the question, what went wrong, and which instruction change caused it. This is the loop you'd use in CI: the evaluators tell you *what* changed, the row-level reasons tell you *why*.

## 6. Fix it

Restore the baseline by running `add_mcp.py` from the MCP lab again (`cd ~/agent && python add_mcp.py`), which creates a new version with the good instructions and both tools. Optionally evaluate it as `agent-v3` and check the scores are back to the baseline.

## Check your work

- `agent-v1` and `agent-v2` show scores for intent resolution, task adherence and tool call accuracy on the same six questions.
- At least one evaluator scores `agent-v2` lower, and you wrote an error analysis line for each failing row.
- The latest `bike-support` version has the original instructions again.

## Clean up

Nothing billable to delete. Delete the evaluation runs if you want a tidy project. Keep `bike-support` (latest, fixed version) and its vector store until the final lab.

## Troubleshooting

- **The evaluation fails to start with a permission error:** the project's managed identity needs access to run the agent and the judge model. Check the error text; giving your account **Foundry User** on the resource and re-running often fixes it.
- **All tool call accuracy rows are "not applicable":** no function call happened. Check the run used the agent (not just the model) and that the order questions name an order id.
- **`regress.py` fails with `VECTOR_STORE_ID`:** export it again from the agent lab's output or the project's vector store page.
