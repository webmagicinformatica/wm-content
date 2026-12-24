# Service accounts: create, attach and grant, without keys

An app on a virtual machine needs to read files from a Cloud Storage bucket. A common first attempt is to create a service account key, copy the JSON file onto the VM and point the app at it. Months later the file turns up in a Git repository. There is a better way that involves no key at all: attach a service account to the resource and let Google Cloud hand out short-lived tokens.

## What a service account is

A **service account** is an identity for code rather than a person. It has an email address such as `app-sa@my-project.iam.gserviceaccount.com`, and it plays two parts:

- **As a principal**, it is granted roles, like a user: "this service account can read objects in that bucket".
- **As a resource**, it has its own IAM policy that says which people or workloads may use it: "the deploy pipeline may attach it; Priya may impersonate it".

Keeping those two policies apart is the key to using service accounts safely.

## Kinds of service accounts

- **User-managed service accounts**: ones you create, usually one per application.
- **Default service accounts**: some products create one when you enable them, for example the Compute Engine default service account `PROJECT_NUMBER-compute@developer.gserviceaccount.com`. In older projects it was automatically given the Editor role, which is far too much. New organizations have a secure-by-default organization policy that stops that automatic grant.
- **Service agents** (Google-managed service accounts): accounts that Google Cloud services use to act on your resources, with names like `service-PROJECT_NUMBER@gcp-sa-SERVICE.iam.gserviceaccount.com`. You usually leave them alone, but sometimes grant them a role, for example so Cloud Storage can publish events to Pub/Sub.

## Attach, don't download

Most compute services can **run as** a service account: Compute Engine VMs, Cloud Run services and jobs, Cloud Run functions, GKE workloads and more. When code runs there, the client libraries and `gcloud` ask the local **metadata server** for an access token for the attached account. The token lasts about an hour and is refreshed automatically. There is no file to copy, leak or rotate.

For a VM, also set the access scope to `cloud-platform` and control what the VM can do with IAM roles alone. Older narrow scopes are a legacy mechanism.

## Who may use a service account

Attaching a service account to a resource lets that resource act with all the account's permissions, so it is itself a permission:

| You want to... | You need, on the service account |
|---|---|
| Attach it to a VM, Cloud Run service or other resource | `roles/iam.serviceAccountUser` (Service Account User) |
| Impersonate it from gcloud or code (get its tokens) | `roles/iam.serviceAccountTokenCreator` (Service Account Token Creator) |
| Manage it (rename, disable, delete) | `roles/iam.serviceAccountAdmin` |

Grant these on the individual service account, not on the whole project, or the person can use every service account in the project.

## Good practice

- One service account per application, named for it.
- Grant it predefined roles on the resources it needs, never basic roles.
- Don't create keys. Organization policies such as "Disable service account key creation" enforce this, and new organizations have it on by default.
- Disable service accounts you no longer use, then delete them later; deleting one by mistake breaks whatever runs as it.

## Worked example: a VM that reads a bucket

```bash
# 1. Create the service account
gcloud iam service-accounts create app-sa --display-name="Inventory app"

# 2. Let it read objects in one bucket only
gcloud storage buckets add-iam-policy-binding gs://inventory-files-example \
  --member="serviceAccount:app-sa@my-project.iam.gserviceaccount.com" \
  --role="roles/storage.objectViewer"

# 3. Run a VM as that account
gcloud compute instances create inventory-vm --zone=us-central1-a \
  --machine-type=e2-micro \
  --service-account=app-sa@my-project.iam.gserviceaccount.com \
  --scopes=cloud-platform
```

To run step 3 you need Service Account User on `app-sa`. On the VM, `gcloud storage ls gs://inventory-files-example` works with no setup, and creating a bucket fails with a permission error, because the account has only the role it needs.

## Try it

1. Create a service account `practice-sa` in your practice project.
2. Grant it `roles/storage.objectViewer` on one bucket you own (create a bucket first if needed).
3. Look at its own policy: `gcloud iam service-accounts get-iam-policy practice-sa@PROJECT_ID.iam.gserviceaccount.com`.
4. List its keys with `gcloud iam service-accounts keys list --iam-account=...` and confirm there are no user-managed keys.
5. Clean up: delete `practice-sa` with `gcloud iam service-accounts delete` and delete the bucket if you created one.

## Exam tips

- Code on Google Cloud should run as an attached service account; a downloaded key is the wrong answer when another option exists.
- Attaching needs Service Account User on the account; impersonating needs Service Account Token Creator.
- The Compute Engine default service account may have Editor in older projects: replace it with a dedicated, minimal account.
- Service agents are Google-managed; sometimes a scenario needs you to grant one a role (for example Pub/Sub Publisher for the Cloud Storage service agent).

## Key terms

- **Service account**: an identity for workloads, which is both a principal and a resource.
- **Default service account**: one a product creates automatically when you enable it.
- **Service agent**: a Google-managed service account a Google Cloud service uses.
- **Metadata server**: the local endpoint that gives attached code short-lived tokens.
- **Service Account User**: the role needed to attach a service account to a resource.
- **Service Account Token Creator**: the role needed to impersonate a service account.
