# Cloud Deploy: delivery pipelines, targets, releases and rollouts

Your build pipeline has just pushed a new container image. Someone now has to put it on staging, check it, and later put exactly the same thing on production. If that someone is a person running commands from a laptop, you can never be quite sure what production is running or how it got there. Cloud Deploy turns that promotion into a managed, recorded process.

## What Cloud Deploy is

**Cloud Deploy** is Google Cloud's managed continuous delivery service. It takes an artifact that continuous integration has already built, such as an image in Artifact Registry, and delivers it through an ordered list of environments. It records every step, so you always know which release is on which environment. It does not build code; Cloud Build or another CI system does that.

## The four objects

| Object | What it is | Example |
|---|---|---|
| **Delivery pipeline** | The ordered path a release follows | `web-pipeline`: staging, then prod |
| **Target** | One place to deploy to | a Cloud Run location or a GKE cluster |
| **Release** | One version of the app, ready for every target | `rel-42`, built from one image digest |
| **Rollout** | One release deployed to one target | `rel-42-to-prod-0001` |

Target types include **Cloud Run** (a project and region), **GKE** clusters, **GKE attached clusters** (clusters on other clouds or on-premises that are registered to a fleet) and **custom targets**, where you supply a container that does the deployment for a system Cloud Deploy doesn't support natively.

A release is **immutable**. When you create it, Cloud Deploy **renders** a manifest for every target in the pipeline and stores them. Promotion never re-renders, so production gets exactly the manifests that were rendered when the release was created.

## Defining the pipeline: clouddeploy.yaml

You describe the pipeline and its targets in YAML, usually in a file called `clouddeploy.yaml`, and register it with `gcloud deploy apply`:

```yaml
apiVersion: deploy.cloud.google.com/v1
kind: DeliveryPipeline
metadata:
  name: web-pipeline
serialPipeline:
  stages:
  - targetId: staging
  - targetId: prod
---
apiVersion: deploy.cloud.google.com/v1
kind: Target
metadata:
  name: staging
run:
  location: projects/my-project/locations/us-central1
---
apiVersion: deploy.cloud.google.com/v1
kind: Target
metadata:
  name: prod
requireApproval: true
run:
  location: projects/my-project/locations/us-east1
```

```bash
gcloud deploy apply --file=clouddeploy.yaml --region=us-central1
```

The pipeline and its targets live in one region. A Cloud Run target can still deploy to a service in another region, as `prod` does here. `requireApproval: true` makes every rollout to that target wait for a person to approve it.

## Creating a release and promoting it

A release needs a Skaffold configuration and the manifests it renders, such as a Cloud Run service YAML. The manifest uses an image placeholder, and you supply the real image when you create the release. Use the **digest**, not just a tag, so the release can never point to different content later:

```bash
gcloud deploy releases create rel-42 \
  --delivery-pipeline=web-pipeline --region=us-central1 \
  --images=web=us-central1-docker.pkg.dev/my-project/apps/web@sha256:<digest>
```

Creating the release starts a rollout to the first target. When staging looks good, you **promote** the release to the next target:

```bash
gcloud deploy releases promote --release=rel-42 \
  --delivery-pipeline=web-pipeline --region=us-central1
```

In the console, the pipeline page shows each target as a box. A **Promote** button moves the release to the right, and a target that needs approval shows **Review** until someone approves.

## Execution service accounts

Cloud Deploy runs render and deploy jobs as an **execution service account**. By default that is the Compute Engine default service account, but a dedicated account per pipeline is better practice. You set it per target in `executionConfigs`. For Cloud Run it needs:

- `roles/clouddeploy.jobRunner` to run Cloud Deploy jobs;
- `roles/run.developer` to create and update Cloud Run services;
- `roles/iam.serviceAccountUser` on the service's runtime identity, so it can deploy a service that runs as that account.

For GKE, it needs a role such as `roles/container.developer` instead of the Cloud Run role. The person creating a release also needs permission to act as the execution service account. Most first failures come from one of these roles missing.

## History and rollback

Every release and rollout stays in the pipeline's history: which image, which manifests, who approved, when it finished and the logs of each job. To go back, roll back the target. Cloud Deploy creates a new rollout of the last successful release on that target:

```bash
gcloud deploy targets rollback prod \
  --delivery-pipeline=web-pipeline --region=us-central1
```

A rollback is itself a recorded rollout, so the history stays complete.

## Worked example

1. CI pushes `web` and prints its digest.
2. You create `rel-42` from that digest. Cloud Deploy renders manifests for staging and prod and rolls out to staging.
3. Tests pass on staging, so you promote `rel-42`. The prod rollout waits at **Pending approval**.
4. An approver reviews and approves. The prod rollout deploys the manifest that was rendered in step 2.
5. An hour later errors rise, so you roll back prod to `rel-41` while you investigate.

## Try it

1. In a test project, enable the Cloud Deploy API and open **Cloud Deploy > Delivery pipelines**.
2. Save the YAML above with your project ID and run `gcloud deploy apply`.
3. Open the pipeline and see two empty target boxes, staging and prod.
4. Clean up: `gcloud deploy delivery-pipelines delete web-pipeline --force --region=us-central1` (this also deletes its releases and rollouts), then delete the two targets with `gcloud deploy targets delete staging --region=us-central1` and the same for `prod`.

## Exam tips

- Release versus rollout: a release is the version, a rollout is that version on one target.
- Manifests are rendered once, at release creation, so promotion is consistent.
- A deploy that fails with a permission error usually points to the execution service account's roles.
- To restore service quickly, roll back the target to the last good release; investigate afterwards.
- Cloud Deploy delivers what CI built. It does not replace Cloud Build.

## Key terms

- **Delivery pipeline**: the ordered sequence of targets a release moves through.
- **Target**: one deployment destination, such as a Cloud Run location or a GKE cluster.
- **Release**: an immutable version with manifests rendered for every target.
- **Rollout**: the deployment of one release to one target.
- **Execution service account**: the identity that runs render and deploy jobs.
- **Promotion**: moving a release to the next target in the pipeline.
