# Custom health checks and resource actions with Lua

A team deploys a database through an operator. Their app has two sync waves: the `Database` custom resource first, then the application that connects to it. Argo CD marks the database as fine the moment it is created, moves on to the next wave, and the application crashes because the database is still provisioning. Argo CD isn't wrong on purpose; it simply doesn't know what "ready" means for a kind it has never seen.

A custom health check is like teaching the receptionist what "ready" looks like for a visitor who speaks a new language.

## Built-in health, and its gap

Argo CD has built-in health checks for core Kubernetes kinds (Deployments, StatefulSets, Services, Ingresses, Jobs and others) and for many popular custom resources, and every release adds more. For a custom resource it has no check for, Argo CD has no health information: the resource doesn't count against the application, so it is effectively treated as fine **as soon as it exists**. Sync waves and hooks that wait for health won't wait for it.

## Writing a health check

A custom health check is a **Lua** script stored in `argocd-cm` under the key `resource.customizations.health.<group>_<kind>`. The script receives the live resource as `obj` and returns a table `hs` with a `status` and a `message`.

The status must be one of: `Healthy`, `Progressing`, `Degraded`, `Suspended`, `Missing` or `Unknown`.

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: argocd-cm
  namespace: argocd
data:
  resource.customizations.health.example.com_Database: |
    hs = {}
    if obj.status ~= nil and obj.status.conditions ~= nil then
      for i, c in ipairs(obj.status.conditions) do
        if c.type == "Ready" and c.status == "True" then
          hs.status = "Healthy"
          hs.message = "Database is ready"
          return hs
        end
        if c.type == "Ready" and c.status == "False" and c.reason == "Failed" then
          hs.status = "Degraded"
          hs.message = c.message
          return hs
        end
      end
    end
    hs.status = "Progressing"
    hs.message = "Waiting for the database"
    return hs
```

How it works:

- The key joins the API **group** (`example.com`) and the **kind** (`Database`) with an underscore.
- The script reads `status.conditions`, the usual place operators report readiness. Other resources may use fields such as `status.phase`; read the operator's documentation.
- Return **Progressing** while waiting. That is what makes sync waves wait correctly.
- Always check for `nil` before reading nested fields: a brand-new resource often has no `status` yet.

## Resource actions

A **resource action** is a Lua script that changes a resource when someone runs it from the UI or the CLI, for example a restart, a scale or a suspend. Argo CD ships actions for several kinds, such as restart for Deployments and the Rollout actions. You can add your own under `resource.customizations.actions.<group>_<kind>`:

```yaml
  resource.customizations.actions.example.com_Database: |
    discovery.lua: |
      actions = {}
      actions["restart"] = {}
      return actions
    definitions:
      - name: restart
        action.lua: |
          if obj.metadata.annotations == nil then
            obj.metadata.annotations = {}
          end
          obj.metadata.annotations["example.com/restartedAt"] = os.date("%Y-%m-%dT%H:%M:%S")
          return obj
```

`discovery.lua` lists which actions are available (it can hide or disable actions based on the resource's state), and each `action.lua` returns the changed object. This example assumes the operator restarts the database when that annotation changes. Run it with:

```bash
argocd app actions run shop restart --kind Database --resource-name orders-db
```

Since 3.1, actions can take **parameters** (for example a replica count for a scale action). Running any action requires the `action` permission in RBAC.

## Ignoring a noisy resource

Sometimes the right answer is to leave a resource out of the application's health. The `argocd.argoproj.io/ignore-healthcheck` annotation does that for a resource, and since 3.2 CronJobs report health of their own, which the annotation lets you ignore; check the current documentation for which kinds and versions support it. For kinds Argo CD should not watch at all, use **resource exclusions** in `argocd-cm`.

## Testing before you commit

Save a live resource and the ConfigMap to files, then test the script locally:

```bash
kubectl get database orders-db -n shop -o yaml > db.yaml
argocd admin settings resource-overrides health ./db.yaml --argocd-cm-path ./argocd-cm.yaml
argocd admin settings resource-overrides run-action ./db.yaml restart --argocd-cm-path ./argocd-cm.yaml
```

The first prints the status and message your health script returns. The second prints the changed object. Edit `db.yaml` to try each condition (not ready, failed, ready) before the script goes to Git.

## Worked example

With the health check above in `argocd-cm`, the team syncs again. The `Database` shows **Progressing** with "Waiting for the database", and the application's wave waits. Two minutes later the operator sets `Ready` to `True`, the database turns **Healthy**, and the next wave deploys the application, which connects first time. A Restart action now appears on the resource in the UI.

## Try it

1. Pick any custom resource in a test cluster and save it with `kubectl get <kind> <name> -o yaml > cr.yaml`.
2. Write a health script for its group and kind in a local copy of `argocd-cm.yaml`.
3. Run `argocd admin settings resource-overrides health ./cr.yaml --argocd-cm-path ./argocd-cm.yaml`.
4. Edit the conditions in `cr.yaml` and run it again to see each status.
5. Clean up: delete the local files. Nothing was changed in the cluster.

## Common mistakes

- Using a dot instead of an underscore between group and kind in the key.
- Reading `obj.status.conditions` without checking for `nil`.
- Returning Healthy as the default, so waves still don't wait.
- Committing a script without testing it against saved resources.

## Key terms

- **Health check:** a Lua script that tells Argo CD a resource's health status.
- **hs:** the table a health script returns, with `status` and `message`.
- **Resource action:** a Lua script that changes a resource on demand.
- **discovery.lua:** the script that lists which actions are available.
