# Lab: Encrypt a bucket with your own key and use service account impersonation

**Goal:** protect data with a customer-managed encryption key (CMEK) from Cloud KMS, then access it through a least-privilege service account using impersonation instead of a key file.

**Where and cost:** your `pca-lab` project, in Cloud Shell. About 30 minutes. A Cloud KMS key version costs a few cents a month until it's destroyed; the bucket and service account cost nothing here.

**Before you start:** continue in the project and region (`us-central1`) from the earlier labs. Set variables:

```bash
export PROJECT=$(gcloud config get-value project)
export BUCKET=pca-cmek-$PROJECT
export KEY=projects/$PROJECT/locations/us-central1/keyRings/pca-ring/cryptoKeys/bucket-key
gcloud services enable cloudkms.googleapis.com storage.googleapis.com
```

## Create a key with rotation

1. Create a key ring and a symmetric encryption key that rotates every 90 days:

   ```bash
   gcloud kms keyrings create pca-ring --location=us-central1
   gcloud kms keys create bucket-key \
     --keyring=pca-ring --location=us-central1 \
     --purpose=encryption \
     --rotation-period=90d \
     --next-rotation-time=$(date -u -d "+90 days" +%Y-%m-%dT%H:%M:%SZ)
   ```

   In the console, **Security > Key Management > pca-ring > bucket-key** shows the key with a rotation period of 90 days.

## Let Cloud Storage use the key

2. Cloud Storage encrypts objects through its own service agent. Find its email:

   ```bash
   export GCS_SA=$(gcloud storage service-agent --project=$PROJECT)
   echo $GCS_SA
   ```

3. Grant it the encrypter/decrypter role on this key only:

   ```bash
   gcloud kms keys add-iam-policy-binding bucket-key \
     --keyring=pca-ring --location=us-central1 \
     --member=serviceAccount:$GCS_SA \
     --role=roles/cloudkms.cryptoKeyEncrypterDecrypter
   ```

## Create the encrypted bucket

4. Create a bucket with your key as its default encryption key, and upload a file:

   ```bash
   gcloud storage buckets create gs://$BUCKET \
     --location=us-central1 --uniform-bucket-level-access \
     --default-encryption-key=$KEY
   echo "patient-free test data" > report.txt
   gcloud storage cp report.txt gs://$BUCKET/
   ```

5. Check which key protects the object:

   ```bash
   gcloud storage objects describe gs://$BUCKET/report.txt | grep -i kms
   ```

   The `kms_key` line shows your key's path, followed by `/cryptoKeyVersions/1`.

## Use a least-privilege service account

6. Create a service account that can only read objects in this bucket:

   ```bash
   gcloud iam service-accounts create reader-sa --display-name="Bucket reader"
   export READER=reader-sa@$PROJECT.iam.gserviceaccount.com
   gcloud storage buckets add-iam-policy-binding gs://$BUCKET \
     --member=serviceAccount:$READER --role=roles/storage.objectViewer
   ```

7. Allow yourself to impersonate it (no key file is created):

   ```bash
   gcloud iam service-accounts add-iam-policy-binding $READER \
     --member=user:$(gcloud config get-value account) \
     --role=roles/iam.serviceAccountTokenCreator
   ```

   IAM changes can take a minute or two to apply.

## Test read and write as the service account

8. Read the object as `reader-sa`:

   ```bash
   gcloud storage cat gs://$BUCKET/report.txt --impersonate-service-account=$READER
   ```

   It prints `patient-free test data`, with a warning that impersonation is in use. If you get a permission error, wait a minute and retry.
9. Try to write as `reader-sa`:

   ```bash
   echo "new" > new.txt
   gcloud storage cp new.txt gs://$BUCKET/ --impersonate-service-account=$READER
   ```

   It fails with a `403` error: the account has no permission to create objects. Notice that `reader-sa` never needed a role on the key: the Cloud Storage service agent decrypts for it.

## Check your work

- `gcloud storage objects describe` shows your Cloud KMS key as the object's `kms_key`.
- Reading as `reader-sa` works, and writing as `reader-sa` is denied.

## Clean up

```bash
gcloud storage rm --recursive gs://$BUCKET/**
gcloud storage buckets delete gs://$BUCKET
gcloud iam service-accounts delete $READER --quiet
gcloud kms keys update bucket-key --keyring=pca-ring --location=us-central1 --remove-rotation-schedule
gcloud kms keys versions destroy 1 --key=bucket-key --keyring=pca-ring --location=us-central1
rm -f report.txt new.txt
```

Key rings and keys can't be deleted in Cloud KMS. Removing the rotation schedule stops new versions being created. Destroying the key version schedules it for destruction after a waiting period (30 days by default) and it is billed until then; after that, a key with no enabled versions doesn't cost anything.
