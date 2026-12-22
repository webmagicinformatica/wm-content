# Set up a Google Cloud project for agent labs: billing, budgets and APIs

You create a new cloud account, try a few services, and a month later a small charge appears from something you forgot to turn off. The labs that build the support-desk agent avoid that problem with a simple habit: every lab runs in one dedicated project, with a budget alert, a browser terminal and the one API the labs need.

## Why one project for every lab

A Google Cloud **project** is a container. It holds your resources, the APIs you have enabled, the permissions, and the link to a billing account.

Think of a separate lab project as a sandbox with a fence. You can build anything inside it, then knock everything down in one go. When you finish, deleting the project removes everything in it, so you don't have to hunt for a forgotten bucket, service or data store.

New accounts can usually start with free trial credits. The amount and terms change, so check the current free trial page before you rely on them.

## What can cost money

Most labs cost very little, but some activities bill while they exist or while they run. Labs that can cost money say so before you start and end with a clean-up section.

| Activity in the labs | What to know |
|---|---|
| Gemini model calls | Each request is billed; lab prompts are small |
| Agent Search apps and data stores | Delete them after the lab so they stop billing |
| Cloud Run services | Scale to zero when idle; delete at the end |
| Vector Search endpoints | Bill while deployed, so the labs use BigQuery vector search instead |
| Cloud Shell | No charge to use |

For real numbers, check the current pricing page for each product.

## Create the project and link billing

1. In the Google Cloud console, open the project picker at the top of the page and choose **New project**.
2. Project name: `agent-lab-<your initials>`.
3. Note the **project ID**. It must be unique across Google Cloud, so the console may add a suffix. Commands use the ID, not the name.
4. Link the project to your billing account or free trial when the console asks, or later under **Billing**.

## Add a budget with alerts

A **budget** is an amount you expect to spend in a period, such as a month. You attach **thresholds** to it, for example 50%, 90% and 100% of the amount. When actual spending, or the forecast, crosses a threshold, billing administrators get an email.

The path is **Billing > Budgets & alerts > Create budget**. Scope the budget to your lab project only, set a small amount, and keep the three thresholds.

The key point: **an alert is a warning, not a spending cap**. When it fires, nothing stops. Your resources keep running and billing continues until you stop or delete them.

## Work in Cloud Shell

**Cloud Shell** is a terminal in your browser, opened from the console toolbar, with no charge to use it. It gives you:

- the `gcloud` command line tool, Python and other common tools, already installed
- a built-in editor for writing agent code without installing anything locally
- a home directory that is kept between sessions, so your agent folder carries over from lab to lab
- your console sign-in, already available to commands and client libraries

Cloud Shell has usage limits; check the current documentation for them.

## Worked example: set defaults and enable the API

In Cloud Shell, set your default project and region, then enable the Agent Platform API. It still uses the Vertex AI service name, `aiplatform.googleapis.com`. Use your own project ID. The region below is only an example: pick one where the models you need are available.

```bash
gcloud config set project agent-lab-ab
gcloud config set compute/region us-central1

gcloud services enable aiplatform.googleapis.com

gcloud config list
```

The first two commands each print `Updated property`. Enabling the API can take a minute and ends with a message that the operation finished successfully. `gcloud config list` prints your active settings: check that the `project` line shows your lab project and the `region` line shows your region.

## Application Default Credentials, not keys

Your agent code must prove who it is when it calls Gemini. The safe way is **Application Default Credentials (ADC)**. Client libraries look for credentials in standard places, so your code never contains a secret.

- In Cloud Shell, your sign-in is used automatically.
- On your own computer, run this once:

```bash
gcloud auth application-default login
```

- Deployed code, for example on Cloud Run, uses the service account attached to it.

A key pasted into code is a long-lived secret. Every copy, commit or screenshot can leak it. Never put keys in code, prompts or agent instructions.

| Application Default Credentials | Keys in code |
|---|---|
| Libraries find them automatically | You paste a secret into a file |
| Your sign-in or a service account | A long-lived key |
| Nothing secret in your repository | Leaks with every copy or commit |

## Try it

1. In the console, choose **New project**, name it `agent-lab-<your initials>`, and link billing or your free trial.
2. Go to **Billing > Budgets & alerts > Create budget**. Scope it to the lab project, set a small amount, and keep alerts at 50%, 90% and 100%.
3. Open Cloud Shell from the toolbar.
4. Run the four commands from the worked example with your own project ID.
5. Confirm that `gcloud config list` shows your lab project.
6. Clean up: keep the project for the other labs. When you finish all of them, delete it with `gcloud projects delete <your-project-id>` (or **IAM & Admin > Settings > Shut down**). A deleted project can be restored for a recovery period; check the documentation for details.

## Common mistakes

- Treating a budget alert as a cap and leaving resources running after it fires.
- Creating lab resources in a work or shared project, which makes clean-up slow and risky.
- Using the project name in commands instead of the project ID.
- Downloading a service account key "just for the lab" instead of using ADC.
- Forgetting to enable `aiplatform.googleapis.com`, then reading the permission or "API not enabled" error as a code bug.

## Key terms

- **Project**: the container for resources, enabled APIs, permissions and the billing link.
- **Project ID**: the unique identifier that commands use.
- **Budget**: an expected spend for a period, with alert thresholds.
- **Threshold**: a percentage of the budget that triggers an email alert.
- **Cloud Shell**: a browser terminal with `gcloud`, Python and an editor.
- **Application Default Credentials (ADC)**: the standard way client libraries find credentials without keys in code.
