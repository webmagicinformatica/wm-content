# Logs Explorer and the Logging query language, with AI-assisted analysis

Users report that checkout failed for about ten minutes. Your project holds millions of log entries from that hour. Scrolling won't find the answer; a precise query will, in seconds.

This page covers the Logs Explorer, the Logging query language, saved and shared queries, Observability Analytics (formerly Log Analytics) for SQL, and how Gemini Cloud Assist can explain what you find.

## The Logs Explorer at a glance

Open **Logging > Logs Explorer** in the console. The page has a few parts you will use every time:

- **Query pane**: where you type a query, or build one with the **Resource**, **Log name** and **Severity** menus above it.
- **Time range**: a selector for the last hour, a custom range, or a window around a point in time.
- **Histogram**: a bar chart of matching entries over time. A spike shows when something started; you can drag across bars to zoom in.
- **Fields pane**: counts of values for fields such as resource type, severity or service name. Clicking a value adds it to the query.
- **Query results**: the matching entries. Expand one to see every field.

## The Logging query language

A query is a set of comparisons. Lines are joined with an implicit `AND`.

```
resource.type="cloud_run_revision"
resource.labels.service_name="checkout"
severity>=ERROR
```

Key building blocks:

| Pattern | Meaning |
|---|---|
| `field="value"` | Equals |
| `field:"text"` | Has: the field contains this text |
| `field=~"regex"` | Matches a regular expression |
| `severity>=ERROR` | Severity at or above a level (DEFAULT, DEBUG, INFO, NOTICE, WARNING, ERROR, CRITICAL, ALERT, EMERGENCY) |
| `AND`, `OR`, `NOT` | Boolean operators, written in capitals; use brackets to group |
| `jsonPayload.orderId="A-1001"` | A field inside a structured log |
| `httpRequest.status>=500` | Request logs with a server error |

A few habits make queries fast and correct:

- **Start with the resource.** `resource.type` and a label such as the service name cut the search space most.
- **Prefer exact fields to free text.** A bare word such as `timeout` searches every field and is slower.
- **Quote values.** Write `"checkout"`, not `checkout`.
- **Use `NOT` carefully.** `NOT severity>=ERROR` also matches entries with no severity.

Regular expressions help with patterns, for example `textPayload=~"order [0-9]+ failed"`.

## Saved queries, shared queries and links

When a query is useful, keep it:

- **Save** stores the query in your query library with a name, so you can run it again.
- Saved queries can be **shared** with others in the project, so the whole team uses the same tested query.
- **Copy link** (the share option) gives a URL that opens the Logs Explorer with the same query and time range. Paste it into an incident ticket so others see exactly what you saw.

## Observability Analytics: SQL over logs

The Logs Explorer is built to find entries. When you need to **aggregate** them, such as errors per revision per hour or the top ten slowest URLs, use **Observability Analytics**, the SQL tool that Google renamed from Log Analytics in 2026 (older pages and exam material still use the old name). You turn on analytics for a log bucket (older documentation calls this upgrading the bucket to use Log Analytics), then query it with SQL on the **Observability Analytics** page. You can also link the bucket to a BigQuery dataset and query it from BigQuery. Check the current documentation for where the page sits in the console menu.

```sql
SELECT
  JSON_VALUE(resource.labels.revision_name) AS revision,
  COUNT(*) AS errors
FROM `my-project.global._Default._AllLogs`
WHERE severity = 'ERROR'
  AND timestamp > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
GROUP BY revision
ORDER BY errors DESC
```

Use the Logs Explorer to find and read entries. Use Observability Analytics to count, group and join.

## AI-assisted analysis with Gemini Cloud Assist

When Gemini Cloud Assist is turned on for your project, the Logs Explorer can **explain a log entry**: you open an entry and ask for an explanation of what it means, what probably caused it and what to check next. You can also ask the Cloud Assist panel to summarise recent errors for a service or to help write a query. It only sees what your own permissions allow. Treat its answers as leads to verify against the logs themselves, not as conclusions. Menus and features here change quickly, so check the current documentation.

## Worked example

Checkout errors were reported between 14:00 and 14:15.

1. Set the time range to 13:45 to 14:30.
2. Query `resource.type="cloud_run_revision"`, `resource.labels.service_name="checkout"` and `severity>=ERROR`.
3. The histogram shows a spike starting at 14:02. In the Fields pane, `revision_name` shows almost every error came from one new revision.
4. Expand one entry and ask Gemini Cloud Assist to explain it: it points to a missing environment variable.
5. Confirm by reading the revision's configuration, then save the query as `checkout-errors` and paste its link into the incident ticket.

## Try it

1. Open **Logging > Logs Explorer** in a project that has some activity.
2. Run `severity>=WARNING` for the last hour and look at the histogram.
3. Add a `resource.type` from the Fields pane and run the query again.
4. Save the query, then use the share option to copy its link.
5. Clean up: delete the saved query from the query library if you don't want to keep it.

## Exam tips

- Narrow by `resource.type` and labels first, then by severity or field.
- To count or group log entries across many lines, the answer is Observability Analytics (formerly Log Analytics, SQL), not the Logs Explorer.
- Fields inside a JSON log are under `jsonPayload`; HTTP details are under `httpRequest`.
- Share a link to the query when others need to see the same evidence.

## Key terms

- **Logs Explorer**: the console page for finding and reading log entries.
- **Logging query language**: the filter syntax used by Logs Explorer, sinks and log-based metrics.
- **Histogram**: the chart of matching entries over time.
- **Observability Analytics** (formerly Log Analytics): SQL queries over log buckets with analytics turned on.
- **Gemini Cloud Assist**: the console's AI assistant for explaining and investigating issues.
