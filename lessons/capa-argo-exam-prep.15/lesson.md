# Artifacts: generating and consuming files between steps

A test step writes a report file. A data step writes a cleaned CSV file. The next step needs that file, but it runs in a different pod, maybe on a different node. An output parameter is fine for a short string, but not for a file of several megabytes. Argo Workflows solves this with **artifacts**.

## What an artifact is

An artifact is a file or a directory that a step saves to an **artifact repository**, so that another step, or you, can use it later. The repository is object storage. Any S3-compatible store works, such as MinIO or Amazon S3, and so do Google Cloud Storage, Azure Blob Storage and a few others. An administrator configures the repository once, for the installation or for a namespace, so your templates only say which files to save and where to put them.

Use parameters for short strings and small JSON values. Use artifacts for files, reports, datasets, build outputs and anything too big to pass as a value.

## Declaring an output artifact

A template declares the files it produces under `outputs.artifacts`. Each artifact has a `name` and a `path`: where the file or directory is inside the container when the main container finishes.

```yaml
- name: gen
  container:
    image: busybox
    command: [sh, -c]
    args: ["echo 'all tests passed' > /tmp/report.txt"]
  outputs:
    artifacts:
    - name: report
      path: /tmp/report.txt
```

The path can be a single file or a whole directory.

## Declaring an input artifact

A template that needs a file declares it under `inputs.artifacts`, again with a `name` and a `path`. This time the path is where Argo places the file before your code starts.

```yaml
- name: show
  inputs:
    artifacts:
    - name: report
      path: /tmp/report.txt
  container:
    image: busybox
    command: [cat, /tmp/report.txt]
```

## Passing an artifact from one step to the next

Declaring both sides is not enough. The template that calls the steps connects them with `arguments.artifacts` and `from`:

```yaml
- name: main
  steps:
  - - name: gen
      template: gen
  - - name: show
      template: show
      arguments:
        artifacts:
        - name: report
          from: "{{steps.gen.outputs.artifacts.report}}"
```

The expression reads: the step `gen`, its outputs, its artifacts, the one named `report`. In a DAG template you use the `tasks` prefix instead, `from: "{{tasks.gen.outputs.artifacts.report}}"`, and the consuming task depends on the producing one. The output and the input can share a name, as here, but they don't have to: the `from` line is what links them.

## What happens inside the pods

Each step pod runs your main container plus helper containers from the Argo executor, `argoexec`:

| Container | What it does with artifacts |
|---|---|
| `init` | Downloads the input artifacts and places them at their paths before the main container starts |
| `main` | Your code: reads the inputs and writes the outputs |
| `wait` | Waits for the main container to exit, then uploads the output artifacts to the repository |

So the file never travels straight from pod to pod. It goes up to the repository and comes down again. That is why the two steps can run on different nodes, and why the artifact is still there after the pods are gone. It also means a repository must be configured before any artifact can move: without one, a step with an output artifact fails.

## Archiving: tar and gzip by default

By default the wait container packs each output artifact into a tarball and compresses it with gzip before the upload, even when it is a single file. If you want the file stored as it is, for example so people can open it straight from the bucket, turn archiving off:

```yaml
outputs:
  artifacts:
  - name: report
    path: /tmp/report.txt
    archive:
      none: {}
```

You can also keep the tarball and change the compression with `archive.tar.compressionLevel` (0 turns compression off).

## Input artifacts from other places

An input artifact doesn't have to come from an earlier step. It can name its own source:

- `git`: clone a repository (`repo` and `revision`) into the path.
- `http`: download a file from a URL.
- `s3`, `gcs`, `azure` and others: fetch an object from a bucket by its key.
- `raw`: write inline content, given in `data`, to the path.

```yaml
inputs:
  artifacts:
  - name: config
    path: /tmp/config.txt
    raw:
      data: |
        threshold=10
```

Git and raw work only as inputs. S3, GCS, Azure Blob and HTTP work as inputs and outputs.

## Try it

You need Argo Workflows from the quick-start manifest, which comes with a MinIO artifact repository.

1. Put the `main`, `gen` and `show` templates above into one Workflow file, `artifact-pass.yaml`, with `generateName: artifact-pass-` and `entrypoint: main`.
2. Submit it: `argo submit -n argo --watch artifact-pass.yaml`.
3. Read the logs with `argo logs -n argo @latest`. The `show` step prints `all tests passed`.
4. In the UI, open the workflow, select the `gen` node and open the INPUTS/OUTPUTS tab. The `report` artifact is listed with a download link.
5. Clean up with `argo delete -n argo @latest`. The artifact itself stays in the bucket unless artifact garbage collection is set up.

## Exam tips

- Output artifacts go under `outputs.artifacts` and input artifacts under `inputs.artifacts`, each with a `name` and a `path`.
- Pass an artifact with `from: "{{steps.NAME.outputs.artifacts.ART}}"`, or the `tasks` prefix in a DAG.
- The wait container uploads outputs; the init container downloads inputs.
- Artifacts are tarred and gzipped by default; `archive: none: {}` stores them as they are.
- `raw` and `git` artifacts are input-only sources.

## Key terms

- **Artifact**: a file or directory a step saves to the artifact repository.
- **Artifact repository**: the object storage (S3, MinIO, GCS, Azure Blob and others) where artifacts are kept.
- **Init container**: the executor container that downloads input artifacts before the main container starts.
- **Wait container**: the executor container that uploads output artifacts after the main container exits.
- **Archive strategy**: how an artifact is packed before upload: tar and gzip by default, or `none`.
