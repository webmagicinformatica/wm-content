# Artifact Registry: repositories, formats, cleanup policies, remote and virtual repositories

Your builds have run for a year. The image repository now holds thousands of versions, nobody knows which ones are still deployed, and last week a build broke because Docker Hub limited how many images your team could pull. Each of these is an Artifact Registry design question: which repositories you create, where, who can use them, and how old versions go away.

## What Artifact Registry stores

**Artifact Registry** is Google Cloud's managed store for build outputs. One service holds container images and language packages, so your pipelines, runtimes and developers all pull from one place with one set of permissions.

Supported **formats** include:

- **Docker** images, and other OCI artifacts in Docker repositories, such as **Helm charts** pushed as OCI artifacts.
- **Maven** (Java), **npm** (JavaScript), **Python** and **Go** packages.
- **Apt** and **Yum** packages for operating systems.
- **Generic** repositories for any file, such as a compiled binary or an archive.

Each repository holds one format. Check the current documentation for the full list, because formats are added over time.

## Three repository modes

| Mode | What it does | Typical use |
|---|---|---|
| **Standard** | Stores artifacts you push | Your own images and packages |
| **Remote** | A caching proxy in front of an upstream source, such as Docker Hub, PyPI, npm or Maven Central | Faster, more reliable pulls of public dependencies, and fewer calls to the upstream |
| **Virtual** | One endpoint in front of several repositories of the same format, searched in priority order | Developers and builds use one address for both private and public packages |

A common layout for Python: a standard repository for your own packages, a remote repository caching PyPI, and a virtual repository in front of both. Builds point `pip` at the virtual repository only. If you give your private repository a higher priority, a package name from your own team wins over a public package with the same name, which helps against dependency confusion attacks.

## Location and data residency

Every repository is created in a **location** and can't be moved later.

- A **regional** repository, such as `us-central1`, keeps artifacts in one region. Put it in the region where your builds and runtimes run, for speed and lower network cost.
- A **multi-regional** repository, such as `us` or `europe`, stores artifacts across several regions of one geography.

If your organization restricts where data may be stored, the resource locations organization policy also applies to repositories, so a repository can only be created in an allowed location.

## Access control per repository

Grant roles on the **repository**, not the whole project, so each identity reaches only what it needs:

| Role | Who gets it |
|---|---|
| Artifact Registry Reader (`roles/artifactregistry.reader`) | Identities that pull: GKE node service accounts, developers, other projects' runtimes |
| Artifact Registry Writer (`roles/artifactregistry.writer`) | The CI build service account only |
| Artifact Registry Repository Administrator (`roles/artifactregistry.repoAdmin`) | People who manage versions and cleanup |

Runtimes only read. If a production runtime can write to the registry, an attacker who reaches it could replace an image.

```bash
gcloud artifacts repositories add-iam-policy-binding app-images \
  --location=us-central1 \
  --member=serviceAccount:app-builder@my-project.iam.gserviceaccount.com \
  --role=roles/artifactregistry.writer
```

## Tags, digests and immutable tags

A **tag**, such as `v1` or `latest`, is a label that can be moved to a different image. A **digest**, such as `sha256:3f2a...`, is a hash of the image's content and always means exactly one image.

- Deploy **by digest** (`my-app@sha256:...`) so staging and production run the same bytes, and a rollback returns to exactly what ran before.
- Turn on **immutable tags** on a Docker repository so a tag, once pushed, can't be moved or deleted. Then `v1` keeps meaning one image.

## Cleanup policies

**Cleanup policies** delete old versions automatically. A repository can have several policies:

- **Delete** policies match versions by tag state (tagged, untagged or any), tag or version name prefixes, package name prefixes, and age (`olderThan`, `newerThan`).
- **Keep** policies protect versions, for example the most recent 10 of each package, or anything tagged `release`.
- When a version matches both, **keep wins**.
- Start with **dry run**: the policy is evaluated and its results logged, but nothing is deleted. Check the logs, then turn dry run off.

Cleanup runs in the background, not at the moment you save the policy. Check the current documentation for how often it runs.

## Worked example

A team keeps app images in `app-images` in `us-central1`. They want only the last 10 versions of each image, but never to lose anything pushed this week. `policy.json`:

```json
[
  {
    "name": "delete-old",
    "action": {"type": "Delete"},
    "condition": {"tagState": "any", "olderThan": "7d"}
  },
  {
    "name": "keep-last-10",
    "action": {"type": "Keep"},
    "mostRecentVersions": {"keepCount": 10}
  }
]
```

```bash
gcloud artifacts repositories set-cleanup-policies app-images \
  --location=us-central1 --policy=policy.json --dry-run
```

A version is deleted only if it is older than seven days and is not among the 10 most recent. Running services use digests, so the team checks that no deployed digest would be deleted before turning dry run off with `--no-dry-run`.

## Try it

This creates an empty repository, which costs nothing.

1. In Cloud Shell, create a repository: `gcloud artifacts repositories create try-repo --repository-format=docker --location=us-central1 --immutable-tags`.
2. Save the `policy.json` above and run `gcloud artifacts repositories set-cleanup-policies try-repo --location=us-central1 --policy=policy.json --dry-run`.
3. Run `gcloud artifacts repositories describe try-repo --location=us-central1` and find the cleanup policies and the dry run setting.
4. In the console, open **Artifact Registry > Repositories > try-repo** and look at the same settings.
5. Clean up: `gcloud artifacts repositories delete try-repo --location=us-central1`.

## Exam tips

- "Docker Hub rate limits" or "cache public dependencies" points to a remote repository.
- "One URL for private and public packages" points to a virtual repository in front of standard and remote ones.
- "Store artifacts only in the EU" points to a regional or `europe` repository plus the resource locations policy.
- Runtimes get Reader and CI gets Writer, granted on the repository, never broad project roles.
- "The same image in staging and production" or "reliable rollback" points to deploying by digest, with immutable tags as extra protection.

## Key terms

- **Standard repository**: stores artifacts you push.
- **Remote repository**: caches artifacts from an upstream public source.
- **Virtual repository**: one endpoint over several repositories, searched in priority order.
- **Digest**: a content hash that identifies exactly one image.
- **Immutable tags**: a setting that stops tags from being moved or deleted.
- **Cleanup policy**: a rule that deletes or keeps versions automatically.
