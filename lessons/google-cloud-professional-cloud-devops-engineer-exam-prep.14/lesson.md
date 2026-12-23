# Securing CI/CD tooling: private pools, build service accounts and trusted triggers

A stranger forks your public repository and opens a pull request. The change looks harmless, but it also edits `cloudbuild.yaml` to print every secret the build can reach and to push an image to your production registry. If your trigger runs that pull request automatically, with a powerful service account, the attacker now controls your pipeline. A build system can deploy to production, so it deserves the same protection as production.

## What you are protecting against

- **Untrusted code running in your build**: pull requests from forks, or a compromised dependency.
- **Too much power in the build identity**: a build service account that can do far more than build.
- **Builds on the public internet**: build workers with public IP addresses that can send data anywhere, and can't reach private systems without opening them up.
- **Unreviewed changes to the pipeline itself**: the build config is code, and changing it changes what the pipeline does.

## Private pools

By default, Cloud Build runs on a **default pool**: Google-managed workers with public internet access. A **private pool** is a set of dedicated workers that Cloud Build runs for you, connected to your own **Virtual Private Cloud (VPC)** network by VPC Network Peering.

With a private pool you can:

- **Reach private resources**: a private GKE control plane, a database on a private IP address, or systems on-premises through Cloud VPN or Cloud Interconnect.
- **Turn off public egress**, so workers have no public IP addresses and can't send data to the internet.
- **Choose machine types and disk sizes** for the workers.
- **Work inside a VPC Service Controls perimeter**, which the default pool doesn't support.

```bash
gcloud builds worker-pools create private-pool \
  --region=us-central1 \
  --peered-network=projects/my-project/global/networks/build-vpc \
  --no-public-egress
```

The network needs private services access (an allocated IP range peered with Google) before you create the pool. A build then selects the pool in its config:

```yaml
options:
  pool:
    name: projects/my-project/locations/us-central1/workerPools/private-pool
```

With public egress off, builds can't download from public sites such as Docker Hub or PyPI. Pull dependencies through Artifact Registry remote repositories instead, and check the current documentation for how private pools reach Google APIs. Private pools are priced differently from the default pool, so check the current pricing page.

## A dedicated build service account per pipeline

Each build runs as one service account, and every step can use all of its permissions. Give each pipeline its own **user-specified service account**:

| Pipeline | Roles it needs |
|---|---|
| Pull request checks | Logs Writer only; it builds and tests, never publishes |
| Main branch build | Logs Writer, Artifact Registry Writer on one repository |
| Release to production | Logs Writer, Cloud Deploy Releaser, and permission to act as the deploy execution account |

Grant roles on single resources where you can, and never give a build account Owner or Editor. Remember that whoever creates or edits a trigger can choose any service account they are allowed to act as, so control who holds `roles/iam.serviceAccountUser` on powerful build accounts.

## Trusted triggers for pull requests

Pull request triggers run code that hasn't been reviewed yet. Cloud Build gives you two controls:

- **Comment control** (for GitHub pull request triggers): a build only starts after a trusted person comments `/gcbrun` on the pull request. The setting can require this for everyone, or for everyone except the repository's owners and collaborators. A pull request from a fork by an outsider then waits until a maintainer has read it.
- **Approval**: tick **Require approval before build executes** on any trigger. Builds wait in an "awaiting approval" state until someone with the Cloud Build Approver role (`roles/cloudbuild.builds.approver`) approves or rejects them in the console or with gcloud.

Combine them with a low-privilege service account for pull request builds, and keep secrets out of those builds entirely.

## VPC Service Controls

**VPC Service Controls** draws a **service perimeter** around projects, so data in Google services such as Cloud Build, Artifact Registry and Cloud Storage can't be copied out to projects outside it, even by someone with valid credentials. Put the build, registry and deploy projects inside one perimeter and run builds in a private pool inside it. Start in **dry-run mode** to see what would be blocked before you enforce the perimeter.

## Protecting the source and the pipeline file

The pipeline is only as trusted as the code that defines it.

- **Protect branches**: require reviews and passing checks before anything merges to `main`, and block force pushes.
- **Signed commits**: require commits signed with a verified key, so you know who wrote each change.
- **Review pipeline changes**: make a senior owner (for example through a `CODEOWNERS` entry) review every change to `cloudbuild.yaml`, Terraform for the pipeline and trigger settings.
- **Audit**: Cloud Audit Logs record who created or changed triggers, worker pools and IAM bindings.

## Worked example

A team has a public open-source repository and a private production service.

1. Pull requests run a trigger with comment control set to require a comment from a maintainer, as `pr-builder`, which can only write logs.
2. Merges to `main` run as `main-builder`, which can also push to one Artifact Registry repository.
3. Release builds run in a private pool with no public egress, inside a VPC Service Controls perimeter, need approval, and run as `release-builder`.
4. `main` is protected; changes to `cloudbuild.yaml` need a review from the platform team.

## Try it

1. In Cloud Shell, run `gcloud builds get-default-service-account` to see which account builds use by default.
2. List its roles: `gcloud projects get-iam-policy $(gcloud config get-value project) --flatten="bindings[].members" --filter="bindings.members:<the account email>" --format="value(bindings.role)"`. Note anything broader than a build needs.
3. In the console, open **Cloud Build > Triggers > Create trigger**. Find the **Approval** checkbox and, for a pull request event, the comment control options. Click **Cancel** without saving.
4. Clean up: nothing was created.

## Exam tips

- "Build must reach a private GKE cluster or an on-premises system" or "no public IP addresses" points to a private pool.
- "Prevent data exfiltration from build and registry services" points to VPC Service Controls, which needs a private pool for Cloud Build.
- "Pull requests from forks must not run automatically" points to comment control or approval on the trigger.
- "Least privilege for the pipeline" points to a dedicated user-specified service account per pipeline, not the default account.
- Protect the build config like code: branch protection, reviews and audit logs.

## Key terms

- **Private pool**: dedicated Cloud Build workers peered with your VPC network.
- **Comment control**: a trigger setting that waits for a trusted comment before building a pull request.
- **Build approval**: a trigger setting that holds builds until an approver allows them.
- **VPC Service Controls**: perimeters that stop data leaving a set of projects through Google APIs.
- **Branch protection**: rules that block unreviewed or unchecked changes to a branch.
