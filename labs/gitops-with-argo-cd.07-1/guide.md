# Lab: Sealed Secrets: commit an encrypted secret and let Argo CD deploy it

**Goal.** Install the Sealed Secrets controller through Argo CD, encrypt a Secret for podinfo in the dev environment with `kubeseal`, and commit only the encrypted version. Argo CD deploys it, the controller turns it back into a normal Secret, and podinfo reads it as an environment variable. Then prove that the encrypted file is useless in any other namespace, and back up the key that makes it all work.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster and Argo CD. The controller comes from its public Helm chart and `kubeseal` from its GitHub release; no cloud account and no cost beyond the free Codespaces allowance. Time: about 30 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app list
```

`root`, `namespaces`, `podinfo-dev`, `podinfo-staging`, `podinfo-prod` and `web-dev` should be listed. If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`. If the Codespace was restarted and `kubectl get nodes` fails, recreate the cluster and Argo CD as described in the setup labs first.

## 1. Install the controller with an Argo CD Application

Sealed Secrets has two parts. The **controller** runs in the cluster and holds a private key. The **kubeseal** CLI runs on your machine and encrypts Secrets with the controller's public key. Only the controller can decrypt them, so the encrypted resource, a **SealedSecret**, is safe to commit to a public repository.

As with everything since the app of apps, you add the controller by committing an Application file to `clusters/gitops-lab/`; the `root` app picks it up.

```bash
cat > clusters/gitops-lab/sealed-secrets.yaml <<'EOF'
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: sealed-secrets
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://bitnami.github.io/sealed-secrets
    chart: sealed-secrets
    targetRevision: 2.22.0
    helm:
      releaseName: sealed-secrets
      valuesObject:
        fullnameOverride: sealed-secrets-controller
  destination:
    server: https://kubernetes.default.svc
    namespace: sealed-secrets
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
      - ServerSideApply=true
EOF
```

- Chart version **2.22.0** installs controller version **0.41.2**. The chart and the controller have separate version numbers; the chart's `appVersion` tells you which controller you get.
- `fullnameOverride: sealed-secrets-controller` names the controller's Service the way `kubeseal` expects. Without it, you would have to pass `--controller-name` on every `kubeseal` command.
- `ServerSideApply=true` applies the chart's CustomResourceDefinition (CRD) with server-side apply, which avoids the size limit of client-side apply for large CRDs.

Commit, push and ask the root app to look at Git now instead of waiting for its next poll:

```bash
git add clusters/gitops-lab/sealed-secrets.yaml
git commit -m "Install Sealed Secrets with Argo CD"
git push
argocd app get root --refresh > /dev/null
sleep 60
argocd app get sealed-secrets | grep -E "Sync Status|Health Status"
kubectl -n sealed-secrets get pods
```

The app should be `Synced` and `Healthy`, and one pod, `sealed-secrets-controller-...`, should be `Running`. If it's still `Progressing`, wait 30 seconds and run the last two commands again. In the UI, the new **sealed-secrets** tile shows a Deployment, a Service, the CRD and the controller's RBAC objects.

## 2. Install kubeseal in the Codespace

Add `kubeseal` to the tool installer, so a rebuilt Codespace gets it too, and run the installer:

```bash
cat >> scripts/install-tools.sh <<'EOF'
# Added in the Sealed Secrets lab
KUBESEAL_VERSION=0.41.2
cd /tmp
curl -fsSL "https://github.com/bitnami/sealed-secrets/releases/download/v${KUBESEAL_VERSION}/kubeseal-${KUBESEAL_VERSION}-linux-amd64.tar.gz" | tar xz kubeseal
sudo install -m 0755 kubeseal /usr/local/bin/kubeseal
rm -f kubeseal
EOF
bash scripts/install-tools.sh
kubeseal --version
```

The installer downloads all the tools again (about a minute) and the last line prints `kubeseal version: 0.41.2`. The project moved from the `bitnami-labs` GitHub organisation to `bitnami`; the release URL above is the current one.

Check that `kubeseal` can reach the controller and fetch its public certificate:

```bash
kubeseal --controller-namespace sealed-secrets --fetch-cert | head -1
```

You should see `-----BEGIN CERTIFICATE-----`. `kubeseal` reaches the controller through the Kubernetes API, so no port-forward is needed.

## 3. Seal a Secret and commit only the SealedSecret

Create the Secret in **dry-run** mode and pipe it straight into `kubeseal`. `--dry-run=client -o yaml` prints the Secret instead of creating it, so the plain value never reaches the cluster or a file on disk:

```bash
mkdir -p apps/podinfo/secrets/dev
kubectl create secret generic podinfo-api-key \
  --namespace podinfo-dev \
  --from-literal=API_KEY=lab-only-not-a-real-key \
  --dry-run=client -o yaml \
| kubeseal --controller-namespace sealed-secrets --format yaml \
> apps/podinfo/secrets/dev/podinfo-api-key.sealed.yaml

cat apps/podinfo/secrets/dev/podinfo-api-key.sealed.yaml
```

The file is a `SealedSecret` named `podinfo-api-key` in namespace `podinfo-dev`. Under `spec.encryptedData`, `API_KEY` is a long random-looking string starting with `Ag`, and `spec.template` describes the Secret the controller will create. Confirm the plain value isn't in it:

```bash
grep -c "lab-only-not-a-real-key" apps/podinfo/secrets/dev/podinfo-api-key.sealed.yaml
```

The answer is `0`.

**Why a separate folder?** By default kubeseal uses the **strict** scope: the encryption is bound to the Secret's name *and* namespace. Your dev overlay adds `namePrefix: dev-`, so if you put this file in the overlay, Kustomize would rename it to `dev-podinfo-api-key` and the controller could no longer decrypt it. Keeping sealed files in their own folder, outside the overlay that renames things, avoids that trap.

Give the folder its own small Application, so Argo CD deploys it into `podinfo-dev`:

```bash
cat > clusters/gitops-lab/podinfo-dev-secrets.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: podinfo-dev-secrets
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
    targetRevision: main
    path: apps/podinfo/secrets/dev
  destination:
    server: https://kubernetes.default.svc
    namespace: podinfo-dev
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
EOF

git add apps/podinfo/secrets clusters/gitops-lab/podinfo-dev-secrets.yaml
git status --short
git commit -m "Add the sealed API key for podinfo-dev"
git push
```

`git status --short` lists only the two new files: the SealedSecret and the Application. No plain Secret is in the commit.

## 4. Let Argo CD sync it and check the Secret

```bash
argocd app get root --refresh > /dev/null
sleep 30
argocd app get podinfo-dev-secrets | grep -E "Sync Status|Health Status"
kubectl -n podinfo-dev get sealedsecret,secret podinfo-api-key
```

The app is `Synced` and `Healthy`. The SealedSecret shows **SYNCED** `True`, which is the controller saying it decrypted it, and a Secret `podinfo-api-key` of type `Opaque` with `DATA` `1` exists. In the UI, open **podinfo-dev-secrets**: the SealedSecret has the Secret as a child, because the controller made the SealedSecret its owner.

Read the value back (you can, because you have admin access to the cluster):

```bash
kubectl -n podinfo-dev get secret podinfo-api-key -o jsonpath='{.data.API_KEY}' | base64 -d; echo
```

It prints `lab-only-not-a-real-key`.

## 5. Give the value to podinfo

Add a patch to the dev overlay that sets an environment variable from the Secret:

```bash
cat > apps/podinfo/overlays/dev/api-key-env.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: podinfo
spec:
  template:
    spec:
      containers:
        - name: podinfo
          env:
            - name: API_KEY
              valueFrom:
                secretKeyRef:
                  name: podinfo-api-key
                  key: API_KEY
EOF
```

Then list it under `patches:` in `apps/podinfo/overlays/dev/kustomization.yaml`. Open the file and add the line `  - path: api-key-env.yaml` at the end of the `patches:` list, or run:

```bash
sed -i 's#^patches:#patches:\n  - path: api-key-env.yaml#' apps/podinfo/overlays/dev/kustomization.yaml
grep -A4 "^patches:" apps/podinfo/overlays/dev/kustomization.yaml
kubectl kustomize apps/podinfo/overlays/dev | grep -A5 "name: API_KEY"
```

The render shows `API_KEY` with `secretKeyRef` name `podinfo-api-key`. Kustomize leaves that name alone (no `dev-` prefix) because the Secret isn't part of this overlay, which is exactly what you want.

```bash
git add apps/podinfo/overlays/dev
git commit -m "podinfo-dev reads API_KEY from the sealed secret"
git push
argocd app get podinfo-dev --refresh > /dev/null
sleep 30
kubectl -n podinfo-dev rollout status deployment/dev-podinfo
kubectl -n podinfo-dev exec deploy/dev-podinfo -- printenv API_KEY
```

The Deployment rolls out a new pod, and `printenv` inside it prints `lab-only-not-a-real-key`. podinfo reads the value from the Secret that the controller created from Git.

## 6. Try the same SealedSecret in another namespace

Imagine someone copies the file to staging. Apply a copy with the namespace changed. This one-off `kubectl apply` is a deliberate test, and you delete it straight after:

```bash
sed 's/namespace: podinfo-dev/namespace: podinfo-staging/' \
  apps/podinfo/secrets/dev/podinfo-api-key.sealed.yaml | kubectl apply -f -
sleep 5
kubectl -n podinfo-staging get sealedsecret podinfo-api-key
kubectl -n podinfo-staging get secret podinfo-api-key
kubectl -n podinfo-staging get events --field-selector involvedObject.kind=SealedSecret
```

- The SealedSecret's **STATUS** column says `no key could decrypt secret (API_KEY)` and **SYNCED** is `False`.
- `get secret` answers `NotFound`: no Secret was created.
- The events show `ErrUnsealFailed` with `Failed to unseal: no key could decrypt secret (API_KEY)`.

The key is the same, but the namespace and name are part of what was encrypted, so the decryption fails. A SealedSecret only works where it was sealed for. Remove the copy:

```bash
kubectl -n podinfo-staging delete sealedsecret podinfo-api-key
```

## 7. Back up the sealing key

Everything you committed depends on one private key inside the cluster. If the cluster is lost without a backup of that key, every SealedSecret in Git becomes unreadable and must be sealed again from the original values. Export it:

```bash
kubectl get secret -n sealed-secrets \
  -l sealedsecrets.bitnami.com/sealed-secrets-key \
  -o yaml > ~/sealing-key-backup.yaml
chmod 600 ~/sealing-key-backup.yaml
grep -E "kind: Secret|name: sealed-secrets-key" ~/sealing-key-backup.yaml
```

You see one `kind: Secret` named `sealed-secrets-key` followed by a few random characters. The file is in your home directory, **outside** the repository, so `git add -A` can never pick it up. It contains a private key in plain base64: anyone with it can decrypt every SealedSecret you commit.

Where would it really go? Into a place built for secrets, separate from the cluster: a password manager or vault that your team trusts, or a cloud secret manager, with access limited to the few people who rebuild clusters. The controller also creates a new key every 30 days by default and keeps the old ones, so a real backup is a repeated job, not a one-off. You'll use this backup again in the capstone, when you rebuild the cluster from Git.

## Check your work

- `git ls-files apps/podinfo/secrets` lists only `podinfo-api-key.sealed.yaml`, and `git log -p` shows no plain value anywhere.
- `kubectl -n podinfo-dev get secret podinfo-api-key` exists and decodes to `lab-only-not-a-real-key`.
- `kubectl -n podinfo-dev exec deploy/dev-podinfo -- printenv API_KEY` prints the same value.
- The copy in `podinfo-staging` reported `no key could decrypt secret (API_KEY)` and produced no Secret.

## Clean up

Keep `~/sealing-key-backup.yaml`. If your cluster ever has to be created again (see "Rebuilding after a restart" in lab 2.1), it is the only way to decrypt the SealedSecret in Git. Your home directory survives a Codespace stop. The capstone replaces the backup with a fresh one and deletes it at the end.

Keep the controller, the SealedSecret and the podinfo change for the next labs. Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
