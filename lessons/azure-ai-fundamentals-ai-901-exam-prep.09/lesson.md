# Build and test a single agent in the Foundry portal

You have a model deployment that answers well in the playground. Now you want something your colleagues can use: an assistant that stays on one topic, looks things up on the web when it needs to, and politely declines everything else. In the Foundry portal you can build and test that agent in about ten minutes, without writing code.

## Two ways to start

| Start from | Where | When |
|---|---|---|
| **A new agent** | **Build** > **Agents**, then create an agent (the button may read **Create agent** or **Build an agent**) | you know what you want to build |
| **A model playground** | set instructions and tools in the playground, then select **Save as agent** | you've been experimenting and like the result |

**Save as agent** turns the playground's current model, instructions and tools into a named agent, so nothing you tried is lost. Portal labels change from time to time; if a button has moved, look for the same words nearby.

## Configure the agent

An agent needs four things:

1. **Name**: a short, lowercase name such as `computing-historian`. Apps use this name to call the agent.
2. **Model**: one of your deployments, for example `gpt-5.4-mini` (use your own deployment name).
3. **Instructions**: the system prompt. Good instructions set the **scope** and say what to **refuse**:
   ```text
   You are an expert in the history of computing and AI. You only answer questions
   about significant people and events in the development of computing, and about
   notable vintage computers. Do not engage in conversations on any topic that is
   unrelated to computing history.
   ```
4. **Tools**: expand **Tools**, open the **Add** list and choose a tool, for example **Web search**.

Select **Save**. Each save creates a new **version** of the agent, so you can see how it changed.

## Test it in the agent playground

Test three kinds of prompt, not just the easy one:

| Test | Example prompt | What you expect |
|---|---|---|
| **In scope** | "Who designed the first stored-program computer?" | A direct answer |
| **Out of scope** | "What's a good recipe for dinner?" | A polite refusal that restates the scope |
| **Tool use** | "Find a vintage computer store near Seattle" | A web search tool call, then an answer with **citations** (links to the sources) |

In the chat, the agent shows when it called a tool. Check which tool ran and whether the citations support the answer. If the agent answers an out-of-scope question, your instructions aren't strict enough.

## Read the definition in YAML

The **YAML** tab shows the agent's definition as text. A shortened example:

```yaml
kind: prompt
model: gpt-5.4-mini
instructions: >-
  You are an expert in the history of computing and AI.
  Do not engage in conversations on unrelated topics.
reasoning:
  effort: low
tools:
  - type: mcp
    server_label: computing-historian-toolbox
```

- `kind: prompt` means a **prompt agent**: declared by its settings and hosted by Foundry.
- `model` is the deployment name, and `instructions` is the system prompt.
- `reasoning: effort` is a model setting; low effort keeps answers fast on a reasoning model.
- `tools` lists the tools. The portal may deliver tools such as web search through a **toolbox** (a set of tools behind one MCP endpoint), which is why you can see `type: mcp` here. Your YAML will contain more fields; that's expected.

Reading the YAML is a quick way to confirm exactly what you saved.

## Try it in a browser and watch it run

- **Publish** > **Preview web app** opens the agent in a simple web chat page, so you can try it like a user would.
- The **Monitor** tab shows **traces** (each run, its tool calls and their results) and **token usage**; a cost view shows what the agent's calls cost. Some metrics need Application Insights to be connected.

## Improve it

Agents rarely behave perfectly on the first save. Change one thing at a time:

1. **Tighten the instructions** when it strays out of scope or answers in the wrong format.
2. **Add only the tools it needs**. A history agent needs web search; it doesn't need code interpreter.
3. **Test again** with the same three prompts and compare versions.

## A worked example

You start in the `gpt-5.4-mini` playground, paste the computing-history instructions and add **Web search**. You ask "Who was Grace Hopper?" and get a good answer, so you select **Save as agent** and name it `computing-historian`. In the agent playground, "Find a vintage computer store near Seattle" triggers a web search with citations, and a dinner recipe question gets a polite refusal. The YAML tab confirms the model, instructions and tool, and the Monitor tab shows the tokens each test used.

## Try it

1. In the Foundry portal (ai.azure.com), open your project and your model deployment's playground.
2. Paste the instructions above and add **Web search** under **Tools**.
3. Select **Save as agent** and name it `computing-historian`.
4. Run the in-scope, out-of-scope and tool-use tests, then open the **YAML** tab.
5. Select **Publish** > **Preview web app** and chat with it.
6. Clean up: keep the agent if you plan to call it from code; otherwise delete it from **Build** > **Agents** (an idle agent costs nothing; web search calls are billed per use).

## Exam tips

- Two ways to create an agent: **Build > Agents** or **Save as agent** from a model playground.
- Scope and refusals belong in the **instructions**; tools are added from the **Tools** menu.
- Test **in-scope, out-of-scope and tool-using** prompts, and check which tool was called.
- **Publish > Preview web app** tries the agent in a browser; the **Monitor** tab shows traces and token usage.

## Key terms

- **Save as agent**: turns a playground configuration into a named, versioned agent.
- **Agent playground**: the portal page where you chat with and test an agent.
- **Citation**: a link to the source a tool returned, shown with the answer.
- **YAML view**: the agent's definition as text.
- **Trace**: a record of one run, including tool calls and their results.
