# Config Management Plugins: rendering manifests with other tools

A team writes its Kubernetes manifests in TypeScript with cdk8s, or generates them with a small script that reads a settings file. Argo CD understands plain YAML, Helm, Kustomize and Jsonnet out of the box, but not these. You could render in CI and commit the output, or you can teach Argo CD's repo server the new tool with a **Config Management Plugin** (CMP).

## What Argo CD renders by itself

The repo server turns a source into manifests with its built-in tools:

- a **directory** of plain YAML or JSON (optionally recursive, with include and exclude patterns),
- **Helm** charts (`helm template`, never `helm install`),
- **Kustomize** overlays,
- **Jsonnet** files.

Anything else needs a plugin: cdk8s, Tanka, ytt, a templating script, or Helm with an extra step such as decrypting values first.

## How a plugin is built

A CMP is a **sidecar container** added to the `argocd-repo-server` Deployment:

- The sidecar image contains the tool you need (for example Node.js and cdk8s).
- Its entrypoint is Argo CD's small `argocd-cmp-server` binary, shared from the main container through a volume, which talks to the repo server over a Unix socket.
- A file `/home/argocd/cmp-server/config/plugin.yaml` in the sidecar describes the plugin:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: ConfigManagementPlugin
metadata:
  name: cdk8s
spec:
  version: v1.0
  init:
    command: [sh, -c, "npm ci"]
  generate:
    command: [sh, -c, "npx cdk8s synth --stdout"]
  discover:
    fileName: "./cdk8s.yaml"
```

- `init` runs once before rendering (install dependencies).
- `generate` must print the manifests to **standard output** as YAML or JSON, and nothing else.
- `discover` lets the plugin claim a source automatically, here any source that contains `cdk8s.yaml`. You can also match with a `find` command or glob.

## Choosing the plugin from an Application

Discovery picks a plugin automatically. To name one explicitly:

```yaml
spec:
  source:
    repoURL: https://github.com/my-org/infra.git
    path: apps/shop
    plugin:
      name: cdk8s-v1.0
      env:
        - name: STAGE
          value: staging
```

The plugin's name is `<metadata.name>-<spec.version>` when a version is set. Variables from `env` reach the commands with an `ARGOCD_ENV_` prefix (`ARGOCD_ENV_STAGE`). Argo CD also passes standard variables such as `ARGOCD_APP_NAME`, `ARGOCD_APP_NAMESPACE` and `KUBE_VERSION`. Plugins can declare **parameters** too, which the UI shows as fields.

## History: from argocd-cm to sidecars

Older Argo CD versions configured plugins as commands in the `argocd-cm` ConfigMap. That method was removed in **Argo CD 2.8**: plugins are sidecars only. If you find a tutorial with `configManagementPlugins:` in `argocd-cm`, it is out of date.

## Security and reliability

A plugin runs **code from the repository** inside the repo server, which can read every repository Argo CD knows. So:

- Keep the sidecar image minimal, pinned to a version, and reviewed like any production image.
- Don't let the `generate` command fetch arbitrary code from the internet.
- Remember that output is cached like any other manifests; secrets printed by a plugin end up in that cache, which is one reason not to inject secrets during rendering.
- Give the sidecar resource limits; a slow plugin slows every sync that uses it.

## The alternative: render in CI

Instead of a plugin, CI can render the manifests and commit plain YAML (the **rendered manifests** pattern). The repo server stays simple, reviewers see exactly what will be applied, and the tool never runs inside Argo CD. The cost is an extra commit per change and some pipeline work. Argo CD's **Source Hydrator** automates a version of this.

## Worked example

A team uses a shell script `render.sh` that turns `settings.env` into manifests with `envsubst`. They build a sidecar image with `envsubst` installed, add `plugin.yaml` with `generate: ["sh", "-c", "./render.sh"]` and discovery on `fileName: ./render.sh`, and patch the repo server Deployment to add the sidecar. Applications whose path contains `render.sh` now render through the plugin, and `argocd app manifests <app>` shows the output.

## Try it

1. Read the **Config Management Plugins** page in the Argo CD operator manual.
2. Write a `plugin.yaml` whose `generate` command prints one ConfigMap with `cat`.
3. On a test installation, add it as a sidecar to `argocd-repo-server` and create an application that uses it.
4. Check `argocd app manifests <app>` shows the ConfigMap.
5. Clean up: remove the application and the sidecar patch.

## Common mistakes

- A `generate` command that prints logs or warnings to standard output, breaking the YAML.
- Configuring plugins in `argocd-cm` as pre-2.8 guides show.
- Forgetting the `ARGOCD_ENV_` prefix when reading variables.
- Unpinned, oversized plugin images.

## Key terms

- **Config Management Plugin (CMP):** a repo-server sidecar that renders manifests with a tool Argo CD doesn't include.
- **Sidecar:** an extra container in the same pod that helps the main container.
- **Discovery:** the rule that lets a plugin claim a source automatically.
- **Rendered manifests:** plain YAML produced from templates and committed to Git.
