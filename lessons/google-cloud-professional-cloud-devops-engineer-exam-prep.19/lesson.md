# Auditing deployments and troubleshooting failed releases

At 10:40 the error rate on production jumps. Three questions come at once: what changed, who changed it, and how do we get back? On Google Cloud, the answers are already recorded across Cloud Build, Artifact Registry, Cloud Deploy and Cloud Audit Logs. You only need to know where to look, and in which order.

## The audit trail

A delivery leaves a trail in four places:

| Where | What it tells you |
|---|---|
| **Cloud Build history** | each build: trigger, source commit, service account, steps, logs and the image digests it pushed |
| **Artifact Registry** | each image: tags, digest, and the **build provenance** that links it to the build and source |
| **Cloud Deploy** | each release: its images and rendered manifests; each rollout: target, times, approvals and job logs |
| **Cloud Audit Logs** | who called which API and when, such as creating a release or approving a rollout |

**Admin Activity audit logs** are always on and record changes such as `CreateRelease`, `CreateRollout` and `ApproveRollout` in Cloud Deploy, or `CreateBuild` in Cloud Build. A Logs Explorer query shows the people and service accounts behind them:

```
protoPayload.serviceName="clouddeploy.googleapis.com"
protoPayload.methodName:"ApproveRollout"
```

**Build provenance** is a signed record that Cloud Build generates for the images it builds and pushes. It says which builder produced the image, from which source and commit, in which build:

```bash
gcloud artifacts docker images describe \
  us-central1-docker.pkg.dev/my-project/apps/web@sha256:<digest> --show-provenance
```

## Which digest is running where

Tags can move; digests cannot. To match what runs with what was built:

1. Read the digest from the runtime. On Cloud Run, the revision's details show the image digest. On GKE, the Deployment's pod template shows the image reference, and the pods' status shows the digest they pulled.
2. Find that digest in Artifact Registry and read its tags and provenance.
3. Find the Cloud Deploy release that contains the same digest, and its rollout history for that target.

If the digest on production doesn't appear in any release, someone deployed around the pipeline. That is a finding in itself.

## Release and rollout history, with logs

In **Cloud Deploy > Delivery pipelines**, open the pipeline. The **Releases** and **Rollouts** lists show what went where, when, and with which result. A failed rollout shows a failure reason. Its job runs link to logs for the **render** and **deploy** jobs, which run in Cloud Build, so the exact error is one click away. From the CLI:

```bash
gcloud deploy rollouts list --release=rel-43 \
  --delivery-pipeline=web-pipeline --region=us-central1
gcloud deploy rollouts describe rel-43-to-prod-0001 --release=rel-43 \
  --delivery-pipeline=web-pipeline --region=us-central1
```

A release can also fail before any rollout, at render time. Then the release itself shows a render failure, with its own logs.

## Common failures

| Symptom | Likely cause | Fix |
|---|---|---|
| Deploy job: permission denied, or `iam.serviceAccounts.actAs` | the execution service account lacks a role | grant the deploy role and Service Account User on the runtime identity |
| Image not found, or a placeholder left in the manifest | wrong image path, or the `--images` name doesn't match the placeholder | fix the path or name and create a new release |
| Rollout fails after deploy | the **verify job** failed | read the verify logs; the release may be bad |
| Job never starts or fails with a quota error | a quota, such as Cloud Run instances or Cloud Build concurrency | request more quota or reduce the deployment |
| New revision fails to start | an application problem, such as listening on the wrong port | check the service's logs, fix and release again |

Most first-time failures are the first row. Read the job's log before changing anything else.

## Mitigation first

When a release breaks production, restore service before you look for the cause. Roll the target back to the last good release:

```bash
gcloud deploy targets rollback prod \
  --delivery-pipeline=web-pipeline --region=us-central1
```

Cloud Deploy creates a new rollout of the previous successful release on that target. Because the old release's manifests are stored, the rollback doesn't depend on the broken code or a new build. Then investigate the bad release, using the trail above, and fix it in a new release.

## Worked example

At 10:40 errors rise on `prod`. The rollout history shows `rel-43` reached prod at 10:31, approved by a release manager. You roll back to `rel-42` and errors fall within minutes. Next, the release shows the digest, the provenance links it to a commit, and Cloud Build history shows that commit's build. The diff shows a changed connection-pool setting. You fix it and ship `rel-44` through staging.

## Try it

1. In a project that has used Cloud Deploy, open **Logging > Logs Explorer** and run `protoPayload.serviceName="clouddeploy.googleapis.com"`.
2. Open one entry and find the principal's email and the method name.
3. Open **Cloud Deploy > Delivery pipelines**, choose a rollout and follow its job's log link.
4. Nothing to clean up: you only read logs.

## Exam tips

- Who deployed: Cloud Audit Logs. What was deployed: the digest, its provenance, and the Cloud Deploy release.
- A permission error in a deploy job points to the execution service account.
- Prefer digests over tags when you trace or deploy.
- First move when a release breaks production: roll back to the last good release, then find the cause.

## Key terms

- **Admin Activity audit log**: an always-on record of who changed what through an API.
- **Build provenance**: a signed record of how and from what an image was built.
- **Image digest**: the content hash that identifies one exact image.
- **Render failure**: a release that could not produce its manifests.
- **Rollback**: a new rollout of the last good release on a target.
