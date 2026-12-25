# Lab: Back up a VM disk on a schedule and restore it in another region

**Goal:** turn an RPO and an RTO into real settings. You attach a snapshot schedule to a VM's disk, take a snapshot now, then act out a regional outage: you build a new disk and VM from the snapshot in a different region and check the data is there. You time the restore, which is your measured RTO for this simple pattern.

**Where and cost:** your `pca-lab` project, in Cloud Shell with a look at the console. About 30 minutes. One `e2-micro` VM with a 10 GB standard disk, a second one for the restore, and a snapshot of a few megabytes. Run for under an hour, this costs a few cents. Snapshots are billed per GB-month of stored data, so delete them at the end.

**Before you start:** watch the lesson "Backup and disaster recovery: RTO, RPO, DR patterns and testing the plan". Continue in the project from the first lab, with the Compute Engine API enabled. This lab uses `us-central1` as the main region and `us-east1` as the recovery region.

## Step 1: Create a VM with some data on it

1. In Cloud Shell, set your variables:

   ```bash
   export PROJECT_ID=$(gcloud config get-value project)
   export REGION=us-central1
   export ZONE=us-central1-a
   export DR_ZONE=us-east1-b
   ```

2. Create a small VM:

   ```bash
   gcloud compute instances create app-vm \
     --zone=$ZONE --machine-type=e2-micro \
     --image-family=debian-12 --image-project=debian-cloud \
     --boot-disk-size=10GB
   ```

   The output is a table with `app-vm` and the status `RUNNING`. The boot disk is also called `app-vm`.

3. Wait a minute for it to boot, then write a file with the current time and read it back:

   ```bash
   gcloud compute ssh app-vm --zone=$ZONE \
     --command='date -u | sudo tee /var/tmp/orders-written-at.txt; sync'
   ```

   The first time, gcloud creates an SSH key: press Enter to accept the defaults. The command prints a UTC date and time. This file is the "data" you protect.

## Step 2: Attach a snapshot schedule

A snapshot schedule is a resource policy. Its frequency sets your RPO: with a daily schedule, you can lose up to a day of writes.

1. Create a daily schedule that keeps snapshots for 7 days and stores them in the `us` multi-region, so they survive the loss of one region:

   ```bash
   gcloud compute resource-policies create snapshot-schedule daily-backup \
     --region=$REGION \
     --max-retention-days=7 \
     --start-time=04:00 \
     --daily-schedule \
     --storage-location=us \
     --on-source-disk-delete=keep-auto-snapshots
   ```

   The command prints `Created [.../resourcePolicies/daily-backup].` The start time is in UTC. `keep-auto-snapshots` keeps the snapshots even if someone deletes the disk, which is what you want from a backup.

2. Attach the schedule to the boot disk:

   ```bash
   gcloud compute disks add-resource-policies app-vm \
     --zone=$ZONE --resource-policies=daily-backup
   ```

3. Check it:

   ```bash
   gcloud compute disks describe app-vm --zone=$ZONE --format="value(resourcePolicies)"
   ```

   The output ends with `resourcePolicies/daily-backup`.

   **UI alternative:** **Compute Engine > Storage > Snapshots > Snapshot schedules** lists `daily-backup` with one disk attached.

## Step 3: Take a snapshot now

The schedule's first snapshot runs at 04:00 UTC. Don't wait for it: take a manual snapshot to the same multi-region.

```bash
gcloud compute disks snapshot app-vm --zone=$ZONE \
  --snapshot-names=app-vm-manual-1 --storage-location=us
```

This takes a minute or two. Then list it:

```bash
gcloud compute snapshots list --format="table(name,status,storageLocations,diskSizeGb)"
```

You see `app-vm-manual-1` with status `READY` and storage location `us`.

## Step 4: Recover in another region and time it

Imagine `us-central1` is unavailable. You restore into `us-east1`. Note the time before you start.

1. Start the clock, then create a disk from the snapshot in the recovery zone and a VM that boots from it:

   ```bash
   START=$(date +%s)
   gcloud compute disks create app-vm-restored \
     --zone=$DR_ZONE --source-snapshot=app-vm-manual-1
   gcloud compute instances create app-vm-dr \
     --zone=$DR_ZONE --machine-type=e2-micro \
     --disk=name=app-vm-restored,boot=yes,auto-delete=yes
   ```

   Both commands print a table: a `READY` disk and a `RUNNING` VM in `us-east1-b`.

2. Check the data and stop the clock:

   ```bash
   gcloud compute ssh app-vm-dr --zone=$DR_ZONE --command='cat /var/tmp/orders-written-at.txt'
   echo "Restore took $(( $(date +%s) - START )) seconds"
   ```

   If SSH is refused, the VM is still booting: wait 30 seconds and try again (the wait counts in your RTO). The file shows the same time as in step 1, so nothing written before the snapshot was lost. The second line is your measured recovery time, usually two to four minutes.

3. Write down three lines for your notes: the RPO this schedule gives (up to 24 hours), the RTO you measured, and one change that would lower each (more frequent snapshots or asynchronous disk replication for RPO; a ready instance template and automation for RTO).

## Check your work

- `gcloud compute resource-policies list` shows `daily-backup`, and the `app-vm` disk lists it.
- `app-vm-manual-1` is `READY` in storage location `us`.
- `app-vm-dr` in `us-east1-b` has the file from the original VM.
- You have a written RPO and a measured RTO.

## Clean up

Delete everything; snapshots and disks keep costing money until you do.

```bash
gcloud compute instances delete app-vm-dr --zone=$DR_ZONE --quiet
gcloud compute instances delete app-vm --zone=$ZONE --quiet
gcloud compute snapshots delete app-vm-manual-1 --quiet
gcloud compute resource-policies delete daily-backup --region=$REGION --quiet
```

Deleting `app-vm` also deletes its boot disk, and the schedule stops with it. If the schedule already took a snapshot (its name starts with `app-vm-`), list snapshots again and delete it too:

```bash
gcloud compute snapshots list --format="value(name)"
```

## Troubleshooting

- **`The resource policy ... is in use` when you delete it.** A disk still has it attached. Delete the VM first, or run `gcloud compute disks remove-resource-policies app-vm --zone=$ZONE --resource-policies=daily-backup`.
- **SSH times out.** The default network needs a firewall rule that allows SSH (`default-allow-ssh`). If your project has no default network rules, use **SSH** in the console's VM list, which goes through Identity-Aware Proxy, or create the rule.
- **`ZONE_RESOURCE_POOL_EXHAUSTED` in `us-east1-b`.** Try another zone in the same region, for example `us-east1-c`.
- **The file is missing on `app-vm-dr`.** Check that you wrote it before step 3: the snapshot holds only what was on the disk when it was taken. `sync` in step 1 flushes the write to disk first.
