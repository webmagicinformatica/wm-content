# Lab: Encrypt data with your own key and switch it off

**Goal:** see that Google Cloud encrypts data at rest by default, then protect a Cloud Storage bucket with a customer-managed encryption key (CMEK) in Cloud KMS, and prove that disabling the key makes the data unreadable.

**Where and cost:** your own Google Cloud project with the free trial or billing, using Cloud Shell and the Google Cloud console. A Cloud KMS software key version costs about US$0.06 a month while it is enabled, disabled or scheduled for destruction, and nothing once it is destroyed; a tiny file in Cloud Storage costs almost nothing. Expect a few rupees at most. About 30 minutes.

**Before you start**

- Use the trial project and `cdl-labs` budget from the lab "Use pre-trained AI APIs for images and text". If you don't have them yet, follow its **Create a project and a budget** steps first.
- Do the clean-up at the end: a key version is billed until it is actually destroyed. This lab creates the key with a one-day destruction wait so that billing stops sooner.
- Key rings and keys can't be deleted in Cloud KMS, only their versions. This is by design, so a key name can never be reused by mistake.

## Set up

Open Cloud Shell and set a few variables. Bucket names must be unique worldwide, so the project ID is part of the name:

```bash
PROJECT_ID=$(gcloud config get-value project)
BUCKET=gs://${PROJECT_ID}-cdl-cmek
KEY=projects/${PROJECT_ID}/locations/us-central1/keyRings/cdl-ring/cryptoKeys/cdl-key
gcloud services enable cloudkms.googleapis.com storage.googleapis.com
```

## See default encryption

1. Create an ordinary bucket and upload a file:

   ```bash
   gcloud storage buckets create gs://${PROJECT_ID}-cdl-default --location=us-central1
   echo "Quarterly forecast: draft" > forecast.txt
   gcloud storage cp forecast.txt gs://${PROJECT_ID}-cdl-default/
   ```

2. In the console, open **Cloud Storage** > **Buckets** > `…-cdl-default` > **Configuration**. Under **Encryption type** you see **Google-managed encryption key**. You did nothing, and the data is still encrypted at rest.

## Create your own key

```bash
gcloud kms keyrings create cdl-ring --location=us-central1
gcloud kms keys create cdl-key --keyring=cdl-ring --location=us-central1 --purpose=encryption \
  --destroy-scheduled-duration=1d
```

In the console, open **Security** > **Key Management**, select `cdl-ring` and `cdl-key`, and note version `1` with state **Enabled**.

## Let Cloud Storage use the key

Cloud Storage uses its own service account (a **service agent**) to encrypt and decrypt with your key. Give it permission on this key only:

```bash
gcloud storage service-agent --project=${PROJECT_ID} --authorize-cmek=${KEY}
```

## Create a bucket protected by your key

```bash
gcloud storage buckets create ${BUCKET} --location=us-central1 --default-encryption-key=${KEY}
gcloud storage cp forecast.txt ${BUCKET}/
gcloud storage objects describe ${BUCKET}/forecast.txt --format="value(kms_key)"
```

The last command prints the key path ending in `cryptoKeys/cdl-key/cryptoKeyVersions/1`. On the bucket's **Configuration** tab in the console, **Encryption type** now shows **Customer-managed encryption key**.

Read the file back:

```bash
gcloud storage cat ${BUCKET}/forecast.txt
```

You see `Quarterly forecast: draft`.

## Switch the key off

```bash
gcloud kms keys versions disable 1 --key=cdl-key --keyring=cdl-ring --location=us-central1
```

Wait a minute, then try to read the file again:

```bash
gcloud storage cat ${BUCKET}/forecast.txt
```

This time it fails with an error that mentions the Cloud KMS key or key version being disabled. The change usually reaches Cloud Storage within a few minutes; if the read still works, wait and retry. The data still exists, but nobody, including Google, can decrypt it until you turn the key back on. That control is why regulated companies choose CMEK.

Turn it back on and read the file again:

```bash
gcloud kms keys versions enable 1 --key=cdl-key --keyring=cdl-ring --location=us-central1
gcloud storage cat ${BUCKET}/forecast.txt
```

## Write three lines

1. What Google does by default for data at rest, and what extra control CMEK gives the customer.
2. Who is responsible for what in this lab under the shared responsibility model (Google: encryption and the KMS service; you: who can use the key and when it is switched off).
3. One risk of CMEK: if the key is destroyed, the data is lost for good.

## Check your work

You saw default encryption, created a key, made a CMEK bucket, read the file, saw the read fail with the key disabled, re-enabled it and wrote the three lines.

## Clean up

Delete both buckets and their files, destroy the key version, and remove the local file:

```bash
gcloud storage rm -r ${BUCKET} gs://${PROJECT_ID}-cdl-default
gcloud kms keys versions destroy 1 --key=cdl-key --keyring=cdl-ring --location=us-central1
rm forecast.txt
```

The version is **scheduled for destruction** and is destroyed after the one-day wait you set when creating the key (without that setting the wait is 30 days). It is still billed until then, a fraction of US$0.06, and nothing after. The key ring and key names stay in the project at no cost.

## Troubleshooting

- **"Permission denied … cloudkms.cryptoKeyVersions.useToEncrypt" when creating the CMEK bucket:** the `service-agent --authorize-cmek` step didn't run or ran in another project. Run it again with the same `KEY` path.
- **The bucket name is already taken:** add a short suffix, for example `BUCKET=gs://${PROJECT_ID}-cdl-cmek-2`.
- **The read still works after disabling:** Cloud Storage may take a few minutes to see the change. Wait and try again.
