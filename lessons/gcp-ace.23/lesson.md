# Google-managed service accounts and service agents, and managing who can use a service account

You open a project's IAM page and tick **Include Google-provided role grants**. Suddenly there are accounts you never created, with names like `service-123456789012@gcp-sa-artifactregistry.iam.gserviceaccount.com`. One of them, the Compute Engine default service account, has the Editor role. Who are these accounts, and which of them should you worry about?

## Three kinds of service account

| Kind | Who creates it | Example | What to do |
|---|---|---|---|
| **User-managed** | You | `app-sa@my-proj.iam.gserviceaccount.com` | Use for workloads, with minimum roles |
| **Default** | Google, when you enable some APIs | Compute Engine default: `PROJECT_NUMBER-compute@developer.gserviceaccount.com` | Replace with dedicated accounts |
| **Service agents** (Google-managed) | Google, for a product to act in your project | `service-PROJECT_NUMBER@gcp-sa-SERVICE.iam.gserviceaccount.com` | Leave in place; grant extra access when a feature needs it |

## Default service accounts

When you enable Compute Engine, Google creates the **Compute Engine default service account**, and new VMs use it unless you choose another. In older projects it was automatically given the **Editor** role, which is far more than most workloads need.

- The organization policy **`iam.automaticIamGrantsForDefaultServiceAccounts`**, when enforced, stops that automatic Editor grant. Newer organizations enforce it by default; check yours.
- Better practice: create a **dedicated service account per workload** with only the roles it needs, attach it to the VM, Cloud Run service or GKE workload, and stop using the default account.

## Service agents

A **service agent** is a Google-managed service account that a product uses to act on your resources, for example to pull images, write logs or encrypt data. Google creates it and grants it a role such as `roles/run.serviceAgent` or `roles/container.serviceAgent` in your project. Most service agent names follow the pattern `service-PROJECT_NUMBER@gcp-sa-*.iam.gserviceaccount.com`; a few older ones use other domains.

- **Don't remove** a service agent's own role; the product will stop working.
- **Do grant** it extra access when a feature reaches outside its project:
  - **CMEK**: give the service agent of the product that stores the data `roles/cloudkms.cryptoKeyEncrypterDecrypter` on the Cloud KMS key.
  - **Another project's Artifact Registry**: give the pulling service's agent (or the runtime service account, depending on the product) `roles/artifactregistry.reader` on the repository.

```bash
gcloud storage service-agent --project=my-proj
gcloud kms keys add-iam-policy-binding data-key \
  --keyring=app-ring --location=us-central1 \
  --member="serviceAccount:service-123456789012@gs-project-accounts.iam.gserviceaccount.com" \
  --role="roles/cloudkms.cryptoKeyEncrypterDecrypter"
```

The first command prints the Cloud Storage service agent's address; the second lets it use the key for CMEK buckets.

## A service account is also a resource

A service account is an **identity** (it can be granted roles) and a **resource** (it has its own IAM policy). That policy decides who can use it:

- **Service Account User** (`roles/iam.serviceAccountUser`): lets a person **attach** the account to a VM, Cloud Run service or other resource, and so act through that workload.
- **Service Account Token Creator** (`roles/iam.serviceAccountTokenCreator`): lets a person **impersonate** it and create short-lived tokens.

Grant these on the **service account itself**, not on the project, so a person can use only the accounts they need.

```bash
gcloud iam service-accounts get-iam-policy deploy-sa@my-proj.iam.gserviceaccount.com

gcloud iam service-accounts add-iam-policy-binding \
  deploy-sa@my-proj.iam.gserviceaccount.com \
  --member="user:eng@example.com" \
  --role="roles/iam.serviceAccountTokenCreator"
```

## Lifecycle and keys

- **Disable** an account to stop it at once without losing its bindings: `gcloud iam service-accounts disable`. Enable it again if something breaks.
- **Delete** when you are sure. For up to 30 days you can **undelete** it with `gcloud iam service-accounts undelete` and its unique numeric ID. Undelete restores the account with its roles. It fails if a new account with the same name now exists, and it works only with gcloud or the API.
- **Keys**: downloaded keys are long-lived secrets. The organization policy **`iam.managed.disableServiceAccountKeyCreation`** (or the legacy `iam.disableServiceAccountKeyCreation`) blocks key creation, and newer organizations enforce it by default. Use attached service accounts, impersonation or Workload Identity Federation instead.

## Worked example

A team's VMs run as the Compute Engine default account with Editor. You create `web-sa` with only the roles the app needs, give the deployment engineer Service Account User on `web-sa`, switch the instance template to `web-sa`, then enforce `iam.automaticIamGrantsForDefaultServiceAccounts` and remove Editor from the default account. A security engineer gets Token Creator on `web-sa` to test access by impersonation.

## Try it

1. In **IAM & Admin > IAM**, tick **Include Google-provided role grants** and identify the service agents.
2. Create a service account `lab-sa` and view its policy with `get-iam-policy`.
3. Grant yourself Token Creator on `lab-sa`, then run `gcloud storage buckets list --impersonate-service-account=lab-sa@PROJECT_ID.iam.gserviceaccount.com`.
4. Disable `lab-sa`, then enable it again.
5. Clean up: `gcloud iam service-accounts delete lab-sa@PROJECT_ID.iam.gserviceaccount.com`.

## Exam tips

- Service agents are Google-managed; grant them access for CMEK or cross-project pulls, but don't remove their own roles.
- "Let an engineer deploy VMs that run as a service account" points to Service Account User on that account; "let them impersonate it" points to Token Creator.
- Replace the Compute Engine default service account with dedicated, least-privilege accounts.
- Block downloadable keys with `iam.managed.disableServiceAccountKeyCreation` (legacy: `iam.disableServiceAccountKeyCreation`); newer organizations enforce it by default.

## Key terms

- **Service agent**: a Google-managed service account a product uses in your project.
- **Default service account**: an account Google creates when you enable some APIs.
- **Service Account User**: a role to attach a service account to resources.
- **Service Account Token Creator**: a role to impersonate a service account.
- **Undelete**: restoring a recently deleted service account.
