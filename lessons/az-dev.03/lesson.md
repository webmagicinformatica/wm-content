# Versioning container images: tags, digests, immutable tags, import and purge

On Monday, production runs `web:latest`. On Tuesday a replica restarts, pulls `web:latest` again and gets a different image, because a new build moved the tag overnight. Nothing was deployed, yet the code changed. Repeatable deployments need image references that never move, and a registry that stays clean needs a plan for old images. Azure Container Registry gives you both.

## Stable tags and unique tags

| | Stable tags | Unique tags |
|---|---|---|
| Examples | `web:1`, `web:latest` | `web:1.4.2`, `web:build-123`, `web:3f9c2ab` (git commit) |
| Moves? | Yes, to each new build | No, used once |
| Good for | Base images that should get patches | Deployments |
| A restart may get... | A different image | The same image |

Use stable tags where you want updates to flow in, such as a base image. Deploy unique tags, so a restart or a scale-out pulls exactly what you tested.

## Digests

Every image is described by a **manifest**, and every manifest has a **digest**: a SHA-256 hash of its content, written `sha256:...`. Tags are pointers to digests. Several tags can point at the same digest, and a tag can move; a digest can never point at anything else.

To pull one exact image, use the digest: `myregistry.azurecr.io/web@sha256:<digest>`. To see the digests in a repository and the tags on each:

```bash
az acr manifest list-metadata --registry myregistry --name web -o table
az acr repository show-tags --name myregistry --repository web --detail -o table
```

Older scripts use `az acr repository show-manifests`, which is deprecated in favour of `az acr manifest list-metadata`.

## Locking images

A unique tag only helps if nobody overwrites it. `az acr repository update` changes an image's attributes:

| Attribute | Set to false and... |
|---|---|
| `--write-enabled` | Pushes to the tag fail: the tag is immutable |
| `--delete-enabled` | The image can't be deleted, including by clean-up jobs |
| `--list-enabled` | The image is hidden from listings |
| `--read-enabled` | The image can't be pulled |

```bash
az acr repository update --name myregistry --image web:1.4.2 \
  --write-enabled false --delete-enabled false
```

You can lock one tag, one image by digest (`web@sha256:...`) or a whole repository (`--repository web`). Check the result with `az acr repository show --name myregistry --image web:1.4.2`.

## Importing images

`az acr import` copies an image from Docker Hub, another registry or another Azure Container Registry straight into yours. Azure does the copy, so no local Docker is needed, and multi-architecture images come across with all their platforms. Import the public images you depend on, then deploy and build from your copies: you avoid public rate limits at deploy time and decide when updates arrive.

```bash
az acr import --name myregistry \
  --source docker.io/library/python:3.12-slim --image base/python:3.12-slim
```

For Docker Hub, add `--username` and `--password` (a token) if you hit anonymous limits.

The same registry can hold multi-architecture images and other OCI artifacts, such as Helm charts pushed with `helm push`.

## Deleting and purging

Deleting needs care:

- `az acr repository untag --name myregistry --image web:old` removes **one tag** and leaves the manifest.
- `az acr repository delete --name myregistry --image web:old` deletes the **manifest** and every tag that points at it.

Untagged manifests still use storage, and they pile up when stable tags keep moving. The `acr purge` command, run inside ACR Tasks, deletes tags older than a given age (`--ago`), removes manifests left with no tags (`--untagged`), can keep the newest few (`--keep`), and skips locked images. Try it with `--dry-run` first, then schedule it:

```bash
PURGE="acr purge --filter 'web:.*' --ago 30d --untagged --keep 5"
az acr run --registry myregistry --cmd "$PURGE --dry-run" /dev/null
az acr task create --registry myregistry --name purge-web \
  --cmd "$PURGE" --schedule "0 1 * * Sun" --context /dev/null
```

On the Premium tier, a **retention policy** can also delete untagged manifests after a set number of days. Check the current documentation for its status and limits.

## Try it

You need an Azure subscription and Cloud Shell (Bash). A Basic registry is billed per day; check the current pricing page.

1. Create a registry (globally unique name, letters and digits):
   ```bash
   ACR=acrversions12345
   az group create --name rg-acr-versions --location eastus
   az acr create --resource-group rg-acr-versions --name $ACR --sku Basic
   ```
2. Import a small public image as a versioned tag: `az acr import --name $ACR --source mcr.microsoft.com/k8se/quickstart:latest --image hello:1.0.0`.
3. List its digest: `az acr manifest list-metadata --registry $ACR --name hello -o table`.
4. Lock it: `az acr repository update --name $ACR --image hello:1.0.0 --write-enabled false`.
5. Try to overwrite it: run the import again with `--force`. The command fails because the tag is locked.
6. Preview a purge: `az acr run --registry $ACR --cmd "acr purge --filter 'hello:.*' --ago 0d --untagged --dry-run" /dev/null`. The locked tag is not listed.
7. Clean up: `az group delete --name rg-acr-versions --yes`.

## Exam tips

- "Every deployment must use exactly the image that was tested" points to unique tags or pulling by **digest**, never `latest`.
- "Nobody may overwrite or delete a released image" is `az acr repository update` with `--write-enabled false` and `--delete-enabled false`.
- "Copy an image from Docker Hub without Docker installed" is `az acr import`.
- In the exam, deleting by tag removes the manifest and all its tags; `untag` removes one tag only.
- Regular clean-up of old and untagged images is `acr purge` in a task with a timer; the untagged retention policy needs Premium.

## Key terms

- **Digest**: the SHA-256 hash that identifies one manifest.
- **Unique tag**: a tag used once and never moved.
- **Untagged manifest**: an image with no tag left, still using storage.
- **acr purge**: an ACR Tasks command that deletes old tags and untagged manifests.
