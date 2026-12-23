# Set up a Google Cloud lab project: billing, budget alerts, Cloud Shell and gcloud

You finish a few weeks of practice in Google Cloud and want to tidy up. There is a virtual machine you forgot, a storage bucket from an early test, and an API you can't remember turning on. Some of it may still be costing money. Finding every piece takes longer than building it did.

A little setup on day one avoids this. This page shows you how to create a dedicated lab project, protect it with a budget alert, and work in it from Cloud Shell with `gcloud`.

## One project for your practice work

A **project** is the basic container in Google Cloud. Every resource, such as a VM, a bucket or a Cloud Run service, belongs to exactly one project. APIs are enabled per project, and billing is linked per project.

That makes a dedicated lab project a sandbox with a fence. Everything you build for a course or a study goal goes in it, and when you're done you delete the project and everything inside goes with it. Nothing is left behind in your other work.

A few points to know:

- **Project ID**: a globally unique, permanent identifier such as `lab-practice-1234`. You choose it when you create the project, and you can't change it later.
- **Billing account**: pays for the project. New Google Cloud customers usually get free trial credits; check the current free trial page for the amount and how long they last.
- **What costs money**: anything that keeps running or keeps data, such as VMs, databases, load balancers, stored container images and high log volumes. Many serverless services have free tiers that cover light practice. Check the current pricing pages for each product.
- **Deleting a project**: it is shut down at once and fully removed after a recovery period of about 30 days, during which you can restore it.

## A budget alert, not a spending cap

A **budget** watches the cost of a billing account, or of selected projects, against an amount you choose. You add **thresholds**, for example 50%, 90% and 100%, and Cloud Billing emails the billing administrators when actual or forecast cost crosses each one.

The important point: **a budget alert does not stop spending**. It only tells you. If you need resources to stop automatically, you have to build that yourself, for example a budget that publishes to Pub/Sub and a function that reacts. For a lab project, an early email is usually enough, because you will then clean up by hand.

When you use free trial credits, look at the budget's credit settings. If credits are subtracted, your cost may show as zero while you are still using up credits. Untick the promotional credits if you want to be warned about usage itself.

## Cloud Shell: a terminal in your browser

**Cloud Shell** is a free, browser-based terminal that you open from the console toolbar. It runs a small temporary VM with your home directory kept between sessions. It comes with the tools you need already installed: the `gcloud` CLI, Terraform, Docker, `kubectl`, Python, Git and a built-in code editor. It is already signed in as you, so there are no credentials to set up.

## gcloud configuration

`gcloud` reads defaults from its active **configuration**, so you don't have to type `--project` and `--region` on every command.

```bash
gcloud config set project lab-practice-1234
gcloud config set compute/region us-central1
gcloud config set run/region us-central1
gcloud config list
```

`gcloud config list` prints the active account, project and any properties you set. Each product reads its own region property, so Cloud Run uses `run/region` and Compute Engine uses `compute/region`.

Most products need their API enabled in the project before you can use them:

```bash
gcloud services enable run.googleapis.com cloudbuild.googleapis.com
gcloud services list --enabled
```

## Credentials for local tools

Tools such as Terraform and the Google Cloud client libraries look for **Application Default Credentials (ADC)**. In Cloud Shell, ADC already works. On your own computer, run:

```bash
gcloud auth application-default login
```

This stores a credential for your own user account in a well-known local file, and the tools find it automatically.

**Never download service account keys** for practice work. A key file is a long-lived password: anyone who copies it can act as that service account until someone deletes the key. Use your own login through ADC, or service account impersonation, which gives short-lived tokens. Many organizations block key creation with an organization policy for this reason.

## Worked example: from new project to working terminal

1. In the console, open the project picker and choose **New project**. Enter a name, keep or edit the generated project ID, and select your billing account.
2. Go to **Billing > Budgets & alerts > Create budget**. Scope it to the new project, set a small amount, and add thresholds at 50%, 90% and 100%.
3. Click the **Activate Cloud Shell** icon in the console toolbar.
4. Run `gcloud config set project` with your project ID, set your default region, and enable the APIs you need.
5. Run `gcloud config list` and `gcloud services list --enabled` to confirm.

## Try it

1. Create a project for practice and link it to your billing account or free trial.
2. Create a budget for it with thresholds at 50%, 90% and 100% of a small amount.
3. In Cloud Shell, set the project and a default region, then enable one API, for example `run.googleapis.com`.
4. Check the result with `gcloud config list` and `gcloud services list --enabled`.
5. Clean up: if you won't use the project again, delete it with `gcloud projects delete PROJECT_ID`, and delete the budget under Budgets & alerts.

## Exam tips

- A budget alert notifies; it never caps spending. To stop spend automatically, a scenario needs programmatic budget notifications, for example through Pub/Sub, and an action you build.
- Projects are the unit of API enablement, billing and clean-up. "Remove everything at once" points to deleting a project.
- Prefer ADC and short-lived credentials. An answer that downloads a service account key is usually wrong when another option exists.
- Cloud Shell is the quickest way to get a ready, signed-in environment with `gcloud` and Terraform installed.

## Key terms

- **Project**: the container for resources, APIs, IAM and billing in Google Cloud.
- **Budget**: a cost amount with alert thresholds; it notifies but does not stop spending.
- **Cloud Shell**: a free browser terminal with Google Cloud tools preinstalled.
- **gcloud configuration**: a named set of defaults, such as account, project and region.
- **Application Default Credentials (ADC)**: the standard way client libraries and tools find credentials.
- **Service account key**: a long-lived credential file for a service account; avoid creating one.
