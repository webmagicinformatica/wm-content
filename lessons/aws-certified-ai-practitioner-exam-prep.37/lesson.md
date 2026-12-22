# Protecting data for AI: encryption, PrivateLink, Macie, Secrets Manager and data lineage

Your team wants to load thousands of old support tickets into an Amazon Bedrock knowledge base, so an assistant can answer from them. Somewhere in those tickets are phone numbers, home addresses and perhaps a password someone pasted into a chat. Before any model sees that data, you need answers to four questions:

- What is in it?
- Who can read it?
- How does it travel?
- Where did it come from?

AWS gives you a specific control for each question.

## Why data protection matters for AI

An AI system touches a lot of data. It uses training datasets and documents for retrieval-augmented generation (RAG). It also handles prompts, responses, and the credentials that connect services.

Under the AWS shared responsibility model, AWS secures the managed service itself. You are responsible for:

- your data
- who can access it
- how you configure its protection

Timing matters. Once sensitive data has been used to train a model or indexed into a knowledge base, it is much harder to remove. So the controls belong *before* the data reaches the model.

## The controls, one by one

### Encryption at rest: AWS KMS

AWS Key Management Service (AWS KMS) creates and controls the keys that encrypt stored data. Many services integrate with it, including Amazon S3 and Amazon Bedrock. You can let AWS manage the key for you, or you can create a **customer managed key**. With a customer managed key:

- you write the key policy that says who can use the key
- you control rotation, and you can disable the key
- every use of the key is recorded in AWS CloudTrail

The list of Bedrock resources that accept a customer managed key changes over time. Examples include knowledge bases, agents and custom models. Check the current Bedrock data protection documentation.

### Encryption in transit: TLS

Transport Layer Security (TLS) is the protection behind HTTPS. Calls to AWS service endpoints use TLS, and that includes Bedrock. So prompts and responses are encrypted while they move.

### Private connectivity: AWS PrivateLink

By default, an app reaches Bedrock through its public endpoint. That traffic is still encrypted with TLS.

With AWS PrivateLink, you create an **interface VPC endpoint** for Bedrock inside your Amazon VPC. Traffic then stays on the AWS network. An app in a private subnet can call Bedrock without an internet gateway or a NAT device.

Bedrock has separate endpoint services. For example:

- `bedrock-runtime` handles model calls
- `bedrock-agent-runtime` handles agent and knowledge base queries

Interface endpoints are billed while they exist, so check the current pricing page.

### Finding sensitive data: Amazon Macie

Amazon Macie discovers sensitive data in Amazon S3 using machine learning and pattern matching. It recognises:

- many kinds of personally identifiable information (PII)
- financial data
- credentials

You can also add custom data identifiers, for example your company's employee ID format. Macie reports what it finds as **findings**.

Macie only looks at data in S3. It does not scan software for vulnerabilities.

### Credentials: AWS Secrets Manager

Apps around an AI system often need secrets, such as an API key for a ticketing system or a database password. AWS Secrets Manager stores these secrets for you:

- it encrypts them with KMS
- it controls access with IAM
- it records access in CloudTrail
- it can rotate them on a schedule

Your app fetches the secret at runtime, so the secret never sits in your code.

| You need to... | Use |
|---|---|
| Control and audit the key that encrypts stored data | AWS KMS customer managed key |
| Protect data while it moves | TLS |
| Reach Bedrock without the public internet | AWS PrivateLink (interface VPC endpoint) |
| Find PII in S3 before it reaches a model | Amazon Macie |
| Store and rotate API keys and passwords | AWS Secrets Manager |

## Documenting where data came from

Auditors and your own team will ask two questions: which data trained this model, and why did the assistant say that? Several controls help you answer.

- **Data lineage** is a record of where data came from and every step that changed it.
- **AWS Glue Data Catalog** is a central catalogue of your datasets, their schemas and where they are stored. It helps people find and describe data.
- **AWS Lake Formation** adds fine-grained permissions on catalogued data, down to tables, columns and rows.
- **Source citation**: Bedrock Knowledge Bases return citations that point to the source documents behind an answer.
- **Amazon SageMaker Model Cards** record a model's intended use, its evaluation results and details of its training data, including where the data came from.

## Secure data engineering

Four practices keep the data itself trustworthy:

- **Data quality**: check for completeness, accuracy, consistency and duplicates, so the model doesn't learn from broken records.
- **Privacy-enhancing techniques**: remove, mask or anonymise personal data so it can't be linked back to a person.
- **Access control**: give each team only the access it needs to each dataset, with IAM and Lake Formation.
- **Integrity**: make sure data can't be changed without anyone noticing, for example with S3 Versioning and logged access.

## Worked example: the help-desk knowledge base

1. The tickets sit in an S3 bucket that is encrypted with a customer managed KMS key.
2. Macie scans the bucket. Any personal data it finds is masked before ingestion.
3. The knowledge base's stored data uses the customer managed key, where the service supports it.
4. The app runs in a private subnet and calls Bedrock through a PrivateLink endpoint, over TLS.
5. The app reads its ticket-system API key from Secrets Manager at runtime.
6. The dataset is catalogued, and each answer cites the ticket document it came from.

## Try it

This takes about 10 minutes. The bucket uses the AWS managed key `aws/s3`. KMS requests may carry a very small charge, so check the current pricing page.

1. In the console, select US East (N. Virginia) us-east-1. Go to **Amazon S3 > Buckets > Create bucket**.
2. Enter a name such as `my-org-ai-data-48213`. Add your own digits, because bucket names must be unique across all of AWS.
3. Under **Default encryption**, choose server-side encryption with AWS Key Management Service keys (SSE-KMS). Pick the AWS managed key `aws/s3`, then create the bucket. Console labels can change, so check the current S3 documentation if they differ.
4. Upload a small text file with made-up content. Open the object, go to the **Properties** tab, and find the server-side encryption settings. They should show SSE-KMS.
5. Go to **VPC > Endpoints > Create endpoint**. Search the services for `bedrock` and read the service names listed. Then choose **Cancel**. Do not create the endpoint, because interface endpoints are billed while they exist.
6. Optional: from the AWS CLI on your own computer, check the bucket's encryption. Use your own bucket name:

```bash
aws s3api get-bucket-encryption --bucket my-org-ai-data-48213
```

The output is JSON. It should show `SSEAlgorithm` set to `aws:kms`.

7. Clean up: delete the object, then delete the bucket.

## Exam tips

- "Find PII or sensitive data in S3" points to **Amazon Macie**. Scanning workloads for software vulnerabilities is Amazon Inspector.
- "Reach Bedrock from a VPC without the public internet" points to **AWS PrivateLink**. It changes the network path; it is not the encryption control.
- "Control, rotate and audit the encryption key" points to a **KMS customer managed key**. "Store and rotate API keys or passwords" points to **Secrets Manager**.
- "Document training data origins" points to **SageMaker Model Cards**. Catalogue datasets with the **Glue Data Catalog**, and set fine-grained permissions with **Lake Formation**.
- Protecting your data and access is the customer's side of the shared responsibility model.

## Key terms

- **Customer managed key**: a KMS key you create, whose policy and rotation you control.
- **TLS**: the protocol that encrypts data in transit.
- **Interface VPC endpoint**: a private entry point to an AWS service inside your VPC, provided by PrivateLink.
- **PII**: personally identifiable information, such as names, phone numbers and addresses.
- **Data lineage**: the record of where data came from and how it changed.
- **Masking / anonymisation**: hiding or removing personal details so data can't be linked to a person.
