# Lab: Measure data quality with SQL in the BigQuery sandbox

**Goal:** check a real public dataset against five data quality dimensions (completeness, uniqueness, validity, timeliness and consistency) and decide whether it is ready to feed an AI or reporting project.

**Where and cost:** the BigQuery sandbox in the Google Cloud console, signed in with a personal Google account. The sandbox is free and needs no billing account or card. Every query below reads a few columns of one public table, well inside the sandbox's free monthly query allowance. About 30 minutes.

**Before you start**

- Use a personal Google account. You don't need to know SQL: every query is given below.
- You will use the public table `bigquery-public-data.austin_bikeshare.bikeshare_trips`: one row per bike trip in Austin, Texas.

## Open BigQuery in sandbox mode

1. Go to **console.cloud.google.com/bigquery** and sign in.
2. Accept the terms of service if this is your first visit.
3. If you are asked to create a project, select **Create project**, name it `cdl-sandbox`, and select **Create**. The sandbox needs no billing account.

## Look at the table

1. In the BigQuery **Explorer**, add the `bigquery-public-data` project if you don't see it (**+ Add** > **Star a project by name**, or search for `austin_bikeshare`).
2. Open `austin_bikeshare` > `bikeshare_trips` and select the **Schema** tab. Note the columns `trip_id`, `subscriber_type`, `start_time`, `start_station_id`, `start_station_name`, `end_station_id` and `duration_minutes`.
3. Select the **Details** tab and note the number of rows and the **Last modified** date.

For each query below, open a new query tab (**+** or **Compose new query**), paste the query and select **Run**. Before running, read the estimate at the top right ("This query will process …").

## Completeness: are values missing?

```sql
SELECT
  COUNT(*) AS trips,
  COUNTIF(subscriber_type IS NULL) AS missing_subscriber_type,
  COUNTIF(end_station_id IS NULL) AS missing_end_station,
  ROUND(100 * COUNTIF(end_station_id IS NULL) / COUNT(*), 2) AS pct_missing_end_station
FROM `bigquery-public-data.austin_bikeshare.bikeshare_trips`;
```

You get one row. Write down the percentage of trips with no end station. A model that predicts where trips end can't learn from those rows.

## Uniqueness: is any record duplicated?

```sql
SELECT trip_id, COUNT(*) AS copies
FROM `bigquery-public-data.austin_bikeshare.bikeshare_trips`
GROUP BY trip_id
HAVING COUNT(*) > 1
ORDER BY copies DESC
LIMIT 10;
```

If the result is empty ("There is no data to display"), every trip ID is unique. If rows appear, the same trip is counted more than once, and any total built on this table would be too high.

## Validity: do values follow the rules?

A trip can't last zero minutes or more than a day.

```sql
SELECT
  COUNTIF(duration_minutes <= 0) AS zero_or_negative,
  COUNTIF(duration_minutes > 1440) AS longer_than_a_day,
  MIN(duration_minutes) AS shortest,
  MAX(duration_minutes) AS longest
FROM `bigquery-public-data.austin_bikeshare.bikeshare_trips`;
```

Note how many trips break each rule. Decide what a business would do with them: drop them, flag them or ask the source system to fix them.

## Timeliness: how fresh is the data?

```sql
SELECT
  MIN(start_time) AS first_trip,
  MAX(start_time) AS latest_trip,
  DATE_DIFF(CURRENT_DATE(), DATE(MAX(start_time)), DAY) AS days_since_latest_trip
FROM `bigquery-public-data.austin_bikeshare.bikeshare_trips`;
```

Public datasets are refreshed on their own schedule. Note how many days old the newest trip is, and whether that would be fresh enough for a daily operations dashboard.

## Consistency: does the same thing have the same name?

```sql
SELECT
  start_station_id,
  COUNT(DISTINCT start_station_name) AS names,
  STRING_AGG(DISTINCT start_station_name, ' | ' LIMIT 4) AS example_names
FROM `bigquery-public-data.austin_bikeshare.bikeshare_trips`
GROUP BY start_station_id
HAVING COUNT(DISTINCT start_station_name) > 1
ORDER BY names DESC
LIMIT 10;
```

Rows here are stations whose ID appears with more than one name: renamed stations, spelling changes or typos. A report grouped by station name would split one station into several.

## Write a short data quality report

In a note, write one line per dimension: what you checked, what you found and what you'd do about it. Finish with one sentence: is this table ready to train a model that predicts trip length? If not, what must be fixed first?

Accuracy, the sixth dimension in the lesson, needs a trusted source to compare against (for example the bike operator's own records), so you can't measure it from this table alone. Say so in your note.

## Check your work

You ran the five queries, recorded a result for each dimension and wrote a report with a ready / not ready verdict.

## Clean up

Nothing to delete: you only read a public table. If you saved queries, you can keep them for revision.

## Troubleshooting

- **"Access Denied" or "Not found":** check that the table name is exactly `bigquery-public-data.austin_bikeshare.bikeshare_trips`, including the backticks.
- **The sandbox asks for billing:** you don't need it for these queries; close the prompt and make sure you are in the project the sandbox created.
- **A column name is not recognised:** public datasets change. Open the **Schema** tab and use the current column name.
