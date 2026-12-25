# Lab: A golden path template in Backstage

## Goal

Turn the golden path from your charter into a Backstage software template. The template fills a skeleton (app, Dockerfile, Kubernetes manifests, a Sloth SLO spec and a catalog descriptor) with the values from a form. You'll run it from the Create page, then use the template editor's dry run to see exactly which files it would produce.

## Where and cost

- **Where:** your `platform-lab` Codespace with the `portal` app from the previous lab. The template creates no repository, so you need no GitHub token. For the dry run you need a Chromium-based desktop browser (Chrome or Edge), because the editor opens a folder from your computer.
- **Time:** about 40 minutes.
- **Cost:** free within your Codespaces hours.

## Before you start

Continue in your `platform-lab` Codespace from the previous lab. Start the portal (`cd portal && yarn start`), set port **7007** to **Public** in the **PORTS** tab again (don't share the address), and open port **3000** in the browser. Open a second terminal in the repository root for the steps below.

## Write the skeleton

The skeleton is the golden path: every file a new service starts with. `${{ values.name }}` and similar placeholders are filled in when the template runs.

```bash
mkdir -p templates/http-service/skeleton/{app,k8s,slo}
cd templates/http-service/skeleton

cat > app/main.py <<'PY'
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Hello from ${{ values.name }}\n")

HTTPServer(("", 8080), Handler).serve_forever()
PY

cat > Dockerfile <<'DOCKER'
FROM python:3.13-slim
WORKDIR /app
COPY app/ .
USER 1000
EXPOSE 8080
CMD ["python", "main.py"]
DOCKER

cat > k8s/deployment.yaml <<'YAML'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ${{ values.name }}
  labels:
    app.kubernetes.io/name: ${{ values.name }}
    team: ${{ values.team }}
spec:
  replicas: 2
  selector:
    matchLabels:
      app.kubernetes.io/name: ${{ values.name }}
  template:
    metadata:
      labels:
        app.kubernetes.io/name: ${{ values.name }}
        team: ${{ values.team }}
    spec:
      containers:
        - name: app
          image: registry.example.com/${{ values.name }}:0.1.0
          ports:
            - containerPort: 8080
          resources:
            requests:
              cpu: 100m
              memory: 64Mi
            limits:
              memory: 128Mi
YAML

cat > slo/sloth.yaml <<'YAML'
version: "prometheus/v1"
service: "${{ values.name }}"
labels:
  team: "${{ values.team }}"
slos:
  - name: "requests-availability"
    objective: 99.5
    description: "Share of requests that don't fail with a 5xx."
    sli:
      events:
        error_query: sum(rate(http_requests_total{service="${{ values.name }}",code=~"5.."}[{{.window}}]))
        total_query: sum(rate(http_requests_total{service="${{ values.name }}"}[{{.window}}]))
    alerting:
      name: ${{ values.name | replace("-", "_") }}_high_error_rate
      page_alert:
        labels:
          severity: page
      ticket_alert:
        labels:
          severity: ticket
YAML

cat > catalog-info.yaml <<'YAML'
apiVersion: backstage.io/v1alpha1
kind: Component
metadata:
  name: ${{ values.name }}
  description: ${{ values.description }}
spec:
  type: service
  lifecycle: experimental
  owner: ${{ values.owner }}
  system: platform-lab
YAML
cd /workspaces/platform-lab
```

`{{.window}}` without a `$` is Sloth's own placeholder; Backstage only fills placeholders that start with `${{`, so it passes through unchanged.

## Write the template

```bash
cat > templates/http-service/template.yaml <<'YAML'
apiVersion: scaffolder.backstage.io/v1beta3
kind: Template
metadata:
  name: http-service
  title: HTTP service
  description: A new HTTP service on the golden path, with manifests, an SLO and a catalog entry
spec:
  owner: group:platform-team
  type: service
  parameters:
    - title: About the service
      required: [name, owner, description]
      properties:
        name:
          title: Name
          type: string
          pattern: "^[a-z0-9-]+$"
          ui:help: Lowercase letters, digits and hyphens
        owner:
          title: Owner
          type: string
          ui:field: OwnerPicker
          ui:options:
            catalogFilter:
              kind: Group
        description:
          title: Description
          type: string
  steps:
    - id: fetch
      name: Fill the skeleton
      action: fetch:template
      input:
        url: ./skeleton
        values:
          name: ${{ parameters.name }}
          owner: ${{ parameters.owner }}
          team: ${{ parameters.owner | parseEntityRef | pick('name') }}
          description: ${{ parameters.description }}
    - id: catalog
      name: Write the catalog descriptor
      action: catalog:write
      input:
        entity:
          apiVersion: backstage.io/v1alpha1
          kind: Component
          metadata:
            name: ${{ parameters.name }}
            description: ${{ parameters.description }}
          spec:
            type: service
            lifecycle: experimental
            owner: ${{ parameters.owner }}
            system: platform-lab
    - id: log
      name: Show the values
      action: debug:log
      input:
        message: "Created ${{ parameters.name }} for ${{ parameters.owner }}: ${{ parameters.description }}"
YAML
```

`catalog:write` writes `catalog-info.yaml` from the form values, replacing the skeleton's copy, so the descriptor always matches what the user entered.

## Register and run the template

1. In `portal/app-config.yaml`, add one more entry at the end of `catalog.locations`:

```yaml
    - type: file
      target: ../../../templates/http-service/template.yaml
      rules:
        - allow: [Template]
```

2. In the first terminal, stop the app with **Ctrl+C** and run `yarn start` again. Reload the portal.
3. Select **Create** in the sidebar. The **HTTP service** template card appears; select **Choose**.
4. Fill in the form:
   - **Name:** `orders-api`
   - **Owner:** `platform-team`
   - **Description:** `Takes orders from the shop`
5. Select **Review**, then **Create**.
6. The task page shows the three steps turning green. Open the **Show the values** step's log: it prints `Created orders-api for group:default/platform-team: Takes orders from the shop`. The files were made in a temporary workspace and are deleted after the run, because no publish step keeps them.

## Dry run in the template editor

1. In the Codespace Explorer, right-click the `templates/http-service` folder > **Download...** and save it to a folder on your computer.
2. In the portal, go to `/create/edit` (add it to the end of the portal address), or open the **...** menu on the Create page and choose the template editor.
3. Choose **Load Template Directory**, select the `http-service` folder you downloaded, and allow the browser to view and edit it.
4. Open `template.yaml` in the editor. Under `description:` in `properties`, add a default and save the file in the editor:

```yaml
        description:
          title: Description
          type: string
          default: A new HTTP service
```

5. The form preview updates with the default. Fill in **Name** `orders-api` and **Owner**, then select **Create**. Nothing is created: the dry run results show the log and a file list.
6. Open `catalog-info.yaml` and `slo/sloth.yaml` in the results. Both contain `orders-api`, and the SLO's labels contain `team: "platform-team"`.

## Add an SLO objective parameter

1. In the editor's `template.yaml`, add a property under `description`, and pass it to the skeleton:

```yaml
        objective:
          title: Availability objective (%)
          type: number
          default: 99.5
```

```yaml
          objective: ${{ parameters.objective }}
```

The second line goes under `values:` in the `fetch` step.

2. In the editor's `skeleton/slo/sloth.yaml`, change `objective: 99.5` to `objective: ${{ values.objective }}`.
3. Run the dry run again with **Availability objective** set to `99.9`. The generated `slo/sloth.yaml` now shows `objective: 99.9`.
4. Copy the same three changes into the files in your Codespace, then commit:

```bash
git add templates && git commit -m "HTTP service golden path template" && git push
```

## Check your work

- The **HTTP service** template appears on the Create page, and a run finishes with all steps green and the debug log showing your name, owner and description.
- The dry run shows a generated `catalog-info.yaml` and `slo/sloth.yaml` with the values you entered, including the objective.

## Clean up

Stop `yarn start` with **Ctrl+C** and set port 7007 back to **Private**. You can delete the downloaded folder on your computer. Keep the `portal` folder until you finish the course, then delete it with `rm -rf portal`.
