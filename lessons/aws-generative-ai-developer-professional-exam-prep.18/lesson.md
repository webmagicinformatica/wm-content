# Retrieval as a tool: function calling, MCP and standard retrieval APIs

A company has one knowledge base and four teams that want to use it: a chat assistant, an agent that files IT tickets, a coding assistant in the IDE and a nightly report job. Each team starts writing its own retrieval code, with its own filters, its own logging and its own idea of who may see which document. Within a month, one of them leaks HR documents to the wrong users. The fix is to treat retrieval as a **shared capability**: a tool that models call when they need it, behind one consistent interface.

## Retrieve always or retrieve on demand

| Pattern | How it works | Good for |
|---|---|---|
| **Plain RAG (always retrieve)** | Every question triggers a search, and the chunks go into the prompt | A focused Q&A assistant where almost every question needs documents |
| **Tool-based retrieval (on demand)** | The model gets a search tool and decides when to call it, how often and with what query | Agents and assistants where many turns need no documents ("thanks", "make it shorter"), or need several searches |

On-demand retrieval saves tokens and latency on turns that don't need documents, and lets the model refine its query and search again. The trade-off: the model may skip a search it needed, so a clear tool description matters.

## A search tool definition

With the Converse API, a tool is a name, a description and a JSON input schema. The **description** is what the model reads to decide when to call it, so say what the tool searches and when to use it.

```python
TOOLS = {"tools": [{"toolSpec": {
    "name": "search_knowledge_base",
    "description": "Search company policy documents (HR, expenses, IT). Use it for any question about company rules.",
    "inputSchema": {"json": {
        "type": "object",
        "properties": {"query": {"type": "string", "description": "A standalone search query"}},
        "required": ["query"],
    }},
}}]}
```

When the model wants documents, it stops with `stopReason` `tool_use` and a `toolUse` block holding the query. Your code calls the knowledge base, returns the chunks in a `toolResult` block and calls the model again.

## Worked example

```python
import boto3

rt = boto3.client("bedrock-agent-runtime", region_name="us-east-1")
bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
KB_ID, MODEL_ID = "<knowledge-base-id>", "<inference-profile-id>"


def search(query):
    res = rt.retrieve(knowledgeBaseId=KB_ID, retrievalQuery={"text": query},
                      retrievalConfiguration={"vectorSearchConfiguration": {"numberOfResults": 4}})
    return [{"source": r["location"]["s3Location"]["uri"], "text": r["content"]["text"]}
            for r in res["retrievalResults"]]


messages = [{"role": "user", "content": [{"text": "How many leave days can I carry over?"}]}]
response = bedrock.converse(modelId=MODEL_ID, messages=messages, toolConfig=TOOLS)
if response["stopReason"] == "tool_use":
    messages.append(response["output"]["message"])
    results = []
    for block in response["output"]["message"]["content"]:
        if "toolUse" in block:
            hits = search(block["toolUse"]["input"]["query"])
            results.append({"toolResult": {"toolUseId": block["toolUse"]["toolUseId"],
                                           "content": [{"json": {"results": hits}}]}})
    messages.append({"role": "user", "content": results})
    response = bedrock.converse(modelId=MODEL_ID, messages=messages, toolConfig=TOOLS)
print(response["output"]["message"]["content"][0]["text"])
```

Run it with the `TOOLS` definition above it in the same file. The first call ends with `tool_use`; the second returns an answer built from the chunks. Because every hit carries its `source`, you can instruct the model in a system prompt to cite them.

## An MCP server in front of the knowledge base

The **Model Context Protocol (MCP)** is an open standard for connecting AI applications to tools and data. If you wrap retrieval in an **MCP server**, any MCP-capable client can use it: an agent built with Strands Agents or LangGraph, an IDE assistant or a desktop chat app. They discover the `search_knowledge_base` tool and its schema from the server, with no custom integration per client.

Ways to build one on AWS:

- AWS publishes open-source MCP servers, including one for Amazon Bedrock Knowledge Bases retrieval; check the current list.
- Write a small MCP server yourself and host it on AWS Lambda or Amazon ECS.
- Put **Amazon Bedrock AgentCore Gateway** in front of a Lambda function or an API, and it exposes them as MCP tools, with authentication.

## One internal retrieval API

Behind the tool, whether called by function calling, MCP or a plain HTTP request, keep **one retrieval service**: Amazon API Gateway in front of an AWS Lambda function that calls the knowledge base.

- **Access checks**: the service reads the caller's identity and adds metadata filters (department, tenant) to every query. Callers cannot skip them.
- **Consistent settings**: the same search type, reranking and number of results for every team.
- **Logging and metrics**: who searched for what, what came back and how long it took, in Amazon CloudWatch.
- **One place to change**: swap the vector store or add reranking without touching the clients.

## Return sources and IDs

Whatever the interface, return each chunk with its **source** (S3 URI or URL), a **document ID** and, where useful, a title or page. The model can then cite them, the UI can link to them, and a reviewer can trace any answer back to its documents. Without IDs, citations are guesswork.

## Try it

1. In AWS CloudShell, save the tool definition and worked example as `rag_tool.py`, with your knowledge base ID and the inference profile ID of a low-cost model that supports tool use.
2. Run `python3 rag_tool.py` and check that the answer uses your documents.
3. Change the question to "Say hello" and print `response["stopReason"]` after the first call: it should be `end_turn`, with no search.
4. Clean up: delete the script. If you created a knowledge base only for this, delete it and its vector store.

## Exam tips

- "Let the model decide when to search" points to a retrieval tool with a clear description, not plain RAG.
- "Many different agents and assistants must use the same knowledge" points to an MCP server (or AgentCore Gateway) wrapping retrieval.
- Enforce access in the shared retrieval service, with filters from the caller's identity, not in each client.
- Return source locations and IDs with chunks so answers can cite them.
- Plain RAG fits when nearly every question needs documents.

## Key terms

- **Tool-based retrieval**: the model calls a search tool on demand.
- **Tool description**: the text a model uses to decide when to call a tool.
- **MCP server**: a service that exposes tools to any MCP client through a standard protocol.
- **Retrieval API**: one internal service that all clients use to search.
