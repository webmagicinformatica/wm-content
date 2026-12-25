# Lab: Run Backstage and model your services in the catalog

## Goal

Create your own Backstage app, run it in the Codespace, and describe the lab's world in the software catalog: a team, the `platform-lab` system, podinfo with its API, and Prometheus as a resource. Then add docs-like-code with TechDocs, and break a descriptor on purpose to see how the catalog reports errors.

## Where and cost

- **Where:** your `platform-lab` Codespace, using the Node.js 24 that the dev container already has. The kind cluster isn't needed for this lab.
- **Time:** about 45 minutes, about 10 of them waiting for the app's dependencies to install.
- **Cost:** free within your Codespaces hours. Stop the Codespace when you take a break.

## Before you start

Continue in your `platform-lab` Codespace from the earlier labs, with a terminal open in the repository root. Check Node.js and turn on Yarn through corepack:

```bash
node --version
corepack enable
```

`node --version` prints a version starting with `v24`. If `corepack enable` reports a permission error, run `sudo corepack enable`.

## Create and start the app

1. Keep the app out of Git (it holds thousands of dependency files), then create it:

```bash
echo "portal/" >> .gitignore
npx @backstage/create-app@latest
```

2. When asked for a name, type `portal` and press Enter. The tool creates the `portal` folder and installs the dependencies. It finishes with a message telling you to `cd portal` and run `yarn start`.
3. In a Codespace, your browser can't reach `localhost` inside the container, so tell Backstage its forwarded addresses. Create `portal/app-config.local.yaml`, which overrides `app-config.yaml` on this machine only:

```bash
cat > portal/app-config.local.yaml <<'YAML'
app:
  baseUrl: https://${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}
  listen:
    host: 0.0.0.0
    port: 3000
backend:
  baseUrl: https://${CODESPACE_NAME}-7007.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}
  listen:
    port: 7007
  cors:
    origin: https://${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}
YAML
```

Backstage replaces `${CODESPACE_NAME}` and `${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}` with the environment variables every Codespace sets.

4. Start the app:

```bash
cd portal
yarn start
```

5. Open the **PORTS** tab next to the terminal. Right-click port **7007** > **Port Visibility** > **Public**, so the portal page can call the backend. Anyone with the address can reach it while the Codespace runs, so don't share the address; you set it back at the end.
6. In the **PORTS** tab, hover over port **3000** and select the globe icon (**Open in Browser**). If a sign-in page appears, choose to enter as a guest. You see the portal with a small sample catalog.

## Describe the lab in the catalog

Open a **second terminal** (the **+** in the terminal panel). It starts in the repository root. Write the descriptors:

```bash
mkdir -p catalog/podinfo/docs
cat > catalog/org.yaml <<'YAML'
apiVersion: backstage.io/v1alpha1
kind: Group
metadata:
  name: platform-team
  description: Runs the lab platform
spec:
  type: team
  children: []
YAML
cat > catalog/system.yaml <<'YAML'
apiVersion: backstage.io/v1alpha1
kind: System
metadata:
  name: platform-lab
  description: Everything running in the platform lab
spec:
  owner: group:platform-team
---
apiVersion: backstage.io/v1alpha1
kind: Resource
metadata:
  name: prometheus
  description: Metrics for the lab cluster
spec:
  type: monitoring
  owner: group:platform-team
  system: platform-lab
YAML
cat > catalog/podinfo/catalog-info.yaml <<'YAML'
apiVersion: backstage.io/v1alpha1
kind: Component
metadata:
  name: podinfo
  description: Demo web service in the demo namespace
  annotations:
    backstage.io/techdocs-ref: dir:.
spec:
  type: service
  lifecycle: experimental
  owner: group:platform-team
  system: platform-lab
  providesApis:
    - podinfo-api
  dependsOn:
    - resource:prometheus
---
apiVersion: backstage.io/v1alpha1
kind: API
metadata:
  name: podinfo-api
  description: podinfo's HTTP API
spec:
  type: openapi
  lifecycle: experimental
  owner: group:platform-team
  system: platform-lab
  definition: |
    openapi: 3.0.3
    info:
      title: podinfo
      version: 1.0.0
    paths:
      /healthz:
        get:
          responses:
            "200":
              description: The service is alive
YAML
```

## Register the descriptors

1. In the Explorer, open `portal/app-config.yaml` and find the `catalog:` section with its `locations:` list.
2. Add these entries at the end of that list, at the same indentation as the existing `- type: file` entries. The paths are relative to `portal/packages/backend`, where the backend runs:

```yaml
    - type: file
      target: ../../../catalog/org.yaml
      rules:
        - allow: [Group]
    - type: file
      target: ../../../catalog/system.yaml
    - type: file
      target: ../../../catalog/podinfo/catalog-info.yaml
```

3. In the first terminal, stop the app with **Ctrl+C**, run `yarn start` again, and reload the portal page.
4. Select **Catalog** in the sidebar, make sure the **Kind** filter shows **Component**, and open **podinfo**. The **About** card shows the owner `platform-team` and the system `platform-lab`. The **Relations** card shows `podinfo-api` and `prometheus`.
5. Select the `platform-lab` link to open the system page and look at its diagram: the component, the API and the resource, all owned by your group.

## Add TechDocs

1. In the second terminal, write the docs next to the descriptor. `dir:.` in the annotation points TechDocs at this folder:

```bash
cat > catalog/podinfo/mkdocs.yml <<'YAML'
site_name: podinfo
nav:
  - Home: index.md
plugins:
  - techdocs-core
YAML
cat > catalog/podinfo/docs/index.md <<'MD'
# podinfo

podinfo runs in the `demo` namespace of the lab cluster and listens on port 9898.

## Runbook

- Health check: `curl localhost:9898/healthz` through a port-forward
- Restart: `kubectl rollout restart deploy/podinfo -n demo`
MD
```

2. On the podinfo page, open the **Docs** tab. The first build runs MkDocs in a Docker container, so it takes a minute or two; then the page shows your runbook.

## Break a descriptor and fix it

1. In `catalog/podinfo/catalog-info.yaml`, delete the line `owner: group:platform-team` under the Component's `spec` (the first one in the file) and save.
2. Watch the first terminal. Within a couple of minutes, or straight away if you restart `yarn start`, the backend logs a warning that names `component:default/podinfo` and says the required `owner` property is missing. The entity page keeps showing the last valid version.
3. Put the `owner` line back and save. The warning stops on the next processing run.
4. Commit the descriptors. The `portal` folder stays out of Git:

```bash
git add .gitignore catalog && git commit -m "Catalog descriptors and TechDocs for podinfo" && git push
```

## Check your work

- The catalog lists the `podinfo` component, owned by `platform-team` and part of the `platform-lab` system.
- The podinfo entity page shows its relation to `podinfo-api`, and its **Docs** tab shows the runbook page.

## Clean up

Stop `yarn start` with **Ctrl+C**, and set port 7007 back to **Private** in the **PORTS** tab. The `portal` app folder stays in your Codespace for the next lab; delete it at the end of the course.
