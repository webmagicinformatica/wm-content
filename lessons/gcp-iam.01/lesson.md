# Service accounts done right: impersonation, short-lived tokens and Workload Identity Federation

A deployment pipeline needs to push images and update a Cloud Run service. Someone creates a service account, downloads a JSON key, and pastes it into the CI system's secrets. A year later the key is still valid, three people have copied it, and nobody knows whether it leaked. Google Cloud gives you better options: credentials that last an hour and are never written to a file.

## Service accounts are workload identities

A **service account** is an identity for software rather than a person. A Cloud Run service, a VM or a build runs as a service account, and IAM roles granted to it decide what that workload can do. Its address looks like `deployer@my-project.iam.gserviceaccount.com`.

Some services create **default service accounts**, such as the Compute Engine default service account. In older setups these were often granted broad roles such as Editor, and many workloads use them without anyone choosing to. Organizations can stop that automatic grant with an organization policy. Good practice:

- Create a **dedicated service account per workload or pipeline**, with only the roles it needs.
- Attach it explicitly when you deploy, instead of relying on a default.

## Two roles that let people use a service account

| Role | What it allows | Risk |
|---|---|---|
| `roles/iam.serviceAccountUser` | Attach the service account to a resource, for example deploy a Cloud Run service that runs as it | The person can make a workload act with that account's permissions |
| `roles/iam.serviceAccountTokenCreator` | Create short-lived tokens for the service account: impersonation | The person can act as the account directly, for as long as they hold the role |

Both effectively hand over the service account's permissions. Grant them on the **single service account**, never on the whole project, where they would cover every service account in it.

## Impersonation instead of key files

With **impersonation**, you use your own login to ask IAM for a short-lived token for the service account. No key file exists.

```bash
gcloud iam service-accounts add-iam-policy-binding \
  deployer@my-project.iam.gserviceaccount.com \
  --member="user:dev@example.com" \
  --role="roles/iam.serviceAccountTokenCreator"

gcloud run services list \
  --impersonate-service-account=deployer@my-project.iam.gserviceaccount.com

gcloud auth print-access-token \
  --impersonate-service-account=deployer@my-project.iam.gserviceaccount.com
```

Behind the scenes, `gcloud` calls the IAM Service Account Credentials API, which returns an access token that expires after **one hour** by default. Every call is logged with both identities: the service account that acted and the person who impersonated it. You can also set `gcloud config set auth/impersonate_service_account` to impersonate for every command in a configuration.

Why this beats keys:

- Nothing to leak from a laptop or a repository.
- Access ends when you remove the role; there is no key to hunt down.
- The audit trail names the real person.

## Workload Identity Federation for external systems

Workloads outside Google Cloud, such as GitHub Actions, GitLab CI, AWS or Azure, already have their own identity tokens. **Workload Identity Federation** lets Google Cloud trust those tokens, so the external workload gets short-lived Google credentials without a key.

- A **workload identity pool** holds external identities.
- A **provider** in the pool describes one identity source, for example GitHub's OIDC issuer, AWS, or an Azure tenant.
- **Attribute mappings** copy claims from the external token, such as the repository name, into Google attributes.
- An **attribute condition** limits who may use the provider at all, for example only repositories owned by `my-org`.

### Worked example: GitHub Actions

```bash
gcloud iam workload-identity-pools create github-pool \
  --location=global --display-name="GitHub"

gcloud iam workload-identity-pools providers create-oidc github \
  --location=global --workload-identity-pool=github-pool \
  --issuer-uri="https://token.actions.githubusercontent.com" \
  --attribute-mapping="google.subject=assertion.sub,attribute.repository=assertion.repository" \
  --attribute-condition="assertion.repository_owner == 'my-org'"
```

Then let one repository impersonate the `deployer` service account by granting `roles/iam.workloadIdentityUser` to the principal set `principalSet://iam.googleapis.com/projects/PROJECT_NUMBER/locations/global/workloadIdentityPools/github-pool/attribute.repository/my-org/octo-app`. In the workflow, the `google-github-actions/auth` action exchanges GitHub's token for Google credentials. Many resources also accept the federated principal directly in their IAM policies, without a service account in between.

## Workload Identity Federation for GKE

Inside Google Kubernetes Engine (GKE), pods run as **Kubernetes service accounts**. With Workload Identity Federation for GKE enabled, a Kubernetes service account becomes a Google principal: you grant IAM roles to it directly, or let it impersonate a Google service account. Pods get short-lived tokens from the GKE metadata server, so no keys are mounted as secrets.

## Auditing service account use

- **Cloud Audit Logs** record `GenerateAccessToken` calls and show who impersonated whom. These are Data Access audit logs, which are off by default, so turn them on for IAM where you need this trail.
- **Activity Analyzer** and service account insights show accounts and keys that have not been used recently.
- Review **key age** for any keys that must exist, and disable unused service accounts before deleting them.

## Try it

1. In a practice project, create a service account `demo-deployer` and grant it `roles/run.viewer` on the project.
2. Grant your own account `roles/iam.serviceAccountTokenCreator` on that service account only.
3. Run `gcloud run services list --impersonate-service-account=demo-deployer@PROJECT_ID.iam.gserviceaccount.com`.
4. Check that no user-managed key exists: `gcloud iam service-accounts keys list --iam-account=demo-deployer@PROJECT_ID.iam.gserviceaccount.com --managed-by=user`.
5. Clean up: `gcloud iam service-accounts delete demo-deployer@PROJECT_ID.iam.gserviceaccount.com`.

## Exam tips

- "Avoid long-lived credentials" or "no keys" points to impersonation inside Google Cloud and Workload Identity Federation outside it.
- An external CI system such as GitHub Actions should use Workload Identity Federation with an attribute condition, not a stored key.
- Grant Service Account User and Token Creator on one service account, never project-wide.
- Pods on GKE should use Workload Identity Federation for GKE, not mounted key files.

## Key terms

- **Service account**: an identity for a workload.
- **Impersonation**: acting as a service account with short-lived tokens from your own credentials.
- **Access token**: a short-lived credential, one hour by default.
- **Workload identity pool**: a container for trusted external identities.
- **Provider**: the configuration for one external identity source.
- **Attribute condition**: an expression that limits which external identities can use a provider.
