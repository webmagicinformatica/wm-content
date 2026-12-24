# Lab: Load a CSV from Cloud Storage into BigQuery and query it

**Goal**: put a small CSV file in Cloud Storage, load it into a BigQuery table with an automatically detected schema, check how much data a query will scan before you run it, and find the jobs that did the work.

**Where and cost**: your lab project, in Cloud Shell and the BigQuery page of the console. About 25 minutes. This stays inside the free tiers: the file is a few hundred bytes, loading data from Cloud Storage is free, and each query scans far less than the monthly free query allowance.

**Before you start**

- Continue in Cloud Shell with your lab project. Run `echo $PROJECT_ID` to check your variables are loaded.
- Enable the BigQuery API if it isn't on already: `gcloud services enable bigquery.googleapis.com`. It prints `Operation ... finished successfully`, or nothing if it was already enabled.

## 1. Create a bucket and upload the CSV

1. Create the sample file. It has a header row and twelve orders across four regions:

   ```bash
   cat > sales.csv <<'CSV'
   order_id,order_date,region,product,quantity,amount
   1001,2026-11-02,North,Notebook,3,450.00
   1002,2026-11-02,South,Desk lamp,1,1200.00
   1003,2026-11-03,East,Notebook,5,750.00
   1004,2026-11-03,West,Backpack,2,1800.00
   1005,2026-11-04,North,Backpack,1,900.00
   1006,2026-11-04,South,Notebook,4,600.00
   1007,2026-11-05,East,Desk lamp,2,2400.00
   1008,2026-11-05,West,Notebook,6,900.00
   1009,2026-11-06,North,Desk lamp,1,1200.00
   1010,2026-11-06,South,Backpack,3,2700.00
   1011,2026-11-07,East,Backpack,1,900.00
   1012,2026-11-07,West,Desk lamp,1,1200.00
   CSV
   ```

2. Create a bucket and upload the file:

   ```bash
   gcloud storage buckets create gs://$PROJECT_ID-data --location=us-central1 \
     --uniform-bucket-level-access
   gcloud storage cp sales.csv gs://$PROJECT_ID-data/
   gcloud storage ls gs://$PROJECT_ID-data/
   ```

   The last command prints `gs://gcf-lab-ab-data/sales.csv` (with your project ID). In the console you can see the file under **Cloud Storage > Buckets > your `-data` bucket**.

## 2. Create the dataset

A **dataset** is a container for tables, and it has a fixed location.

1. In the console, open **BigQuery** from the navigation menu. This opens **BigQuery Studio**.
2. In the **Explorer** pane, find your project, open its actions menu (three dots) and choose **Create dataset**.
3. **Dataset ID**: `lab_data`. **Location type**: Multi-region. **Multi-region**: `US (multiple regions in United States)`. Choose **Create dataset**.

The same in Cloud Shell:

```bash
bq --location=US mk --dataset $PROJECT_ID:lab_data
```

`bq` prints `Dataset 'gcf-lab-ab:lab_data' successfully created.` If you already made it in the console, it says the dataset already exists instead, which is fine.

## 3. Load the CSV with schema autodetection

```bash
bq load --autodetect --source_format=CSV lab_data.sales gs://$PROJECT_ID-data/sales.csv
bq show lab_data.sales
```

The load waits for its job and prints `Waiting on bqjob_... (1s) Current status: DONE`. You didn't give a schema: `--autodetect` samples the file, uses the header row for column names and guesses each type.

`bq show` prints a small table with the last modified time, the schema, the total rows (`12`) and the size in bytes. In the schema, expect `order_id` and `quantity` as `INTEGER`, `order_date` as `DATE`, `region` and `product` as `STRING`, and `amount` as `FLOAT`. In the console, open **lab_data > sales** in the Explorer and look at the **Schema** and **Preview** tabs.

## 4. Check the cost, then query

1. Run the query as a dry run first. A dry run checks the SQL and reports the bytes it would scan, without running it or charging for it:

   ```bash
   bq query --use_legacy_sql=false --dry_run \
     'SELECT region, SUM(amount) AS total_sales
      FROM lab_data.sales
      GROUP BY region
      ORDER BY total_sales DESC'
   ```

   It prints that the query was successfully validated and would process a small number of bytes. Only the `region` and `amount` columns are counted, because BigQuery stores data by column and reads only what the query uses.
2. Run it for real by removing `--dry_run`:

   ```bash
   bq query --use_legacy_sql=false \
     'SELECT region, SUM(amount) AS total_sales
      FROM lab_data.sales
      GROUP BY region
      ORDER BY total_sales DESC'
   ```

   You get a four-row table sorted from highest to lowest: South `4500.0`, East `4050.0`, West `3900.0` and North `2550.0`.
3. Try the same query in the console. In BigQuery Studio choose **+** (or **Compose new query**), paste the SQL and look at the top right of the editor: it shows "This query will process ... when run", the same dry-run estimate. Choose **Run** and read the results below.

## 5. Find your jobs

Every load and query in BigQuery runs as a **job** with an ID and a status.

1. In BigQuery Studio, open the **Job history** tab at the bottom of the page and choose **Personal history**. You see your load job and your queries, each with a green tick for success. Click one to see its details, such as bytes processed.
2. In Cloud Shell, list recent jobs:

   ```bash
   bq ls -j -n 5
   ```

   The table shows a `jobId`, the `Job Type` (`load` or `query`), the `State` `SUCCESS`, and start times. A dry run doesn't create a job, so it isn't listed.

## Check your work

- `bq show lab_data.sales` shows the table with the autodetected schema and 12 rows.
- The query returns total sales for each of the four regions.
- `bq ls -j` lists your load and query jobs with state `SUCCESS`.

## Clean up

Delete the dataset with its table, then the bucket and the local file:

```bash
bq rm -r -f lab_data
gcloud storage rm --recursive gs://$PROJECT_ID-data
rm -f sales.csv
```

`bq rm` prints nothing when it succeeds; `-r` removes the tables inside and `-f` skips the confirmation. Keep the lab project for the next lab; the last lab deletes it.
