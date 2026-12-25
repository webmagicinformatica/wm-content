# Argo CD Image Updater: automatic image updates with the ImageUpdater resource

A third-party team publishes a new patch release of their image every few days: 2.4.1, 2.4.2, 2.4.3. Your dev environment should always run the newest 2.4 patch, but nobody wants to open a pull request for each one, and your CI doesn't build that image, so it can't commit the tag. **Argo CD Image Updater** watches the registry for you and updates the application when a new version matches your rules.

## What it is

- A controller that runs next to Argo CD (usually in the `argocd` namespace).
- It checks container registries for new tags of the images your applications use.
- When a newer tag matches the rules, it updates the application: either through the Argo CD API or by committing to Git.
- It is an **Argo Labs** project (`argoproj-labs/argocd-image-updater`), separate from Argo CD. Version **1.x** (1.5 in December 2026) is configured with an **`ImageUpdater` custom resource**; versions before 1.0 used annotations on each Application.
- It works with applications rendered by **Kustomize** or **Helm** (and plugins), not plain YAML directories.

## The ImageUpdater resource

```yaml
apiVersion: argocd-image-updater.argoproj.io/v1alpha1
kind: ImageUpdater
metadata:
  name: web-updater
  namespace: argocd
spec:
  writeBackConfig:
    method: argocd
  applicationRefs:
    - namePattern: "web-dev"
      images:
        - alias: web
          imageName: ghcr.io/my-org/web:1.0.x
          commonUpdateSettings:
            updateStrategy: semver
            ignoreTags: ["latest"]
```

- `applicationRefs` selects applications by `namePattern` (a glob such as `web-*`) and optionally label selectors. The applications must be in the same namespace as the ImageUpdater.
- Each image has an `alias` (a short name used in status and Helm parameters) and an `imageName`. With `semver`, the tag part is the **constraint**: `1.0.x` or `~1.0` means "newest 1.0 patch".
- `commonUpdateSettings` can be set for the whole resource, per application, or per image; the most specific wins.

## Update strategies

| Strategy | Picks | Good for |
|---|---|---|
| `semver` (default) | the highest version within a constraint, such as `~1.4` | released software with version tags |
| `newest-build` | the most recently built image among the allowed tags | build tags such as commit SHAs |
| `digest` | the newest digest of one moving tag, such as `stable` | following a tag that is re-pushed |
| `alphabetical` | the last tag in lexical order | date-based tags such as `2026-12-01` |
| `calver` | the newest calendar version | tags like `2026.12.1` |

`allowTags` (a regular expression such as `regexp:^v[0-9]+\.[0-9]+\.[0-9]+$`) and `ignoreTags` filter what may be picked, so test builds or `latest` never get deployed.

## Write-back methods

- **`argocd`** (the default): Image Updater changes the Application in the cluster, setting an image override as a parameter (like `argocd app set --kustomize-image`). It is quick and needs no Git credentials. But it is **not in Git**: if the Application is recreated, or an app of apps syncs it back from Git, the change is lost.
- **`git`**: Image Updater commits the new tag to the repository, either into a `.argocd-source-<app>.yaml` file next to the manifests or into the Kustomize or Helm file you point it at (`writeBackTarget`). It needs write credentials. This is the GitOps choice: Git stays the source of truth. A pull request mode opens a pull request instead of pushing, for protected branches.

## Registries and credentials

- Public registries need no credentials but have rate limits; Docker Hub in particular limits anonymous pulls.
- Private registries need a `pullSecret` reference, such as a Kubernetes Secret with registry credentials.
- Check how often it polls (the controller's check interval) against those limits.

## Compatibility

Because it is a separate project, each Image Updater release is built against specific Argo CD versions. Check its compatibility notes before upgrading either.

## Worked example

`web-dev` is a Kustomize application. Its ImageUpdater uses `semver` with `ghcr.io/my-org/web:~1.0` and the `argocd` write-back. The team pushes Git tag `v1.0.1`; CI builds and pushes image tag `1.0.1`. On its next check, Image Updater logs that it found `1.0.1`, sets the image override on `web-dev`, and Argo CD syncs the new pods. Tag `1.1.0` is ignored, because `~1.0` only allows 1.0 patches.

## Try it

1. Install Image Updater from its release manifest into the `argocd` namespace.
2. Create an ImageUpdater for a test Kustomize app that uses a public image with semver tags.
3. Set a constraint one patch behind the newest and watch the logs: `kubectl -n argocd logs deploy/argocd-image-updater-controller`.
4. Check the app's image with `argocd app get <app>`.
5. Clean up: delete the ImageUpdater resource and the test app.

## Common mistakes

- Expecting it to work on a plain YAML directory application.
- Using the `argocd` write-back with an app-of-apps that syncs the Application from Git, so the change keeps being undone.
- No tag filter, so a `latest` or test tag gets deployed.
- Forgetting registry rate limits.
- A Kustomize overlay whose `images` entry has a short name (such as `web`, with `newName` pointing at the registry): Image Updater writes its override under the full image name, which matches nothing. Set `manifestTargets.kustomize.name` on the image to the entry's name.

## Key terms

- **ImageUpdater:** the custom resource that tells Image Updater which apps and images to watch.
- **Update strategy:** the rule for choosing the next tag (semver, newest-build, digest, alphabetical, calver).
- **Write-back method:** how the update is stored: in the Application (`argocd`) or in Git (`git`).
- **Constraint:** a version range such as `~1.4` that limits which tags may be chosen.
