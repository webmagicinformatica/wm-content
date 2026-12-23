# Lab: Pass an artifact between two steps

**Goal:** check where the quick start stores artifacts, pass a report file from one step to the next, download it from the UI, and make Argo delete it when the workflow is deleted.

**Where and cost:** your local kind cluster `argo-lab`, on your own computer or in a GitHub Codespace. About 15 minutes. Free.

**Before you start:** continue with the Argo Workflows quick start you installed in the `argo` namespace in the earlier Argo Workflows lab. Keep the UI port-forward running in a second terminal:

```bash
kubectl -n argo port-forward svc/argo-server 2746:2746
```

Open https://localhost:2746 and accept the browser's warning about the self-signed certificate.

## Check the artifact repository

1. Look at the controller's ConfigMap:

   ```bash
   kubectl get configmap workflow-controller-configmap -n argo -o yaml
   ```

   Find the `artifactRepository` key. This is the installation-wide default. In current quick-start manifests it holds a `plugin` entry used by Argo's own tests rather than an `s3` block. Either way, a namespace setting comes first, so look one level closer.

2. Look at the namespace's repository ConfigMap:

   ```bash
   kubectl get configmap artifact-repositories -n argo -o yaml
   ```

   You should see the annotation `workflows.argoproj.io/default-artifact-repository: default-v1`, and under the `default-v1` key an `s3` block with `bucket: my-bucket`, `endpoint: minio:9000`, `insecure: true` and the Secret `my-minio-cred`. A namespace's `artifact-repositories` ConfigMap wins over the controller default, so every workflow in `argo` saves its artifacts to MinIO.

3. Check that the MinIO pod is running: `kubectl get pods -n argo -l app=minio`. It shows one pod with status `Running`.

## Write and run the workflow

4. Create `artifact-pass.yaml`:

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: Workflow
   metadata:
     generateName: artifact-pass-
   spec:
     entrypoint: main
     templates:
     - name: main
       steps:
       - - name: write-report
           template: write-report
       - - name: print-report
           template: print-report
           arguments:
             artifacts:
             - name: report
               from: "{{steps.write-report.outputs.artifacts.report}}"
     - name: write-report
       container:
         image: busybox
         command: [sh, -c]
         args: ["echo 'Report for {{workflow.name}}: all checks passed' > /tmp/report.txt"]
       outputs:
         artifacts:
         - name: report
           path: /tmp/report.txt
     - name: print-report
       inputs:
         artifacts:
         - name: report
           path: /tmp/report.txt
       container:
         image: busybox
         command: [cat, /tmp/report.txt]
   ```

5. Submit it and watch:

   ```bash
   argo submit -n argo --watch artifact-pass.yaml
   ```

   Both steps turn `Succeeded` within a minute.

6. Read the logs:

   ```bash
   argo logs -n argo @latest
   ```

   The `print-report` line shows `Report for artifact-pass-xxxxx: all checks passed`. The second step printed the file that the first step wrote.

## Find and download the artifact in the UI

7. In the UI, select **Workflows** in the left menu, set the namespace filter to `argo`, and open your `artifact-pass-...` workflow.
8. In the graph, select the **write-report** node. In the panel that opens, select the **INPUTS/OUTPUTS** tab. Under the outputs you see the artifact **report** with a download icon.
9. Select the download icon. Your browser saves `report.tgz`, because artifacts are tarred and gzipped by default. Unpack it with `tar -xzf report.tgz` and read `report.txt`.

## Store the file as is and clean it up automatically

10. Edit `artifact-pass.yaml`. Under `spec`, next to `entrypoint`, add:

    ```yaml
      artifactGC:
        strategy: OnWorkflowDeletion
    ```

    In the `write-report` template, add `archive` to the output artifact:

    ```yaml
        outputs:
          artifacts:
          - name: report
            path: /tmp/report.txt
            archive:
              none: {}
    ```

11. Submit it again with `argo submit -n argo --watch artifact-pass.yaml`. In the UI, the download for this run is `report.txt`, a plain text file.
12. Look inside the bucket. In a third terminal, port-forward the MinIO console:

    ```bash
    kubectl -n argo port-forward svc/minio 9001:9001
    ```

    Read the lab login from the Secret:

    ```bash
    kubectl get secret my-minio-cred -n argo -o jsonpath='{.data.accesskey}' | base64 -d; echo
    kubectl get secret my-minio-cred -n argo -o jsonpath='{.data.secretkey}' | base64 -d; echo
    ```

    Open http://localhost:9001, sign in with those two values and browse the bucket `my-bucket`. There is a folder for each workflow, and inside it a folder per step pod. The newest one holds `report.txt`.

13. Delete the newest workflow and watch the clean-up:

    ```bash
    argo delete -n argo @latest
    kubectl get pods -n argo -w
    ```

    A short-lived pod whose name contains `artgc` appears and completes. The controller keeps the Workflow until it finishes, using the finalizer `workflows.argoproj.io/artifact-gc`. Press Ctrl+C to stop watching.

14. Refresh the bucket in the MinIO console. The newest workflow's `report.txt` is gone. The first run's artifact is still there, because that run had no `artifactGC` strategy and the default is to keep artifacts.

## Check your work

- `argo logs` for a run shows the `print-report` step printing the report written by `write-report`.
- The **report** artifact appears on the **write-report** node's INPUTS/OUTPUTS tab, and you downloaded it.
- After you deleted the second run, its `report.txt` disappeared from `my-bucket`.

## Clean up

- Delete the remaining workflows: `argo delete -n argo --all`.
- Stop the MinIO console port-forward with Ctrl+C. Keep Argo Workflows and the `argo-server` port-forward for the next lab.
- The first run's artifact stays in the lab MinIO bucket. That's harmless here; it disappears when you delete the cluster at the end.
