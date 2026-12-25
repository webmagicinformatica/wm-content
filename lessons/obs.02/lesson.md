# Grafana dashboards as code: provisioning, Git Sync and the dashboard schema

Someone changed the latency panel on the production dashboard last week, and now it shows the wrong service. Nobody knows who did it or what it looked like before. Staging has a different version again. Treating dashboards as code fixes this: the definitions live in files or Git, every change is reviewed, and every environment gets the same dashboards.

## Why dashboards as code

- **Review**: a change is a diff that someone approves.
- **History**: you can see who changed a panel and roll it back.
- **Consistency**: development, staging and production load the same files.
- **Rebuild**: if the Grafana server is lost, its dashboards come back from the repository.

Provisioning is like a building's floor plan. Rebuild the building anywhere and every room is where the plan says.

## File provisioning

Grafana reads YAML files at start-up from its provisioning folder, by default `/etc/grafana/provisioning/`. Data sources go in `datasources/`, dashboard providers in `dashboards/`.

```yaml
# /etc/grafana/provisioning/datasources/datasources.yaml
apiVersion: 1
datasources:
  - name: Prometheus
    type: prometheus
    uid: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
```

A **dashboard provider** does not hold dashboards. It points Grafana at a folder of dashboard JSON files:

```yaml
# /etc/grafana/provisioning/dashboards/dashboards.yaml
apiVersion: 1
providers:
  - name: services
    folder: Services
    type: file
    allowUiUpdates: false
    updateIntervalSeconds: 30
    options:
      path: /var/lib/grafana/dashboards
```

Key points:

- Give every data source and dashboard a fixed **`uid`**. Links, alert rules and panels refer to it, so a stable `uid` keeps them working across environments.
- Grafana checks the folder every `updateIntervalSeconds` and reloads changed files.
- With `allowUiUpdates: false`, people can still edit a provisioned dashboard in the browser but cannot save it over the file's version. They copy the JSON out and change the file instead.
- With `allowUiUpdates: true`, a UI save is stored in Grafana's database, but the next change to the file overwrites it. The file always wins, so most teams leave it `false`.

## The dashboard JSON model

A dashboard is a JSON document. In the classic model you will see:

- `panels`: each with a `type`, a position on the grid, options, and `targets` (its queries);
- `templating`: the dashboard variables;
- `time`, `refresh`, `uid`, `title` and `schemaVersion`.

Grafana 13 turns on **dynamic dashboards** and the **v2 schema** by default. The v2 schema describes layouts separately from panels and adds tabs, rows that can repeat and conditional rendering (show a panel only when a variable has a value). Older dashboards are converted when they open, so existing JSON keeps working. Read the Grafana documentation for the v2 format before you write new files by hand.

## Git Sync

**Git Sync**, generally available in Grafana 13, connects a Grafana folder to a GitHub, GitLab or Bitbucket repository. Dashboards in that folder are stored as files in the repository. When someone edits a dashboard in the UI and saves, Grafana offers to save it as a commit on a branch or as a pull request, so UI editing and code review work together.

## Other ways to manage dashboards

| Method | Good for |
|---|---|
| Grafana HTTP API | Scripts that create or update dashboards |
| Terraform provider for Grafana | Platform teams that manage Grafana with the rest of their infrastructure |
| Grafana Foundation SDK | Writing dashboards in Go, TypeScript or Python instead of raw JSON |
| `grafanactl` CLI | Pulling and pushing resources from the command line |

## Exporting from the UI

Build a dashboard by clicking, then open **Export > Export as JSON**. Turn on the option to export for sharing externally when the JSON will be used on another Grafana: it replaces your data source references with inputs that are chosen at import. Save the file into your provisioning folder or repository.

## Choosing a method

- A small, self-run Grafana: **file provisioning**.
- Teams who like to edit in the UI but want review: **Git Sync**.
- A platform that manages many Grafana instances or stacks: **Terraform**.

## Worked example: provision a dashboard

You run Grafana in Docker Compose and want a service overview dashboard on every start.

1. Build the dashboard in the UI, set a `uid` such as `service-overview`, and export it as JSON.
2. Save it as `grafana/dashboards/service-overview.json` in your repository.
3. Add the provider file above and mount both folders into the container: `./grafana/provisioning` to `/etc/grafana/provisioning` and `./grafana/dashboards` to `/var/lib/grafana/dashboards`.
4. Restart Grafana. The dashboard appears in the **Services** folder, marked as provisioned.
5. To change it, edit the JSON (or export again), commit, and Grafana reloads it within 30 seconds.

## Try it

1. Run Grafana locally: `docker run -d --name grafana-test -p 3000:3000 grafana/grafana:13.4.1`, and sign in at `http://localhost:3000`.
2. Create a small dashboard and use **Export > Export as JSON** to look at its model: find `panels`, `targets` and `uid`.
3. Read the provisioning page of the Grafana documentation and write a provider file for a folder of dashboards.
4. Clean up: `docker rm -f grafana-test`.

## Common mistakes

- Leaving `uid` out, so every environment gets a new random one and links break.
- Setting `allowUiUpdates: true` and losing UI edits when the file changes.
- Committing dashboards with a data source name that only exists on one Grafana; export for sharing or use a fixed data source `uid`.
- Putting passwords or API tokens in provisioning files. Use environment variable substitution or a secret store.

## Key terms

- **Provisioning**: Grafana loading data sources, dashboards and alerting from files at start-up.
- **Dashboard provider**: a provisioning entry that points at a folder of dashboard JSON files.
- **`uid`**: a fixed identifier that keeps links to a dashboard or data source stable.
- **v2 schema**: the newer dashboard format with separate layouts, tabs and conditional rendering.
- **Git Sync**: Grafana's link between a folder and a Git repository, saving changes as commits or pull requests.
