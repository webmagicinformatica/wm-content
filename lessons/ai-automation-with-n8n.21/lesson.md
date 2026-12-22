# Giving an agent tools: data tables, apps, HTTP and sub-workflows

An agent without tools can only talk. Ask it about a customer's request and it can only guess. Give it a tool that reads your `requests` table, and it can look the answer up. Give it a tool that changes a row, and it can act. Each tool is new power, so give an agent exactly the tools it needs, each one as small as possible.

## Three kinds of tools

**App nodes as tools.** Many n8n nodes can connect straight to the AI Agent's **Tool** connector: the Data table node, Google Sheets, Gmail, Slack, Microsoft Teams, Telegram and many more. You set them up as usual, with a credential and an operation, and the agent decides when to run them.

**The HTTP Request node as a tool.** When a service has no node, the HTTP Request tool can call any API. You set the address, method and credential; the model fills only the parts you open to it.

**The Call n8n Workflow Tool.** This runs another workflow you built, a sub-workflow that starts with the "When Executed by Another Workflow" trigger. It is the best choice when one action needs several steps or checks, such as "look up the order, check the refund rules, then return a short summary". The agent sees one simple tool; the detail lives in the sub-workflow, where you control it.

## Descriptions: the tool's instructions

The model chooses a tool from its name and description, and fills each field from that field's description. So write both carefully:

- **What it does**: "Finds customer requests in the requests table."
- **When to use it**: "Use it before answering any question about a customer or a request."
- **What each field means**: "email: the customer's email address, exactly as written."
- **What it returns**: "Returns matching rows with name, topic, status and message."

Give tools short, clear names, such as `find_requests` and `update_status`, that don't sound alike.

## Read tools and write tools

A **read tool** only looks things up: get rows, search, fetch a page. A **write tool** changes something: updates a row, sends an email, posts a message. A wrong read wastes a little time. A wrong write can email a customer or change the wrong record.

So start with read-only tools. Add a write tool only when the job needs it, and give it limits:

| Limit | Example |
|---|---|
| Fix what can be fixed | The table and the column to change are set by you, not the model |
| Narrow what the model fills | The model gives only the email and the new status |
| One thing at a time | Update one row, send one email, to one address |
| Say it in the description | "Changes data. Use only when the user asks to change a status." |

In the system message, tell the agent to look up a record with the read tool before it changes it. The read step lets it, and you, check that it has the right row.

## Watching the tool calls

After a run, open the **logs panel** under the canvas. It shows every model call and tool call in order, with the inputs sent and the output returned. This answers "why did it do that?":

- No tool call: the description did not match the question, or the system message let it answer from memory.
- Wrong tool: two descriptions overlap.
- Right tool, wrong values: a field description is unclear.

## Human review for risky tools

Some tool calls should wait for a person. In n8n you can add **human review** to an agent's tools. Click the AI Agent's **Tool** connector; in the Tools Panel, the **Human review** section lets you choose a channel, such as Chat, Slack, Microsoft Teams, Telegram or Gmail, and connect the tools that need approval to it.

When the agent wants a gated tool, the workflow pauses and sends a message to the reviewer with the tool's name and the values the model chose. **Approve** runs the tool with exactly those values. **Deny** cancels it, and the agent is told it was rejected. Because approval runs the exact values shown, the reviewer must actually read them. Mention the approval step in the system message, so the agent knows what to say when a call is denied.

## Worked example

The support team's agent has two Data table tools:

1. **find_requests** (Get rows from `requests`): "Find customer requests by email, category or status. Use it before answering or changing anything."
2. **update_status** (Update rows in `requests`): "Changes data. Sets the status of the request with this email. Use only when the user asks to change a status." The model fills the email and the new status; the table is fixed. Human review is on.

You ask: "Mark the newest technical request as in progress." In the logs you see find_requests run first, returning the newest technical row with its email. Then update_status is requested with that email and the status `in progress`. The run pauses for approval. You approve, and the row changes.

## Try it

1. In your `AI sandbox` workflow, add an **AI Agent** with your chat model and a Manual Trigger, with the prompt set to **Define below**: `List the three newest requests.`
2. Connect a **Data table** tool to the **Tool** connector: operation **Get**, table `requests`. Describe it: "Find customer requests by email, category or status. Returns matching rows."
3. Run it and open the logs panel. Find the tool call and the rows it returned.
4. Change the description to just "Data table" and run again. Compare what the agent does.
5. Clean up: put the clear description back, or delete the agent from the sandbox.

## Common mistakes

- Giving a write tool when a read tool would do.
- Letting the model fill the table name, the recipient or other fields that should be fixed.
- Writing no field descriptions, so the model guesses the format.
- Turning on human review but approving without reading the values.

## Key terms

- **Tool connector**: where tools attach to the AI Agent node.
- **Read tool / write tool**: a tool that only looks things up, or one that changes something.
- **HTTP Request tool**: calls an API that has no dedicated node.
- **Call n8n Workflow Tool**: runs one of your workflows as a tool.
- **Human review**: an approval step a person must pass before a tool runs.
