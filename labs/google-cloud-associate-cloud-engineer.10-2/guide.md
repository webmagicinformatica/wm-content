# Lab: Protect a bucket with a customer-managed key, rotate it and see what disabling a version does

**Goal:** practise the key management tasks an engineer is asked to do. You create a Cloud KMS key with automatic rotation, let Cloud Storage use it, make it the bucket's default key, rotate it by hand, and disable an old key version to see that data encrypted with it becomes unreadable until you enable it again.

**Where and cost:** your `ace-lab` project, in Cloud Shell. About 25 minutes. Each active key version costs a few cents a month, billed per hour, and a few cryptographic operations cost a fraction of a cent. Destroy the key versions at the end. A key ring can't be deleted, but an empty key ring costs nothing.

**Before you start:** watch the lesson "Cloud KMS: key rings, keys, rotation and CMEK". Continue in the project from the first lab. Your user account is an Owner of the project.

## Step 1: Create a key ring and a key with rotation

```bash
gcloud services enable cloudkms.googleapis.com
export PROJECT_ID=$(gcloud config get-value project)
export REGION=us-central1
gcloud kms keyrings create ace-keys --location=$REGION
gcloud kms keys create bucket-key --keyring=ace-keys --location=$REGION \
  --purpose=encryption --rotation-period=30d \
  --next-rotation-time=$(date -u -d "+30 days" +%Y-%m-%dT%H:%M:%SZ)
export KEY=projects/${PROJECT_ID}/locations/${REGION}/keyRings/ace-keys/cryptoKeys/bucket-key
gcloud kms keys describe $KEY --format="yaml(primary.name,rotationPeriod,nextRotationTime)"
```

The output shows primary version `.../cryptoKeyVersions/1`, a rotation period of `2592000s` (30 days) and the next rotation time. The key must be in the same location as the bucket that uses it.

## Step 2: Let Cloud Storage use the key

Cloud Storage encrypts with your key through its own service agent. One command grants it **Cloud KMS CryptoKey Encrypter/Decrypter** on the key:

```bash
gcloud storage service-agent --authorize-cmek=$KEY
```

The command prints `Authorized project PROJECT_ID to encrypt and decrypt with key: ...`. It granted the project's Cloud Storage service agent the Encrypter/Decrypter role on the key. To see that agent's email (`service-PROJECT_NUMBER@gs-project-accounts.iam.gserviceaccount.com`), run `gcloud storage service-agent` with no flag.

## Step 3: Create a bucket that uses the key by default

```bash
export BUCKET=${PROJECT_ID}-cmek
gcloud storage buckets create gs://$BUCKET --location=$REGION \
  --uniform-bucket-level-access --default-encryption-key=$KEY
echo "customer record v1" > record-1.txt
gcloud storage cp record-1.txt gs://$BUCKET/
gcloud storage objects describe gs://$BUCKET/record-1.txt --format="value(kms_key)"
```

The last command prints your key name ending in `cryptoKeyVersions/1`. Every new object in the bucket is encrypted with your key unless the writer names another.

## Step 4: Rotate the key by hand

Rotation creates a new key version and makes it primary. Old versions stay enabled to decrypt older data.

```bash
gcloud kms keys versions create --key=bucket-key --keyring=ace-keys --location=$REGION --primary
echo "customer record v2" > record-2.txt
gcloud storage cp record-2.txt gs://$BUCKET/
for F in record-1.txt record-2.txt; do
  gcloud storage objects describe gs://$BUCKET/$F --format="value(name,kms_key)"
done
```

`record-1.txt` still uses version 1 and `record-2.txt` uses version 2. Rotation doesn't re-encrypt existing objects; to move old data to the new version you would rewrite it, for example with `gcloud storage objects update gs://BUCKET/OBJECT --encryption-key=KEY`.

## Step 5: Disable the old version and see the effect

```bash
gcloud kms keys versions disable 1 --key=bucket-key --keyring=ace-keys --location=$REGION
sleep 60
gcloud storage cat gs://$BUCKET/record-1.txt
gcloud storage cat gs://$BUCKET/record-2.txt
```

Reading `record-1.txt` fails with an error that the key version is disabled or that the operation can't decrypt. `record-2.txt` still reads `customer record v2`. Disabling a key version is how you cut off access to data quickly, even for people with storage roles, and it is reversible.

Enable it again and read the first file:

```bash
gcloud kms keys versions enable 1 --key=bucket-key --keyring=ace-keys --location=$REGION
sleep 60
gcloud storage cat gs://$BUCKET/record-1.txt
```

It prints `customer record v1`. If it still fails, wait another minute: key state changes can take a short while to reach Cloud Storage.

Write down for your notes the difference between disabling (reversible, data unreadable while disabled) and destroying (after the scheduled destruction period, data encrypted with that version is lost for good).

## Check your work

- The bucket's default key is `bucket-key`, with a 30-day rotation period.
- The two objects use key versions 1 and 2.
- Reading `record-1.txt` failed while version 1 was disabled and worked after you enabled it.

## Clean up

Delete the data first, then destroy the key versions:

```bash
gcloud storage rm -r gs://$BUCKET
for V in 1 2; do
  gcloud kms keys versions destroy $V --key=bucket-key --keyring=ace-keys --location=$REGION --quiet
done
rm -f record-1.txt record-2.txt
```

Each version moves to `DESTROY_SCHEDULED` and is destroyed after the waiting period (30 days by default), after which it stops costing anything. You can't delete the key ring or the key; they cost nothing without active versions. Turn off automatic rotation so no new version is created:

```bash
gcloud kms keys update bucket-key --keyring=ace-keys --location=$REGION --remove-rotation-schedule
```

## Troubleshooting

- **`Permission denied on Cloud KMS key` when you create the bucket or upload.** The service agent grant in step 2 is missing or hasn't applied yet. Run it again and wait a minute.
- **`Location ... does not match`.** The key and the bucket must be in the same location. Both use `us-central1` here.
- **The destroy command says the version is the primary.** That's fine: destroying the primary is allowed once nothing needs it. If you get an error, disable the version first, then destroy it.
