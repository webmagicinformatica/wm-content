# Lab: Install Argo Workflows and submit your first workflow

**Goal:** install Argo Workflows on your `argo-lab` cluster with the quick-start manifest, open the UI, and run a one-step workflow that prints `hello argo`.

**Where and cost:** your local kind cluster `argo-lab` (Docker Desktop or Docker Engine), or the GitHub Codespace you used for the earlier labs. About 15 minutes. Free: everything runs on your own machine or within the Codespaces free monthly allowance.

**Before you start:** continue on the `argo-lab` cluster from the first lab, with `kubectl` and the `argo` CLI installed. Check that `kubectl config current-context` prints `kind-argo-lab` and that `argo version` prints a version.

## Install Argo Workflows

1. Make sure you are working against the lab cluster:

   ```bash
   kubectl config use-context kind-argo-lab
   ```

2. Open the Argo Workflows quick-start page in the official documentation (argo-workflows.readthedocs.io, **Quick Start**) and note the newest full release on the releases page it links to. Set it in a variable, replacing `vX.Y.Z` with that release:

   ```bash
   ARGO_WORKFLOWS_VERSION="vX.Y.Z"
   ```

3. Create the namespace and apply the quick-start manifest. The `--server-side` flag is needed because the custom resource definitions are large:

   ```bash
   kubectl create namespace argo
   kubectl apply --server-side -n argo -f "https://github.com/argoproj/argo-workflows/releases/download/${ARGO_WORKFLOWS_VERSION}/quick-start-minimal.yaml"
   ```

   You should see a long list of lines ending in `serverside-applied`: custom resource definitions, roles, ConfigMaps and Deployments. If the documentation names a different quick-start file, use that one.

4. Wait until everything is ready. This can take a few minutes while the images download:

   ```bash
   kubectl wait -n argo --for=condition=Available deployment --all --timeout=300s
   kubectl get pods -n argo
   ```

   Expect `condition met` for each Deployment, then pods for `workflow-controller`, `argo-server` and `minio` (plus a few helper pods) in the `Running` state. MinIO is a small S3-compatible store that the quick start uses as its artifact repository. It is for labs only.

## Open the UI

5. In a **second terminal**, forward the Argo Server's port and leave the command running:

   ```bash
   kubectl -n argo port-forward svc/argo-server 2746:2746
   ```

   It prints `Forwarding from 127.0.0.1:2746 -> 2746`.

6. Open **https://localhost:2746** in your browser. Note the `https`: plain `http` gives an error. The certificate is self-signed, so accept the browser warning (for example **Advanced > Proceed to localhost**).

   In a Codespace, open the **Ports** tab, right-click port **2746**, choose **Change Port Protocol > HTTPS**, then click the globe icon to open it.

7. The UI opens on the **Workflows** page without a login. That is because the quick start turns on `server` auth mode, where the Argo Server uses its own service account. This is fine for a local lab and must never be used on a shared cluster. In the namespace box at the top, type `argo`. The list is empty for now.

## Submit your first workflow

8. Create a file named `hello.yaml`:

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: Workflow
   metadata:
     generateName: hello-
   spec:
     entrypoint: main
     templates:
     - name: main
       container:
         image: busybox
         command: [echo]
         args: ["hello argo"]
   ```

   `generateName` gives every run a unique name, `entrypoint` names the first template, and `main` is a container template.

9. Submit it and watch it run:

   ```bash
   argo submit -n argo --watch hello.yaml
   ```

   The screen refreshes while the step runs. After a short wait, `Status` changes from `Running` to `Succeeded`, and the step line shows a green tick. The watch then stops on its own.

## Inspect the run

10. List workflows:

    ```bash
    argo list -n argo
    ```

    You see one row such as `hello-x7k2p` with status `Succeeded`, its age and duration.

11. Show the details of the latest run:

    ```bash
    argo get -n argo @latest
    ```

    The output shows the name, namespace, status, timings, and a step tree with one node, `hello-x7k2p`, its template `main` and its pod name. `@latest` always means the most recent workflow in the namespace.

12. Read the logs:

    ```bash
    argo logs -n argo @latest
    ```

    You see a line that starts with the pod name and ends with `hello argo`. Argo's own `level=INFO` lines appear around it.

13. In the UI, refresh the **Workflows** page. Click the `hello-...` run. The graph shows one green node. Click the node: the **SUMMARY** tab shows its phase and pod name. Click **LOGS** to see `hello argo`, then **EVENTS** to see the pod being scheduled and started.

## Check your work

- `argo list -n argo` shows the hello workflow with status **Succeeded**.
- `argo logs -n argo @latest` prints **hello argo**.
- The same run appears in the UI with a green node.

If the status is `Error` or `Failed`, run `argo get -n argo @latest` and read the `Message` column, and check `kubectl get pods -n argo` for an image pull problem.

## Clean up

1. Delete the workflow, which also removes its pod:

   ```bash
   argo delete -n argo @latest
   ```

   It prints `Workflow '@latest' deleted`.

2. Stop the port-forward with **Ctrl+C** in the second terminal when you are done with the UI.

Keep Argo Workflows installed in the `argo` namespace, and keep `hello.yaml`: the next labs build on them.
