# Lab: Move data between buckets with a scheduled Storage Transfer Service job

**Goal:** plan a data move with a managed service instead of a script. You create a Storage Transfer Service job that copies only one prefix from a source bucket to a bucket in another region, run it, check the result, then add new files and run it again to see that only the changes move. You finish by setting a daily schedule, the way a team keeps a copy in sync during a migration.

**Where and cost:** your `pca-lab` project, in Cloud Shell and the console. About 25 minutes. Storage Transfer Service has no charge for transfers between Cloud Storage buckets. You pay for a few kilobytes of storage and network transfer between US regions, which rounds to zero. Delete the job and buckets at the end.

**Before you start:** watch the lesson "Moving data: Storage Transfer Service, Transfer Appliance, Database Migration Service and Datastream". Continue in the project from the first lab. Your user account is an Owner of the project.

## Step 1: Create two buckets and some data

1. Set names. Bucket names are global, so they include your project id:

   ```bash
   export PROJECT_ID=$(gcloud config get-value project)
   export SRC=${PROJECT_ID}-sts-src
   export DST=${PROJECT_ID}-sts-dst
   ```

2. Create a source bucket in `us-central1` and a destination in `us-east1`:

   ```bash
   gcloud storage buckets create gs://$SRC --location=us-central1 --uniform-bucket-level-access
   gcloud storage buckets create gs://$DST --location=us-east1 --uniform-bucket-level-access
   ```

3. Add files under two prefixes. Only `orders/` should move:

   ```bash
   mkdir -p sts-demo/orders sts-demo/scratch
   for i in 1 2 3; do echo "order $i" > sts-demo/orders/order-$i.csv; done
   echo "temp" > sts-demo/scratch/tmp.txt
   gcloud storage cp -r sts-demo/orders sts-demo/scratch gs://$SRC/
   gcloud storage ls -r gs://$SRC/**
   ```

   The list shows three files under `orders/` and one under `scratch/`.

## Step 2: Give Storage Transfer Service access

The service uses its own Google-managed service account to read the source and write the destination. One command enables the API and grants the roles it needs in this project:

```bash
gcloud services enable storagetransfer.googleapis.com
gcloud transfer authorize --add-missing
```

The second command lists the roles it granted to your account and to the Storage Transfer service agent. In production you would grant narrower roles on the two buckets only; the command's help links to the list.

## Step 3: Create and run a filtered job

1. Create a job that copies only the `orders/` prefix, overwrites a destination object only when it differs, and runs at once:

   ```bash
   gcloud transfer jobs create gs://$SRC gs://$DST \
     --name=orders-sync \
     --description="Copy orders to us-east1" \
     --include-prefixes=orders/ \
     --overwrite-when=different \
     --no-async
   ```

   `--no-async` waits for the first run to finish. The output ends with the job's details, and the job name starts with `transferJobs/orders-sync`.

2. Check what arrived:

   ```bash
   gcloud storage ls -r gs://$DST/**
   ```

   You see the three `orders/` files and no `scratch/` file.

3. Look at the run's counters:

   ```bash
   gcloud transfer operations list --job-names=orders-sync --limit=1
   ```

   The latest operation shows status `SUCCESS`. In the console, open **Storage Transfer Service > Transfer jobs > orders-sync** to see the same run with objects found, copied and skipped.

## Step 4: Change the source and run again

1. Add a new order and change an existing one:

   ```bash
   echo "order 4" > sts-demo/orders/order-4.csv
   echo "order 1 corrected" > sts-demo/orders/order-1.csv
   gcloud storage cp sts-demo/orders/order-4.csv sts-demo/orders/order-1.csv gs://$SRC/orders/
   ```

2. Run the job again and wait for it:

   ```bash
   gcloud transfer jobs run orders-sync --no-async
   gcloud storage cat gs://$DST/orders/order-1.csv
   ```

   The file now says `order 1 corrected`. In the job's run history in the console, the second run copied two objects and skipped the two that didn't change. This incremental behaviour is what makes repeated syncs cheap before a cutover.

## Step 5: Put the job on a schedule

Make the job repeat every day, the usual pattern while a migration is in progress:

```bash
gcloud transfer jobs update orders-sync --schedule-repeats-every=1d \
  --schedule-starts=$(date -u -d tomorrow +%Y-%m-%dT02:00:00+00:00)
gcloud transfer jobs describe orders-sync --format="yaml(schedule)"
```

The output shows a `schedule` with a start date tomorrow and `repeatInterval: 86400s`.

Write down for your notes when you would choose something else: Transfer Appliance when the network is too slow for the data volume, Database Migration Service or Datastream for databases, and `gcloud storage rsync` for a small one-off copy.

## Check your work

- The destination bucket holds only the `orders/` files, including `order-4.csv`.
- `gcloud storage cat gs://DST/orders/order-1.csv` prints `order 1 corrected`.
- `gcloud transfer jobs describe orders-sync` shows a daily schedule.

## Clean up

Delete the job, both buckets and the local files:

```bash
gcloud transfer jobs delete orders-sync
gcloud storage rm -r gs://$SRC gs://$DST
rm -rf sts-demo
```

## Troubleshooting

- **`PERMISSION_DENIED` when the job runs, naming a `storage-transfer-service` account.** The service agent can't read the source or write the destination. Run `gcloud transfer authorize --add-missing` again and wait a minute.
- **The `date -u -d tomorrow` part fails.** That syntax is for Linux, which Cloud Shell runs. On macOS, type the date by hand, for example `2026-12-26T02:00:00+00:00`.
- **The job copied `scratch/` too.** Check that `--include-prefixes=orders/` has no space after the `=`.
