# Encryption at rest and in transit across AWS services: ACM, TLS and key rotation

An auditor asks two questions about your application: is the data encrypted where it is stored, and is it encrypted on every hop between the user and the database? On AWS you can answer yes to both with a few design choices, most of them made when a resource is created. This page covers Amazon S3, Amazon EBS and Amazon RDS at rest, TLS and AWS Certificate Manager (ACM) in transit, and how keys and certificates stay current.

## Encryption at rest in Amazon S3

| Option | Who manages the key | When to choose it |
|---|---|---|
| **SSE-S3** | S3 | The default for every new object; nothing to configure |
| **SSE-KMS** | A KMS key you choose (AWS managed or customer managed) | You need key policies, separate permission to decrypt and a CloudTrail record of every key use |
| **DSSE-KMS** | KMS key, two independent layers | Rules that require dual-layer encryption |
| **Client-side encryption** | Your application | Data must be encrypted before it leaves your systems |

S3 also supports SSE-C, where you send your own key with each request. Set a default encryption type on the bucket to apply SSE-KMS to every new object; turning on an S3 Bucket Key reduces the number of calls S3 makes to KMS.

## Encryption at rest in EBS and RDS

- **Chosen at creation.** An EBS volume or an RDS DB instance is encrypted, or not, from the moment it is created. You cannot switch encryption on for an existing one.
- **KMS keys.** Each uses the AWS managed key for the service (`aws/ebs`, `aws/rds`) or a customer managed key.
- **Inherited.** Snapshots of an encrypted volume or database are encrypted, and so are volumes and replicas created from them. A read replica has the same encryption state as its source.
- **EBS encryption by default** is a per-Region account setting: once on, every new volume in that Region is encrypted.

### Encrypting something that already exists

1. Take a snapshot of the unencrypted DB instance (or EBS volume).
2. Copy the snapshot and choose encryption with a KMS key during the copy.
3. Restore a new DB instance (or create a new volume) from the encrypted copy.
4. Point the application at the new resource. Plan a short cutover window for writes made after the snapshot.

## Encryption in transit

Use TLS on every hop:

- **Viewer to edge**: browsers connect to Amazon CloudFront or a load balancer over HTTPS.
- **Edge to origin**: CloudFront connects to the origin over HTTPS.
- **Load balancer to targets**: an Application Load Balancer terminates TLS; when every hop must be encrypted, use an HTTPS target group so it re-encrypts to the instances. A Network Load Balancer can terminate TLS or pass it through to the targets.

## AWS Certificate Manager

- **Public certificates that ACM deploys to integrated services are free** and integrate with Elastic Load Balancing, CloudFront and Amazon API Gateway.
- **Automatic renewal**: ACM renews its certificates while they are in use by those services (DNS validation makes this fully hands-off).
- **CloudFront needs us-east-1**: a certificate used by a CloudFront distribution must be in `us-east-1`, wherever the origin runs. A regional load balancer uses a certificate from its own Region.
- **Imported certificates do not renew themselves.** ACM can warn you as expiry approaches, but you must import the replacement.

## Key rotation and hardware control

| | AWS managed key | Customer managed key | AWS CloudHSM |
|---|---|---|---|
| Who manages it | AWS | You (in KMS) | You (dedicated HSMs) |
| Rotation | Automatic, every year | Optional automatic rotation, yearly by default | You rotate keys yourself |
| Typical reason | Simple default | Your own key policy and rotation control | You must control the HSM itself |

When KMS rotates a key, it keeps the old key material, so data encrypted earlier still decrypts and nothing has to be re-encrypted. **AWS CloudHSM** gives you single-tenant hardware security modules in your VPC, where you manage the keys and the crypto users; AWS cannot use your keys. Check the current documentation for rotation periods you can configure.

## Forcing TLS for an S3 bucket

Add a bucket policy statement that denies any request not made over TLS:

```json
{
  "Sid": "DenyInsecureTransport",
  "Effect": "Deny",
  "Principal": "*",
  "Action": "s3:*",
  "Resource": ["arn:aws:s3:::example-bucket", "arn:aws:s3:::example-bucket/*"],
  "Condition": { "Bool": { "aws:SecureTransport": "false" } }
}
```

An explicit deny wins over any allow, so plain-HTTP requests are refused for everyone.

## Worked example

A clinic's booking application must encrypt everything. Its S3 bucket uses SSE-KMS with a customer managed key that has automatic rotation on, plus the deny statement above. EBS encryption by default is on in `us-east-1`. The old reporting database was unencrypted, so the team snapshots it, copies the snapshot with the customer managed key, restores a new instance and switches the connection string during a quiet hour. CloudFront uses an ACM certificate from `us-east-1`; the Application Load Balancer uses its own ACM certificate and re-encrypts to the instances.

## Try it

1. In the S3 console in `us-east-1`, create a bucket called `enc-lab-<your-initials>-<random>` and open **Properties > Default encryption**: note that SSE-S3 is already set.
2. On the **Permissions** tab, add the bucket policy above with your bucket name.
3. In the EC2 console, open **Settings > Data protection and security** (EBS encryption) and check whether encryption by default is on.
4. Clean up: delete the bucket.

## Exam tips

- Associate-level questions often describe an unencrypted RDS database or EBS volume: the answer is snapshot, encrypted copy, restore.
- "Certificate for CloudFront" points to ACM in `us-east-1`.
- "Certificates must renew automatically" points to ACM-issued certificates, not imported ones.
- "Require HTTPS for S3" points to a bucket policy with `aws:SecureTransport` set to `false` in a Deny.
- "Must control the HSM" or "single-tenant HSM" points to AWS CloudHSM.

## Key terms

- **SSE-S3 / SSE-KMS / DSSE-KMS**: server-side encryption with S3-managed keys, with KMS keys, and with two layers of KMS encryption.
- **AWS Certificate Manager (ACM)**: issues and renews TLS certificates for AWS services.
- **TLS termination**: decrypting TLS at a load balancer or edge before passing traffic on.
- **Key rotation**: replacing a key's cryptographic material on a schedule.
- **AWS CloudHSM**: dedicated hardware security modules you control.
