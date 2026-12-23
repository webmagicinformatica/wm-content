# From business KPIs to DevOps success metrics: DORA, flow, quality, security and operations

Your director says the business wants "faster delivery and fewer outages". Your team proudly reports 400 commits last month. Did delivery get faster? Nobody can tell, because the number you measured doesn't connect to the goal. Good DevOps metrics start from the business and work down.

## Start from the business KPI

A **key performance indicator (KPI)** is a number the business already cares about: time to market, availability, customer satisfaction or cost. Pick team metrics that move it:

- **Time to market** depends on how often you deploy and how long a change waits.
- **Availability** depends on how often changes fail and how fast you recover.
- **Customer satisfaction** depends on defects that escape and how quickly you fix them.
- **Cost** depends on rework, failed builds and wasted environments.

Avoid **vanity metrics**: numbers that look good but drive nothing, such as commits per day, lines of code or the number of builds. They are easy to inflate and say little about outcomes.

Think of it as a pyramid: business KPIs at the top, the DORA metrics in the middle, and team metrics for flow, quality, security and operations at the base.

## The DORA metrics

The DevOps Research and Assessment (DORA) programme describes four delivery metrics:

| Metric | Question it answers |
|---|---|
| Deployment frequency | How often do we deploy to production? |
| Lead time for changes | How long from commit to running in production? |
| Change failure rate | What share of deployments cause a failure? |
| Failed deployment recovery time | How long to recover from a failed deployment? |

The first two measure speed; the last two measure stability. Older material calls the last one "time to restore service". Track all four together: speed without stability just moves outages faster.

DORA's current guide adds a fifth metric, **deployment rework rate**: the share of deployments that are unplanned and happen because of a production incident. It also groups the metrics as throughput and instability, so check the DORA site for the current wording.

## Flow metrics in Azure Boards

Azure Boards Analytics provides dashboard widgets for the flow of work:

- **Lead time**: from when a work item is created to when it is completed.
- **Cycle time**: from when work starts (the item enters an In Progress category state) to completion.
- **Cumulative flow diagram (CFD)**: items in each state over time. A widening band shows a bottleneck.
- **Velocity**: work completed per sprint.
- **Burndown**: remaining work against time in a sprint or release.

## Development, testing and delivery

- **Pull request time to merge** and **review depth** (comments and reviewers per pull request).
- **Build success rate** and **pipeline duration**, from Azure Pipelines analytics reports.
- **Test pass rate**, **code coverage** and **flaky test count**. A flaky test passes and fails on the same code; it erodes trust in every build.
- For GitHub, repository **Insights** and Actions usage and performance metrics show similar data.

## Security and operations

- **Security**: open alerts by severity, mean time to remediate, and secret scanning push protection bypasses. GitHub security overview and GitHub Advanced Security for Azure DevOps report these.
- **Operations**: availability, error rate, **mean time to detect (MTTD)** and **mean time to recover (MTTR)**, from Azure Monitor and Application Insights.

## Set standards and watch trends

A metric without a target is just a number. Write a target per metric, for example "lead time under two days" or "change failure rate below an agreed share". Then review the **trend** every sprint or month, not single values. One bad week is noise; three bad months is a signal. Never turn metrics into individual performance scores, or people will optimise the number instead of the outcome.

## Worked example

Asha's team owns octo-app. The business KPI is availability. They choose:

| Metric | Target | Source |
|---|---|---|
| Change failure rate | Falling trend each quarter | Azure Pipelines deployments and incident work items |
| Failed deployment recovery time | Under one hour | Incident work items |
| Error rate | Below 1% of requests | Application Insights |
| Cycle time for bugs | Under two days | Azure Boards Analytics |

For the error rate they use a Kusto Query Language (KQL) query in Application Insights Logs:

```kusto
requests
| where timestamp > ago(7d)
| summarize total = count(), failed = countif(success == false) by bin(timestamp, 1d)
| extend errorRatePercent = round(100.0 * failed / total, 2)
```

It returns one row per day with the total requests, the failed requests and the error rate as a percentage.

## AI-assisted queries

GitHub Copilot connected to the Azure DevOps MCP server or the GitHub MCP server can draft queries and summaries for you: "list bugs closed this sprint with their cycle time" or "summarise failed pipeline runs this week". Copilot can also draft KQL from a plain-English question. Treat the result as a draft: check the query logic, the time range and the numbers against the source before anyone makes a decision from them.

## Try it

1. In a test Azure DevOps project, open **Overview > Dashboards** and create a dashboard.
2. Add the **Cycle Time** and **Cumulative Flow Diagram** widgets and point them at your team's backlog.
3. Move a few work items through the board and watch the widgets update; Analytics data can take a short while to refresh.
4. Clean up: delete the test dashboard.

## Exam tips

- Know the four DORA metrics and which measure speed and which measure stability.
- Lead time starts when an item is created; cycle time starts when work begins.
- A widening band in a cumulative flow diagram points to a bottleneck.
- Start from a business KPI and reject vanity metrics.
- AI-drafted queries must be checked before you trust the numbers.

## Key terms

- **KPI**: a business measure of success, such as availability.
- **DORA metrics**: deployment frequency, lead time for changes, change failure rate and failed deployment recovery time.
- **Cycle time**: time from starting work on an item to finishing it.
- **Vanity metric**: a number that looks good but doesn't drive an outcome.
