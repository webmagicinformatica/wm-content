# Lab: Add an MCP server tool with approval to your agent

**Goal:** give `bike-support` a second version that can call a remote MCP server (Microsoft Learn's public documentation server), limit it to one tool, require your approval for every call, and see what happens when you approve and when you reject.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell. About 25 minutes. The Microsoft Learn MCP server is free and needs no key; your tokens cost a few cents.

**Before you start:** finish the previous lab. In Cloud Shell run `source ~/ai103/bin/activate && cd ~/agent` and check that `PROJECT_ENDPOINT`, `MODEL_DEPLOYMENT` and `VECTOR_STORE_ID` are set (`echo $VECTOR_STORE_ID`). If the vector store id is lost, find it with `python -c "import os;from azure.identity import DefaultAzureCredential;from azure.ai.projects import AIProjectClient;c=AIProjectClient(endpoint=os.environ['PROJECT_ENDPOINT'],credential=DefaultAzureCredential()).get_openai_client();print([(v.id,v.name) for v in c.vector_stores.list()])"`.

## 1. Create version 2 with an MCP tool

The MCP tool needs a label, the server URL, the tools the agent may use and an approval rule. The Microsoft Learn server's URL is `https://learn.microsoft.com/api/mcp`, and its search tool is named `microsoft_docs_search`.

```bash
cat > add_mcp.py <<'PY'
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition, FileSearchTool, FunctionTool, MCPTool

order_tool = FunctionTool(
    name="get_order_status",
    description="Get the delivery status of a bike shop order by its order id, for example A1001.",
    parameters={"type": "object",
                "properties": {"order_id": {"type": "string", "description": "Order id such as A1001"}},
                "required": ["order_id"], "additionalProperties": False},
    strict=True,
)
docs_tool = MCPTool(
    server_label="docs",
    server_url="https://learn.microsoft.com/api/mcp",
    allowed_tools=["microsoft_docs_search"],
    require_approval="always",
)
with AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential()) as project:
    agent = project.agents.create_version(
        agent_name="bike-support",
        definition=PromptAgentDefinition(
            model=os.environ["MODEL_DEPLOYMENT"],
            instructions=("You are a support agent for a bike shop. Answer policy questions only from the policy "
                          "files and cite them. Use get_order_status for any question about an order. "
                          "The shop's staff also ask you Azure questions: use the docs tool for those and give the source. "
                          "Keep answers to three sentences. If you don't know, say so."),
            tools=[FileSearchTool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]]), order_tool, docs_tool],
        ),
    )
    print(agent.name, "version", agent.version)
PY
python add_mcp.py
```

Expect `bike-support version 2`. A new version doesn't change version 1: each version is an immutable snapshot of model, instructions and tools.

## 2. Ask a question that needs the docs and handle the approval request

```bash
cat > ask_docs.py <<'PY'
import os, sys
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

question = "What is the Azure CLI command to list the model deployments of a Foundry (Cognitive Services) resource?"
with AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential()) as project:
    with project.get_openai_client(agent_name="bike-support") as openai:
        conversation = openai.conversations.create()
        response = openai.responses.create(conversation=conversation.id, input=question)
        while True:
            requests = [i for i in response.output if i.type == "mcp_approval_request"]
            if not requests:
                break
            replies = []
            for req in requests:
                print(f"Approval needed: {req.server_label}.{req.name} {req.arguments}")
                ok = input("Approve? (y/n) ").strip().lower() == "y"
                replies.append({"type": "mcp_approval_response", "approve": ok, "approval_request_id": req.id})
            response = openai.responses.create(conversation=conversation.id, input=replies)
        used = [i for i in response.output if i.type == "mcp_call"]
        print("MCP calls in the final response:", len(used))
        print("Agent:", response.output_text)
PY
python ask_docs.py
```

The first response contains no answer, only an `mcp_approval_request` item with the tool name and the search arguments the model chose. Nothing has been sent to the server yet. Type `y`.

Expect a second response with the answer, such as `az cognitiveservices account deployment list --name <resource> --resource-group <group>`, and a link to the Microsoft Learn page. The tool call itself shows up as an `mcp_call` item (in this response or, on some SDK versions, in the conversation's items).

## 3. Reject the call

Run `python ask_docs.py` again and type `n`. The agent gets a rejection instead of tool output. Expect an answer that says it couldn't check the documentation, or one from the model's own knowledge with no source. Compare the two answers: this is why approval is the safe default for a tool that reaches outside your system, and why you limit `allowed_tools` to what the agent needs.

## 4. Compare the versions

```bash
cat > versions.py <<'PY'
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

with AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential()) as project:
    for v in project.agents.list_versions(agent_name="bike-support"):
        tools = [t.get("type") if isinstance(t, dict) else t.type for t in v.definition.tools]
        print("version", v.version, "tools:", tools)
PY
python versions.py
```

Expect version 1 with `file_search` and `function`, and version 2 with `file_search`, `function` and `mcp`. If your SDK version names the method differently, open the portal: **Build** > **Agents** > `bike-support` and look at its versions there.

## Check your work

You're done when an approved call returns an answer with a Microsoft Learn source, a rejected call returns an answer without the tool, and the version list shows two versions.

## Clean up

Keep `bike-support` (now at version 2) and the vector store: later labs use them, and the final lab deletes everything. The MCP server costs nothing.
