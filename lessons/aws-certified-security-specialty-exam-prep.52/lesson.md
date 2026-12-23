# Encryption between resources: Nitro, EKS, EMR and SageMaker AI

A compliance rule says "all data must be encrypted in transit, including inside the VPC". The load balancer already uses TLS. But what about traffic between the nodes of a Spark cluster, between containers in a distributed training job, between pods in Kubernetes, or between two microservices? Each of these has its own setting, and some are encrypted without any setting at all.

## AWS Nitro System: encryption you get automatically

Many current EC2 instance types are built on the **AWS Nitro System**. On **supported instance types**, the Nitro hardware automatically encrypts traffic between instances, with no configuration and no certificates. It applies when:

- both instances are of supported types;
- they are in the same VPC or in peered VPCs;
- the traffic doesn't pass through a virtual network device or service, such as a load balancer or a transit gateway.

It works below the operating system, so applications don't change. Check the current documentation for the full list of supported types and conditions. From AWS CloudShell you can list them:

```bash
aws ec2 describe-instance-types \
  --filters Name=network-info.encryption-in-transit-supported,Values=true \
  --query 'InstanceTypes[].InstanceType' --output text
```

On the exam, Nitro encryption is often the answer when a question asks for encryption between instances with **the least operational overhead**. It doesn't replace TLS when you need to prove identity (authentication) between services, or when traffic leaves those conditions.

## Amazon EKS

Kubernetes on Amazon EKS has three layers to think about:

- **The API server**: the EKS control plane endpoint uses TLS. `kubectl` and other clients connect over HTTPS. You control who can reach it with public or private endpoint access.
- **Pod-to-pod traffic**: Kubernetes doesn't encrypt it by default. A **service mesh** such as Istio adds **mutual TLS (mTLS)**: a sidecar proxy beside each pod encrypts traffic and each side proves its identity with a certificate. On supported Nitro instance types, node-to-node traffic is also encrypted by the hardware.
- **Kubernetes secrets at rest**: EKS supports **envelope encryption** of secrets with an AWS KMS key. Newer clusters encrypt Kubernetes API data by default; you can supply your own customer managed key for control over the key policy and rotation. Check the EKS documentation for the current default behaviour on your Kubernetes version.

## Amazon EMR security configurations

An **EMR security configuration** is a reusable object you create once and attach when you launch a cluster. It covers:

- **In-transit encryption**: turns on TLS for the open-source frameworks (for example Hadoop, Spark and others) between cluster nodes. You supply certificates, either as a zip file of PEM files in Amazon S3 or through a custom certificate provider.
- **At-rest encryption**: for data in Amazon S3 (EMRFS, with SSE-S3, SSE-KMS or client-side encryption) and for local disks (with a KMS key, and optionally EBS encryption).
- Authentication (Kerberos) and authorization settings.

```json
{
  "EncryptionConfiguration": {
    "EnableInTransitEncryption": true,
    "EnableAtRestEncryption": true,
    "InTransitEncryptionConfiguration": {
      "TLSCertificateConfiguration": {
        "CertificateProviderType": "PEM",
        "S3Object": "s3://amzn-s3-demo-bucket/certs/my-certs.zip"
      }
    },
    "AtRestEncryptionConfiguration": {
      "S3EncryptionConfiguration": { "EncryptionMode": "SSE-S3" },
      "LocalDiskEncryptionConfiguration": {
        "EncryptionKeyProviderType": "AwsKms",
        "AwsKmsKey": "arn:aws:kms:us-east-1:111122223333:key/1234abcd-12ab-34cd-56ef-1234567890ab"
      }
    }
  }
}
```

You create it with `aws emr create-security-configuration --name scs-emr-sec --security-configuration file://sec.json`. A security configuration can't be added to a running cluster; it applies at launch.

## SageMaker AI distributed training

Distributed training in **Amazon SageMaker AI** runs several containers that exchange model data. Setting **inter-container traffic encryption** (`EnableInterContainerTrafficEncryption` on the training job) encrypts that traffic. It can make training slower, so turn it on where your data requires it. Combine it with **network isolation** and a **VPC configuration** for the training job, and KMS keys for the volumes and output.

## Mutual TLS for APIs and internal certificates

Normal TLS proves the server's identity to the client. **Mutual TLS** also makes the **client** present a certificate.

- **Amazon API Gateway**: enable mTLS on a **custom domain name** by giving it a **truststore**, a PEM bundle of trusted certificate authorities in S3. Clients without a valid certificate are refused. Disable the default `execute-api` endpoint, or clients could skip the custom domain.
- **Application Load Balancer**: an HTTPS listener can use mTLS in **verify** mode with a trust store, or **passthrough** mode, which forwards the client certificate to the targets in an HTTP header for them to check.
- **AWS Private CA**: a managed private certificate authority. It issues certificates for internal services, mesh workloads and mTLS clients, without running your own CA servers. Private certificates can be used with ACM on load balancers, and a short-lived certificate mode suits workloads that renew often.

## Worked example

A bank runs a Spark cluster on EMR, a training pipeline in SageMaker AI and microservices on EKS. To meet "encrypted in transit everywhere":

1. EMR: a security configuration with in-transit TLS using certificates issued by AWS Private CA, and at-rest encryption with KMS.
2. SageMaker AI: training jobs with inter-container traffic encryption and network isolation.
3. EKS: Istio with strict mTLS between services; secrets encrypted with a customer managed KMS key.
4. Nodes on Nitro instance types that support automatic encryption, as an extra layer.
5. Partner APIs on API Gateway with mTLS and the default endpoint disabled.

## Try it

1. In AWS CloudShell (us-east-1), run the `describe-instance-types` command above and check whether instance types you use appear.
2. Open the EMR console, choose **Security configurations**, then **Create**, and read the in-transit options without saving.
3. Nothing to clean up, because nothing was created.

## Exam tips

- Encryption between instances with no changes: supported **Nitro** instance types in the same or peered VPCs.
- EMR node-to-node encryption: an **EMR security configuration** with in-transit encryption and certificates, set at launch.
- Distributed training traffic: **inter-container traffic encryption** in SageMaker AI.
- "Only clients with our certificates may call the API": **mTLS** on an API Gateway custom domain, with the default endpoint disabled.
- Internal certificates without running a CA yourself: **AWS Private CA**.

## Key terms

- **Nitro encryption in transit**: automatic hardware encryption between supported instances.
- **Mutual TLS (mTLS)**: both client and server present certificates.
- **Security configuration**: EMR's reusable encryption and authentication settings.
- **Truststore**: the set of CA certificates used to verify clients.
- **AWS Private CA**: a managed private certificate authority.
