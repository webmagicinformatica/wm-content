# Encryption in application code: KMS APIs, data keys, client-side and server-side encryption

Your app must encrypt each customer's 20 MB contract before storing it. You call AWS KMS `Encrypt` with the file and get an error: the input is too large. Then, under load, you start seeing `ThrottlingException`. Both problems have the same answer: **envelope encryption** with data keys.

## What AWS KMS does

**AWS Key Management Service (KMS)** creates and protects **KMS keys**. The key material of a KMS key never leaves KMS unencrypted; you ask KMS to use it for you, and every use is logged in AWS CloudTrail. Access is controlled by the **key policy** (plus IAM policies and grants).

The direct APIs are simple:

- `Encrypt`: encrypts up to **4 KB** of data (4,096 bytes). Good for small secrets such as a password or an API key.
- `Decrypt`: returns the plaintext. For symmetric keys you don't even need to name the key; the ciphertext records which key was used.
- `ReEncrypt`: moves ciphertext to another key without exposing the plaintext to you.

Anything bigger than 4 KB needs **envelope encryption**.

## Envelope encryption with GenerateDataKey

1. Call `GenerateDataKey` with your KMS key. KMS returns a **data key** twice: as **plaintext** and **encrypted** under the KMS key.
2. Encrypt your data **locally** with the plaintext data key (for example AES-256-GCM).
3. **Store the encrypted data key with the encrypted data**, and erase the plaintext key from memory.
4. To decrypt, send the encrypted data key to KMS `Decrypt`, get the plaintext data key back, and decrypt the data locally.

Think of locking your valuables in a box, then putting the box key in a bank's safe deposit: you carry the box, the bank guards the key. Only the small data key ever travels to KMS, so file size doesn't matter and KMS calls stay few. `GenerateDataKeyWithoutPlaintext` gives only the encrypted copy, for a component that will encrypt later.

## The AWS Encryption SDK

Writing envelope encryption by hand is easy to get wrong. The **AWS Encryption SDK** (Python, Java, JavaScript, C, .NET and others) does it for you: it generates data keys, encrypts with a safe algorithm, and writes a portable message that contains the ciphertext **and** the encrypted data keys. It also supports **data key caching**, which reuses a data key for a limited time or number of messages, cutting KMS calls (check the current documentation for the recommended keyring and caching options in your language).

## Encryption context

An **encryption context** is a set of non-secret key-value pairs, such as `{"tenant": "t-42", "purpose": "contract"}`, that you pass when encrypting. KMS binds it to the ciphertext as **additional authenticated data**: decryption only succeeds with the exact same context. It appears in CloudTrail logs, and key policies can require it with conditions such as `kms:EncryptionContext:tenant`. That stops one tenant's ciphertext from being decrypted in another tenant's request.

## Quotas and throttling

KMS has **request quotas** per account and Region for cryptographic operations, shared by all your applications. Exceed them and calls fail with `ThrottlingException`. The fixes, in order: retry with exponential backoff (the SDKs do this), **cache data keys**, use **S3 Bucket Keys** for Amazon S3, and request a quota increase if you still need one. Check the current quota values in the Service Quotas console.

## Server-side encryption in Amazon S3

| Option | Who manages the key | Notes |
|---|---|---|
| **SSE-S3** | Amazon S3 | the default for all new objects, no cost or setup |
| **SSE-KMS** | a KMS key (AWS managed or yours) | CloudTrail audit, key policy control; callers need KMS permissions |
| **DSSE-KMS** | a KMS key | two layers of encryption, for strict compliance rules |
| **SSE-C** | you, sent with every request | S3 never stores the key; rarely the right choice, and newer buckets may block it, so check the current documentation |

You choose per request with the `x-amz-server-side-encryption` header (`AES256`, `aws:kms` or `aws:kms:dsse`) or set a bucket default. With SSE-KMS, turn on **S3 Bucket Keys** so S3 uses a bucket-level key and makes far fewer KMS requests.

## Client-side encryption

With **client-side encryption**, your application encrypts data **before** it leaves, for example with the AWS Encryption SDK or the Amazon S3 Encryption Client. AWS only ever stores ciphertext. Choose it when the provider must never see plaintext; choose server-side encryption when you want the simplest option with the service doing the work.

## Encryption in transit

Use **TLS** for every call (the AWS SDKs do by default). To refuse plain HTTP to a bucket, add a bucket policy statement that denies requests where `aws:SecureTransport` is `false`.

## Worked example

The contract service calls `GenerateDataKey` with the encryption context `{"tenant": "t-42"}`, encrypts the 20 MB file locally, and stores the ciphertext plus the encrypted data key in Amazon S3 (which also applies SSE-KMS with a Bucket Key). With data key caching, a burst of uploads uses one data key for a few minutes instead of one KMS call per file, and the throttling stops.

## Try it

A customer managed KMS key has a small monthly charge, prorated; check the current pricing page. In CloudShell:

```bash
KEY=$(aws kms create-key --description dev-demo --query KeyMetadata.KeyId --output text)
echo "card=4111" > secret.txt
aws kms encrypt --key-id $KEY --plaintext fileb://secret.txt --encryption-context app=demo \
  --query CiphertextBlob --output text | base64 -d > secret.enc
aws kms decrypt --ciphertext-blob fileb://secret.enc --encryption-context app=demo \
  --query Plaintext --output text | base64 -d
```

1. The decrypt prints `card=4111`. Run it again without `--encryption-context`: it fails with `InvalidCiphertextException`.
2. Run `aws kms generate-data-key --key-id $KEY --key-spec AES_256` and look at the two copies of the key.
3. Clean up: `aws kms schedule-key-deletion --key-id $KEY --pending-window-in-days 7` and `rm secret.*`.

## Exam tips

- Data over 4 KB: **envelope encryption** with `GenerateDataKey`, or the AWS Encryption SDK.
- `ThrottlingException` from KMS: backoff, **data key caching**, **S3 Bucket Keys**, then a quota increase.
- Audit and control key use for S3: **SSE-KMS**; simplest default: **SSE-S3**; customer supplies the key: **SSE-C**.
- Provider must never see plaintext: **client-side encryption**.
- Bind ciphertext to a tenant or purpose: **encryption context**.

## Key terms

- **KMS key**: a key that never leaves KMS unencrypted.
- **Data key**: a key generated by KMS to encrypt data locally.
- **Envelope encryption**: encrypting data with a data key, and the data key with a KMS key.
- **Encryption context**: non-secret pairs that must match on decrypt.
