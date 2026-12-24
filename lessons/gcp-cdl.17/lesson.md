# Looker: business intelligence for everyone, on BigQuery

In many companies, the monthly meeting starts with an argument about numbers. Sales says revenue grew 8%, finance says
6%, and marketing has a third figure from its own spreadsheet. Each team pulled the data at a different time and
calculated "revenue" in its own way. Nobody decides anything until the numbers agree. This lesson explains how
**Looker** solves this problem on top of **BigQuery**, and how it differs from **Data Studio**, the free reporting tool.

## Business intelligence and data analytics

- **Business intelligence (BI)** turns data into reports and dashboards that people use to make decisions: what
  happened, where and how much.
- **Data analytics** is the wider work of examining data to find patterns, test ideas and explain why things happen.

BI puts the results of analytics in front of the people who decide, in a form they can use every day.

## What Looker is

**Looker** is Google Cloud's enterprise BI platform. Its key idea is a **semantic model**: a shared layer, written in
a language called **LookML**, that defines each business metric once. "Revenue", "active customer" and "churn" are
defined in one place, with the agreed rules, and every report and dashboard uses those definitions.

The result: sales, finance and marketing see the **same number**, because it comes from the same definition.

## Self-service for business users

- Business users **explore data and build their own dashboards** by choosing fields and filters, without writing SQL.
- **Gemini in Looker** lets people ask questions in natural language, such as "Which regions grew fastest last
  quarter?", and get a chart back, still using the governed definitions.
- Data teams keep control of the definitions and access; business users get freedom to answer their own questions.

This is what **democratising data** means: more people can use data safely, without waiting for a specialist.

## Current data, straight from BigQuery

Looker **queries BigQuery directly**. It does not depend on copying data into extracts that go stale. When new data
lands in BigQuery, the next dashboard refresh shows it. Because BigQuery scales, a dashboard can summarise billions of
rows and still respond quickly.

## Beyond dashboards: embedding and actions

- **Embedded analytics**: put Looker dashboards and charts inside other applications, such as a customer portal or an
  internal tool, so people see data where they already work.
- **Actions and workflows**: from a dashboard, trigger a next step, such as sending an alert, posting a message,
  or exporting a list to another system, for example when stock falls below a threshold.
- **Scheduled delivery**: send reports by email or to other destinations on a schedule.

## Looker and Data Studio

| | Looker | Data Studio |
|---|---|---|
| What it is | Enterprise BI platform | Free, self-service reporting tool |
| Metric definitions | Governed semantic model (LookML) | Defined per report |
| Best for | Company-wide, consistent metrics; embedding; actions | Quick reports and dashboards from many sources |
| Paid option | Licensed | Data Studio Pro adds team and AI features |

**Data Studio** was called **Looker Studio** from 2022 until April 2026, when Google returned to the original name.
It is a separate product from Looker. Both can read BigQuery data.

## A worked example

1. A BigQuery table holds every order.
2. In Looker, the data team defines **revenue** once in LookML: completed orders, minus refunds, excluding tax.
3. That single definition flows to a **sales dashboard**, a **finance report**, and a chart **embedded** in the
   company's partner portal.
4. The monthly meeting starts with one revenue number, and the discussion moves to what to do about it.

## Try it

1. Open Data Studio with a personal Google account and create a blank report.
2. Connect it to a BigQuery public dataset and add a scorecard and a chart.
3. Notice that the metric is defined inside this one report: that is the gap Looker's semantic model closes.
4. Clean up: delete the report if you don't need it.

## Exam tips

- **One definition of each metric** for everyone = Looker's **semantic model (LookML)**.
- Looker **queries BigQuery directly**, so dashboards show **current data**.
- **Self-service** and **Gemini in Looker** let business users answer questions without SQL.
- **Data Studio** (formerly Looker Studio) is the **free** reporting tool; **Looker** is the enterprise BI platform.

## Key terms

- **Business intelligence (BI)**: reports and dashboards that support decisions.
- **Semantic model**: a shared layer that defines business metrics once.
- **LookML**: Looker's language for defining the semantic model.
- **Embedded analytics**: dashboards shown inside other applications.
- **Data democratisation**: letting more people use data safely, without depending on specialists.
