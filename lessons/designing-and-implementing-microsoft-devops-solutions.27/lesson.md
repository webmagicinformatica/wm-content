# Investigating and resolving issues raised by Azure SRE Agent

At 14:05 an alert fires: failed requests on the octo-app checkout API have jumped. By the time you open the incident, Azure SRE Agent has already pulled the metrics, read the logs, found a deployment at 14:02 and proposed a rollback. Your job is no longer to collect the data. It is to check the agent's evidence, decide whether to approve its action, and make sure the real fix lands in code.

## How an investigation starts

An incident reaches the agent from **Azure Monitor alerts** (the default) or from the connected incident platform, such as PagerDuty or ServiceNow. An **incident response plan** decides which incidents it handles, filtering by severity, service or keywords. The agent then gathers:

- **Metrics**: error rate, latency, CPU and memory for the affected resources
- **Logs**: queries against Application Insights and Log Analytics
- **Recent deployments and configuration changes** in the managed resource groups
- **Code**: with a GitHub or Azure DevOps connection, it can trace an error back to source

## Reading its findings

The agent writes its findings into the incident thread:

| Part | What to check |
|---|---|
| **Timeline** | Does the order of events make sense: change, then symptoms, then alert? |
| **Likely cause** | Is it supported by evidence, or only by timing? |
| **Evidence** | Open the queries and charts it used; rerun one yourself |
| **Proposed mitigations** | Restart, scale out, roll back: what each will change and how you would undo it |

Treat the likely cause as a hypothesis. A deployment just before an alert is a strong clue, not proof.

## Run modes: Review or Autonomous

Each **incident response plan** and each **scheduled task** has its own run mode (its agent autonomy level):

| | Review | Autonomous |
|---|---|---|
| What happens | The agent proposes; a person approves or denies | The agent acts, then reports |
| Who approves | An **SRE Agent Administrator** | Nobody, before the action |
| Fits | Production and security alerts | Dev and test, health checks, reports |

- In Review mode, only **Azure infrastructure write actions** wait for **Approve** or **Deny**. Other steps, such as sending a Teams message or email, follow the plan.
- The agent-level default under Settings > Basics is **Review**, but new response plans and scheduled tasks default to **Autonomous**, so set each one deliberately.
- Run mode and permissions are separate checks. Run mode decides whether a person must approve; the agent's identity must still have the permission (or get it through an on-behalf-of approval).
- Microsoft recommends starting production in Review for the first few weeks, then deciding plan by plan what can run autonomously.

## From mitigation to fix

A rollback stops the bleeding, but the bug is still in the code. With its **GitHub** or **Azure DevOps** connection, the agent can file an **issue** or **work item** that carries the evidence: the timeline, the queries, the failing request and the suspected change. From there:

1. Someone assigns the issue to **Copilot cloud agent** (or a developer picks it up).
2. Copilot cloud agent works on a `copilot/` branch and opens a draft **pull request**.
3. People review it. Branch rules, status checks and required approvals apply, and the person who asked Copilot for the pull request can't approve it.
4. The fix ships through the normal pipeline, with its own checks.

## Close the loop

- **Verify recovery** in Azure Monitor: the failure rate and p95 duration should return to their normal range, and the alert should resolve.
- **Record the incident**: what happened, what the agent found, what was approved and by whom. The incident thread and the linked issue are your record.
- **Prevent a repeat**: add a runbook to the agent's knowledge base, add or tune an alert so the problem is caught earlier, or add a scheduled health check.

## You stay accountable

The agent speeds up diagnosis; it doesn't own the outcome. Before you approve anything that changes production, read the evidence, check the blast radius, and know how to undo it. If the evidence is thin, deny the action and ask the agent to investigate further in chat.

## Worked example: the checkout rollback

1. **14:05**: an Azure Monitor alert on failed requests opens an incident.
2. The agent's **timeline** shows a deployment at 14:02 that changed the database connection settings.
3. Its **evidence**: a query showing HTTP 500 responses from checkout only, and exceptions about an exhausted connection pool.
4. It **proposes**: roll back to the previous release. The plan is in Review mode, so an SRE Agent Administrator opens the evidence, reruns the query, and selects **Approve**.
5. The failure rate chart drops back to normal within minutes.
6. The agent files a GitHub issue in `my-org/octo-app` with the evidence. Copilot cloud agent drafts a pull request that fixes the setting; two engineers review and merge it.
7. The team adds an alert on connection-pool exceptions and a runbook for the agent.

## Try it

This uses the agent you created when deploying Azure SRE Agent, so the always-on charge applies while it exists.

1. In the agent, open **incident response plans** and check the run mode of each one. Set any production plan to Review.
2. Trigger a test alert on a test resource (for example, a metric alert with a low threshold).
3. Open the incident, read the timeline and evidence, and deny any proposed action.
4. Clean up: delete the test alert rule, and delete the agent if you no longer need it.

## Exam tips

- Review: the agent proposes, an SRE Agent Administrator approves or denies Azure write actions. Autonomous: it acts, then reports.
- Run mode is set per incident response plan and per scheduled task; start production in Review.
- Run mode and permissions both have to allow an action.
- The code fix goes through an issue or work item and a reviewed pull request, never straight to production.
- Verify recovery in Azure Monitor and add an alert or runbook afterwards.

## Key terms

- **Incident response plan**: rules that decide which incidents the agent handles and its run mode.
- **Run mode**: Review (approve first) or Autonomous (act, then report).
- **Mitigation**: a step that reduces impact now, such as a rollback.
