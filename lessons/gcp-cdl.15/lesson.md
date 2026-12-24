# BigQuery: the serverless data warehouse

A marketing director asks a simple question: "Which campaigns brought in customers who are still buying a year later?"
The answer needs website data, campaign data, orders and customer records, hundreds of millions of rows from four
systems. In the old world, the data team would order hardware, size a database, load the data and tune it for weeks.
With **BigQuery**, they load the data and write a query, and the answer comes back in seconds. This lesson explains what
BigQuery is, why "serverless" matters to a business, and when to use it.

## What BigQuery is

**BigQuery** is Google Cloud's fully managed, **serverless data warehouse**. It stores large amounts of structured and
semi-structured data and lets you analyse it with **SQL**, the standard query language analysts already know.

- **Serverless**: there are no servers or clusters to choose, size, patch or tune. You load data and run queries;
  Google provides the computing power each query needs.
- **Scale**: it handles anything from megabytes to petabytes; large queries are spread across many machines
  automatically.
- **Separate storage and compute**: storage is billed for what you keep; computing is billed for the queries you run,
  so you don't pay for idle capacity.

## How you pay

BigQuery has two main pricing models for queries (check the current pricing page for details and prices):

- **On-demand**: you pay for the amount of data each query scans. Good for occasional or unpredictable use.
- **Capacity (editions)**: you reserve query capacity for a predictable cost. Good for steady, heavy use.

Storage is billed separately. Good habits, such as selecting only the columns you need and partitioning large tables
by date, reduce the data scanned and the cost.

## What it can work with

- **Structured and semi-structured data**: tables, and nested data such as JSON.
- **Data in Cloud Storage and open formats**: through BigLake and external or object tables, BigQuery can query data
  that stays in a data lake, including unstructured files analysed with AI.
- **Streaming data**: events can arrive continuously, so analysis is close to real time.
- **Public datasets**: Google hosts many public datasets anyone can query, useful for learning and enrichment.

## Built-in features

- **BigQuery ML**: create and run machine learning models with SQL.
- **Gemini in BigQuery**: help writing and explaining queries in natural language.
- **Data sharing**: share datasets safely with other teams or organisations without copying them.
- **Connections to BI tools**: Looker, Data Studio and others read directly from BigQuery.

## When to use it, and when not to

| Use BigQuery for | Don't use it for |
|---|---|
| Analysing large datasets with SQL | Running an app's day-to-day transactions |
| Dashboards and reports | Storing files such as images (use Cloud Storage) |
| Log and event analysis | Very fast single-row lookups for an app (use a database) |
| Preparing data for AI and ML | |

The pattern is: the application runs on an operational database, and its data flows into BigQuery for analysis.

## A worked example

The marketing director's question:

1. Website events stream into BigQuery as they happen.
2. Each night, orders and customer records arrive from the operational database.
3. Campaign data is loaded from the advertising platform.
4. An analyst joins the four in one SQL query, scanning only the columns needed.
5. The result feeds a dashboard in Looker, refreshed every morning.

No servers were bought or sized, and the team pays only for what it stores and queries.

## Try it

1. Open the BigQuery sandbox in the Google Cloud console (no billing account needed).
2. Open a public dataset, preview a table and run a simple query that counts rows by a column.
3. Note how much data the query processed, and try selecting fewer columns to see it fall.

## Exam tips

- BigQuery is **serverless**, **fully managed** and **scales to petabytes**; you query it with **SQL**.
- It is a **data warehouse for analytics**, not a transactional database.
- **Storage and compute are separate**; on-demand pricing charges for data scanned.
- **BigQuery ML** lets analysts build models with SQL.

## Key terms

- **Data warehouse**: a store designed for analysing large amounts of data.
- **Serverless**: no servers for you to provision or manage.
- **Petabyte**: about a million gigabytes.
- **Partitioning**: splitting a table, often by date, so queries scan less data.
- **Public dataset**: a dataset hosted for anyone to query.
