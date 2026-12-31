# Lab: Build a diamond DAG with a condition

**Goal:** build the classic diamond DAG, add a task that runs only when a coin lands on heads, and use `depends` so that the last task runs even when one branch fails.

**Where and cost:** your local kind cluster `argo-lab` (Docker Desktop or Docker Engine), or a GitHub Codespace. About 15 minutes. It costs nothing.

**Before you start:** continue in your `argo-lab` cluster from the Argo Workflows labs, with Argo Workflows running in the `argo` namespace and the `argo` CLI installed. For the UI, keep the port-forward running in a second terminal and open `https://localhost:2746` as before (accept the self-signed certificate warning):

```bash
kubectl -n argo port-forward service/argo-server 2746:2746
```

## Build the diamond

1. Create a file called `diamond.yaml` with this content. Tasks B and C depend on A, and D depends on both. Each task sleeps for five seconds so you can see B and C overlap.

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: Workflow
   metadata:
     generateName: diamond-
   spec:
     entrypoint: diamond
     templates:
     - name: diamond
       dag:
         tasks:
         - name: A
           template: echo
           arguments: {parameters: [{name: msg, value: A}]}
         - name: B
           depends: "A"
           template: echo
           arguments: {parameters: [{name: msg, value: B}]}
         - name: C
           depends: "A"
           template: echo
           arguments: {parameters: [{name: msg, value: C}]}
         - name: D
           depends: "B && C"
           template: echo
           arguments: {parameters: [{name: msg, value: D}]}
     - name: echo
       inputs:
         parameters:
         - name: msg
       container:
         image: busybox
         command: [sh, -c]
         args: ["echo {{inputs.parameters.msg}}; sleep 5"]
   ```

2. Submit it and watch it run:

   ```bash
   argo submit -n argo --watch diamond.yaml
   ```

   The tree shows A first, then B and C, then D. The workflow ends with `Status: Succeeded`.

3. In the UI, select **Workflows** in the left menu, make sure the namespace field says `argo`, and open the newest `diamond-` workflow. The graph shows the diamond: one node, two side by side, one node. Select node **B**, then node **C**, and compare the start times in the **Summary** panel.

4. Check the start times from the CLI too:

   ```bash
   argo get -n argo @latest -o yaml | grep -E "^ +(displayName|startedAt):"
   ```

   B and C start within a second or two of each other. D starts only after both have finished.

## Add a coin flip with when

5. Add two tasks at the end of the `tasks` list (same indent as task D). `flip` prints heads or tails, and `heads` runs only when the result is heads:

   ```yaml
         - name: flip
           template: flip-coin
         - name: heads
           depends: "flip"
           template: echo
           when: "{{tasks.flip.outputs.result}} == heads"
           arguments: {parameters: [{name: msg, value: "it was heads"}]}
   ```

6. Add this script template at the end of the `templates` list (same indent as `- name: echo`):

   ```yaml
     - name: flip-coin
       script:
         image: python:alpine3.23
         command: [python]
         source: |
           import random
           print("heads" if random.randint(0, 1) == 0 else "tails")
   ```

7. Submit it two or three times until you get tails:

   ```bash
   argo submit -n argo --watch diamond.yaml
   argo logs -n argo @latest
   ```

   The `flip` task has no dependencies, so it runs at the same time as A. On tails, the `heads` node shows as skipped in the tree, with a message that its `when` condition evaluated false, and no pod is created for it. On heads, it runs and prints `it was heads`.

## Make C fail and keep D running

8. Add a template that always fails, at the end of the `templates` list:

   ```yaml
     - name: fail
       container:
         image: busybox
         command: [sh, -c]
         args: ["echo C fails on purpose; exit 1"]
   ```

9. Replace task C so it uses that template (remove its `arguments` line):

   ```yaml
         - name: C
           depends: "A"
           template: fail
   ```

10. Submit once with D unchanged (`depends: "B && C"`). C ends `Failed`, D is never run (its phase is `Omitted`; the CLI tree leaves it out), and the workflow ends `Failed`.

11. Now change D so it accepts either outcome of C:

    ```yaml
          - name: D
            depends: "B && (C.Succeeded || C.Failed)"
            template: echo
            arguments: {parameters: [{name: msg, value: D}]}
    ```

12. Submit again with `argo submit -n argo --watch diamond.yaml`. C still fails, but D runs and prints `D`. Because D, the last task of the diamond, handled C's failure, the workflow ends `Succeeded`. In the UI graph, C is red and D is green.

## Check your work

- The UI graph shows the diamond: A, then B and C side by side, then D.
- On a tails run, the `heads` task is skipped and created no pod.
- On the last run, C failed and D still ran, because its `depends` expression accepts `C.Failed`.

## Clean up

Delete the workflows:

```bash
argo delete -n argo --all
```

Keep Argo Workflows installed and the `argo-lab` cluster running: the next lab uses them. You can keep `diamond.yaml` for revision.
