# Ways to work with AWS: the console, the CLI, SDKs, APIs and infrastructure as code

An engineer creates a storage bucket by clicking through the console. A week later the team needs the same bucket in three more environments, with exactly the same settings, and an auditor asks who changed a setting last Tuesday. Clicking worked once; it doesn't scale. AWS offers several ways in, and choosing the right one is part of working well in the cloud.

## Everything is an API call

Every action in AWS, from launching a server to reading a bill, is a request to an AWS **application programming interface (API)**. The request is signed with your credentials, checked against your permissions, and recorded by AWS CloudTrail. The console, the command line and the SDKs are different ways of making the same API calls.

## The four main ways in

| Way | What it is | Best for |
|---|---|---|
| **AWS Management Console** | A web interface in your browser (and the **AWS Console Mobile Application** for checking on the go) | Learning, exploring, viewing, one-time tasks |
| **AWS CLI** | Commands in a terminal, such as `aws s3 ls`; also available pre-authenticated in **AWS CloudShell** in the browser | Scripts and repeatable admin tasks |
| **AWS SDKs** | Libraries for languages such as Python, JavaScript, Java, .NET and Go | Calling AWS from your application code |
| **Infrastructure as code (IaC)** | Templates that describe resources, applied by a tool such as **AWS CloudFormation** (or the **AWS CDK**, which generates CloudFormation from code) | Creating whole environments consistently, reviewed like code |

For example, the same action, listing your S3 buckets, from the CLI:

```bash
aws s3 ls
```

and from Python with the SDK (boto3):

```python
import boto3
s3 = boto3.client("s3")
for bucket in s3.list_buckets()["Buckets"]:
    print(bucket["Name"])
```

## One-time operation or repeatable process

A simple rule helps:

- **One-time**: a quick look, a single change, exploring a new service. The console is fine.
- **Repeatable**: anything you will do again, in several environments or Regions, or that needs an audit trail and review. Put it in a script, or better, in infrastructure as code.

Infrastructure as code brings big benefits: environments are identical, changes are reviewed before they happen, a mistake can be rolled back, and a whole environment can be rebuilt from the template after a disaster.

## Credentials for each way in

- The **console** uses a sign-in: an IAM Identity Center user, an IAM user with a password, or federation from your company's identity provider, ideally with multi-factor authentication.
- The **CLI** and **SDKs** use programmatic credentials. Prefer short-lived credentials from IAM Identity Center or an IAM role; avoid long-term access keys, and never put keys in code.
- On AWS compute, such as Amazon EC2 or AWS Lambda, code gets temporary credentials from an attached **IAM role** automatically.

## Other managed ways to provision

- **AWS Elastic Beanstalk** provisions servers, load balancing and scaling for a web application from your uploaded code.
- **AWS Service Catalog** lets an organisation publish approved templates that teams launch themselves.

## Worked example: the bucket, done again

1. The engineer writes a short **AWS CloudFormation** template describing the bucket and its settings.
2. A colleague reviews the template like code.
3. The same template creates the bucket in all four environments, identically.
4. The next change is made in the template, reviewed, and applied; CloudTrail and version control show who changed what, and when.

## Try it

1. Open **AWS CloudShell** from the console's top bar and run `aws s3 ls` to list your buckets.
2. Run `aws sts get-caller-identity` to see which identity your commands use.
3. Close CloudShell. Nothing was created, so nothing to clean up.

## Exam tips

- The console, the CLI and the SDKs all call the same **AWS APIs**.
- "Repeatable, consistent environments" or "version-controlled infrastructure" points to **infrastructure as code** with **AWS CloudFormation**.
- "Call AWS from application code" points to the **SDKs**; "scripts in a terminal" points to the **AWS CLI**.
- "A one-time task by someone exploring" is the **console**.

## Key terms

- **API**: the interface programs use to send requests to a service.
- **AWS CLI**: the command line tool for AWS.
- **SDK**: a software development kit, a library for calling AWS from code.
- **Infrastructure as code (IaC)**: managing infrastructure with templates and code instead of by hand.
