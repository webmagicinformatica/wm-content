# Lab: Run a VM as its own service account, without keys

**Goal**: create a service account with one narrow role, run a VM as that identity, prove what it can and can't do, and use the same identity from Cloud Shell through impersonation, all without a single downloaded key.

**Where and cost**: your lab project, in Cloud Shell and the console. About 25 minutes. The e2-micro VM costs a fraction of a cent an hour (free-tier eligible in `us-central1`), and the bucket holds one tiny file. Delete the VM at the end.

**Before you start**

- Continue in Cloud Shell with your lab project, and check `echo $PROJECT_ID $ZONE`.
- Set two variables you'll use throughout:

  ```bash
  export SA=app-sa@$PROJECT_ID.iam.gserviceaccount.com
  export ME=$(gcloud config get-value account)
  ```

- This lab uses the project's `default` network and its `default-allow-ssh` firewall rule. If your project has no `default` network (some organisations turn it off), create the VM in Lab 04-1's way instead, through IAP.

## Create the service account and grant one role

1. Create it:

   ```bash
   gcloud iam service-accounts create app-sa --display-name="App service account"
   ```

2. Grant it read-only access to objects in the project's buckets:

   ```bash
   gcloud projects add-iam-policy-binding $PROJECT_ID \
     --member="serviceAccount:$SA" --role="roles/storage.objectViewer" --condition=None
   ```

   The updated policy now includes `roles/storage.objectViewer` for `app-sa`.
3. In the console, **IAM & Admin > Service Accounts** lists `app-sa`. Its **Keys** tab is empty, and it stays that way.

## Create a bucket and a file

```bash
gcloud storage buckets create gs://$PROJECT_ID-sa-lab --location=$REGION --uniform-bucket-level-access
echo "Hello from the lab bucket" > hello.txt
gcloud storage cp hello.txt gs://$PROJECT_ID-sa-lab/
```

The last command reports one file copied.

## Run a VM as app-sa

1. Create a small VM that runs as `app-sa`:

   ```bash
   gcloud compute instances create sa-vm --zone=$ZONE --machine-type=e2-micro \
     --image-family=debian-12 --image-project=debian-cloud \
     --service-account=$SA --scopes=cloud-platform
   ```

   The output lists `sa-vm` with status `RUNNING`. The `cloud-platform` scope lets IAM alone decide what the VM can do; the scope doesn't add access.
2. In the console, **Compute Engine > VM instances > sa-vm** shows `app-sa` under **API and identity management**.

## Test what the VM can do

1. Connect:

   ```bash
   gcloud compute ssh sa-vm --zone=$ZONE
   ```

   The first time, gcloud creates an SSH key for you; press Enter at the passphrase prompts. You land in a shell on the VM.
2. Ask the metadata server which identity the VM uses:

   ```bash
   curl -s -H "Metadata-Flavor: Google" \
     http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/email
   ```

   It prints `app-sa@gcf-lab-ab.iam.gserviceaccount.com`. Tools on the VM get short-lived tokens for this identity from the same server, so no key file is ever needed.
3. List and read the bucket. Replace `gcf-lab-ab` with your project ID:

   ```bash
   gcloud storage ls gs://gcf-lab-ab-sa-lab/
   gcloud storage cat gs://gcf-lab-ab-sa-lab/hello.txt
   ```

   The file name is listed and `Hello from the lab bucket` is printed.
4. Try something the role doesn't allow:

   ```bash
   gcloud storage buckets create gs://gcf-lab-ab-not-allowed --location=us-central1
   ```

   It fails with HTTP 403 and a message that `app-sa` doesn't have `storage.buckets.create` access. That's least privilege working.
5. Type `exit` to return to Cloud Shell.

## Use app-sa from Cloud Shell by impersonation

1. Allow yourself to create tokens for `app-sa`:

   ```bash
   gcloud iam service-accounts add-iam-policy-binding $SA \
     --member="user:$ME" --role="roles/iam.serviceAccountTokenCreator"
   ```

2. Repeat the read as `app-sa`:

   ```bash
   gcloud storage cat gs://$PROJECT_ID-sa-lab/hello.txt --impersonate-service-account=$SA
   ```

   gcloud warns that it's impersonating `app-sa`, then prints the file. If you get a permission error, wait a minute for the new grant to take effect and try again.
3. Check there are no keys to leak:

   ```bash
   gcloud iam service-accounts keys list --iam-account=$SA --managed-by=user
   ```

   It prints `Listed 0 items.` Google-managed keys exist behind the scenes and rotate automatically, but no one can download them.

## Check your work

- From the VM and through impersonation, `gcloud storage cat` printed the file.
- Creating a bucket as `app-sa` failed with a 403.
- `gcloud iam service-accounts keys list --iam-account=$SA --managed-by=user` lists no user-managed keys.

## Clean up

Delete the VM and the bucket:

```bash
gcloud compute instances delete sa-vm --zone=$ZONE --quiet
gcloud storage rm --recursive gs://$PROJECT_ID-sa-lab
```

Keep `app-sa`, its Storage Object Viewer role and your Token Creator grant: later labs use them. Keep the lab project for the next lab; the last lab deletes it.
