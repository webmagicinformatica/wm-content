# Artifact repositories: configuring S3 and MinIO, key-only artifacts and garbage collection

Your workflows save reports and datasets as artifacts. After a month, someone asks two questions. Where exactly do these files go, and who pays for the storage? If every workflow carried its own bucket name and credentials, changing storage would mean editing every template. Argo Workflows avoids this with an **artifact repository** configured outside the workflows.

## Where the repository is configured

An artifact repository is a block of settings: the storage type (S3, GCS, Azure Blob and others), the bucket, the endpoint and the credentials. The controller looks for it in this order:

1. **`spec.artifactRepositoryRef`** in the workflow: an explicit choice of ConfigMap and key.
2. **The `artifact-repositories` ConfigMap in the workflow's namespace**, if it has the annotation `workflows.argoproj.io/default-artifact-repository`. The annotation names the key to use by default.
3. **The `artifactRepository` key in the `workflow-controller-configmap`**: the default for the whole installation.

The first one found wins. A per-namespace ConfigMap lets each team use its own bucket and credentials. The quick-start manifest uses this: it creates an `artifact-repositories` ConfigMap in the `argo` namespace whose default key, `default-v1`, points at the MinIO bucket `my-bucket`.

## S3 and MinIO settings

MinIO speaks the S3 API, so it is configured as `s3`. This is the default for a whole installation, in the controller ConfigMap:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: workflow-controller-configmap
  namespace: argo
data:
  artifactRepository: |
    archiveLogs: true
    s3:
      bucket: my-bucket
      endpoint: minio:9000
      insecure: true
      accessKeySecret:
        name: my-minio-cred
        key: accesskey
      secretKeySecret:
        name: my-minio-cred
        key: secretkey
```

- `endpoint` and `bucket`: where to store. For Amazon S3 the endpoint is the regional S3 endpoint, and you can add `region`.
- `insecure: true` turns TLS off. It suits a lab MinIO, never production.
- `accessKeySecret` and `secretKeySecret`: a Kubernetes Secret holding the keys. The Secret must exist in every namespace where workflows save artifacts. On a cloud provider you can leave the keys out and use workload identity instead, such as IAM roles for service accounts on Amazon EKS.
- `keyFormat`: how object keys are laid out. By default keys are grouped by workflow name and then by pod name. You can add a prefix or dates, for example `my-artifacts/{{workflow.creationTimestamp.Y}}/{{workflow.name}}/{{pod.name}}`.
- `archiveLogs: true` also saves each main container's log as an artifact, so you can read logs after the pods are gone.

A namespace ConfigMap holds the same block under a key of your choice. A workflow picks a key with:

```yaml
spec:
  artifactRepositoryRef:
    configMap: artifact-repositories
    key: my-key
```

## Key-only artifacts

When a repository is configured, an artifact can give just its **key** and inherit the bucket, endpoint and credentials:

```yaml
outputs:
  artifacts:
  - name: report
    path: /tmp/report.txt
    s3:
      key: reports/{{workflow.name}}/report.txt
```

Another step, or another workflow, can read the same object back with an input artifact that names the same key. Key-only artifacts keep workflows small and free of storage details, so you can move to a new bucket without changing any template. The documentation recommends them as your default, together with `artifactRepositoryRef`.

## Artifact garbage collection

By default, artifacts stay in the bucket for ever, even after you delete the workflow. **Artifact garbage collection** (`artifactGC`) deletes them for you:

```yaml
spec:
  artifactGC:
    strategy: OnWorkflowDeletion
```

| Strategy | When artifacts are deleted |
|---|---|
| `OnWorkflowCompletion` | As soon as the workflow finishes |
| `OnWorkflowDeletion` | When the Workflow resource is deleted |
| `Never` | Never: the default |

You can set the strategy for the whole workflow and override it on one artifact, for example keep a final report with `strategy: Never` while temporary files go on completion. The controller runs short pods named `<workflow>-artgc-...` to do the deletion and holds the Workflow with a finalizer until they finish. If deletion fails, the Workflow gets an "Artifact GC Failure" condition, and the logs of those pods say why. Garbage collection works for S3, GCS, Azure Blob and OSS, not for every storage type.

## Parameters or artifacts

| Parameters | Artifacts |
|---|---|
| Short strings, numbers, small JSON | Files and directories of any size |
| Stored in the Workflow's status | Stored in the artifact repository |
| Used in expressions, `when` and loops | Mounted as files at a path |

Parameters live inside the Workflow resource, which is limited in size, so anything bigger than a short value belongs in an artifact.

## Viewing artifacts in the UI

In the Argo UI, open a workflow and select a node. The INPUTS/OUTPUTS tab lists its artifacts with a download link. The Argo Server fetches the file from the repository for you.

## Try it

1. Show the quick start's repository settings: `kubectl get configmap artifact-repositories -n argo -o yaml`.
2. Note the `workflows.argoproj.io/default-artifact-repository` annotation and the `default-v1` key.
3. Run any workflow with an output artifact and download the artifact from the INPUTS/OUTPUTS tab.
4. Clean up with `argo delete -n argo @latest`.

## Exam tips

- The installation-wide default repository lives in the `workflow-controller-configmap` under `artifactRepository`.
- A namespace's `artifact-repositories` ConfigMap, chosen with `artifactRepositoryRef` or the default annotation, comes first.
- A key-only artifact sets only `key` and inherits everything else from the repository.
- `artifactGC` strategies are `OnWorkflowCompletion` and `OnWorkflowDeletion`; without one, artifacts are never deleted.
- Credentials come from a Kubernetes Secret, never from the workflow YAML.

## Key terms

- **Artifact repository**: the storage settings Argo uses to save and load artifacts.
- **`artifactRepositoryRef`**: a workflow field that picks a repository from a ConfigMap and key.
- **Key-only artifact**: an artifact that names only its object key.
- **`keyFormat`**: the pattern for object keys in the bucket.
- **Artifact garbage collection**: deleting a workflow's artifacts on completion or deletion.
