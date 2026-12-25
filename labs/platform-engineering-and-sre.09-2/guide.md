# Lab: Self-service team environments with Argo CD ApplicationSets

## Goal

Make team environments self-service through Git. Each folder under `tenants/` in your repository holds one team's namespace, quota and app. An Argo CD ApplicationSet turns every folder into an Application, so adding a folder in a pull request creates a new environment, and nobody runs `kubectl` by hand.

## Where and cost

- **Where:** your `platform-lab` Codespace and its kind cluster, plus the GitHub web UI for the token and the pull request.
- **Time:** about 40 minutes.
- **Cost:** free within your Codespaces hours.

## Before you start

Continue in your `platform-lab` Codespace from the previous lab, with Kyverno and its enforced policies installed. Make sure the cluster is up:

```bash
bash scripts/cluster.sh
```

The tenant manifests below already carry a `team` label, CPU and memory requests and a fixed image tag, so they pass the guardrails.

## Install Argo CD and open its UI

1. Install Argo CD with Helm. `server.insecure` makes the UI serve plain HTTP, which suits a port-forward in a Codespace:

```bash
helm repo add argo https://argoproj.github.io/argo-helm
helm repo update
helm install argocd argo/argo-cd -n argocd --create-namespace --wait \
  --set 'configs.params.server\.insecure=true'
kubectl get pods -n argocd
```

All pods, including `argocd-applicationset-controller`, show `Running`.

2. Read the initial admin password:

```bash
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d; echo
```

3. In a **second terminal**, forward the UI and leave it running:

```bash
kubectl port-forward -n argocd svc/argocd-server 8080:80
```

4. In the **PORTS** tab, open port **8080** in the browser (globe icon). Sign in with **Username** `admin` and the password from step 2. The **Applications** page is empty.

## Give Argo CD read access to your repository

Skip this part if `platform-lab` is public.

1. On github.com, select your avatar > **Settings** > **Developer settings** > **Personal access tokens** > **Fine-grained tokens** > **Generate new token**.
2. Fill in:
   - **Token name:** `argocd-platform-lab`
   - **Expiration:** 30 days
   - **Repository access:** Only select repositories > `platform-lab`
   - **Permissions** > **Repository permissions** > **Contents:** Read-only
3. Select **Generate token** and copy it.
4. In the Codespace terminal, store it as an Argo CD repository secret. `read -s` keeps the token out of your shell history and off the screen:

```bash
read -s -p "Token: " TOKEN; echo
kubectl create secret generic platform-lab-repo -n argocd \
  --from-literal=type=git \
  --from-literal=url="https://github.com/${GITHUB_REPOSITORY}.git" \
  --from-literal=username="${GITHUB_USER}" \
  --from-literal=password="$TOKEN"
kubectl label secret platform-lab-repo -n argocd argocd.argoproj.io/secret-type=repository
unset TOKEN
```

`GITHUB_REPOSITORY` and `GITHUB_USER` are set in every Codespace.

## Create two tenant folders

A small shell function writes the same three files for each team:

```bash
make_tenant() {
  team="$1"; cpu="$2"
  mkdir -p "tenants/$team"
  cat > "tenants/$team/namespace.yaml" <<YAML
apiVersion: v1
kind: Namespace
metadata:
  name: $team
YAML
  cat > "tenants/$team/quota.yaml" <<YAML
apiVersion: v1
kind: ResourceQuota
metadata:
  name: team-quota
  namespace: $team
spec:
  hard:
    requests.cpu: "$cpu"
    requests.memory: 1Gi
    pods: "10"
YAML
  cat > "tenants/$team/app.yaml" <<YAML
apiVersion: apps/v1
kind: Deployment
metadata:
  name: podinfo
  namespace: $team
  labels:
    app.kubernetes.io/name: podinfo
    team: $team
spec:
  replicas: 1
  selector:
    matchLabels:
      app.kubernetes.io/name: podinfo
  template:
    metadata:
      labels:
        app.kubernetes.io/name: podinfo
        team: $team
    spec:
      containers:
        - name: podinfo
          image: ghcr.io/stefanprodan/podinfo:7.1.0
          ports:
            - containerPort: 9898
          resources:
            requests:
              cpu: 50m
              memory: 64Mi
            limits:
              memory: 128Mi
---
apiVersion: v1
kind: Service
metadata:
  name: podinfo
  namespace: $team
spec:
  selector:
    app.kubernetes.io/name: podinfo
  ports:
    - port: 9898
YAML
}
make_tenant team-a 1
make_tenant team-b 1
ls tenants/*
```

## Write the ApplicationSet

The Git directory generator finds every folder under `tenants/` and the template turns each one into an Application named after it:

```bash
mkdir -p argocd
cat > argocd/tenants-appset.yaml <<YAML
apiVersion: argoproj.io/v1alpha1
kind: ApplicationSet
metadata:
  name: tenants
  namespace: argocd
spec:
  goTemplate: true
  goTemplateOptions: ["missingkey=error"]
  generators:
    - git:
        repoURL: https://github.com/${GITHUB_REPOSITORY}.git
        revision: HEAD
        directories:
          - path: tenants/*
  template:
    metadata:
      name: 'tenant-{{.path.basename}}'
    spec:
      project: default
      source:
        repoURL: https://github.com/${GITHUB_REPOSITORY}.git
        targetRevision: HEAD
        path: '{{.path.path}}'
      destination:
        server: https://kubernetes.default.svc
        namespace: '{{.path.basename}}'
      syncPolicy:
        automated:
          prune: true
          selfHeal: true
YAML
grep repoURL argocd/tenants-appset.yaml
```

The heredoc isn't quoted, so the shell fills in your repository's name; `grep` shows the two `repoURL` lines with it. The `{{.path...}}` placeholders are for Argo CD and stay as they are.

## Push and watch the environments appear

```bash
git add tenants argocd && git commit -m "Tenant environments for team-a and team-b" && git push
kubectl apply -f argocd/tenants-appset.yaml
kubectl get applications -n argocd -w
```

Within a minute, `tenant-team-a` and `tenant-team-b` appear and move to `Synced` and `Healthy`. Press **Ctrl+C** to stop watching. In the Argo CD UI, open **tenant-team-a** to see the namespace, quota, Deployment and Service it created.

## Add a team with a pull request

1. Create the folder on a branch and push it:

```bash
git switch -c add-team-c
make_tenant team-c 1
git add tenants/team-c && git commit -m "Add team-c environment" && git push -u origin add-team-c
```

(If you opened a new terminal since you defined `make_tenant`, paste the function again first.)

2. On github.com, open `platform-lab` > **Pull requests** > **New pull request**, choose **compare:** `add-team-c`, select **Create pull request** twice, then **Merge pull request** > **Confirm merge**.
3. Back in the Codespace, return to `main`:

```bash
git switch main && git pull
kubectl get applications -n argocd -w
```

The Git generator checks the repository every few minutes, so within about three minutes `tenant-team-c` appears and syncs. To speed it up, select **Refresh** on any tenant Application in the UI. You didn't run `kubectl apply` for team-c.

## Change in Git, and self-heal

1. Raise team-b's quota in Git: in `tenants/team-b/quota.yaml`, change `requests.cpu: "1"` to `requests.cpu: "2"`, then:

```bash
git commit -am "Raise team-b CPU quota" && git push
```

2. Within about three minutes (or after **Refresh** on `tenant-team-b`), check it:

```bash
kubectl get resourcequota team-quota -n team-b
```

The `REQUEST` column shows used and hard values, for example `requests.cpu: 50m/2`. `kubectl describe resourcequota -n team-b` shows the same as a table with `Used` and `Hard` columns.

3. Delete a resource by hand and watch Argo CD put it back:

```bash
kubectl delete service podinfo -n team-a
kubectl get service podinfo -n team-a
```

After a few seconds, the second command finds the Service again: self-heal restored the state described in Git.

## Check your work

- `kubectl get applications -n argocd` lists `tenant-team-a`, `tenant-team-b` and `tenant-team-c`, all `Synced` and `Healthy`.
- The team-c environment appeared after a merge in GitHub, without any `kubectl` command for it.

## Clean up

Keep Argo CD and the tenants if you want to explore further. Stop the port-forward with **Ctrl+C** and stop the Codespace when you take a break; `scripts/reset.sh` deletes the kind cluster and everything the labs made. When you finish the course, delete the `argocd-platform-lab` token on GitHub (**Settings** > **Developer settings** > **Personal access tokens** > **Fine-grained tokens** > **Delete**).
