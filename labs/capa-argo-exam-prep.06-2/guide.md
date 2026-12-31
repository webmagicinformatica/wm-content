# Lab: Parameters and script templates

**Goal:** pass a workflow parameter into a container, override it at submit time, then run a script template and a resource template from a two-step `steps` template.

**Where and cost:** your local kind cluster `argo-lab` (Docker Desktop or Docker Engine), or your GitHub Codespace. About 15 minutes. Free.

**Before you start:** continue on the `argo-lab` cluster with Argo Workflows installed in the `argo` namespace from the previous lab. Check that `argo list -n argo` runs without an error. Start the port-forward again if you want to use the UI: `kubectl -n argo port-forward svc/argo-server 2746:2746`.

## Pass a parameter into a container

1. Create `params.yaml`. The workflow argument `message` has the value `hello`, and the `main` template declares an input with the same name, so it receives that value:

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: Workflow
   metadata:
     generateName: params-
   spec:
     entrypoint: main
     arguments:
       parameters:
       - name: message
         value: hello
     templates:
     - name: main
       inputs:
         parameters:
         - name: message
       container:
         image: busybox
         command: [echo]
         args: ["{{inputs.parameters.message}}"]
   ```

   Keep the quotes around `{{inputs.parameters.message}}`: without them, YAML reads the braces as a map.

## Submit it twice

2. Submit it with the default value:

   ```bash
   argo submit -n argo --watch params.yaml
   argo logs -n argo @latest
   ```

   The status ends `Succeeded`, and one log line ends with `hello` (Argo's own `level=INFO` lines appear around it).

3. Submit it again and override the parameter:

   ```bash
   argo submit -n argo --watch params.yaml -p message=capa
   argo logs -n argo @latest
   ```

   This time that line ends with `capa`. The `Parameters` section at the top of the watch output also shows `message: capa`. You changed the run without editing the file.

4. Run `argo list -n argo`. You see two `params-...` workflows, both `Succeeded`.

## Allow the workflow to create ConfigMaps

The resource template in the next part runs `kubectl create` inside a pod, as the `default` service account of the `argo` namespace. The quick-start roles do not let that account create ConfigMaps, so grant it.

5. Create `configmap-writer.yaml`:

   ```yaml
   apiVersion: rbac.authorization.k8s.io/v1
   kind: Role
   metadata:
     name: configmap-writer
     namespace: argo
   rules:
   - apiGroups: [""]
     resources: ["configmaps"]
     verbs: ["create", "get", "list", "delete"]
   ---
   apiVersion: rbac.authorization.k8s.io/v1
   kind: RoleBinding
   metadata:
     name: configmap-writer
     namespace: argo
   roleRef:
     apiGroup: rbac.authorization.k8s.io
     kind: Role
     name: configmap-writer
   subjects:
   - kind: ServiceAccount
     name: default
     namespace: argo
   ```

6. Apply it:

   ```bash
   kubectl apply -f configmap-writer.yaml
   ```

   Expect `role.rbac.authorization.k8s.io/configmap-writer created` and `rolebinding.rbac.authorization.k8s.io/configmap-writer created`.

## Add a script template and a resource template

7. Create `types.yaml`. The `main` template has two step groups, so `random` runs first and `make-config` runs after it:

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: Workflow
   metadata:
     generateName: types-
   spec:
     entrypoint: main
     templates:
     - name: main
       steps:
       - - name: random
           template: random
       - - name: make-config
           template: make-config
           arguments:
             parameters:
             - name: number
               value: "{{steps.random.outputs.result}}"

     - name: random
       script:
         image: python:3.12-alpine
         command: [python]
         source: |
           import random
           print(random.randint(1, 100))

     - name: make-config
       inputs:
         parameters:
         - name: number
       resource:
         action: create
         manifest: |
           apiVersion: v1
           kind: ConfigMap
           metadata:
             name: "{{workflow.name}}"
             labels:
               lab: capa-06-2
           data:
             createdBy: argo-workflows
             number: "{{inputs.parameters.number}}"
   ```

   The script's standard output becomes the step's `outputs.result`, which the second step passes on as `number`. Argo records a script's result only when something refers to it. The resource template creates a ConfigMap named after the run, using the built-in `{{workflow.name}}` variable.

8. Submit it:

   ```bash
   argo submit -n argo --watch types.yaml
   ```

   The step tree shows `random` and then `make-config`, both with green ticks, and the status ends `Succeeded`. The first run can take a little longer while the Python image downloads.

## Inspect the results

9. Find the script's output in the workflow's status:

   ```bash
   argo get -n argo @latest -o yaml | grep 'result: "'
   ```

   You see one line such as `result: "42"`, with your own random number.

10. In the UI, open the `types-...` run, click the `random` node and open **INPUTS/OUTPUTS**. The **Result** field shows the same number.

11. Check the ConfigMap:

    ```bash
    kubectl get configmap -n argo -l lab=capa-06-2
    ```

    You see one ConfigMap with the same name as the workflow, for example `types-k8d2m`, with `2` in the `DATA` column. `kubectl get configmap -n argo -l lab=capa-06-2 -o yaml` shows the number under `data`.

## Check your work

- The second `params-...` run logs **capa**.
- `argo get -n argo @latest -o yaml` shows a `result:` value for the `random` step.
- `kubectl get configmap -n argo` lists a ConfigMap named after the `types-...` workflow.

If `make-config` fails with a message containing `forbidden`, check steps 5 and 6, then run `argo retry -n argo @latest` to rerun only the failed step.

## Clean up

1. Delete all workflows in the namespace:

   ```bash
   argo delete -n argo --all
   ```

2. Delete the ConfigMaps the resource step created. They are not deleted with the workflow, because nothing set an owner reference:

   ```bash
   kubectl delete configmap -n argo -l lab=capa-06-2
   ```

3. Remove the extra permissions:

   ```bash
   kubectl delete -f configmap-writer.yaml
   ```

Keep Argo Workflows installed, and keep `params.yaml` and `types.yaml` for the next labs.
