# Lab: Fan out over a list with a WorkflowTemplate

**Goal:** store a reusable `say` template in a WorkflowTemplate, call it from a workflow with `templateRef`, fan it out over a list made at run time with `withParam`, limit the fan-out with `parallelism`, and finally submit the WorkflowTemplate on its own.

**Where and cost:** your local kind cluster `argo-lab` (Docker Desktop or Docker Engine), or a GitHub Codespace. About 15 minutes. It costs nothing.

**Before you start:** continue in your `argo-lab` cluster from the previous lab, with Argo Workflows in the `argo` namespace, the `argo` CLI, and the UI port-forward on `https://localhost:2746`.

## Create the WorkflowTemplate

1. Create `greet.yaml`. It holds one template, `say`, which takes a `name` parameter and echoes it. The five-second sleep makes the timing easy to see.

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: WorkflowTemplate
   metadata:
     name: greet
   spec:
     templates:
     - name: say
       inputs:
         parameters:
         - name: name
       container:
         image: busybox
         command: [sh, -c]
         args: ["echo hello {{inputs.parameters.name}}; sleep 5"]
   ```

2. Create it in the cluster and list it:

   ```bash
   argo template create -n argo greet.yaml
   argo template list -n argo
   ```

   The list shows `greet`. Creating it runs nothing: no pods start.

3. In the UI, select **Workflow Templates** in the left menu (namespace `argo`) and open `greet` to see its YAML.

## Fan out with templateRef and withParam

4. Create `fanout.yaml`. The first step is a script that prints a JSON list of three names. The second step calls `greet`'s `say` template with `templateRef`, once per name, using `withParam`:

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: Workflow
   metadata:
     generateName: fanout-
   spec:
     entrypoint: main
     templates:
     - name: main
       steps:
       - - name: list-names
           template: list-names
       - - name: say
           templateRef:
             name: greet
             template: say
           arguments:
             parameters:
             - name: name
               value: "{{item}}"
           withParam: "{{steps.list-names.outputs.result}}"
     - name: list-names
       script:
         image: python:alpine3.23
         command: [python]
         source: |
           import json, sys
           json.dump(["asha", "ravi", "meera"], sys.stdout)
   ```

5. Submit it:

   ```bash
   argo submit -n argo --watch fanout.yaml
   ```

   After `list-names` finishes, three nodes appear under `say`, named like `say(0:asha)`, `say(1:ravi)` and `say(2:meera)`. They run at the same time, so the whole group takes about as long as one of them (around ten seconds, including pod start-up). The workflow ends `Succeeded`.

6. Check the logs and the timing:

   ```bash
   argo logs -n argo @latest
   argo get -n argo @latest -o yaml | grep -E "^ +(displayName|startedAt):"
   ```

   You see `hello asha`, `hello ravi` and `hello meera`, and the three `say` nodes have almost the same start time. In the UI graph, the three `say` nodes sit side by side below `list-names`.

## Limit the fan-out with parallelism

7. In `fanout.yaml`, add `parallelism: 1` to the `main` template, directly under its name:

   ```yaml
     - name: main
       parallelism: 1
       steps:
   ```

8. Submit again and watch:

   ```bash
   argo submit -n argo --watch fanout.yaml
   argo get -n argo @latest -o yaml | grep -E "^ +(displayName|startedAt):"
   ```

   This time the `say` nodes run one after another. Each starts only after the one before it has finished, about ten seconds apart, so the group takes about three times as long.

## Submit the WorkflowTemplate directly

9. A WorkflowTemplate needs an `entrypoint` before you can submit it on its own. Edit `greet.yaml` and add these lines under `spec:`, above `templates:`. The workflow argument gives `name` a default value:

   ```yaml
     entrypoint: say
     arguments:
       parameters:
       - name: name
         value: world
   ```

10. Update the template in the cluster, then submit it with your own value:

    ```bash
    argo template update -n argo greet.yaml
    argo submit -n argo --watch --from workflowtemplate/greet -p name=you
    argo logs -n argo @latest
    ```

    The workflow ends `Succeeded` and the log prints `hello you`. Without `-p`, it would print `hello world`. You can also submit it from the UI: open `greet` under **Workflow Templates** and select **Submit**.

## Check your work

- The fan-out run created three `say` nodes from a list printed at run time.
- With `parallelism: 1`, the three `say` nodes ran one at a time.
- The direct submit with `--from workflowtemplate/greet -p name=you` succeeded and printed `hello you`.

## Clean up

Delete the workflows and the WorkflowTemplate:

```bash
argo delete -n argo --all
argo template delete -n argo greet
```

Keep Argo Workflows installed and the `argo-lab` cluster running for the artifact labs that follow.
