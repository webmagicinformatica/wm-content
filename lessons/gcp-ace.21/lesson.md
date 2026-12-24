# Diagnosing applications: Cloud Profiler, Query Insights and index advisor

An alert fires: the checkout service's response time has doubled since this morning's release. The dashboards show that it is slow but not why. Is it the code, a downstream call or the database? Google Cloud has a tool for each question, and using them in order gets you to the cause quickly.

## A diagnosis path

1. **Symptom**: a Cloud Monitoring alert or dashboard shows latency, errors or CPU rising.
2. **Trace (where does the time go?)**: **Cloud Trace** shows each request as a waterfall of spans, so you see which call (a database query, another service, an external API) takes the time.
3. **Profile (which code burns resources?)**: **Cloud Profiler** shows which functions use CPU or memory.
4. **Database insights (which queries?)**: **Query Insights** and **index advisor** show the slow queries and how to speed them up.

## Cloud Profiler

Cloud Profiler is a **continuous profiler** with low overhead, so you can leave it on in production. It samples your running application and builds **flame graphs**: each bar is a function, and a wider bar means more of the measured resource.

- **Languages**: Java, Go, Node.js and Python, by adding the profiling agent or library to the app.
- **Profile types** include CPU time, heap (memory in use), allocated heap, contention, threads and wall time; which are available depends on the language.
- **Compare** profiles between two versions or time ranges to see what a release changed.

```python
import googlecloudprofiler

googlecloudprofiler.start(service="checkout", service_version="2.4.0")
```

Enable the Cloud Profiler API and give the app's service account the **Cloud Profiler Agent** role (`roles/cloudprofiler.agent`).

## Query Insights for Cloud SQL and AlloyDB

**Query Insights** helps you find and fix slow queries in Cloud SQL and AlloyDB:

- The **database load** chart shows load over time, split by query, user, client address or wait type.
- **Top queries** lists the normalised queries that cause the most load, with their call counts and average times.
- **Query plans** show sampled execution plans, so you can see a full table scan.
- **Query tags**: frameworks and ORMs that add tags in SQL comments (for example through SQLcommenter) let you see which application route or controller sent each query.
- **Wait events** and **lock analysis** show time spent waiting on locks, input and output, or CPU, where your edition supports them.

## Index advisor

**Index advisor** studies the queries your database runs and recommends **indexes** that would make slow queries faster, with the `CREATE INDEX` statement and an estimate of the improvement. It is available for AlloyDB, Cloud SQL for MySQL and PostgreSQL, and Spanner; check the documentation for edition details. For BigQuery, Active Assist gives **partitioning and clustering recommendations** for large tables.

## Spanner and BigQuery

- **Spanner** has **query insights**, **lock insights** and **transaction insights**, which show the costliest queries and which rows or keys cause lock contention. Spanner also has its own index advisor.
- **BigQuery** shows an **execution graph** for each query, with stages, the time each took and rows read, so you can spot a slow join or a skewed stage.

## Acting on what you find, safely

- Test the change in a staging copy first: a new index, a rewritten query or a code fix.
- Create indexes at a quiet time; on a large table it takes resources.
- **Measure again** with the same tool: the trace, the flame graph or the database load chart should show the improvement.
- Remove indexes nobody uses, because every index slows down writes.

## Worked example

The checkout alert fires. In Cloud Trace, the waterfall shows most of the time in one `SELECT` on the orders database. Query Insights shows that query at the top of the load chart, tagged with the `checkout` route, and its plan shows a full table scan on `customer_id`. Index advisor recommends an index on that column. You test it on a clone, create it, and the database load chart and the p95 latency both drop. Cloud Profiler also showed a wide JSON serialisation function, which you fix in the next release.

## Try it

1. Open **Cloud SQL**, choose an instance, and open **Query insights**; turn it on if needed.
2. Look at the database load chart and open the top query's details and plan.
3. Check whether index advisor has any recommendations for the instance.
4. Open **Profiler** in the console and look at a demo or your own service's CPU flame graph.
5. Clean up: turn off anything you enabled only for this exercise.

## Exam tips

- "Which part of a request is slow across services" points to Cloud Trace.
- "Which function uses the most CPU or memory in production" points to Cloud Profiler.
- "Find the slowest queries in Cloud SQL or AlloyDB" points to Query Insights; "which index to add" points to index advisor.
- Lock contention in Spanner points to lock insights.

## Key terms

- **Span**: one timed operation within a traced request.
- **Flame graph**: a chart where wider bars mean more resource use by a function.
- **Database load**: how much work the database is doing, split by query or wait.
- **Query tag**: a comment in a SQL statement that names the code that sent it.
- **Index advisor**: a tool that recommends indexes for slow queries.
