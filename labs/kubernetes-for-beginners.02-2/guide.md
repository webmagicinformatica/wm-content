# Lab: Manage the app declaratively with manifests, labels and diff

**Goal:** run the Tasklist API from a manifest you keep in Git, label it with the recommended labels, preview changes with `kubectl diff`, see how manual changes cause drift, and look at field ownership with server-side apply.

**Where and cost:** your `k8s-lab` Codespace and kind cluster. No cost beyond Codespace time. About 25 minutes.

## Before you start

Continue in your `k8s-lab` Codespace from the previous lab, with the current namespace set to `tasklist` (`kubectl config get-contexts` shows it). If you stopped the Codespace, start the cluster with `docker start lab-control-plane lab-worker lab-worker2`.

## 1. Generate a starting manifest

1. Let kubectl write a first draft instead of typing it from memory. Nothing is created: `--dry-run=client` only prints the object:

   ```bash
   mkdir -p k8s/api
   kubectl create deployment api --image=tasklist-api:v1 --port=8080 --replicas=2 --dry-run=client -o yaml
   ```

   The output is a Deployment with `apiVersion: apps/v1`, a `selector` and a Pod `template`, plus empty fields such as `strategy: {}`, `resources: {}` and `status: {}`.

2. Save a tidied version with the recommended `app.kubernetes.io/*` labels and an annotation. Create `k8s/api/deployment.yaml` with this content:

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: api
     labels:
       app.kubernetes.io/name: api
       app.kubernetes.io/part-of: tasklist
       app.kubernetes.io/version: v1
       app.kubernetes.io/managed-by: kubectl
     annotations:
       tasklist.example.com/owner: "team-tasklist"
   spec:
     replicas: 2
     selector:
       matchLabels:
         app.kubernetes.io/name: api
     template:
       metadata:
         labels:
           app.kubernetes.io/name: api
           app.kubernetes.io/part-of: tasklist
           app.kubernetes.io/version: v1
           tier: backend
       spec:
         containers:
         - name: api
           image: tasklist-api:v1
           ports:
           - name: http
             containerPort: 8080
   ```

   The `selector` uses only `app.kubernetes.io/name`: a Deployment's selector can't be changed later, so keep it to the label that never changes. The version label lives on the object and the Pods, not in the selector.

## 2. Apply, change and diff

3. Apply the whole folder and look at what was created:

   ```bash
   kubectl apply -f k8s/api/
   kubectl get deployment,replicaset,pods -l app.kubernetes.io/name=api
   ```

   You see `deployment.apps/api created`, then one Deployment, one ReplicaSet named `api-<hash>` and two Pods named `api-<hash>-<suffix>`, which become `Running`.

4. Change `replicas: 2` to `replicas: 3` in the file and save it. Preview the change before applying it:

   ```bash
   kubectl diff -f k8s/api/
   ```

   The diff shows `-  replicas: 2` and `+  replicas: 3` (and a `generation` change). `kubectl diff` exits with code `1` when there are differences and `0` when there are none, which is handy in scripts.

5. Apply it:

   ```bash
   kubectl apply -f k8s/api/
   kubectl get deployment api
   ```

   `READY` becomes `3/3` after a few seconds.

## 3. See drift happen and remove it

6. Make a change by hand, the way people do during an incident:

   ```bash
   kubectl scale deployment api --replicas=5
   kubectl diff -f k8s/api/
   ```

   The cluster now runs five Pods, while the file says three. The diff shows `-  replicas: 5` and `+  replicas: 3`: your Git copy and the cluster disagree. That is drift.

7. Apply the file again, which puts the cluster back to what Git says:

   ```bash
   kubectl apply -f k8s/api/
   kubectl get deployment api
   kubectl diff -f k8s/api/ && echo "no drift"
   ```

   The Deployment goes back to three replicas and the last command prints `no drift`. A manual change is lost at the next apply, so make changes in the file.

## 4. Server-side apply and field ownership

8. Apply the same folder with server-side apply, then look at who owns which fields:

   ```bash
   kubectl apply -f k8s/api/ --server-side
   kubectl get deployment api --show-managed-fields -o yaml | grep -E "manager:|operation:"
   ```

   The first command prints `deployment.apps/api serverside-applied`. The managed fields list several managers: `kubectl` with `operation: Apply` (your server-side apply), `kubectl-last-applied` (the fields from the earlier client-side applies), and `kube-controller-manager` with `operation: Update` (it writes `status`). With server-side apply, the API server tracks this ownership, so if another tool tries to change a field you own, it gets a conflict instead of silently overwriting it.

## 5. Select with labels

9. Try equality and set-based selectors:

   ```bash
   kubectl get pods -l app.kubernetes.io/name=api
   kubectl get pods -l 'tier=backend,app.kubernetes.io/version in (v1,v2)'
   kubectl get pods -l '!tier'
   kubectl get pods --show-labels
   kubectl get deployment api -o jsonpath='{.metadata.annotations}{"\n"}'
   ```

   The first two return the three API Pods, the third returns nothing (every Pod has a `tier` label), and `--show-labels` lists each Pod's labels, including `pod-template-hash`, which the Deployment adds. The annotation is on the Deployment, and you can't select on it.

10. Commit the manifests:

    ```bash
    git add k8s && git commit -m "API Deployment manifest" && git push
    ```

## Check your work

- The API runs from `k8s/api/deployment.yaml` with three Ready replicas.
- `kubectl diff -f k8s/api/` shows no changes.
- `kubectl get pods -l app.kubernetes.io/name=api` and the set-based selector return the three API Pods.

## Clean up

Keep the Deployment and everything else for the next lab. Stop the Codespace when you take a break; the cluster comes back with `docker start lab-control-plane lab-worker lab-worker2`, or recreate it from `kind/cluster.yaml` and re-apply `k8s/`.
