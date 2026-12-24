# Lab: Create a Cloud SQL instance, back it up, restore it and run BigQuery jobs

**Goal:** practise the backup and restore cycle on Cloud SQL, estimate and inspect a BigQuery job, and find your instance in Database Center.

**Where and cost:** your `ace-lab` project, in Cloud Shell and the console. About 30 minutes. A small shared-core Cloud SQL instance costs a few cents an hour while it runs; the BigQuery query scans a small public table within the free monthly query allowance. Delete the instance at the end.

**Before you start:** use the project and region from the first lab. Pick a password for the `postgres` user and keep it for this lab only.

## Create the instance

1. Enable the API and create a small PostgreSQL instance (it takes several minutes):

   ```bash
   gcloud services enable sqladmin.googleapis.com
   gcloud sql instances create ace-sql --database-version=POSTGRES_16 \
     --edition=ENTERPRISE --tier=db-f1-micro --region=us-central1 \
     --storage-size=10GB --availability-type=zonal \
     --root-password=YOUR_PASSWORD
   ```

   In the console, the same choices are under **SQL > Create instance > PostgreSQL**: edition **Enterprise**, preset **Sandbox**, machine **Shared core**, **Single zone**.

## Add some data

2. Connect from Cloud Shell. gcloud allowlists your Cloud Shell address for a few minutes:

   ```bash
   gcloud sql connect ace-sql --user=postgres
   ```

3. At the `postgres=>` prompt, run:

   ```sql
   CREATE DATABASE shop;
   \c shop
   CREATE TABLE items (id INT PRIMARY KEY, name TEXT);
   INSERT INTO items VALUES (1, 'pen'), (2, 'book'), (3, 'lamp');
   SELECT * FROM items;
   ```

   You'll be asked for the password again after `\c`. The query shows three rows. Type `\q` to leave.

## Back up and restore

4. Take an on-demand backup and list it:

   ```bash
   gcloud sql backups create --instance=ace-sql
   gcloud sql backups list --instance=ace-sql
   ```

   Note the `ID` of the backup with status `SUCCESSFUL`.
5. Connect again (this adds your Cloud Shell address to the allowlist again) and delete a row:

   ```bash
   gcloud sql connect ace-sql --user=postgres
   ```

   ```sql
   \c shop
   DELETE FROM items WHERE id = 3;
   SELECT * FROM items;
   ```

   Two rows remain. Type `\q`.
6. Restore the backup to the same instance. This overwrites all current data in it:

   ```bash
   gcloud sql backups restore BACKUP_ID --restore-instance=ace-sql
   ```

   Confirm with `y`. The instance restarts. Connect again and run `\c shop` and `SELECT * FROM items;`. The `lamp` row is back.

## Estimate and inspect a BigQuery job

7. Dry-run a query on a public dataset:

   ```bash
   bq query --dry_run --use_legacy_sql=false \
     'SELECT name, SUM(number) AS total FROM `bigquery-public-data.usa_names.usa_1910_2013` GROUP BY name ORDER BY total DESC LIMIT 10'
   ```

   The output says the query will process a number of bytes, without running it.
8. Run the same query without `--dry_run`, then inspect the job:

   ```bash
   bq query --use_legacy_sql=false \
     'SELECT name, SUM(number) AS total FROM `bigquery-public-data.usa_names.usa_1910_2013` GROUP BY name ORDER BY total DESC LIMIT 10'
   bq ls -j -n 3
   bq show -j JOB_ID
   ```

   The job shows `SUCCESS` and the bytes processed, which match the dry run. In the console, **BigQuery > Job history** shows the same job.

## Find the instance in Database Center

9. In the console, search for **Database Center** and open it. Find `ace-sql` in the inventory and open its issues. Issues such as no high availability or no deletion protection are expected for a lab instance.

## Check your work

- The deleted row is back after the restore.
- You can state the bytes your BigQuery query processed.

## Clean up

```bash
gcloud sql instances delete ace-sql --quiet
```

Deleting the instance also deletes its automatic and on-demand backups.
