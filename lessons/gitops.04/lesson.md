# Multiple sources and OCI: charts, values and manifests from more than one place

Your team deploys a public Helm chart, such as an ingress controller or a monitoring stack. The chart lives in its maintainers' repository and you don't want to copy it into yours. But your values file must live in your own Git repository, where it is reviewed and versioned. A single-source application can't point at both. Argo CD's **multiple sources** can, and since Argo CD 3.1 a source can also be an **OCI artifact** in a container registry.

## Multiple sources

An Application normally has one `spec.source`. With `spec.sources` (plural) it has a list, and Argo CD renders each one and combines the manifests into one application:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: podinfo-staging
  namespace: argocd
spec:
  project: default
  destination:
    server: https://kubernetes.default.svc
    namespace: staging
  sources:
    - repoURL: https://stefanprodan.github.io/podinfo
      chart: podinfo
      targetRevision: 7.1.0
      helm:
        valueFiles:
          - $values/values/podinfo-staging.yaml
    - repoURL: https://github.com/my-org/gitops-config.git
      targetRevision: main
      ref: values
```

How it works:

- The second source has `ref: values` and no `path`, so it produces no manifests itself. It only gives the first source a name to refer to.
- `$values/values/podinfo-staging.yaml` means "the file `values/podinfo-staging.yaml` in the source named `values`".
- A change to either the chart version or the values file makes the application OutOfSync.

The same pattern works with several values files, or with a source that adds extra manifests (for example a NetworkPolicy) next to the chart.

## Limits and good habits

- **No overlaps:** if two sources produce the same resource, the result is confusing. Keep each resource in exactly one source.
- **Keep it small:** two or three sources are easy to understand; ten are not.
- Some features treat multi-source applications differently. For example, history and rollback work per revision set, and parts of the UI show the first source more prominently. Check the current documentation for your version.
- **Prefer one source when you can:** a Kustomize overlay that includes a Helm chart, or an umbrella chart with a dependency, is often easier to review.

## OCI registries as sources

An **OCI artifact** is anything stored in a container registry using the same format as images. Helm charts have long been published this way, and since **Argo CD 3.1** an application can use OCI sources directly, for Helm charts and for plain manifests packaged as OCI artifacts:

```yaml
spec:
  source:
    repoURL: oci://ghcr.io/stefanprodan/charts/podinfo
    targetRevision: 7.1.0
    path: .
```

- `repoURL` starts with `oci://` and names the registry and repository.
- `targetRevision` is a tag (or a digest, which can never change).
- Registries such as GitHub Container Registry, Docker Hub and the cloud providers' registries all work.

Why teams like it: the same registry that holds the images holds the deployable configuration, with the same access controls and signing tools. Argo CD 3.7 adds Helm values files from OCI registries.

## Credentials for private sources

Private Git, Helm and OCI sources need credentials, stored as **Secrets** in the `argocd` namespace with a label:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: private-charts
  namespace: argocd
  labels:
    argocd.argoproj.io/secret-type: repository
stringData:
  type: helm
  url: ghcr.io/my-org/charts
  enableOCI: "true"
  username: my-bot
  password: <a read-only token>
```

This form, `type: helm` with `enableOCI`, is for Helm charts pulled from an OCI registry with `chart:`. For a native OCI source like the one above (`repoURL: oci://...`), use `type: oci` and give the URL with its prefix, such as `url: oci://ghcr.io/my-org/configs`.

A **credential template** (`argocd.argoproj.io/secret-type: repo-creds`) holds one credential for every repository whose URL starts with a prefix, such as `https://github.com/my-org`. Since Argo CD 3.0, repositories can't be listed in `argocd-cm` any more; Secrets are the only way. Never commit such a Secret in plain text.

## Helm 4 since Argo CD 3.5

Argo CD 3.5 bundles **Helm 4**. A few charts render slightly differently (for example around `null` values), so after upgrading Argo CD, look at the diff of Helm-based apps before syncing.

## Worked example

A platform team deploys podinfo to staging from its OCI chart, with values from the team's own repository. A reviewer changes `replicaCount` in `values/podinfo-staging.yaml` through a pull request. After the merge, the application shows OutOfSync with a diff on the Deployment's replicas only; a sync applies it. The chart itself was never copied into the team's repository.

## Try it

1. Write a values file in a repository you own.
2. Create an Application with two sources: the podinfo chart (`oci://ghcr.io/stefanprodan/charts/podinfo`) and your repository with `ref: values`.
3. Reference the file as `$values/<path>` in `valueFiles`, sync, and check the pods.
4. Change a value in Git and watch the diff.
5. Clean up: delete the application with cascade.

## Common mistakes

- Giving the `ref` source a `path`, so it also produces manifests.
- Two sources creating the same resource.
- Using `latest` or a moving tag for an OCI source; pin a version or a digest.
- Adding repositories to `argocd-cm` as older guides show.

## Key terms

- **Multi-source application:** an application whose `spec.sources` lists several sources whose manifests are combined.
- **`ref` source:** a source that only provides files to other sources through `$<ref>`.
- **OCI artifact:** content stored in a container registry in the OCI format, such as a Helm chart.
- **Credential template:** a `repo-creds` Secret that supplies credentials for every repository under a URL prefix.
