# Lab: Install Argo CD 3.6 and deploy your first application from the UI and the CLI

**Goal.** Install Argo CD 3.6 into your kind cluster, log in to its web UI and its CLI, secure the admin account, and deploy podinfo from your `gitops-lab` repository twice: once from the UI and once from the CLI. Then delete the CLI copy and watch Argo CD remove what it created.

**Where and cost.** Your `gitops-lab` Codespace and its kind cluster from the previous lab. No cloud account; it uses the free Codespaces allowance. Time: about 30 minutes.

**Before you start.** Open your Codespace and make sure the cluster is running:

```bash
cd /workspaces/gitops-lab
./scripts/cluster-up.sh
echo "$GITHUB_USER"
```

The last command prints your GitHub user name; Codespaces sets it for you, and the commands below use it to build your repository's address.

## 1. Install Argo CD

Create the namespace and apply the official install manifest for v3.6.7:

```bash
kubectl create namespace argocd
kubectl apply -n argocd --server-side --force-conflicts \
  -f https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.7/manifests/install.yaml
```

- `--server-side` is needed because some Argo CD CRDs (the ApplicationSet CRD in particular) are too large for a normal client-side apply.
- `--force-conflicts` lets the apply take ownership of fields if you ever run it again, for example after a Codespace restart.

The output lists about 60 objects: CRDs, service accounts, roles, ConfigMaps, Services and Deployments. Wait for every pod to be ready:

```bash
kubectl -n argocd wait --for=condition=Ready pods --all --timeout=300s
kubectl -n argocd get pods
```

You should see seven pods `Running` with `1/1` ready: the application controller, the ApplicationSet controller, Dex, the notifications controller, Redis, the repo server and the API server.

## 2. Serve the UI over plain HTTP inside the Codespace

The Argo CD API server uses HTTPS with a self-signed certificate by default. Codespaces already puts its own HTTPS in front of forwarded ports, so the simplest setup for the lab is to let the server speak plain HTTP behind it:

```bash
kubectl -n argocd patch configmap argocd-cmd-params-cm --type merge \
  -p '{"data":{"server.insecure":"true"}}'
kubectl -n argocd rollout restart deployment argocd-server
kubectl -n argocd rollout status deployment argocd-server
```

Only do this in a lab or behind a proxy that terminates TLS. Some lessons show the default HTTPS setup instead (forwarding port 443 and logging in with `--insecure`, which skips the certificate check); both work, but plain HTTP avoids certificate warnings in the Codespace browser. Then forward the port in the background:

```bash
kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &
```

## 3. Log in to the UI

Read the initial admin password that Argo CD generated:

```bash
argocd admin initial-password -n argocd
```

The first line is a random password. Copy it.

In the Codespace, open the **Ports** tab, find port **8080** and click the globe icon (**Open in Browser**). The Argo CD login page opens. Log in with:

- **Username:** `admin`
- **Password:** the password you copied

You land on the **Applications** page, which is empty.

## 4. Log in with the CLI and change the password

```bash
argocd login localhost:8080 --plaintext --username admin \
  --password "$(argocd admin initial-password -n argocd | head -1)"
```

You should see `'admin:login' logged in successfully`. Now set your own password (at least 8 characters) and remove the initial one:

```bash
argocd account update-password
```

Type the current password, then your new password twice. Then:

```bash
kubectl -n argocd delete secret argocd-initial-admin-secret
argocd version --short
```

The secret only held the first password; deleting it is the recommended step once you've changed it. `argocd version` prints the client version and `argocd-server: v3.6.7`. In the browser, log out (**User Info > Log out**) and log in again with the new password.

## 5. Create podinfo-dev from the UI

1. On the **Applications** page, click **+ New App**.
2. Under **General**:
   - **Application Name:** `podinfo-dev`
   - **Project Name:** `default`
   - **Sync Policy:** `Manual`
   - Under **Sync Options**, tick **Auto-Create Namespace**.
3. Under **Source**:
   - **Repository URL:** `https://github.com/YOUR-USER/gitops-lab.git` (replace `YOUR-USER` with the name `echo "$GITHUB_USER"` printed)
   - **Revision:** `main`
   - **Path:** `apps/podinfo/base` (the field suggests paths once it has read the repository)
4. Under **Destination**:
   - **Cluster URL:** `https://kubernetes.default.svc` (the cluster Argo CD runs in)
   - **Namespace:** `podinfo-dev`
5. Click **Create** at the top.

The new tile shows **OutOfSync** (yellow) and **Missing** health: Argo CD has read Git, and nothing in the cluster matches yet.

6. Click the tile, then **Sync > Synchronize**.

The resource tree fills in: the namespace, the Service, the Deployment, its ReplicaSet and its Pod. Within a minute the app shows **Synced** and **Healthy** (green).

## 6. Check podinfo answers

```bash
kubectl -n podinfo-dev port-forward svc/podinfo 9898:9898 > /tmp/podinfo-pf.log 2>&1 &
sleep 2
curl -s localhost:9898 | grep -E '"version"|"message"'
```

You should see `"version": "7.0.0"` and `"message": "Hello from GitOps"`. Stop that port-forward with `pkill -f 'port-forward svc/podinfo'`, and keep the Argo CD one running.

## 7. Create a second copy from the CLI

```bash
argocd app create podinfo-cli \
  --repo "https://github.com/${GITHUB_USER}/gitops-lab.git" \
  --revision main \
  --path apps/podinfo/base \
  --dest-server https://kubernetes.default.svc \
  --dest-namespace podinfo-cli \
  --sync-option CreateNamespace=true

argocd app sync podinfo-cli
argocd app wait podinfo-cli --health --timeout 120
```

`argocd app create` prints `application 'podinfo-cli' created`. The sync prints a table of resources with `Synced` and `namespace/podinfo-cli created`, `service/podinfo created` and `deployment.apps/podinfo created`. The wait returns when the app is **Healthy**.

## 8. Compare the CLI with the UI

```bash
argocd app list
argocd app get podinfo-cli
```

`argocd app list` shows both apps with **STATUS** `Synced` and **HEALTH** `Healthy`. `argocd app get` shows the source (repository, path, revision), the sync status with the commit it synced, and a table of resources. In the UI, open the **podinfo-cli** tile: the tree view shows the same resources, plus the ReplicaSet and Pod that Kubernetes created from the Deployment. Click the Deployment to see its **Summary**, **Events**, **Logs** (on the Pod) and the **Diff** and **Live Manifest** tabs.

## 9. Delete the CLI copy

```bash
argocd app delete podinfo-cli --yes
```

By default this is a **cascading** delete: Argo CD deletes the app's resources and then the Application itself. Watch them go:

```bash
kubectl get all -n podinfo-cli
```

After a few seconds it says `No resources found in podinfo-cli namespace.` The namespace itself remains: Argo CD created it through the `CreateNamespace` option, but doesn't own it as a resource of the app. Remove it:

```bash
kubectl delete namespace podinfo-cli
```

## Check your work

- `argocd version --short` shows `argocd-server: v3.6.7`.
- `argocd app get podinfo-dev` reports **Sync Status** `Synced to main` and **Health Status** `Healthy`.
- podinfo answered through a port-forward with version 7.0.0.
- `argocd app list` no longer lists `podinfo-cli`, and `kubectl get all -n podinfo-cli` found nothing.

## Clean up

Keep Argo CD and `podinfo-dev` for the next lab.

**Rebuilding after a restart.** If `./scripts/cluster-up.sh` ever says it had to create the cluster again, the new cluster is empty. Rebuild it like this, in any later lab:

1. From lab 7.1 on, restore the Sealed Secrets key first, so the controller reuses it when Git installs it: `kubectl create namespace sealed-secrets` and `kubectl apply -f ~/sealing-key-backup.yaml`.
2. Repeat steps 1, 2 and 4 of this lab: install the same Argo CD version, serve it over plain HTTP, start the port-forward and log in. A fresh install has a new initial admin password, so change it again.
3. Restore the Argo CD settings you patched in by hand: the Application health check from lab 6.1, and, once you have them, each file in `platform/argocd/` from labs 8.1, 11.1 and 11.2, patched in exactly as those labs did (`kubectl -n argocd patch configmap <name> --type merge --patch-file <file>`). Set the local users' passwords again too.
4. Bring the applications back from Git. Before lab 6.1, apply each Application file you have created so far, for example `kubectl apply -f argocd/podinfo-dev.yaml` (in this lab, recreate `podinfo-dev` as in step 5). From lab 6.1 on, apply only the root app: `kubectl apply -f bootstrap/root.yaml`.
5. From lab 7.2 on, create the `vault-sim` namespace and its `orders-db` Secret again, as in step 3 of that lab.
6. Sync any app that uses manual sync, such as production, by hand.

From the capstone on, `bootstrap.sh` does most of this for you.

Stop the Codespace when you take a break, and delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
