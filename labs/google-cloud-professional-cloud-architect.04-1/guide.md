# Lab: Design a bucket for retention, lifecycle and recovery

**Goal:** create a Cloud Storage bucket that protects data the way an architect would design it: no public access, versioning to recover overwrites, lifecycle rules to cut cost, and a retention policy that blocks deletion.

**Where and cost:** your `pca-lab` project, in Cloud Shell. About 25 minutes. A few small files cost almost nothing; soft-deleted copies are kept for 7 days at the same tiny cost.

**Before you start:** continue in the project from the earlier labs. Set a bucket name that's unique worldwide:

```bash
export BUCKET=pca-lab-data-$(gcloud config get-value project)
echo $BUCKET
```

## Create a locked-down bucket

1. Create a regional bucket with uniform bucket-level access and public access prevention:

   ```bash
   gcloud storage buckets create gs://$BUCKET \
     --location=us-central1 \
     --uniform-bucket-level-access \
     --public-access-prevention
   ```

   In the console, **Cloud Storage > Buckets > your bucket > Permissions** shows **Public access: Not public** and **Access control: Uniform**.

## Turn on versioning and check soft delete

2. Turn on object versioning:

   ```bash
   gcloud storage buckets update gs://$BUCKET --versioning
   ```

3. Describe the bucket:

   ```bash
   gcloud storage buckets describe gs://$BUCKET \
     --format="yaml(versioning_enabled,soft_delete_policy)"
   ```

   You'll see `versioning_enabled: true` and a soft delete policy with a retention of `604800` seconds: 7 days, the default.

## Add lifecycle rules

4. Create a lifecycle file. It moves Standard objects to Nearline after 30 days and Nearline objects to Coldline after 90 days, and deletes old (noncurrent) versions 30 days after they're replaced:

   ```bash
   cat > lifecycle.json <<'JSON'
   {
     "rule": [
       {"action": {"type": "SetStorageClass", "storageClass": "NEARLINE"},
        "condition": {"age": 30, "matchesStorageClass": ["STANDARD"]}},
       {"action": {"type": "SetStorageClass", "storageClass": "COLDLINE"},
        "condition": {"age": 90, "matchesStorageClass": ["NEARLINE"]}},
       {"action": {"type": "Delete"},
        "condition": {"daysSinceNoncurrentTime": 30, "isLive": false}}
     ]
   }
   JSON
   gcloud storage buckets update gs://$BUCKET --lifecycle-file=lifecycle.json
   ```

   The bucket's **Lifecycle** tab in the console lists the three rules.

## Recover an overwritten file

5. Upload a file, overwrite it, then delete it:

   ```bash
   echo "version one" > notes.txt
   gcloud storage cp notes.txt gs://$BUCKET/
   echo "version two" > notes.txt
   gcloud storage cp notes.txt gs://$BUCKET/
   gcloud storage rm gs://$BUCKET/notes.txt
   ```

6. List every version:

   ```bash
   gcloud storage ls --all-versions gs://$BUCKET/notes.txt
   ```

   You'll see two lines ending in `#` and a generation number. Both are noncurrent now.
7. Restore the first version by copying it over the live name (use the first generation number from the list):

   ```bash
   gcloud storage cp gs://$BUCKET/notes.txt#GENERATION gs://$BUCKET/notes.txt
   gcloud storage cat gs://$BUCKET/notes.txt
   ```

   It prints `version one`.

## Block deletion with a retention policy

8. A bucket can't have versioning and a retention policy at the same time, so turn versioning off, then set a 1-day retention policy. Don't lock it:

   ```bash
   gcloud storage buckets update gs://$BUCKET --no-versioning
   gcloud storage buckets update gs://$BUCKET --retention-period=1d
   ```

9. Try to delete the file:

   ```bash
   gcloud storage rm gs://$BUCKET/notes.txt
   ```

   It fails with an error saying the object is under retention. That's the policy working.

## Check your work

```bash
gcloud storage buckets describe gs://$BUCKET \
  --format="yaml(lifecycle_config,retention_policy)"
```

It shows the three lifecycle rules and a retention period of `86400` seconds, and you restored an overwritten version in step 7.

## Clean up

An unlocked retention policy can be removed at any time. Remove it, then delete the objects (including old versions) and the bucket:

```bash
gcloud storage buckets update gs://$BUCKET --clear-retention-period
gcloud storage rm --recursive --all-versions gs://$BUCKET/**
gcloud storage buckets delete gs://$BUCKET
rm -f lifecycle.json notes.txt
```
