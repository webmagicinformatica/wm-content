# Consoles, command lines, SDKs and APIs: four ways to drive any cloud

You need a storage bucket. You could click through a web page, type one command, write a few lines of Python, or describe the bucket in a file and let a tool create it. All four end in the same place: an API request to the provider. Knowing when to use each one saves time and mistakes.

## The web console

Every provider has a browser-based console:

- **AWS Management Console**
- **Azure portal**
- **Google Cloud console**

The console is the best place to learn, explore what a service offers, look at what exists and do one-off tasks. Each provider also has a mobile app for checking on resources and alerts on the go.

The weakness of the console is repetition. Clicking through the same twenty settings for every new environment is slow, and it is easy to miss one.

## Command lines and cloud shells

A **command-line interface (CLI)** lets you do the same things by typing commands:

| Provider | CLI | Browser-based shell |
|---|---|---|
| AWS | AWS CLI (`aws`) | AWS CloudShell |
| Microsoft Azure | Azure CLI (`az`) and Azure PowerShell | Azure Cloud Shell |
| Google Cloud | gcloud CLI (`gcloud`) | Cloud Shell |

The browser-based shells open from the console with the CLI already installed and signed in as you, so you can start without installing anything. Commands are quick, easy to repeat and easy to save in a script.

Creating a bucket or container with each CLI:

```bash
# AWS
aws s3 mb s3://my-practice-bucket-12345 --region eu-west-1
# Azure (in an existing storage account)
az storage container create --account-name mystorageacct12345 --name practice --auth-mode login
# Google Cloud
gcloud storage buckets create gs://my-practice-bucket-12345 --location=europe-west1
```

Bucket names on Google Cloud and AWS must be unique across all customers, so choose your own name.

## SDKs and client libraries

A **software development kit (SDK)**, or client library, lets programs talk to the cloud in a language such as Python, JavaScript, Java, Go or .NET. Applications use SDKs to read files from storage or send messages, and scripts use them to automate tasks.

The same bucket in Python, with the Google Cloud client library:

```python
from google.cloud import storage

client = storage.Client()
bucket = client.create_bucket("my-practice-bucket-12345", location="europe-west1")
print(f"Created {bucket.name}")
```

The library handles signing in, building the request and reading the reply.

## The API underneath

Every action is an authenticated **HTTPS request** to the provider's API. The console, the CLI and the SDKs are all clients of that same API. When you click **Create** in the console, the page sends an API request on your behalf.

This has two useful consequences:

- Anything you can do in the console, you can usually automate.
- Permissions work the same way whichever tool you use. If you are not allowed to delete a bucket, the CLI won't let you either.

## Infrastructure as code: the fourth way

With **infrastructure as code** (IaC), you describe the resources you want in files, and a tool creates, updates or deletes them to match. Examples are Terraform, AWS CloudFormation, Bicep for Azure, and Pulumi. Because the files can be reviewed, versioned and run again, you get the same environment every time. This topic deserves its own deeper look later.

## AI assistants in the consoles

Each console now includes an AI assistant: **Amazon Q Developer** on AWS, **Azure Copilot (formerly Microsoft Copilot in Azure)** and **Gemini Cloud Assist** on Google Cloud. They can explain a service, help troubleshoot, and suggest commands or configurations. Treat their output as a suggestion: read and check a command before you run it, especially anything that deletes or opens access.

## Which to use when

| Task | Good choice |
|---|---|
| Learning a new service, a one-off look | Console |
| A quick repeatable task, a small script | CLI or cloud shell |
| An application that uses cloud services | SDK |
| Environments you build again and again | Infrastructure as code |

## A worked example

Lina is learning storage. She first creates a bucket in the console to see every option. Next she opens Cloud Shell and creates a second bucket with one command. Her application then uploads files to it with the Python library. When her team needs the same setup for test and production, they write it as infrastructure as code.

## Try it

1. Open the console of a cloud where you have a practice account.
2. Open its browser-based shell (AWS CloudShell, Azure Cloud Shell or Cloud Shell).
3. Run a read-only command: `aws s3 ls`, `az group list --output table` or `gcloud projects list`.
4. Read-only commands create nothing, so there is nothing to clean up.

## Common mistakes

- Doing everything in the console, then being unable to repeat it exactly.
- Running a command suggested by an AI assistant without reading it.
- Thinking the CLI bypasses permissions. It uses the same API and the same checks.
- Saving access keys in scripts instead of using the signed-in cloud shell or a proper identity.

## Key terms

- **Console**: the provider's web interface.
- **CLI**: a command-line tool for working with a cloud.
- **Cloud shell**: a browser-based terminal with the CLI installed and signed in.
- **SDK or client library**: code that lets programs call cloud APIs.
- **API**: the set of HTTPS requests the provider accepts; every tool uses it.
- **Infrastructure as code (IaC)**: describing resources in files that a tool turns into real resources.
