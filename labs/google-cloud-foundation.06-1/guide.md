# Lab: Secure a bucket, add versioning and lifecycle rules, and share an object with a signed URL

**Goal**: create a private bucket that can never be made public, keep old versions of objects, let lifecycle rules tidy them up, restore a deleted file, and share one object for 10 minutes with a signed URL.

**Where and cost**: your lab project, in Cloud Shell and the Google Cloud console. About 25 minutes. A bucket with two tiny files costs a fraction of a cent; it is well inside the Cloud Storage free tier.

**Before you start**

- Open Cloud Shell and run `echo $PROJECT_ID $REGION`. You should see your project ID and `us-central1`.
- You need the service account `app-sa` from the IAM lab. Check it exists with `gcloud iam service-accounts list`; the list shows `app-sa@<your project>.iam.gserviceaccount.com`.
- The bucket in this guide is `$PROJECT_ID-secure`. Bucket names are global, and your project ID makes it unique.

## 1. Create a locked-down bucket

1. In the console, open **Cloud Storage > Buckets** and choose **Create**.
2. **Name**: your project ID followed by `-secure`, for example `gcf-lab-ab-secure`. Choose **Continue**.
3. **Location type**: Region. **Location**: `us-central1 (Iowa)`. **Storage class**: Standard.
4. Under **Choose how to control access to objects**, keep **Enforce public access prevention on this bucket** ticked and **Access control** set to **Uniform**.
5. Leave the protection options as they are for now and choose **Create**. If a dialog asks you to confirm that public access will be prevented, choose **Confirm**.

The same in Cloud Shell:

```bash
gcloud storage buckets create gs://$PROJECT_ID-secure --location=us-central1 \
  --uniform-bucket-level-access --public-access-prevention
```

The command prints `Creating gs://gcf-lab-ab-secure/...` and returns to the prompt. Uniform bucket-level access means only IAM controls who can read objects; there are no per-object ACLs. Public access prevention means nobody can grant access to `allUsers`, even by mistake.

## 2. Turn on versioning and upload a file twice

```bash
gcloud storage buckets update gs://$PROJECT_ID-secure --versioning
echo "Quarterly report, draft one" > report.txt
gcloud storage cp report.txt gs://$PROJECT_ID-secure/
echo "Quarterly report, draft two" > report.txt
gcloud storage cp report.txt gs://$PROJECT_ID-secure/
gcloud storage ls --all-versions gs://$PROJECT_ID-secure/report.txt
```

The update prints `Updating gs://gcf-lab-ab-secure/...`. Each copy prints `Copying file://report.txt`. The last command lists two lines, both `gs://.../report.txt#` followed by a long number. That number is the **generation**: each version has its own. The higher number is the live version, "draft two"; the other is now a **noncurrent** version.

In the console, open the bucket, choose `report.txt` and look at the **Version history** tab to see both.

## 3. Add lifecycle rules

Create a file with two rules: move objects to Nearline after 30 days, and delete noncurrent versions 7 days after they stop being live.

```bash
cat > lifecycle.json <<'JSON'
{
  "rule": [
    {
      "action": {"type": "SetStorageClass", "storageClass": "NEARLINE"},
      "condition": {"age": 30, "matchesStorageClass": ["STANDARD"]}
    },
    {
      "action": {"type": "Delete"},
      "condition": {"daysSinceNoncurrentTime": 7}
    }
  ]
}
JSON
gcloud storage buckets update gs://$PROJECT_ID-secure --lifecycle-file=lifecycle.json
gcloud storage buckets describe gs://$PROJECT_ID-secure
```

The describe output is a list of settings. Look for `lifecycle_config` with your two rules, `versioning_enabled: true`, `public_access_prevention: enforced` and `uniform_bucket_level_access: true`.

In the console, the bucket's **Lifecycle** tab shows the same two rules: "Set to Nearline" and "Delete object".

## 4. Delete the live object and restore it

1. Delete the file, then list all versions again:

   ```bash
   gcloud storage rm gs://$PROJECT_ID-secure/report.txt
   gcloud storage ls gs://$PROJECT_ID-secure/
   gcloud storage ls --all-versions gs://$PROJECT_ID-secure/report.txt
   ```

   The plain `ls` prints nothing: there is no live object. The `--all-versions` list still shows both generations, because with versioning on, a delete only makes the live version noncurrent.
2. Copy the newest generation back on top of the live name. Replace the number with the higher generation from your list:

   ```bash
   gcloud storage cp gs://$PROJECT_ID-secure/report.txt#1766570000000000 \
     gs://$PROJECT_ID-secure/report.txt
   gcloud storage cat gs://$PROJECT_ID-secure/report.txt
   ```

   `cat` prints `Quarterly report, draft two`. The object is live again. In the console, the **Version history** tab offers the same with **Restore** next to a version.
3. Check the soft delete policy, which is a second safety net for objects that are deleted for good:

   ```bash
   gcloud storage buckets describe gs://$PROJECT_ID-secure --format="yaml(soft_delete_policy)"
   ```

   It shows `retentionDurationSeconds: '604800'`, which is 7 days, the default for new buckets. In the console it's on the bucket's **Protection** tab under **Soft delete policy**.

## 5. Share the file with a signed URL

A signed URL lets someone download one object for a short time without a Google account. You sign it as `app-sa`, using impersonation, so you never create a key file.

1. Turn on the API that signs on behalf of service accounts, give yourself the Token Creator role on `app-sa` (you may already have it from the IAM lab; running it again is harmless), and let `app-sa` read this bucket:

   ```bash
   gcloud services enable iamcredentials.googleapis.com
   SA=app-sa@$PROJECT_ID.iam.gserviceaccount.com
   gcloud iam service-accounts add-iam-policy-binding $SA \
     --member="user:$(gcloud config get-value account)" \
     --role=roles/iam.serviceAccountTokenCreator
   gcloud storage buckets add-iam-policy-binding gs://$PROJECT_ID-secure \
     --member="serviceAccount:$SA" --role=roles/storage.objectViewer
   ```

   Each binding command prints the updated policy, which includes your new role.
2. Create a URL valid for 10 minutes:

   ```bash
   gcloud storage sign-url gs://$PROJECT_ID-secure/report.txt \
     --duration=10m --impersonate-service-account=$SA
   ```

   You see a warning that gcloud is impersonating `app-sa`, then the object name, the expiry time and a long `https://storage.googleapis.com/...` URL. If you get a permission error, wait a minute for the role to take effect and try again.
3. Copy the whole URL and open it in a private (incognito) browser window, where you're not signed in. The browser shows or downloads `Quarterly report, draft two`.
4. Wait 10 minutes and reload the page. You now get an XML error saying the request has expired.

## Check your work

- The signed URL downloaded the file in a private window without signing in, and stopped working after 10 minutes.
- `gcloud storage buckets describe gs://$PROJECT_ID-secure` shows `versioning_enabled: true` and two lifecycle rules.
- `gcloud storage cat gs://$PROJECT_ID-secure/report.txt` prints the restored file, so the object is live.

## Clean up

Delete every object, including noncurrent versions, and then the bucket:

```bash
gcloud storage rm --recursive gs://$PROJECT_ID-secure
rm -f report.txt lifecycle.json
```

`--recursive` on a bucket removes all versions and then the bucket itself. Soft delete may keep deleted data for its retention period at a tiny cost before it is removed for good. Keep `app-sa` and the lab project for the next lab; the last lab deletes the project.
