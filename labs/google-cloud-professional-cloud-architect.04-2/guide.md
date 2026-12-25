# Lab: Design a BigQuery table for growth with partitioning and clustering

**Goal:** see how table design controls query cost as data grows. You copy a public dataset into an unpartitioned table and into a table partitioned by day and clustered by station, then compare how many bytes the same query reads. You also require a partition filter and set a partition expiration, two guardrails for a growing table.

**Where and cost:** your `pca-lab` project, in Cloud Shell with the `bq` tool and the BigQuery console. About 25 minutes. The BigQuery free tier includes 1 TiB of queries and 10 GiB of storage a month. This lab reads well under 5 GB and stores under 1 GB, so it normally costs nothing. Delete the dataset at the end.

**Before you start:** watch the lesson "Data and analytics services: BigQuery, Pub/Sub, Dataflow and loading data". Continue in the project from the first lab. The BigQuery API is on by default in new projects.

## Step 1: Create a dataset in the US multi-region

The public dataset you read lives in the `US` multi-region, and a query can only write to a dataset in the same location.

```bash
export PROJECT_ID=$(gcloud config get-value project)
bq --location=US mk --dataset ${PROJECT_ID}:pca_growth
```

The command prints `Dataset '...:pca_growth' successfully created.`

## Step 2: Make an unpartitioned copy

Copy the Austin bike share trips since 2018, about a million rows, into a plain table:

```bash
bq query --use_legacy_sql=false --destination_table=pca_growth.trips_plain \
  'SELECT * FROM `bigquery-public-data.austin_bikeshare.bikeshare_trips`
   WHERE start_time >= "2018-01-01"'
```

The command waits for the job and prints the first rows of the result. Check the table:

```bash
bq show --format=prettyjson pca_growth.trips_plain | grep -E '"numRows"|"numBytes"'
```

You see the row count and the size in bytes, a few hundred megabytes.

## Step 3: Make a partitioned and clustered copy

Create a table partitioned by the trip's start date and clustered by start station, with two guardrails: queries must filter on the partition column, and partitions older than 20 years are dropped automatically. Choose the expiration to match your retention rule; 7,300 days keeps all of the data you copy. Expiration counts from the partition date, so a short setting would drop old partitions at once. Copying from 2018 also keeps the table under BigQuery's limit of 4,000 partitions written by one query.

```bash
bq query --use_legacy_sql=false '
CREATE TABLE pca_growth.trips_part
PARTITION BY DATE(start_time)
CLUSTER BY start_station_name
OPTIONS (
  require_partition_filter = TRUE,
  partition_expiration_days = 7300
) AS
SELECT * FROM `bigquery-public-data.austin_bikeshare.bikeshare_trips`
WHERE start_time >= "2018-01-01"'
```

The command prints `Created ...trips_part`. Look at its design:

```bash
bq show --format=prettyjson pca_growth.trips_part | grep -A3 -E '"timePartitioning"|"clustering"'
```

You see `"type": "DAY"` with `"field": "start_time"`, and the clustering field `start_station_name`.

**UI alternative:** in the console, open **BigQuery**, expand your project and `pca_growth`, select `trips_part` and open the **Details** tab. It shows **Partitioned by DAY on field start_time** and **Clustered by start_station_name**.

## Step 4: Compare the bytes each query reads

A dry run tells you how many bytes a query would process, without running it or costing anything.

1. The question: how many trips started at one station in one month?

   ```bash
   Q='SELECT COUNT(*) AS trips FROM pca_growth.TABLE
   WHERE start_time >= "2019-06-01" AND start_time < "2019-07-01"
   AND start_station_name = "21st & Speedway @PCL"'
   for T in trips_plain trips_part; do
     echo "== $T"
     bq query --use_legacy_sql=false --dry_run "${Q/TABLE/$T}"
   done
   ```

   Each run prints `Query successfully validated. Assuming the tables are not modified, running this query will process N bytes of data.` The plain table reads both columns for every row. The partitioned table reads only the June 2019 partitions, so its number is far smaller.

2. Run the query on the partitioned table to see the answer:

   ```bash
   bq query --use_legacy_sql=false "${Q/TABLE/trips_part}"
   ```

   You get a single count. If it is `0`, pick a station that exists in that month with `SELECT DISTINCT start_station_name FROM pca_growth.trips_part WHERE start_time >= "2019-06-01" LIMIT 10`.

   For a clustered table, the dry run shows an upper bound. After a real run, the job details in the console (**Query results > Job information > Bytes processed**) can show fewer bytes, because clustering lets BigQuery skip blocks for other stations.

## Step 5: See the guardrail work

Try a query without a filter on `start_time`:

```bash
bq query --use_legacy_sql=false --dry_run \
  'SELECT COUNT(*) FROM pca_growth.trips_part WHERE start_station_name = "21st & Speedway @PCL"'
```

It fails with `Cannot query over table ... without a filter over column(s) 'start_time' that can be used for partition elimination`. This stops someone from scanning years of data by mistake, which matters more as the table grows.

Write down the rule for your notes: partition on the column most queries filter by time, cluster on the columns they filter or group by next, and set expiration from the retention requirement.

## Check your work

- `trips_part` is partitioned by day on `start_time` and clustered by `start_station_name`.
- The dry run on `trips_part` reports far fewer bytes than on `trips_plain`.
- A query without a `start_time` filter on `trips_part` is refused.

## Clean up

Delete the dataset and both tables:

```bash
bq rm -r -f pca_growth
```

## Troubleshooting

- **`Not found: Dataset ... was not found in location ...`.** The dataset must be in `US`. Delete it and create it again with `--location=US`.
- **`Access Denied` on the public dataset.** Make sure the project is set (`gcloud config get-value project`) and has billing linked; the free tier still needs a billing account or the BigQuery sandbox.
- **The station name returns no rows.** Station names change over the years. List names for your month as shown in step 4 and use one of them.
