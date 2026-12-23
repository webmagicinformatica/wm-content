# Cloud KMS: key rings, keys, rotation and CMEK

A security reviewer asks two questions about a storage bucket full of customer files. Who controls the key that encrypts this data? And if something goes wrong, how fast can you make the data unreadable? With default encryption, the honest answer is "Google does, and we can't". Cloud Key Management Service (Cloud KMS) is how you change that answer.

## Three ways to hold the key

Everything Google Cloud stores is encrypted at rest. The difference between the options is who manages the key that protects your data.

| Option | Who manages the key | What you control |
|---|---|---|
| Default encryption | Google (Google-owned and Google-managed keys) | Nothing to set up, nothing to manage |
| Customer-managed encryption keys (CMEK) | You, in Cloud KMS | Location, rotation, who can use it, disabling and destroying it, audit logs of its use |
| Cloud External Key Manager (Cloud EKM) | You, in a supported key manager outside Google | Key material never sits in Google Cloud; every use calls out to your key manager |

Services that support CMEK use **envelope encryption**. The service encrypts your data with a data encryption key, then asks Cloud KMS to encrypt (wrap) that data key with your key. Your key never leaves Cloud KMS. Disable it and the service can no longer unwrap the data keys, so the data can't be read.

Choose CMEK when a regulation or contract says you must control the key. Choose Cloud EKM only when the key must be held outside Google, and accept that an outage of your key manager makes the data unavailable.

## How keys are organised

- **Key ring**: a named group of keys in one **location** (a region such as `us-central1`, a multi-region such as `us`, or `global`). The location is fixed. A key ring can only be deleted once every key in it has been deleted, and a key only once all its versions are destroyed and deleted, so give key rings plain names you are happy to keep.
- **Key**: has a **purpose** (symmetric encryption, asymmetric signing, asymmetric decryption or MAC signing) and a **protection level**.
- **Key version**: the actual key material. A key has one or more versions; for a symmetric key, the **primary** version is used to encrypt new data.

Protection levels:

- **Software**: keys protected in software by Cloud KMS. The lowest cost.
- **HSM**: keys generated and used inside hardware security modules (Cloud HSM). Choose it when a standard requires hardware protection. It costs more.
- **External** and **External VPC**: the key lives in your external key manager (Cloud EKM).

A CMEK key must be in a location that matches the resource it protects: a bucket in `us-central1` needs a key in `us-central1`. Cloud KMS charges per active key version per month and per operation; check the current pricing page.

## Rotation and old versions

For symmetric keys you can set **automatic rotation**: a rotation period and the next rotation time. When the key rotates, Cloud KMS creates a new version and makes it primary. New data is encrypted with the new version.

Old versions are **not** destroyed and data is **not** re-encrypted. Old versions stay enabled so existing data can still be decrypted. To retire an old version, re-encrypt (rewrite) the data that uses it, then disable the version, then destroy it. Destruction is scheduled with a waiting period, so a mistake can be undone before the material is gone. Once a version is destroyed, anything still encrypted with it is lost for good.

Asymmetric keys don't rotate automatically. You create a new version yourself and move whoever verifies signatures over to the new public key.

## IAM and separation of duties

| Role | Can do |
|---|---|
| `roles/cloudkms.admin` | Create keys, set rotation, disable and destroy versions. Cannot encrypt or decrypt. |
| `roles/cloudkms.cryptoKeyEncrypterDecrypter` | Use a key to encrypt and decrypt. Cannot manage it. |
| `roles/cloudkms.signerVerifier` | Sign with an asymmetric key and verify signatures. |
| `roles/cloudkms.publicKeyViewer` | Read the public key, for example to verify signatures. |

**Separation of duties** means the people who manage keys are not the people or workloads who use them. A common layout keeps keys in a dedicated key project, run by a security team, and grants the encrypter/decrypter role on one key to one service agent.

## Worked example: a bucket protected by your key

```bash
gcloud kms keyrings create lab-keys --location us-central1

gcloud kms keys create data-key --keyring lab-keys --location us-central1 \
  --purpose encryption --rotation-period 90d \
  --next-rotation-time "$(date -u -d '+1 day' +%Y-%m-%dT%H:%M:%SZ)"

KEY=projects/$PROJECT_ID/locations/us-central1/keyRings/lab-keys/cryptoKeys/data-key
gcloud storage service-agent --authorize-cmek $KEY

gcloud storage buckets create gs://$PROJECT_ID-cmek-demo \
  --location us-central1 --default-encryption-key $KEY
```

The `service-agent --authorize-cmek` command grants Cloud Storage's service agent the encrypter/decrypter role on that one key. If you disable the key version, reads of the bucket's objects fail until you enable it again.

## Asymmetric keys for signing

A key with the purpose `asymmetric-signing` holds a private key that never leaves Cloud KMS. A pipeline with `roles/cloudkms.signer` asks Cloud KMS to sign a digest; anyone with the public key can verify the signature. This is how a pipeline signs container images and creates **attestations** (signed statements such as "this image passed its tests") for Binary Authorization, without a private key file anywhere.

```bash
gcloud kms keys create image-signer --keyring lab-keys --location us-central1 \
  --purpose asymmetric-signing --default-algorithm ec-sign-p256-sha256 \
  --protection-level hsm
```

## Try it

1. In Cloud Shell, set `PROJECT_ID` to a test project and enable the API: `gcloud services enable cloudkms.googleapis.com`.
2. Run the worked example to create the key ring, the key and the bucket.
3. Upload a file with `gcloud storage cp` and run `gcloud storage objects describe` on it. Look for the `kms_key` field.
4. In the console, open **Security > Key Management**, select `data-key` and look at its versions and next rotation date.
5. Clean up: delete the bucket with `gcloud storage rm --recursive gs://$PROJECT_ID-cmek-demo`, then destroy the key version with `gcloud kms keys versions destroy 1 --key data-key --keyring lab-keys --location us-central1`. Destroyed versions are not charged. The version is only scheduled for destruction (30 days by default), so the key and key ring stay for now; once destruction completes you can delete them too, after removing the key's rotation schedule. Check the current documentation for the deletion steps.

## Exam tips

- "The company must control, rotate or revoke the key" points to CMEK; "the key must never be stored in Google Cloud" points to Cloud EKM.
- Rotation does not re-encrypt existing data, and old versions stay enabled so that data can still be read.
- The service agent of the service using the key needs the encrypter/decrypter role on that key, not the admin role.
- Key admins and key users should be different principals; `roles/cloudkms.admin` can't decrypt.
- Signing images or attestations from a pipeline points to an asymmetric signing key in Cloud KMS, not a key file.

## Key terms

- **CMEK**: customer-managed encryption keys, held in Cloud KMS and used by Google Cloud services.
- **Cloud EKM**: Cloud External Key Manager, for keys held outside Google Cloud.
- **Envelope encryption**: data is encrypted with a data key, and the data key is encrypted with your key.
- **Key version**: the key material; the primary version encrypts new data.
- **Separation of duties**: the people who manage keys are not the ones who use them.
