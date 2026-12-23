# Imperative vs declarative: kubectl create, apply, diff and server-side apply

On Friday someone runs `kubectl scale deployment web --replicas=6` to handle a busy afternoon. On Monday a pipeline applies the manifest from Git, which still says three. The extra Pods vanish, and nobody remembers why there were six. Both people did something reasonable. The problem is that the cluster was changed in two different ways, and only one of them left a record.

## Two ways to tell Kubernetes what to do

**Imperative** commands say what to do, one action at a time:

```bash
kubectl run debug --image=busybox:1.36 -- sleep 3600
kubectl create deployment web --image=nginx:1.27
kubectl scale deployment web --replicas=5
kubectl set image deployment/web nginx=nginx:1.27.3
```

They are quick, which makes them great for experiments, debugging and timed exams. But they **leave no record**: nothing says what the cluster is meant to look like, or why it changed.

**Declarative** management says what you want and lets Kubernetes work out the steps. You keep manifests in Git and apply a file or a whole folder:

```bash
kubectl apply -f k8s/web/
```

Apply compares your files with the live objects and creates, updates or leaves alone whatever is needed. Run it twice and the second run changes nothing.

Think of a taxi. Imperative is telling the driver every turn. Declarative is giving the address.

## Preview before you change: kubectl diff

```bash
kubectl diff -f k8s/web/
```

`kubectl diff` shows what `apply` would change, as a familiar line-by-line diff, without changing anything. No output means the cluster already matches your files. Make it a habit before every apply, and a step in pipelines.

## Client-side and server-side apply

Plain `kubectl apply` is **client-side apply**. kubectl stores the configuration you last applied in an annotation on the object (`kubectl.kubernetes.io/last-applied-configuration`) and uses it to work out what to change. It works, but only kubectl knows about that annotation.

**Server-side apply** (`kubectl apply --server-side`) moves that work into the API server. The API server records which **field manager** (a tool or a person's kubectl) owns each field, in the object's `managedFields`. If two managers try to set the same field to different values, the second gets a **conflict** instead of silently overwriting the first:

```
error: Apply failed with 1 conflict: conflict with "team-a": .spec.replicas
```

You then decide: change your file, or take ownership on purpose with `--force-conflicts`. To see who owns what, run `kubectl get deployment web -o yaml --show-managed-fields`.

| | Client-side apply | Server-side apply |
|---|---|---|
| Where the merge happens | In kubectl | In the API server |
| What it remembers | An annotation with your last apply | Field ownership per manager |
| Two tools setting one field | The last one wins quietly | A conflict you must resolve |

## Deleting things: be careful with prune

Apply creates and updates, but it doesn't delete objects you removed from your folder. `kubectl apply --prune` can, but it is **risky**: a wrong label selector or folder can delete things you meant to keep. GitOps tools and Helm track what they created and handle deletion more safely.

## Drift: why live edits cause trouble

**Drift** is when the live cluster no longer matches your files. It comes from `kubectl edit`, `kubectl scale` and other live changes. The next apply either undoes them without anyone noticing, or, with several tools involved, they fight over the same fields. The fix is simple to say: make every lasting change in the files, then apply.

## The path to GitOps

Declarative files are the first step towards **GitOps**: manifests in Git, reviewed in pull requests, and applied by a pipeline or by an agent running in the cluster, such as **Argo CD** or **Flux**, that keeps the cluster matching the repository.

## Worked example: finding and fixing drift

```bash
kubectl apply -f k8s/web/deployment.yaml      # replicas: 3
kubectl scale deployment web --replicas=5     # a live change
kubectl diff -f k8s/web/deployment.yaml       # shows -  replicas: 5  /  +  replicas: 3
kubectl apply -f k8s/web/deployment.yaml      # back to 3
```

The diff shows exactly where the cluster and the file disagree. If five replicas was the right decision, change the file and apply that instead, so the record stays true.

## Try it

You need a cluster and kubectl.

1. Generate a manifest: `kubectl create deployment web --image=nginx:1.27 --replicas=3 --dry-run=client -o yaml > web.yaml`.
2. Apply it: `kubectl apply -f web.yaml`. Run the same command again and see `unchanged`.
3. Make a live change: `kubectl scale deployment web --replicas=5`.
4. Run `kubectl diff -f web.yaml` and read the replicas lines.
5. Apply the file again and check that three replicas remain.
6. Apply with server-side apply: `kubectl apply -f web.yaml --server-side`, then look at `kubectl get deployment web -o yaml --show-managed-fields`.
7. Clean up: `kubectl delete -f web.yaml`.

## Common mistakes

- Fixing production with `kubectl edit` and never updating the files, so the next apply undoes the fix.
- Applying without `kubectl diff` first, and being surprised by what changed.
- Using `--prune` with a broad selector and deleting objects you meant to keep.
- Forcing conflicts in server-side apply by habit, which hides a real disagreement between tools.
- Building production from imperative commands that nobody can repeat.

## Key terms

- **Imperative**: commands that perform one action, such as `create` or `scale`.
- **Declarative**: describing the desired state in files and letting `apply` work out the changes.
- **kubectl diff**: a preview of what apply would change.
- **Server-side apply**: apply done by the API server, which tracks field ownership.
- **Field manager**: the tool or user recorded as owning a field.
- **Drift**: a difference between the live cluster and your files.
