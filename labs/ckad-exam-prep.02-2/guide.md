# Lab: Declarative changes: kubectl apply, diff, drift and server-side apply conflicts

**Goal:** manage a Deployment from a file the way teams and the exam expect: apply it, preview changes with `kubectl diff`, see how an imperative change drifts from the file and how `apply` puts it back, then use server-side apply to see which field manager owns which field, hit a conflict and resolve it.

**Where and cost:** your own computer, on the kind cluster from lab 01-1. Free. About 20 minutes.

**Before you start:** continue on the `ckad` kind cluster from lab 01-1 with the `k` alias and `$do` variable. Then set up a namespace and folder:

```bash
mkdir -p ~/ckad/lab02b && cd ~/ckad/lab02b
k create namespace apply-lab
k config set-context --current --namespace=apply-lab
```

## Step 1: Apply from a file

1. Generate a Deployment file and apply it:

   ```bash
   k create deployment api --image=nginx:1.28 --replicas=2 $do > api.yaml
   k apply -f api.yaml
   k rollout status deploy api
   k get deploy api
   ```

   `deployment.apps/api created`, then `READY 2/2`.
2. Look at what client-side `apply` stored:

   ```bash
   k get deploy api -o jsonpath='{.metadata.annotations.kubectl\.kubernetes\.io/last-applied-configuration}{"\n"}'
   ```

   It prints your file as one JSON line. `apply` compares three things: this last-applied copy, your file now, and the live object. Fields you delete from the file are removed from the object; fields others set and you never wrote are left alone.
3. `create` doesn't do that comparison:

   ```bash
   k create -f api.yaml
   ```

   `Error from server (AlreadyExists)`. Use `apply` for anything you'll change later.

## Step 2: Preview with diff

4. Change the file: 3 replicas and a newer image:

   ```bash
   sed -i 's/replicas: 2/replicas: 3/; s/image: nginx:1.28/image: nginx:1.29/' api.yaml
   k diff -f api.yaml
   echo "exit code $?"
   ```

   `diff` prints a unified diff of the live object against what it would become: `-  replicas: 2` / `+  replicas: 3` and the image lines (plus `generation`). The exit code is `1` when there are differences, `0` when there are none, and above `1` on errors, which is handy in scripts.
5. Apply it and diff again:

   ```bash
   k apply -f api.yaml
   k diff -f api.yaml; echo "exit code $?"
   ```

   No diff output, `exit code 0`.

## Step 3: Drift

6. Make an imperative change, as someone might during an incident:

   ```bash
   k scale deploy api --replicas=5
   k set env deploy api MODE=debug
   k diff -f api.yaml
   ```

   The diff shows `replicas: 5` going back to `3`. The `MODE` variable doesn't appear: `apply` only manages fields that are in your file or were in the last-applied copy, so it leaves the added variable in place.
7. Re-apply and check:

   ```bash
   k apply -f api.yaml
   k get deploy api -o jsonpath='{.spec.replicas} {.spec.template.spec.containers[0].env}{"\n"}'
   ```

   `3 [{"name":"MODE","value":"debug"}]`: the replica count followed the file; the variable stayed. To make the file the full truth, add the variable to it, or remove it with `k set env deploy api MODE-`.

## Step 4: Server-side apply and field managers

8. With server-side apply, the API server records which **field manager** owns each field. Apply a new Deployment that way:

   ```bash
   k create deployment worker --image=busybox:1.37 --replicas=2 $do -- sleep 3600 > worker.yaml
   k apply --server-side -f worker.yaml
   k get deploy worker --show-managed-fields -o yaml | grep -A3 'manager:'
   ```

   You see `manager: kubectl` with `operation: Apply` (your file's fields), and `manager: kube-controller-manager` with `operation: Update` and `subresource: status`.
9. Now a second actor, for example an autoscaler, applies its own idea of the replica count under its own manager name:

   ```bash
   cat > scale.yaml <<'EOF'
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: worker
   spec:
     replicas: 4
   EOF
   k apply --server-side --field-manager=autoscaler -f scale.yaml
   ```

   It fails with `Apply failed with 1 conflict: conflict with "kubectl": .spec.replicas`, and suggests three ways out: force it, drop the field from your file, or set the same value to share ownership. Server-side apply refuses to take a field another manager set to a different value, instead of silently overwriting it.
10. Take ownership on purpose:

    ```bash
    k apply --server-side --field-manager=autoscaler --force-conflicts -f scale.yaml
    k get deploy worker -o jsonpath='{.spec.replicas}{"\n"}'
    k apply --server-side -f worker.yaml
    ```

    The count is `4`, owned now by `autoscaler`. Your own re-apply of `worker.yaml` (still `replicas: 2`) now conflicts with `"autoscaler"`. The fix in real life: remove `replicas` from the file when something else owns it, as you would with a HorizontalPodAutoscaler.
11. Remove the field from your file and apply again:

    ```bash
    sed -i '/replicas:/d' worker.yaml
    k apply --server-side -f worker.yaml
    k get deploy worker -o jsonpath='{.spec.replicas}{"\n"}'
    ```

    `deployment.apps/worker serverside-applied`, and the count stays `4`.

## Check your work

- `k diff -f api.yaml` exits `0`, and `api` has 3 replicas with the `MODE=debug` variable.
- `worker` has 4 replicas, and `k get deploy worker --show-managed-fields -o yaml | grep -B2 -A12 'manager: autoscaler'` shows the `autoscaler` manager owning `f:replicas`.

## Clean up

```bash
k delete namespace apply-lab
k config set-context --current --namespace=default
cd ~ && rm -r ~/ckad/lab02b
```

## Troubleshooting

- **`kubectl diff` says it can't find `diff`.** It runs the `diff` program from your system. Install `diffutils`, or set `KUBECTL_EXTERNAL_DIFF` to another diff tool.
- **The conflict in step 9 names a different manager** (`kubectl-client-side-apply` or `kubectl-create`). `worker` wasn't created with `--server-side`. Delete it and run step 8 again. No conflict at all means `replicas` is already 4.
- **`sed -i` fails on macOS.** BSD `sed` needs `sed -i ''`, or edit the file with vim.
