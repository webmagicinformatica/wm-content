# The Vault Secrets Operator: syncing Vault secrets into Kubernetes

Your team runs octo-app on Kubernetes. The pods already read their settings from ordinary Kubernetes Secrets, through environment variables or a mounted volume. You want those values to come from Vault, without adding a sidecar to every pod and without changing the app. The **Vault Secrets Operator** (VSO) does this: it copies secrets from Vault into native Kubernetes Secrets and keeps them in sync.

## What VSO is

VSO is a **Kubernetes operator**: a controller that runs in the cluster, watches custom resources, and acts on them. You install it with Helm:

```bash
helm repo add hashicorp https://helm.releases.hashicorp.com
helm install vault-secrets-operator hashicorp/vault-secrets-operator \
  --namespace vault-secrets-operator-system --create-namespace
```

You then describe, in custom resources, which Vault secret should end up in which Kubernetes Secret. The operator logs in to Vault, reads the secret, and writes a normal Kubernetes Secret. Pods use that Secret exactly as they would any other, so the app needs no Vault code and no sidecar.

VSO works with Vault Community Edition, Vault Enterprise and HCP Vault Dedicated. Check the current documentation for the supported Vault and Kubernetes versions.

## The custom resources

| Resource | What it describes |
|---|---|
| `VaultConnection` | How to reach Vault: the address, and TLS settings such as a CA certificate |
| `VaultAuth` | How to log in: the auth method (usually Kubernetes), its mount, the Vault role and the service account |
| `VaultStaticSecret` | A static secret to sync, such as a KV v1 or KV v2 secret |
| `VaultDynamicSecret` | A dynamic secret, such as database credentials, with lease renewal |
| `VaultPKISecret` | A certificate issued by the PKI secrets engine |

The resources chain together: a secret resource points to a `VaultAuth`, and a `VaultAuth` points to a `VaultConnection`. The Helm chart can also create a default connection and a default auth, so secret resources can leave those references out.

## How a sync works

1. You apply a `VaultStaticSecret` in the app's namespace.
2. The operator sees it and logs in to Vault using the referenced `VaultAuth`, usually with the Kubernetes auth method and the app's service account.
3. It reads the secret from Vault with the policies of that role.
4. It writes the values to the Kubernetes Secret named in `destination`.
5. The pod reads the Secret as environment variables or as a volume.

## A worked example

```yaml
apiVersion: secrets.hashicorp.com/v1beta1
kind: VaultStaticSecret
metadata:
  name: octo-config
  namespace: octo
spec:
  vaultAuthRef: octo-auth
  mount: octo
  type: kv-v2
  path: app/config
  refreshAfter: 60s
  destination:
    name: octo-config
    create: true
  rolloutRestartTargets:
    - kind: Deployment
      name: octo-app
```

- `mount`, `type` and `path` name the KV v2 secret. Unlike a policy or a Vault Agent template, you don't add `data/`; the operator knows the KV v2 layout from `type`.
- `refreshAfter: 60s` makes the operator read the secret again every minute and update the Kubernetes Secret when it changes.
- `destination` names the Kubernetes Secret; `create: true` lets the operator create it.
- `rolloutRestartTargets` lists Deployments (or StatefulSets, DaemonSets) to restart when the Secret changes. Environment variables are read only when a container starts, so a restart is how the app picks up new values.

## Static and dynamic secrets

- A **static** secret has no lease. The operator polls it on `refreshAfter`.
- A **dynamic** secret, through `VaultDynamicSecret`, has a lease. The operator renews the lease and, when it can no longer be renewed, requests new credentials, updates the Secret, and can restart the targets.
- A **PKI** secret, through `VaultPKISecret`, is a certificate. The operator issues a new one before the old one expires.

## VSO, the Agent Injector and the CSI provider

| | Vault Secrets Operator | Vault Agent Injector | Vault CSI provider |
|---|---|---|---|
| What the pod gets | A native Kubernetes Secret | Files from a sidecar | Files on a CSI volume |
| Sidecar per pod | No | Yes | No |
| Secret stored in Kubernetes | Yes | No | No, by default |

VSO is the simplest for apps, because they get ordinary Secrets. The trade-off is that the secret is **stored in Kubernetes**, in etcd. Protect it: turn on encryption at rest for etcd and limit who can read Secrets with RBAC.

## Try it

If you have a local Kubernetes cluster, such as kind or minikube:

1. Install VSO with the Helm commands above.
2. Enable the Kubernetes auth method in Vault and create a role for the app's service account with a policy that reads the secret.
3. Apply a `VaultConnection`, a `VaultAuth` and the `VaultStaticSecret` above.
4. Run `kubectl get secret octo-config -n octo -o yaml` and see the synced keys.
5. Clean up with `helm uninstall vault-secrets-operator -n vault-secrets-operator-system` and delete the namespace and the cluster.

## Exam tips

- VSO writes native Kubernetes Secrets; pods use them as usual, with no sidecar.
- `VaultConnection` is where, `VaultAuth` is how to log in, `VaultStaticSecret` syncs KV.
- `VaultDynamicSecret` handles leased credentials; `VaultPKISecret` handles certificates.
- `refreshAfter` sets the polling interval for static secrets; `rolloutRestartTargets` restarts workloads on change.
- The trade-off: secrets live in etcd, so protect it.

## Key terms

- **Operator**: a controller that watches custom resources and acts on them.
- **Custom resource**: a Kubernetes object type added by an operator, such as `VaultStaticSecret`.
- **Destination**: the Kubernetes Secret that VSO writes.
- **Rollout restart**: restarting a workload's pods so they read new values.
