# The AI Agent node: model, memory, tools and instructions

Your team lead asks: "What share of this week's requests were about billing?" A fixed workflow follows only the path you drew. It cannot decide to look up the requests, then do the sum, then answer. An agent can. In n8n, the **AI Agent node** is how you build an agent inside a workflow: a model that chooses which tool to use, one step at a time.

## The parts of the AI Agent node

The AI Agent node is a root node with connectors for sub-nodes, the small nodes that plug into it.

| Part | Where you set it | What it does | Needed? |
|---|---|---|---|
| Chat model | **Chat Model** connector | Reads, decides and writes, such as the Google Gemini Chat Model | Yes |
| Memory | **Memory** connector | Keeps earlier messages, such as Simple Memory | Optional |
| Tools | **Tool** connector | Actions it may ask for: get rows, send a message, call an API | At least one |
| System message | **System Message** option | The agent's job, rules and tone | Recommended |

The node also needs the request, the **Prompt**. With a Chat Trigger it arrives automatically; with any other trigger, choose **Define below** and type it or map it with an expression.

## How the agent decides: the loop

The agent works in a loop:

1. The model reads the system message, the prompt, any memory, and the list of tools with their names and descriptions.
2. It decides: answer now, or call a tool. To call a tool, it writes a request with the tool's name and the values to use.
3. n8n runs the tool and hands the result back to the model.
4. The model reads the result and decides again.
5. This repeats until it can write a final answer.

The **Max Iterations** option caps how many times the model runs in one request (the documented default is 10). It protects you from an agent that never finishes, since every round costs tokens and time. If an agent hits the limit, fix the instructions or tools; raising the number only hides the problem.

## The model chooses tools by their description

The model never sees your canvas. It sees each tool's **name**, its **description** and the fields it can fill. So write a tool description like a short job description: what the tool does, when to use it and what it returns.

- Weak: "Data table."
- Better: "Find customer requests in the requests table by email, category or status. Returns the matching rows."

Give each tool one clear job; similar descriptions confuse the model.

## Letting the model fill a field

Inside a tool, each field is fixed by you or left to the model. Click the star button at the end of a field ("Let the model define this parameter") and it becomes defined automatically by the model, using an expression like this:

```
{{ $fromAI('email', 'The customer email address', 'string') }}
```

The arguments are a name, an optional description for the model and an optional type (string, number, boolean or json). Keep fixed what should never change, such as which data table to use, and open only the fields the model needs. That keeps the tool's power small.

## The system message

A short, plain system message does a lot of work:

```
You help the support team find and summarise customer requests.
Use the tools to look things up. Answer only from the tool results.
If the tools return nothing useful, say you don't know.
Keep answers short.
```

Always say what to do when the agent is unsure; otherwise a model tends to guess.

## Worked example

An agent has the Google Gemini Chat Model, Simple Memory and two tools: **Find requests** (a Data table node that gets rows from `requests`) and **Calculator**. You ask: "What share of this week's requests were billing?"

The model calls Find requests to get the week's rows, counts the billing rows, calls Calculator for the percentage, and answers in one sentence.

Open the **logs panel** under the canvas after the run. It lists each step in order, with each tool's inputs and output. When an answer looks wrong, this trace shows whether the model picked the wrong tool, sent the wrong values or misread the result.

## Agent or fixed chain?

| Fixed chain (Basic LLM Chain, Text Classifier, Information Extractor) | AI Agent |
|---|---|
| Steps you draw on the canvas | Steps the model chooses |
| Predictable cost and easy to test | Cost and path vary each time |
| Best for a known process, such as triage | Best when the number of steps is unknown |

A simple rule: if you can draw the steps, draw them. Use an agent when the request decides the steps.

n8n also has an **Agents** area in projects (Agent Builder) with a **Message an Agent** node. At the time of writing it is in preview; check the current documentation. The AI Agent node in a workflow is the established way, and it is what we use here.

## Try it

You need the chat model credential you created earlier.

1. Open your `AI sandbox` workflow and add a **Manual Trigger** if it has none.
2. Add an **AI Agent** node after it. Set **Prompt** to **Define below** and type: `What is 17 percent of 2,340?`
3. Connect your chat model to the **Chat Model** connector, and a **Calculator** tool to the **Tool** connector.
4. Under **Options**, add a **System Message**: "Use the calculator for any arithmetic. Answer in one sentence."
5. Run the workflow, then open the logs panel and find the Calculator call.
6. Change the prompt to `Say hello in French.` and run again. There should be no tool call.
7. Clean up: delete the AI Agent and Calculator nodes, or keep them.

## Common mistakes

- Vague tool descriptions, so the model calls the wrong tool or none.
- Connecting many tools "just in case", which gives more chances to choose wrong.
- Letting the model fill every field, including ones that should stay fixed.
- Raising Max Iterations to hide a loop instead of fixing its cause.

## Key terms

- **AI Agent node**: the n8n root node that runs a model in a loop with tools.
- **Sub-node**: a node that plugs into a root node's connector.
- **System message**: standing instructions the agent reads on every request.
- **Tool description**: the text the model reads to decide when to use a tool.
- **$fromAI()**: the expression behind a field that the model fills.
- **Max Iterations**: the cap on model runs for one request.
- **Logs panel**: the panel that shows each step and tool call of a run.
