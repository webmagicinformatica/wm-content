# Lab: External Secrets Operator: sync a secret from a store into the cluster

**Goal.** Install External Secrets Operator (ESO) through Argo CD, set up a small stand-in for an external secret store, and commit an **ExternalSecret** that tells ESO which values to fetch and how to shape them. You'll watch a change in the store reach the cluster on its own, then break the key path on purpose and read the error in Argo CD.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster and Argo CD. ESO comes from its public Helm chart. There is no real secret store: a namespace in the same cluster plays that part, so there is no cloud account and no cost. Time: about 30 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app get podinfo-staging | grep -E "Sync Status|Health Status"
```

`podinfo-staging` should be `Synced` and `Healthy`. If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`.

## 1. How the pieces fit

With Sealed Secrets, the encrypted value lives in Git. With ESO, Git holds only a **reference**, and the value stays in a secret store (Vault, a cloud secret manager, and so on):

| Resource | Where it lives | What it says |
|---|---|---|
| `ClusterSecretStore` | cluster-wide | How to reach a store and how to log in to it |
| `ExternalSecret` | your app's namespace | Which keys to read from the store, how often, and what Secret to write |
| `Secret` | your app's namespace | Created and kept up to date by ESO; never in Git |

In this lab the "store" is a Secret in a namespace called `vault-sim`. ESO's **kubernetes provider** reads Secrets from a namespace through the Kubernetes API, which lets you practise the whole flow without any outside service.

## 2. Install ESO with an Argo CD Application

```bash
cat > clusters/gitops-lab/external-secrets.yaml <<'EOF'
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: external-secrets
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://charts.external-secrets.io
    chart: external-secrets
    targetRevision: 3.0.0
    helm:
      releaseName: external-secrets
  destination:
    server: https://kubernetes.default.svc
    namespace: external-secrets
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
      - ServerSideApply=true
EOF

git add clusters/gitops-lab/external-secrets.yaml
git commit -m "Install External Secrets Operator with Argo CD"
git push
argocd app get root --refresh > /dev/null
```

- Chart **3.0.0** is pinned, so nothing changes until you edit this line.
- The chart installs ESO's CRDs by default (its `installCRDs` value is `true`), so one Application brings everything.
- Some ESO CRDs are very large; `ServerSideApply=true` avoids the size limit of client-side apply.

ESO has three Deployments: the controller, a webhook that checks your resources, and a certificate controller for that webhook. Wait for them:

```bash
sleep 90
argocd app get external-secrets | grep -E "Sync Status|Health Status"
kubectl -n external-secrets get pods
```

The app is `Synced` and `Healthy`, and three pods are `Running` with `1/1` ready. The webhook pods take a minute to become ready; if the app still says `Progressing`, wait and check again. Don't continue until it's `Healthy`: the next step creates ESO resources, and the webhook must be ready to accept them.

## 3. Create the stand-in store

The values in a real store are never in Git, so create the store's Secret with kubectl, playing the person who manages the store:

```bash
kubectl create namespace vault-sim
kubectl -n vault-sim create secret generic orders-db \
  --from-literal=username=orders_app \
  --from-literal=password=lab-password-1
```

Now describe in Git *how ESO may read* the store: a ServiceAccount with read-only access to Secrets in `vault-sim`, and a ClusterSecretStore that uses it.

```bash
mkdir -p platform/vault-sim
cat > platform/vault-sim/store.yaml <<'EOF'
apiVersion: v1
kind: ServiceAccount
metadata:
  name: eso-reader
  namespace: vault-sim
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: eso-reader
  namespace: vault-sim
rules:
  - apiGroups: [""]
    resources: ["secrets"]
    verbs: ["get", "list", "watch"]
  - apiGroups: ["authorization.k8s.io"]
    resources: ["selfsubjectrulesreviews"]
    verbs: ["create"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: eso-reader
  namespace: vault-sim
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: Role
  name: eso-reader
subjects:
  - kind: ServiceAccount
    name: eso-reader
    namespace: vault-sim
---
apiVersion: external-secrets.io/v1
kind: ClusterSecretStore
metadata:
  name: vault-sim
spec:
  provider:
    kubernetes:
      remoteNamespace: vault-sim
      server:
        caProvider:
          type: ConfigMap
          name: kube-root-ca.crt
          key: ca.crt
          namespace: vault-sim
      auth:
        serviceAccount:
          name: eso-reader
          namespace: vault-sim
EOF
```

- The Role only allows reading Secrets (`get`, `list`, `watch`) in `vault-sim`. The `selfsubjectrulesreviews` rule lets ESO check which permissions it has when it validates the store.
- `remoteNamespace` is where ESO looks for the remote keys.
- `server.caProvider` points at `kube-root-ca.crt`, a ConfigMap that Kubernetes puts in every namespace with the cluster's CA certificate, so ESO can verify the API server. The server address defaults to the in-cluster API.
- `auth.serviceAccount` tells ESO to request a short-lived token for `eso-reader` and use it. No long-lived token is stored anywhere.

Add an Application for the folder:

```bash
cat > clusters/gitops-lab/vault-sim.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: vault-sim
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
    targetRevision: main
    path: platform/vault-sim
  destination:
    server: https://kubernetes.default.svc
    namespace: vault-sim
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
EOF

git add platform/vault-sim clusters/gitops-lab/vault-sim.yaml
git commit -m "Add the vault-sim ClusterSecretStore"
git push
argocd app get root --refresh > /dev/null
sleep 30
argocd app get vault-sim | grep -E "Sync Status|Health Status"
kubectl get clustersecretstore vault-sim
```

The app is `Synced` and `Healthy`. The store shows **STATUS** `Valid`, **CAPABILITIES** `ReadWrite` and **READY** `True`: ESO logged in with the ServiceAccount and validated its access. (The kubernetes provider can also write, which is why it says `ReadWrite`; the Role still only allows reads.)

## 4. Commit an ExternalSecret for staging

Add an ExternalSecret to the staging overlay. It reads two keys from the store and writes one Secret with a **template** that builds a connection string:

```bash
cat > apps/podinfo/overlays/staging/orders-db-externalsecret.yaml <<'EOF'
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata:
  name: orders-db
spec:
  refreshInterval: 30s
  secretStoreRef:
    kind: ClusterSecretStore
    name: vault-sim
  target:
    name: orders-db
    creationPolicy: Owner
    template:
      type: Opaque
      data:
        DB_USER: "{{ .username }}"
        DATABASE_URL: "postgres://{{ .username }}:{{ .password }}@orders-db.example.internal:5432/orders"
  data:
    - secretKey: username
      remoteRef:
        key: orders-db
        property: username
    - secretKey: password
      remoteRef:
        key: orders-db
        property: password
EOF
```

- `data` maps each remote value to a local name: `remoteRef.key` is the Secret in the store, `property` is the key inside it.
- `target.template` decides what the final Secret contains. Here it holds `DB_USER` and a `DATABASE_URL` built from both values; the raw `password` key isn't copied on its own.
- `refreshInterval: 30s` makes ESO read the store again every 30 seconds. That is short for the lab; an hour is a common real value.
- `creationPolicy: Owner` makes the ExternalSecret the owner of the Secret, so deleting the ExternalSecret deletes the Secret too.

Add it to the overlay's `resources` and render:

```bash
sed -i 's#^  - ../../base$#  - ../../base\n  - orders-db-externalsecret.yaml#' apps/podinfo/overlays/staging/kustomization.yaml
grep -A3 "^resources:" apps/podinfo/overlays/staging/kustomization.yaml
kubectl kustomize apps/podinfo/overlays/staging | grep -B2 -A3 "kind: ExternalSecret"
```

The render shows the ExternalSecret named `staging-orders-db`: the overlay's `namePrefix` renamed it. That's harmless here. Unlike a SealedSecret, an ExternalSecret has nothing encrypted to its name, and `target.name` still says `orders-db`, so the Secret keeps its name.

```bash
git add apps/podinfo/overlays/staging
git commit -m "Staging: orders-db connection string from the store"
git push
argocd app get podinfo-staging --refresh > /dev/null
sleep 30
kubectl -n podinfo-staging get externalsecret
kubectl -n podinfo-staging get secret orders-db -o jsonpath='{.data.DATABASE_URL}' | base64 -d; echo
```

The ExternalSecret shows **STATUS** `SecretSynced` and **READY** `True`. The Secret's `DATABASE_URL` prints `postgres://orders_app:lab-password-1@orders-db.example.internal:5432/orders`.

In the Argo CD UI, open **podinfo-staging**. The `staging-orders-db` ExternalSecret is `Synced` and `Healthy`, with the `orders-db` Secret as its child. Argo CD has a built-in health check for ExternalSecrets, based on the `Ready` condition you just saw.

## 5. Change the value in the store

Rotate the password in the store, as the store's owner would:

```bash
kubectl -n vault-sim patch secret orders-db --type merge \
  -p '{"stringData":{"password":"lab-password-2"}}'
sleep 40
kubectl -n podinfo-staging get secret orders-db -o jsonpath='{.data.DATABASE_URL}' | base64 -d; echo
```

Within one refresh interval the connection string ends in `lab-password-2@...`. Nobody touched Git and Argo CD stayed `Synced`: the ExternalSecret didn't change, only the value behind it. This is the main difference from Sealed Secrets, where every new value is a new commit. Note that the pods don't restart by themselves when a Secret changes; apps either read the value again or are restarted by a tool such as a reloader.

## 6. Break the key path and read the status

Change the second `property` to a key that doesn't exist:

```bash
sed -i 's/property: password/property: passwd/' apps/podinfo/overlays/staging/orders-db-externalsecret.yaml
git commit -am "Break the orders-db key path on purpose"
git push
argocd app get podinfo-staging --refresh > /dev/null
sleep 40
kubectl -n podinfo-staging get externalsecret
kubectl -n podinfo-staging get events --field-selector involvedObject.kind=ExternalSecret | tail -3
argocd app get podinfo-staging | grep -E "Health Status|ExternalSecret"
```

- The ExternalSecret shows **STATUS** `SecretSyncedError` and **READY** `False`.
- The newest event is `UpdateFailed` with `could not get secret data from provider`.
- Argo CD shows the ExternalSecret as `Synced` but `Degraded`, and the app's health is `Degraded`. The YAML was applied correctly; it's the result that is unhealthy.

In the UI, click the ExternalSecret: the health message is the same `could not get secret data from provider`, and the **Live Manifest** tab shows the `Ready` condition with reason `SecretSyncedError`. The existing Secret still holds the last good value, so running apps aren't affected while you fix it:

```bash
kubectl -n podinfo-staging get secret orders-db -o jsonpath='{.data.DATABASE_URL}' | base64 -d; echo
```

Fix it with a revert commit:

```bash
git revert --no-edit HEAD
git push
argocd app get podinfo-staging --refresh > /dev/null
sleep 40
kubectl -n podinfo-staging get externalsecret
argocd app get podinfo-staging | grep -E "Sync Status|Health Status"
```

The ExternalSecret is back to `SecretSynced` and `True`, and the app is `Synced` and `Healthy`.

## Check your work

- `kubectl get clustersecretstore vault-sim` shows `Valid` and `True`.
- In Argo CD, the `staging-orders-db` ExternalSecret is `Synced` and `Healthy`, and `kubectl -n podinfo-staging get externalsecret` shows `SecretSynced`.
- The `orders-db` Secret's `DATABASE_URL` is built by the template, and it changed from `lab-password-1` to `lab-password-2` after you changed the store, with no commit.
- While the key path was wrong, the ExternalSecret showed `SecretSyncedError` and Argo CD showed it `Degraded`, until the revert fixed it.

## Clean up

Leave ESO, the store and the ExternalSecret in place for now. The capstone removes the simulator from Git, and the `vault-sim` namespace goes when you delete the cluster in that lab. Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
