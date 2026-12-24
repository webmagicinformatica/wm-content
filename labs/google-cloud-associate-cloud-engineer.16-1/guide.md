# Lab: Create a custom role, a least-privilege service account and use impersonation

**Goal:** build a least-privilege setup: a custom role, a service account that holds only that role, and impersonation instead of keys, then test and explain the access.

**Where and cost:** your `ace-lab` project, in Cloud Shell and the console. About 25 minutes. Nothing here costs money apart from a tiny object in a bucket.

**Before you start:** use the project from the first lab. Replace `PROJECT_ID` with your project ID and `BUCKET` with a globally unique name, for example `PROJECT_ID-ace-iam`.

## Create the custom role

1. Write the role definition and create it:

   ```bash
   cat > role.yaml <<'YAML'
   title: ACE Bucket Reader
   description: List buckets and read objects
   stage: GA
   includedPermissions:
   - storage.buckets.list
   - storage.objects.get
   - storage.objects.list
   YAML
   gcloud iam roles create aceBucketReader --project=PROJECT_ID --file=role.yaml
   ```

   The role appears in **IAM & Admin > Roles** as **ACE Bucket Reader** with the type **Custom**.

## Create the service account

2. Create the service account and grant it the role on the project:

   ```bash
   gcloud iam service-accounts create ace-reader --display-name="ACE reader"
   gcloud projects add-iam-policy-binding PROJECT_ID \
     --member="serviceAccount:ace-reader@PROJECT_ID.iam.gserviceaccount.com" \
     --role="projects/PROJECT_ID/roles/aceBucketReader"
   ```

3. Let your own account impersonate this one service account only:

   ```bash
   gcloud iam service-accounts add-iam-policy-binding \
     ace-reader@PROJECT_ID.iam.gserviceaccount.com \
     --member="user:$(gcloud config get-value account)" \
     --role=roles/iam.serviceAccountTokenCreator
   ```

## Test with impersonation

4. Create a bucket with one object, then list it as the service account:

   ```bash
   gcloud storage buckets create gs://BUCKET --location=us-central1
   echo "hello" > note.txt
   gcloud storage cp note.txt gs://BUCKET/
   gcloud storage ls gs://BUCKET \
     --impersonate-service-account=ace-reader@PROJECT_ID.iam.gserviceaccount.com
   ```

   gcloud warns that it's impersonating, then lists `gs://BUCKET/note.txt`. Role changes can take a minute or two; retry if you get a permission error at first.
5. Try to delete the object as the service account:

   ```bash
   gcloud storage rm gs://BUCKET/note.txt \
     --impersonate-service-account=ace-reader@PROJECT_ID.iam.gserviceaccount.com
   ```

   It fails with `403` and a message that the service account lacks `storage.objects.delete`.

## Explain the result

6. In the console, go to **IAM & Admin > Policy Troubleshooter**.
   - Principal: `ace-reader@PROJECT_ID.iam.gserviceaccount.com`.
   - Resource: `//storage.googleapis.com/projects/_/buckets/BUCKET`.
   - Permission: `storage.objects.list`. Select **Add another pair** and enter the same principal and bucket with `storage.objects.delete`.
   - Select **Check access**. The result shows access granted for `list` through the custom role binding, and not granted for `delete`.
7. Print the project policy as a table:

   ```bash
   gcloud projects get-iam-policy PROJECT_ID \
     --flatten="bindings[].members" \
     --format="table(bindings.role,bindings.members)"
   ```

   Find the custom role with `serviceAccount:ace-reader@...` as its member.

## Check your work

- Listing works and deleting fails while impersonating `ace-reader`.
- Policy Troubleshooter explains both results.

## Clean up

```bash
gcloud projects remove-iam-policy-binding PROJECT_ID \
  --member="serviceAccount:ace-reader@PROJECT_ID.iam.gserviceaccount.com" \
  --role="projects/PROJECT_ID/roles/aceBucketReader"
gcloud iam service-accounts delete ace-reader@PROJECT_ID.iam.gserviceaccount.com --quiet
gcloud iam roles delete aceBucketReader --project=PROJECT_ID
gcloud storage rm -r gs://BUCKET
```

Deleting the service account also removes the Token Creator binding on it. A deleted custom role can be restored for a period before it is removed permanently, and its ID can't be reused until then.
