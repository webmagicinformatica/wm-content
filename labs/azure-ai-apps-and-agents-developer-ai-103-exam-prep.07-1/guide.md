# Lab: Build a support agent with a function tool and file search in Python

**Goal:** create a versioned prompt agent named `bike-support` with the Foundry SDK that answers policy questions from uploaded files (file search, with citations) and looks up orders through a Python function you run (function calling), then hold a multi-turn conversation with it.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell and the Microsoft Foundry portal. About 40 minutes. You pay for a few cents of tokens. Vector store storage is billed per GB per day after a small free amount; two tiny files stay far below it, and the final lab deletes everything.

**Before you start:** continue with your project, `gpt-5.4-mini` and the `~/ai103` virtual environment (`source ~/ai103/bin/activate`, `PROJECT_ENDPOINT` and `MODEL_DEPLOYMENT` exported). Make a folder: `mkdir -p ~/agent && cd ~/agent`.

## 1. Create two policy files

```bash
cat > returns.md <<'TXT'
# Returns policy
Unused items can be returned within 30 days with a receipt. Bikes must be unridden.
Refunds go to the original payment method within 5 working days.
TXT
cat > warranty.md <<'TXT'
# Warranty
Frames have a 5-year warranty against manufacturing defects. Components have 1 year.
Wear parts such as tyres, chains and brake pads are not covered.
TXT
```

## 2. Upload them to a vector store

```bash
cat > store.py <<'PY'
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential())
openai = project.get_openai_client()
store = openai.vector_stores.create(name="bike-policies")
for path in ["returns.md", "warranty.md"]:
    with open(path, "rb") as f:
        openai.vector_stores.files.upload_and_poll(vector_store_id=store.id, file=f)
print(store.id)
PY
export VECTOR_STORE_ID=$(python store.py)
echo $VECTOR_STORE_ID
```

Expect an id that starts with `vs_`. File search chunks and embeds the files for you.

## 3. Create the agent version

```bash
cat > create_agent.py <<'PY'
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
    strict=True,
)
with AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential()) as project:
    agent = project.agents.create_version(
        agent_name="bike-support",
        definition=PromptAgentDefinition(
            model=os.environ["MODEL_DEPLOYMENT"],
            instructions=("You are a support agent for a bike shop. Answer policy questions only from the policy "
                          "files and cite them. Use get_order_status for any question about an order. "
                          "Keep answers to three sentences. If you don't know, say so."),
            tools=[FileSearchTool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]]), order_tool],
        ),
    )
    print(agent.name, "version", agent.version)
PY
python create_agent.py
```

Expect `bike-support version 1`.

## 4. Write the client loop

```bash
cat > chat.py <<'PY'
import json, os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

ORDERS = {"A1001": "delivered on Monday", "A1002": "out for delivery today", "A1003": "waiting for a frame from the supplier"}

def get_order_status(order_id):
    return ORDERS.get(order_id.upper(), "no such order")

with AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential()) as project:
    with project.get_openai_client(agent_name="bike-support") as openai:
        conversation = openai.conversations.create()
        for message in ["Can I return a helmet I bought last week? I still have the receipt.",
                        "Where is order A1002?",
                        "And when will it arrive, roughly?"]:
            print("You:", message)
            response = openai.responses.create(conversation=conversation.id, input=message)
            calls = [i for i in response.output if i.type == "function_call"]
            if calls:
                outputs = []
                for call in calls:
                    args = json.loads(call.arguments)
                    print(f"  [tool] {call.name}({args})")
                    outputs.append({"type": "function_call_output", "call_id": call.call_id,
                                    "output": json.dumps({"status": get_order_status(**args)})})
                response = openai.responses.create(conversation=conversation.id, input=outputs)
            print("Agent:", response.output_text, "\n")
        print("conversation:", conversation.id)
PY
python chat.py
```

## 5. Read the results

Expect:

1. The returns answer says 30 days with a receipt and cites `returns.md` (citations appear as annotations; the text may show a marker or the file name).
2. For A1002, a line `[tool] get_order_status({'order_id': 'A1002'})`, then an answer saying it is out for delivery today.
3. The follow-up refers to the same order without you repeating the id: the conversation keeps the history on the server.

If no function call happens, check the tool's description and that the agent version you created is the one in use. Submit tool outputs promptly: a run expires 10 minutes after it is created.

## 6. Look at it in the portal

Open your project > **Build** > **Agents** > `bike-support`. Check the model, instructions and both tools, and look for the conversation or trace of your run (some views need Application Insights, which you connect in a later lab). The portal can run this agent but can't edit function definitions: those are managed in code.

## Check your work

You're done when the agent answers the returns question with a citation from `returns.md`, calls `get_order_status` for A1002 and reports its status, and answers the follow-up about the same order.

## Clean up

Keep the `bike-support` agent, the vector store and the `~/agent` folder: the next lab adds an MCP tool, and the speech lab calls this agent. The final lab deletes everything. To remove the vector store now instead, run `openai.vector_stores.delete(vector_store_id)` in Python.
