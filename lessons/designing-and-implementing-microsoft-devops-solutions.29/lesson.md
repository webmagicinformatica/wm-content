# Natural-language log queries and GitHub Copilot agent logs

Two questions land on your desk on the same morning. Operations asks which API operations failed most in the last hour. Security asks what Copilot cloud agent did in the payments repository last week, and who started it. The first is answered from Log Analytics, the second from GitHub's agent session logs and audit log. AI can help write the first query, but you still need to read what it wrote.

## From natural language to KQL

In Azure Monitor you can describe the question in plain language instead of writing KQL first:

- In **Log Analytics** (Logs), use the agent or Copilot option in the toolbar and type the question.
- Or ask **Azure Copilot** in the portal, scoped to the workspace or resource.

The tool generates a KQL query. The habit that matters: **read the generated KQL, run it, then refine it by hand**. Check the table, the time range, the filters and the grouping. A query that runs without errors can still answer a different question from the one you asked. Button names in the portal change often; check the current documentation.

## Basic KQL you must still read

| Operator | What it does |
|---|---|
| `where` | Keeps rows that match a condition |
| `project` | Chooses or renames columns |
| `summarize` ... `count()` | Aggregates rows, for example counting them |
| `bin()` | Groups time into buckets, such as 5 minutes |
| `top` | Keeps the first N rows by a column |
| `render` | Draws a chart, such as `timechart` |
| `join` | Combines rows from two tables on a shared column |

Prompt: "Show the five operations with the most failed requests in the last hour."

```kusto
AppRequests
| where TimeGenerated > ago(1h)
| where Success == false
| summarize failures = count() by Name
| top 5 by failures
```

Requests over time, as a chart:

```kusto
AppRequests
| where TimeGenerated > ago(1d)
| summarize requests = count() by bin(TimeGenerated, 15m)
| render timechart
```

Failed requests with their exception type, using `join`:

```kusto
AppRequests
| where TimeGenerated > ago(1h) and Success == false
| join kind=inner (AppExceptions | project OperationId, ExceptionType) on OperationId
| project TimeGenerated, Name, ResultCode, ExceptionType
```

## Copilot cloud agent session logs

Every Copilot cloud agent session has a **session log**: its reasoning, the tools it used, the commands it ran, the tests and linters, token usage and duration. You can open it:

- from the **pull request** (**View session**)
- from the repository's **Agents** tab, which lists all sessions
- from the **agents panel**, available on any GitHub page

Each commit the agent makes links back to its session. **Stop session** ends the run but keeps any commits already pushed, so review the branch after stopping. Cloud agent sessions are visible to people with access to the repository.

## Audit events for agents

The session log shows *how* the agent worked. The **audit log** records *what* it did:

- In the organization or enterprise audit log, filter with **`actor:Copilot`** to see agent activity for the last **180 days**.
- Agent events carry **`actor_is_agent`** (true), **`agent_session_id`**, which links the event to its session log, and the **user** who started the session. The `action` field says what happened, for example a pull request being created.
- To keep events longer, or to analyse them with other security data, **stream the audit log** from your enterprise to a SIEM or to storage such as Azure Event Hubs or Azure Blob Storage.

Audit events are records of actions, not transcripts. For the reasoning, follow `agent_session_id` to the session log.

## Usage metrics

The **Copilot usage metrics** dashboards and API are generally available. They show adoption at enterprise, organization and user level, including Copilot cloud agent and Copilot code review activity. To see them, the **usage metrics policy** must be enabled, and you need the right role: enterprise owner, billing manager, organization owner, or a custom role with permission to view Copilot metrics.

## In VS Code

For problems on the IDE side:

- **Agent Debug Logs** panel: each agent run's steps, tool calls, token use and errors.
- **Chat Debug view**: the raw prompts and responses.
- **Output** channels **GitHub Copilot** and **GitHub Copilot Chat**; set the log level to Trace when diagnosing.

Turn debug logging on before you reproduce a problem; logs aren't captured after the fact.

## Worked example: what did the agent do last week?

1. In the organization audit log, search `actor:Copilot` and narrow it to the payments repository and last week's dates.
2. One event shows a pull request created by the agent, with `user` set to the developer who asked and an `agent_session_id`.
3. Open the pull request and select **View session**: the log shows the agent ran the unit tests, changed two files and used a package registry.
4. Your enterprise streams the audit log to Azure Blob Storage, so the record is kept beyond 180 days for the compliance team.

## Try it

You need a repository where Copilot cloud agent has opened a pull request, and organization owner access for the audit log.

1. Open the pull request and select **View session**. Find a command the agent ran.
2. In the organization's **Settings > Audit log**, search `actor:Copilot` and open one event. Note its `agent_session_id`.
3. In a Log Analytics workspace with Application Insights data, ask for "failed requests by operation in the last hour", then read and run the generated KQL.
4. Clean up: nothing was created.

## Exam tips

- Natural language generates KQL; you still read, run and refine it.
- Know where, project, summarize, count, bin, top, render and join on sight.
- Session logs: from the pull request, the Agents tab or the agents panel. Stopping keeps pushed commits.
- `actor:Copilot` covers 180 days; `agent_session_id` links an event to its session; stream for longer retention.
- Usage metrics need the policy enabled and the right role.

## Key terms

- **Session log**: the step-by-step record of one agent session.
- **`agent_session_id`**: the audit field that links an event to a session.
- **Audit log streaming**: sending audit events to a SIEM or storage.
- **Agent Debug Logs**: the VS Code view of local agent runs.
