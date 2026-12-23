# AWS CloudHSM vs KMS, and client-side vs server-side encryption

Two requirements arrive in the same week. A payments team says: "Our keys must sit in a hardware security module that only we control, and our software talks PKCS#11." A data team says: "Even AWS staff must never see our files in plaintext, so encrypt them before they leave our app." The first is a choice between AWS CloudHSM and AWS KMS. The second is a choice between client-side and server-side encryption. Both are classic exam scenarios.

## AWS CloudHSM

AWS CloudHSM gives you **single-tenant hardware security modules (HSMs)** that appear in your VPC through network interfaces.

- **You control the keys and users.** You create the HSM users (crypto officers and crypto users) and the keys. AWS manages the hardware, patching and backups, but has no access to your keys. If you lose your HSM credentials, AWS can't recover them.
- **Validated hardware.** The current HSM type is validated at FIPS 140-3 Level 3; check the CloudHSM documentation for the validation of each HSM type.
- **Standard APIs.** Applications use PKCS#11, the Java Cryptography Extension (JCE), OpenSSL, or Microsoft CNG and KSP through the CloudHSM client software. There is no simple "encrypt this S3 object" integration.
- **Clusters.** HSMs are grouped in a cluster, and keys sync between them. For high availability, put at least two HSMs in different Availability Zones.
- **Cost and effort.** You pay per HSM per hour while it runs (check the current pricing page), and you manage users, keys, client software and capacity.

Typical uses: SSL/TLS offload for web servers, the private key of an internal certificate authority, Oracle Transparent Data Encryption (TDE), and applications written for PKCS#11 or JCE.

## AWS KMS

AWS KMS is a **managed, multi-tenant** key service. Its HSMs are FIPS validated too, but AWS runs them for all customers.

- Integrated with most AWS services (S3, EBS, RDS, Secrets Manager and many more).
- Access through key policies, IAM and grants; every use logged in CloudTrail.
- Pay per key per month and per request; no capacity to manage.

## Choosing

| Requirement | Choose |
|---|---|
| Encrypt data in AWS services with the least effort | KMS |
| Single-tenant HSMs, exclusive control of keys and users | CloudHSM |
| PKCS#11, JCE or OpenSSL APIs; SSL offload; Oracle TDE | CloudHSM |
| Keys in your own HSM cluster but used by S3 and EBS | KMS with a CloudHSM key store |
| Asymmetric signing with IAM control and audit | KMS (asymmetric keys) |

If a question says "least operational overhead" and nothing forces exclusive control, the answer is KMS.

## Server-side vs client-side encryption

**Server-side encryption (SSE):** your data travels to the service over TLS, and the service encrypts it before writing to disk and decrypts it when an authorised caller reads it. Examples: S3 SSE-S3 and SSE-KMS, EBS encryption, RDS encryption. It is transparent to applications and easy to enforce with policies. The service handles plaintext in memory.

**Client-side encryption (CSE):** your application encrypts data before sending it, so the service only ever stores ciphertext. AWS tools for this:

- **AWS Encryption SDK**: a library for envelope encryption in your own code, with KMS keys (or other key sources) as wrapping keys. It produces a portable message format that holds the encrypted data keys.
- **Amazon S3 Encryption Client**: encrypts objects before they are uploaded to S3.
- **AWS Database Encryption SDK**: client-side encryption for items in DynamoDB.

| | Server-side | Client-side |
|---|---|---|
| Who encrypts | The AWS service | Your application |
| What the service sees | Plaintext, briefly | Ciphertext only |
| Effort | Low: a setting or a policy | Higher: code, libraries, key handling |
| Service features on the data (search, queries, S3 Select) | Work normally | Often unavailable |

## Worked example

- The **payments team** runs software written for PKCS#11 and needs exclusive control: **CloudHSM**, a cluster of two HSMs in different Availability Zones.
- The **data team** wants files that AWS never sees in plaintext: **client-side encryption** with the AWS Encryption SDK and a KMS key as the wrapping key. KMS still protects the data keys, but the file content is encrypted inside the app.
- A third team just needs S3 objects encrypted with an audit trail: **SSE-KMS**, the low-effort answer.

## Try it

This compares the two kinds of encryption in S3. Storage for two tiny objects costs a fraction of a cent, and the AWS managed key `aws/s3` has no monthly key charge (requests are charged; check the pricing page). In AWS CloudShell, us-east-1:

1. Create a bucket (the name must be unique):
```bash
BUCKET=cse-demo-<your-initials>-$RANDOM
aws s3 mb s3://$BUCKET --region us-east-1
```
2. Server-side: upload with SSE-KMS and check the object's encryption:
```bash
echo "server side" > sse.txt
aws s3 cp sse.txt s3://$BUCKET/sse.txt --sse aws:kms
aws s3api head-object --bucket $BUCKET --key sse.txt --query ServerSideEncryption
```
You should see `"aws:kms"`. Downloading it gives readable text, because S3 decrypts it for you.
3. Client-side: encrypt locally first, then upload:
```bash
echo "client side" > cse.txt
openssl rand -hex 32 > local.key
openssl enc -aes-256-cbc -pbkdf2 -in cse.txt -out cse.enc -pass file:local.key
aws s3 cp cse.enc s3://$BUCKET/cse.enc
aws s3 cp s3://$BUCKET/cse.enc - | head -c 40
```
The download is unreadable: S3 only ever held ciphertext. (In real code, use the AWS Encryption SDK instead of a local key file.)
4. Clean up: `aws s3 rb s3://$BUCKET --force` and `rm sse.txt cse.txt cse.enc local.key`.

## Exam tips

- "Single-tenant", "exclusive control", "FIPS 140 Level 3 HSM you manage", "PKCS#11" or "SSL offload" point to CloudHSM.
- "Least operational overhead" with AWS service integration points to KMS.
- "AWS must never see plaintext" points to client-side encryption, not to a different SSE option.
- Losing CloudHSM credentials or all HSMs without a backup means losing the keys; AWS can't help.
- A CloudHSM key store lets AWS services use keys held in your CloudHSM cluster through KMS.

## Key terms

- **CloudHSM cluster**: a group of your HSMs that keep keys in sync.
- **Crypto user**: a CloudHSM user that performs key operations.
- **Server-side encryption**: the service encrypts data it receives.
- **Client-side encryption**: your application encrypts data before sending it.
- **AWS Encryption SDK**: a library for client-side envelope encryption.
