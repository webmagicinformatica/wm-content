# Skaffold and Kustomize in Cloud Deploy: one configuration, many environments

Staging runs one replica with debug logging. Production runs four replicas, more memory and quiet logs. The easy answer is two copies of every manifest, and within a month they drift apart: someone fixes a probe in one copy and forgets the other. The better answer is one base configuration, small per-environment differences, and the same image everywhere.

## What Skaffold does for Cloud Deploy

**Skaffold** is an open-source tool that renders and deploys Kubernetes and Cloud Run configuration. Cloud Deploy uses it behind the scenes in two phases:

- **Render**: when you create a release, Cloud Deploy runs Skaffold once per target. Skaffold turns your source configuration into plain, final manifests (it "hydrates" them), with the release's image digest filled in. Cloud Deploy stores these rendered manifests with the release.
- **Deploy**: when a rollout runs, Skaffold applies the rendered manifest for that target, for example with `kubectl` for GKE or with the Cloud Run API.

A **Skaffold profile** is a named variation of the configuration. In the delivery pipeline, each stage can list the profiles to use for its target. That is how one `skaffold.yaml` renders differently for staging and production.

## Kustomize: a base and overlays

**Kustomize** customises Kubernetes YAML without templates. You keep:

- a **base**: the full, shared manifests (Deployment, Service);
- an **overlay** per environment: a `kustomization.yaml` that points to the base and lists only the differences.

```
k8s/
  base/            deployment.yaml, service.yaml, kustomization.yaml
  overlays/
    staging/       kustomization.yaml
    prod/          kustomization.yaml, memory.yaml
```

The prod overlay might look like this:

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
- ../../base
replicas:
- name: web
  count: 4
patches:
- path: memory.yaml
configMapGenerator:
- name: web-config
  literals:
  - LOG_LEVEL=warn
```

Common overlay changes are replica counts, resource requests and limits, configuration values, labels and namespaces. The image is not one of them: the release decides the image.

## Wiring profiles to targets

`skaffold.yaml` defines one profile per overlay:

```yaml
apiVersion: skaffold/v4beta7
kind: Config
metadata:
  name: web
profiles:
- name: staging
  manifests:
    kustomize:
      paths: ["k8s/overlays/staging"]
- name: prod
  manifests:
    kustomize:
      paths: ["k8s/overlays/prod"]
deploy:
  kubectl: {}
```

The delivery pipeline picks a profile for each stage:

```yaml
serialPipeline:
  stages:
  - targetId: staging
    profiles: [staging]
  - targetId: prod
    profiles: [prod]
```

When you create a release, Cloud Deploy renders the staging overlay for the staging target and the prod overlay for the prod target, both with the same image digest. You can check the rendered result locally with `skaffold render --profile prod` before you commit.

## Deploy parameters for small values

Sometimes one value is all that differs, and a whole overlay is too much. **Deploy parameters** let you put a marker in a manifest and give the value in Cloud Deploy:

```yaml
spec:
  replicas: 1 # from-param: ${replicas}
```

You set `replicas` in the target's `deployParameters`, in a pipeline stage, or when you create the release (`--deploy-parameters=replicas=4`). Cloud Deploy fills in the value when it renders. Check the current documentation for which level wins when the same key is set in more than one place.

## Cloud Run YAML or Kubernetes manifests

What you deploy depends on the target:

| | Cloud Run target | GKE target |
|---|---|---|
| Deployable | a Cloud Run service YAML (Knative serving format) | Kubernetes manifests |
| Skaffold deployer | `deploy: cloudrun: {}` | `deploy: kubectl: {}` |
| Typical per-environment change | memory, CPU, min and max instances, environment variables | replicas, requests and limits, config maps |

For Cloud Run, the simplest pattern is one service file per environment selected by profile, or one file with deploy parameters. Kustomize also works on Cloud Run service YAML, though it understands Kubernetes kinds best.

## Same image, different configuration

Build once, then promote. The release pins one image digest for every target, so production runs exactly the bytes you tested on staging. Only configuration changes between environments, and that configuration is in Git, reviewed like code. Rebuilding an image per environment breaks this guarantee and is a common exam distractor.

## Try it

1. In Cloud Shell, create `k8s/base` with a small Deployment and a `kustomization.yaml` listing it, and `k8s/overlays/prod/kustomization.yaml` like the one above, without the patch.
2. Run `kubectl kustomize k8s/overlays/prod` and check that `replicas: 4` and the generated config map appear.
3. Clean up: delete the `k8s` folder with `rm -r k8s`. Nothing was created in your project.

## Exam tips

- One base plus overlays per environment beats copied manifests.
- Skaffold profiles are mapped to targets in the pipeline's stages; rendering happens once, at release creation.
- Deploy parameters suit a few small per-target values; overlays suit structural differences.
- Promote the same image digest; change only configuration between environments.

## Key terms

- **Skaffold**: the tool Cloud Deploy uses to render and deploy configuration.
- **Profile**: a named Skaffold variation, chosen per pipeline stage.
- **Kustomize base**: the shared manifests every environment starts from.
- **Overlay**: an environment's list of differences from the base.
- **Deploy parameter**: a value Cloud Deploy fills into a marked place in a manifest.
- **Rendered manifest**: the final YAML that is actually applied to a target.
