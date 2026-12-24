# Encryption choices: default encryption, CMEK, Autokey, Cloud HSM, Cloud EKM and Confidential Computing

A security questionnaire arrives from a large customer. "Is our data encrypted at rest?" is easy: yes. Then come the harder questions. "Can you rotate the key on our schedule?" "Can you cut off access within minutes?" "Are the keys in hardware?" "Can the keys stay outside your cloud provider?" Each answer points to a different encryption model on Google Cloud. Your job as an architect is to pick the lightest model that meets the requirement, because every step up adds control and also adds work.

## The default: Google encrypts everything

All data stored in Google Cloud is **encrypted at rest by default**, with keys that Google creates, rotates and protects. Data moving between Google's facilities and to Google services is **encrypted in transit**. You do nothing to switch this on, and you cannot switch it off. For many workloads, default encryption is enough.

## Customer-managed encryption keys (CMEK)

With **CMEK**, the service still encrypts your data, but it uses a key you own in **Cloud KMS**. You decide:

- the **rotation** schedule;
- who may use the key, through IAM;
- when to **disable** or **destroy** it. Disabling the key makes the protected data unreadable until you enable it again; destroying it makes the data unrecoverable.

Many services support CMEK, including Cloud Storage, BigQuery, Compute Engine disks, Cloud SQL, GKE and Pub/Sub. Support differs by service and location, so check the CMEK integrations list in the documentation. The service's **service agent** needs the CryptoKey Encrypter/Decrypter role on the key.

## Cloud KMS Autokey

Creating the right key for every new bucket or dataset is repetitive, and people get it wrong. **Cloud KMS Autokey** creates keys on demand: when a developer creates a supported resource, Autokey makes a key in a dedicated key project, with recommended settings such as protection level and rotation, and sets the resource to use it. You enable Autokey on a folder, with keys in a dedicated key project (this needs an organization), or on a single project, with keys created in that project.

## Cloud HSM and Cloud External Key Manager

- **Cloud HSM** keeps keys in hardware security modules validated to **FIPS 140-3 Level 3** (or 140-2 Level 3). You use them through the same Cloud KMS API: set the protection level to HSM. Check the documentation for the current certification details.
- **Cloud External Key Manager (Cloud EKM)** uses keys held in a supported **external key manager**, run by a partner or by you, outside Google. Google services call out to it for each encryption or decryption. If you withhold the key, the data cannot be read. **Key Access Justifications** attaches a reason to each request, so your policy can approve or refuse it.

## Customer-supplied encryption keys (CSEK)

With CSEK you passed your own raw key with each request for Cloud Storage or Compute Engine disks. CSEK is deprecated for Compute Engine disks (shut down in June 2027) and isn't recommended for new Cloud Storage designs: **prefer CMEK**, and move existing CSEK use to CMEK.

## Data in use: Confidential Computing

Encryption at rest and in transit leaves one gap: data in memory while it is processed. **Confidential VMs** and **Confidential GKE Nodes** use hardware memory encryption in the CPU, so data in use stays encrypted, with keys that even the host cannot read. You choose it when creating the VM or node pool, with a supported machine type.

## Secrets and certificates

Encryption keys are not the same as application secrets. Store passwords, API keys and connection strings in **Secret Manager**, with versions, IAM and audit logs. Manage TLS certificates for load balancers with **Certificate Manager**.

## Choosing a model

| Requirement | Choose |
|---|---|
| Encrypted at rest, no special control | Google default encryption |
| Control rotation, disable or destroy the key | CMEK in Cloud KMS |
| CMEK everywhere without manual key work | Cloud KMS Autokey |
| Hardware-backed keys, FIPS 140-3 Level 3 | Cloud HSM |
| Keys never stored in Google | Cloud EKM, with Key Access Justifications |
| Protect data while it is processed | Confidential VMs or Confidential GKE Nodes |

As control rises, so do cost, operational work and the risk that a key mistake makes data unreadable.

## Worked example: a CMEK bucket

A team must show it controls rotation for files in a bucket. It creates a key with a 90-day rotation period, authorises the Cloud Storage service agent, and sets the key as the bucket default.

```bash
gcloud kms keyrings create data-ring --location=europe-west1

gcloud kms keys create bucket-key --keyring=data-ring \
  --location=europe-west1 --purpose=encryption \
  --rotation-period=90d --next-rotation-time=2027-03-01T00:00:00Z

gcloud storage service-agent --authorize-cmek=projects/PROJECT_ID/locations/europe-west1/keyRings/data-ring/cryptoKeys/bucket-key

gcloud storage buckets create gs://example-cmek-bucket --location=europe-west1 \
  --default-encryption-key=projects/PROJECT_ID/locations/europe-west1/keyRings/data-ring/cryptoKeys/bucket-key
```

The key must be in a location compatible with the bucket. Add `--protection-level=hsm` to the key for Cloud HSM.

## Try it

1. In a test project, enable the Cloud KMS API and run the commands above with your project ID and a unique bucket name. Key versions have a small monthly cost; check the current pricing page.
2. Upload a file and open it in the console: the object's encryption shows your key.
3. Clean up: delete the bucket (`gcloud storage rm -r gs://example-cmek-bucket`) then stop rotation (`gcloud kms keys update bucket-key --keyring=data-ring --location=europe-west1 --remove-rotation-schedule`) and destroy the key version (`gcloud kms keys versions destroy 1 --key=bucket-key --keyring=data-ring --location=europe-west1`). Key rings and keys cannot be deleted, but destroyed versions are not billed.

## Exam tips

- "Control rotation" or "be able to revoke" points to CMEK; "keys never in Google" points to Cloud EKM; "hardware-backed" or "FIPS 140-3 Level 3" points to Cloud HSM.
- Don't pick CSEK for new designs; prefer CMEK.
- "Protect data in use" or "in memory" is Confidential Computing, not a stronger key.
- Passwords and API keys belong in Secret Manager, not in Cloud KMS or code.

## Key terms

- **CMEK:** a key you manage in Cloud KMS that a Google service uses to protect your data.
- **Service agent:** the Google-managed identity a service uses to call your key.
- **Key Access Justifications:** a reason attached to each key request to an external key manager.
- **Confidential VM:** a VM whose memory is encrypted by the CPU while in use.
