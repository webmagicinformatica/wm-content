# Argo Workflows architecture: workflow controller, Argo Server, executor and UI

You submit a workflow, and a minute later three pods have come and gone, a log file sits in a storage bucket, and a web page shows a green graph. Several parts worked together to make that happen. When something goes wrong, for example a step's output never appears, you need to know which part was responsible. This lesson names each part and what it does during a run.

## Two Deployments in the `argo` namespace

A standard install runs two Deployments, usually in a namespace called `argo`:

- **Workflow controller** (`workflow-controller`): the engine. It watches Workflow resources, creates a pod for each step that is ready, follows those pods and writes the results into the Workflow's `status`. It does all of the reconciling.
- **Argo Server** (`argo-server`): the API and the web UI. It listens on port **2746**, over HTTPS by default. The `argo` CLI can talk to it, and so can your browser.

The controller can work on its own. If you only use `kubectl` or the `argo` CLI with your kubeconfig, workflows still run without the Argo Server. The server adds the UI and an HTTP API for other tools.

## How the Argo Server checks who you are

The server's `--auth-mode` flag sets how it authenticates requests to Kubernetes. You can pass the flag more than once to allow several modes.

| Mode | What it does |
|---|---|
| `server` | Uses the Argo Server's own service account for every request. Convenient on a laptop, unsafe for shared clusters. |
| `client` | Uses the Kubernetes bearer token that the client sends. This is the default. |
| `sso` | Single sign-on with an OpenID Connect provider. |

Newer releases also offer a `header` mode for use behind a trusted reverse proxy; check the current documentation. The quick-start manifests enable `server` mode so that the UI opens without a login, which is fine for a local lab and nothing else.

## Inside a step pod: the executor

Each step that runs a container becomes a pod with three containers:

- **init**: an init container that fetches input artifacts and parameters and makes them available to the main container.
- **main**: runs the image and command you wrote. The `argoexec` binary is mounted into it and starts your command as a sub-process, so it can capture the exit code and output.
- **wait**: a sidecar that waits for `main` to finish, then saves output parameters and artifacts, and can upload the logs to the artifact repository.

`argoexec` is called the **executor**. The init, main wrapper and wait parts are all the executor's work. The executor in current releases is called **emissary**. Newer releases also offer an opt-in pod layout with no init container; check the current documentation if you see it in a cluster.

## The controller's ConfigMap

The controller reads its settings from a ConfigMap named `workflow-controller-configmap` in its own namespace. Common keys:

- `artifactRepository`: where artifacts and archived logs go, such as an S3-compatible bucket.
- `executor`: settings for the init and wait containers, such as resource requests.
- `workflowDefaults`: default values merged into every Workflow, such as a `ttlStrategy`. A value set in the Workflow itself wins.
- `persistence`: the database connection, and whether the **workflow archive** is on.
- `parallelism`: the most workflows that may run at once.

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: workflow-controller-configmap
  namespace: argo
data:
  workflowDefaults: |
    spec:
      ttlStrategy:
        secondsAfterCompletion: 86400
  persistence: |
    archive: true
    postgresql:
      host: postgres
      port: 5432
      database: postgres
      tableName: argo_workflows
      userNameSecret:
        name: argo-postgres-config
        key: username
      passwordSecret:
        name: argo-postgres-config
        key: password
```

## The workflow archive

Finished Workflows are Kubernetes objects, and they pile up. When you delete them, their history is gone. The **workflow archive** keeps a copy of each finished Workflow in a database, **PostgreSQL** or **MySQL**, so you can still see it after it has been deleted from the cluster. You turn it on with `archive: true` under `persistence`, plus the database details and a Secret with the user name and password.

The archive stores the Workflow's status, its nodes and their results. It does not store pod logs. To keep logs, set `archiveLogs: true` on the artifact repository so the wait container uploads them. You can browse archived workflows in the UI and with `argo archive list`.

## Install options

- **Cluster install** (`install.yaml`): watches and runs workflows in all namespaces. This is the default.
- **Namespace install** (`namespace-install.yaml`): runs workflows only in the namespace where it is installed, with namespaced permissions.
- **Quick-start manifests**: a cluster install plus extras for trying things out, including a MinIO artifact repository and sample roles. They are for labs, not production.

## Try it

With the quick-start install in the `argo` namespace:

1. List the two Deployments: `kubectl get deploy -n argo`.
2. Read the controller's settings: `kubectl get configmap workflow-controller-configmap -n argo -o yaml`.
3. Submit any small workflow, then list its pod's containers:

   ```bash
   kubectl get pods -n argo -l workflows.argoproj.io/workflow \
     -o jsonpath='{range .items[*]}{.metadata.name}{": "}{.spec.initContainers[*].name}{" "}{.spec.containers[*].name}{"\n"}{end}'
   ```

   You should see `init`, then `wait` and `main`.
4. Clean up with `argo delete -n argo @latest`.

## Exam tips

- The workflow controller creates and follows pods; the Argo Server only serves the API and UI on port 2746.
- The **wait** container saves outputs and artifacts after `main` ends; the **init** container fetches inputs before it starts.
- Auth modes: `server`, `client` (the default) and `sso`.
- The workflow archive keeps finished workflows in PostgreSQL or MySQL after they are deleted from the cluster. It is configured under `persistence` in `workflow-controller-configmap`.
- `workflowDefaults` in the same ConfigMap sets defaults for every Workflow.

## Key terms

- **Workflow controller:** reconciles Workflows by creating and watching step pods.
- **Argo Server:** serves the Argo API and web UI.
- **Executor (`argoexec`):** the program in the init, main and wait containers that handles inputs, outputs and logs.
- **Workflow archive:** a database copy of finished Workflows.
- **`workflow-controller-configmap`:** the controller's configuration.
