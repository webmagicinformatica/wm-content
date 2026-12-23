# Managing environments: staging, production, ephemeral and serverless

A change passes every test in staging and then fails in production. The cause turns out to be a setting that only production had, added by hand months ago. Most environment problems look like this: the environments drifted apart. This page covers how to keep staging, production and short-lived preview environments consistent, while still giving each the configuration and policy it needs.

## Environment parity

**Parity** means your environments differ only where they must. Three rules get you most of the way:

- **Same artifact.** Build the container image once and promote the same image, by **digest**, from staging to production. Never rebuild for production.
- **Same templates.** The same Terraform modules and the same Kubernetes or Cloud Run definitions describe every environment.
- **Different configuration.** Only values change: project, region, replica count, instance limits, feature flags and which secret to read.

If production needs something staging doesn't have, it goes in code and review, not in a console click.

## Ephemeral preview environments

An **ephemeral environment** is a short-lived copy of your app created for one pull request (PR). Reviewers open a real URL, automated tests run against it, and it is deleted when the PR closes.

A typical flow:

1. A PR trigger in Cloud Build builds the image.
2. The pipeline deploys it as its own service, for example `hello-devops-pr-42`, with labels such as `env=preview` and `pr=42`.
3. Tests run against the preview URL and the result is posted to the PR.
4. When the PR is merged or closed, a pipeline step deletes the service.

Things go wrong when deletion is forgotten, so add a safety net: a scheduled job (for example Cloud Scheduler calling a Cloud Run job) that deletes anything labelled `env=preview` older than a set time to live (TTL). Labels also let you see what previews cost in billing reports. Keep previews in a separate non-production project, with test data only.

On GKE the same idea uses one **namespace** per PR, deleted when the PR closes.

## Configuration per environment

Avoid copying whole folders per environment. Keep one base and small differences:

| Tool | How it varies by environment |
|---|---|
| **Kustomize** | A `base/` folder with the manifests and `overlays/staging` and `overlays/prod` that patch replicas, resources or config |
| **Terraform variables** | One module, a `staging.tfvars` and a `prod.tfvars` |
| **Terraform workspaces** | One configuration and backend, a separate state per workspace |
| **Separate root configurations** | A small root per environment calling shared modules, each with its own state bucket and permissions |
| **Parameter Manager** | Versioned configuration parameters (plain, YAML or JSON) that can reference Secret Manager secrets |

Workspaces are quick, but every environment shares one backend and one set of credentials, and it is easy to apply to the wrong workspace. For production, **separate state per environment**, ideally in each environment's own project, gives stronger isolation. A Kustomize overlay is short:

```yaml
# overlays/prod/kustomization.yaml
resources:
  - ../../base
patches:
  - path: replicas.yaml
```

**Parameter Manager** is a newer service for application configuration. It keeps versions of each parameter, so you can see and roll back a configuration change the same way you would a secret. Check the current documentation for its formats and how your runtime reads it.

## Serverless environments

Cloud Run makes environments cheap, which is useful but needs discipline.

- A **service** is the stable thing with a URL. Each deploy creates an immutable **revision**.
- A revision **tag** gives a revision its own URL without sending it production traffic, which is handy for testing before a release:

```bash
gcloud run deploy hello-devops --image=IMAGE_URL \
  --region=us-central1 --no-traffic --tag=candidate
```

- Put staging and production in **separate projects**. Then IAM, quotas, budgets and audit logs separate cleanly, and a mistake in staging can't touch production.
- Use the same service definition in both, with different settings such as minimum instances, maximum instances and the runtime service account.

## Policy per environment

Configuration is not the only thing that should differ. Policy should be **stricter in production**:

- **Organization policies** set on the production folder: for example no service account keys, no public IPs, allowed regions only.
- **Policy Controller** on GKE clusters: constraints in **dry run** (audit only) in staging while you tune them, and **enforced** in production.
- **IAM**: developers can deploy to staging; in production only the pipeline's service account deploys, and people get read access plus a break-glass process.

## Worked example

`hello-devops` lives in two projects, `hello-staging` and `hello-prod`. One Cloud Build pipeline builds the image once. Cloud Deploy releases the same digest to a staging target, then to production after approval. The Cloud Run definitions are the same file; a per-target value sets maximum instances to 5 in staging and 50 in production. Production's folder enforces the resource locations constraint, and only `deploy-runner` can deploy there. A PR opens `hello-devops-pr-42` in a third, preview project, which a nightly job deletes if it is more than three days old.

## Try it

In Cloud Shell, with a project that has the Cloud Run API on (this costs nothing when idle):

1. Deploy a sample: `gcloud run deploy preview-try --image=us-docker.pkg.dev/cloudrun/container/hello --region=us-central1 --labels=env=preview --allow-unauthenticated`. If an organization policy blocks public access, drop the last flag.
2. List previews by label: `gcloud run services list --filter="metadata.labels.env=preview"`.
3. Clean up: `gcloud run services delete preview-try --region=us-central1 --quiet`.

## Exam tips

- Promote the **same image digest** through environments; never rebuild for production.
- Preview environments per PR need **automatic deletion** plus labels and a TTL safety net.
- Prefer **overlays and variables** over copied folders; prefer **separate state** for production over shared workspaces.
- Separate **projects** per environment give clean IAM, quota and billing boundaries.
- Stricter **policy** in production: organization policies on the folder, enforced Policy Controller constraints, no human deploy rights.

## Key terms

- **Parity**: environments that differ only in configuration.
- **Ephemeral environment**: a short-lived environment for one change, deleted automatically.
- **Overlay**: a Kustomize folder that patches a shared base.
- **Revision tag**: a name attached to one Cloud Run revision that gives it its own URL.
- **Parameter Manager**: a Google Cloud service for versioned configuration parameters.
