# Azure Boards queries, charts and dashboards

Every Monday a team lead copies numbers from the board into a slide: open bugs, work finished last week, how long stories take. Azure Boards can answer those questions directly, and keep the answers up to date on a dashboard. The building blocks are queries, charts, widgets and the Analytics service.

## Queries

A **query** is a saved search over work items. You build it in **Boards > Queries** from clauses: a field, an operator and a value.

There are three query types:

| Type | Returns | Use it for |
|---|---|---|
| **Flat list of work items** | Matching items, one per row | Lists and charts |
| **Work items and direct links** | Items plus items linked to them | Dependencies, related bugs |
| **Tree of work items** | Parent-child hierarchies | Epics with their features and stories |

**Macros** make a query work for everyone, every day:

- `@Me`: the person running the query.
- `@CurrentIteration`: the team's current sprint.
- `@Today`: today's date, and `@Today - 7` for a week ago.
- `@Project`: the current project.

Queries are saved under **My Queries** (private) or **Shared Queries** (visible to the project, with folder permissions). Save anything a dashboard uses as a shared query.

## WIQL

Behind every query is **WIQL**, the Work Item Query Language. It reads like SQL. You can run WIQL through the REST API or the Azure DevOps CLI extension:

```bash
az boards query --wiql "SELECT [System.Id], [System.Title], [System.State] FROM workitems WHERE [System.TeamProject] = @project AND [System.WorkItemType] = 'Bug' AND [System.AssignedTo] = @Me AND [System.ChangedDate] >= @Today - 7 ORDER BY [System.ChangedDate] DESC"
```

This returns your bugs changed in the last seven days, newest first. Knowing WIQL helps when you automate reports or read a query someone else wrote.

## Charts

From a **flat list** query, open the **Charts** tab and create a chart:

- **Pie**, **bar** and **column** charts group items by a field, such as State or Assigned To.
- **Pivot tables** cross two fields, such as State by Area Path.
- **Trend** charts show how the count changed over a period.

Tree and direct-links queries can't be charted. A chart is only as current as its query, so fix the query, not the chart.

## Dashboards

A **dashboard** collects widgets on one page. Team dashboards belong to a team; project dashboards belong to the project. Useful widgets include:

- **Query results** and **Chart for work items**, which show a shared query or its chart.
- **Build history** and **Deployment status**, from Azure Pipelines.
- **Test results trend**, for pass rate over recent runs.
- **Cycle time**, **Lead time** and **Cumulative flow diagram**, for flow of work.
- **Markdown**, for team notes and links.

**Lead time** runs from when a work item is created to when it is completed. **Cycle time** runs from when work starts on it to when it is completed. Lead time is what a customer feels; cycle time is what the team controls.

Each dashboard has its own **permissions**, so you can decide who edits it, and an **auto-refresh** setting for screens on a wall. Build one dashboard per question, such as "is the sprint on track?", not one page for everything.

## Analytics

The **Analytics service** stores the history of work items, pipelines and tests. It powers the cycle time, lead time, cumulative flow, velocity and burndown widgets, and the **Analytics** tabs in Azure Pipelines and Azure Test Plans (pass rate, duration, flaky tests).

For your own reports, use:

- **Analytics views**: saved, filtered sets of work item data that Power BI can load.
- The **OData** feed: query Analytics directly from Power BI or other tools.

## Worked example

A team wants three answers. *What is assigned to me?* A shared flat query with `Assigned To = @Me`, shown with a Query results widget. *Are bugs growing?* A flat query for open bugs, with a trend chart pinned to the dashboard. *Are we getting faster?* The Cycle time and Lead time widgets, fed by Analytics. Three widgets, three questions, on one team dashboard.

## Try it

1. In **Boards > Queries**, create a flat-list query: Work Item Type = Bug, State <> Closed, Changed Date >= `@Today - 30`.
2. Save it under **Shared Queries** as `Open bugs`.
3. Open its **Charts** tab, create a pie chart grouped by State, and select **Add to dashboard**.
4. On the dashboard, add the **Cycle time** widget and a **Markdown** widget.
5. Clean up: delete the test widgets, chart and query.

## Exam tips

- Only **flat list** queries can be charted; tree and direct-links queries can't.
- Use `@Me`, `@CurrentIteration` and `@Today` so one query works for every person and sprint.
- Lead time starts at creation; cycle time starts when work begins.
- Cycle time, lead time and cumulative flow come from the **Analytics service**.
- For Power BI reports, use **Analytics views** or the **OData** feed.

## Key terms

- **WIQL**: the Work Item Query Language behind every query.
- **Macro**: a placeholder such as `@Me` resolved when the query runs.
- **Widget**: one tile on a dashboard.
- **Analytics service**: the reporting store that powers flow widgets and Power BI.
- **Cumulative flow diagram**: work items in each state over time.
