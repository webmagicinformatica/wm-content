# Agent tools: function calling, OpenAPI, code interpreter, file search and web search

The bike shop's support agent can talk, but on its own it can't look up an order, read the warranty policy, work out a pro-rata refund or check a supplier's stock. **Tools** give an agent those abilities. Foundry Agent Service has built-in tools that the service runs for you, and custom tools that call your code or your APIs. Choosing the right one for each job is a design decision the exam tests often.

## Function tools: your code runs the function

A **function tool** describes a function with a name, a description and JSON schema parameters. The agent never runs it. When it decides to call it, the response contains a **`function_call`** item with arguments. Your app runs the function and sends a **`function_call_output`** back in the next `responses.create` call on the same conversation.

Use a function tool when the logic or data lives in **your own code**: a database query, a calculation with business rules, or a call that needs your app's context. Function definitions are created in code (SDK or REST); the portal can run an agent that has them but can't edit them. Submit outputs promptly: a run expires 10 minutes after it is created.

## OpenAPI tools: Foundry calls an existing REST API

If the API already exists and has an **OpenAPI 3** specification, you don't need to write a function. Add an **OpenAPI tool** with the spec, and Foundry calls the API directly when the agent chooses an operation. Authentication options:

- **anonymous**, for public APIs;
- **API key**, stored in a **project connection**, never in the agent definition;
- **managed identity**, for APIs protected by Microsoft Entra ID.

Good operation ids and descriptions in the spec matter, because the model reads them to choose.

## Code interpreter

**Code interpreter** lets the agent write and run Python in a sandbox. Use it for calculations, data analysis on an uploaded CSV, charts and file conversions. The model is weak at exact arithmetic; code interpreter is not. Sessions are isolated, time-limited and can't reach the internet, and code interpreter has charges beyond tokens: check the pricing page.

## File search

**File search** searches your uploaded documents. You upload files to a **vector store**, which chunks and embeds them for you, and attach the store to the agent. Answers come with **citations** to the files. It is the quickest way to ground an agent in a handful of documents, such as the shop's returns and warranty policies.

## Web search

**Web search** grounds answers in the public web, with citations to the pages used. It is useful for current information the model wasn't trained on. Don't use it when data must stay inside your boundary: the agent sends a search query built from the conversation to an external service, which may not be allowed for confidential questions. Your organisation can restrict it.

## Knowledge tools and toolboxes

- **Foundry IQ** knowledge bases connect an agent to indexed enterprise content with planned, multi-source retrieval: the choice for large or many document collections.
- **Azure Content Understanding** turns documents, images, audio and video into Markdown or structured fields an agent can use.
- A **toolbox** bundles a curated, **versioned** set of tools (for example web search, file search, code interpreter, MCP servers and OpenAPI tools) behind **one managed MCP endpoint**. Many agents can share it, with credentials and policy managed in one place. Function tools can't go in a toolbox, because they run in your app.

## Adding tools in code

```python
from azure.ai.projects.models import (PromptAgentDefinition, FunctionTool, FileSearchTool,
                                      CodeInterpreterTool, AutoCodeInterpreterToolParam)

agent = project.agents.create_version(
    agent_name="bike-support",
    definition=PromptAgentDefinition(
        model=os.environ["MODEL_DEPLOYMENT"],
        instructions="Use file search for policies, get_order_status for orders, and code for refund maths.",
        tools=[
            FileSearchTool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]]),
            order_tool,   # a FunctionTool with a JSON schema
            CodeInterpreterTool(container=AutoCodeInterpreterToolParam(file_ids=[])),
        ],
    ),
)
```

The instructions say when to use each tool. Without that, the agent guesses.

## Choosing a tool

| The job | The tool |
|---|---|
| Logic or data in your own code | **Function** tool |
| An existing REST API with a spec | **OpenAPI** tool |
| A shared catalogue of tools across agents | **MCP** server or a **toolbox** |
| Numbers, data files, charts | **Code interpreter** |
| A few documents you upload | **File search** |
| Large indexed enterprise knowledge | **Foundry IQ** |
| Current public information | **Web search** (if policy allows) |

## Try it

1. Complete the support agent lab, which adds file search and a function tool to `bike-support`.
2. Ask a question that needs both, such as "Order A1002 has a cracked frame. Is that covered?", and print the output items to see both tool calls.
3. Optionally, create a test agent with code interpreter and ask it for a refund of 40 percent of 129.99, then compare with your own calculation.
4. Clean up: delete any test agent version you created. Keep `bike-support` for the next labs.

## Exam tips

- "The agent must call logic in your application" points to a **function tool**; your code runs it.
- "Existing REST API with a specification" points to an **OpenAPI tool**; keys go in a **project connection**.
- "Accurate calculations or charts from a CSV" points to **code interpreter**.
- "Answer from a few uploaded files with citations" points to **file search**; large indexed content points to **Foundry IQ**.
- "Data must not leave your boundary" rules out **web search**.

## Key terms

- **Function tool**: a tool your app runs when the agent returns a function call.
- **OpenAPI tool**: a tool that calls a REST API described by an OpenAPI 3 spec.
- **Code interpreter**: a sandbox where the agent runs Python.
- **Vector store**: chunked, embedded files that file search queries.
- **Toolbox**: a versioned set of tools exposed through one managed MCP endpoint.
