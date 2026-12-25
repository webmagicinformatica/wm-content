# External Secrets Operator: secrets from a store, defined in Git

Your security team already keeps every database password in a cloud secret manager. They rotate the passwords there, they audit who read them there, and they will not copy them into anything else. You still want your deployments to come from Git. External Secrets Operator joins the two: Git says **which** secret an application needs, and the store keeps the **value**.

An ExternalSecret works like a standing order at a pharmacy: the prescription is on file, and the medicine is fetched fresh each time.

## What it is

**External Secrets Operator** (ESO) is a CNCF project. It runs a controller in your cluster that reads secrets from an external store and writes them into ordinary Kubernetes Secrets. Your pods use those Secrets exactly as before. The API group is `external-secrets.io/v1`.

Because Git only holds references, there is no ciphertext in the repository and no decryption key to back up. What you protect instead is the operator's **access to the store**.

## The three resources

| Resource | Scope | What it says |
|---|---|---|
| `SecretStore` | One namespace | Which provider, and how to authenticate to it |
| `ClusterSecretStore` | Every namespace | The same, shared by the whole cluster |
| `ExternalSecret` | One namespace | Which keys to fetch, and the Secret to write |

A platform team usually owns the stores. Application teams write ExternalSecrets that point at a store by name.

## Providers

ESO supports many stores, among them AWS Secrets Manager and Parameter Store, Azure Key Vault, Google Secret Manager, HashiCorp Vault and OpenBao. Two providers are handy for testing: **fake**, which returns values written in the store definition itself, and **kubernetes**, which reads Secrets from another namespace or cluster. Check the provider list in the documentation for the full set and each provider's options.

## A store that uses workload identity

```yaml
apiVersion: external-secrets.io/v1
kind: ClusterSecretStore
metadata:
  name: aws-secrets
spec:
  provider:
    aws:
      service: SecretsManager
      region: eu-west-1
      auth:
        jwt:
          serviceAccountRef:
            name: external-secrets
            namespace: external-secrets
```

Here ESO authenticates with the identity of a Kubernetes service account that the cloud trusts (workload identity), so there is **no long-lived cloud key** anywhere. Stores can also use a token or static credentials kept in a Secret, but prefer workload identity on AWS, Azure and Google Cloud whenever you can.

## An ExternalSecret

```yaml
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata:
  name: db-creds
  namespace: shop
spec:
  refreshInterval: 1h
  secretStoreRef:
    kind: ClusterSecretStore
    name: aws-secrets
  target:
    name: db-creds
  data:
    - secretKey: password
      remoteRef:
        key: shop/prod/db
        property: password
```

- `secretStoreRef` names the store.
- `target.name` is the Kubernetes Secret ESO creates and owns.
- Each `data` entry copies one value: `remoteRef.key` is the secret's name in the store, `property` picks one field of a JSON secret, and `secretKey` is the key inside the Kubernetes Secret.
- `refreshInterval` is how often ESO checks the store. When someone rotates the password in the store, the Kubernetes Secret follows within that interval. Your application still has to reload it, for example through a restart or a tool that watches Secrets.

## Templates and dataFrom

Applications often need more than single values. A **template** builds new content from the fetched values:

```yaml
  target:
    name: db-creds
    template:
      data:
        DATABASE_URL: "postgres://app:{{ .password }}@db.example.com:5432/shop"
```

To pull every key of a JSON secret at once, use `dataFrom` with `extract`:

```yaml
  dataFrom:
    - extract:
        key: shop/prod/app-config
```

## PushSecret

The opposite direction also exists. A **PushSecret** takes a Kubernetes Secret and writes it into a store. It is useful when something in the cluster generates a credential that other systems need to read.

## Status and health in Argo CD

ESO writes a status condition on each ExternalSecret. Argo CD understands it: the ExternalSecret shows **Healthy** once its `Ready` condition is true. If the key path is wrong or ESO can't read the store, the condition reason is `SecretSyncedError`, and Argo CD shows the resource as degraded with the error message. `kubectl describe externalsecret db-creds -n shop` shows the same events.

## Worked example

A platform team installs ESO with its Helm chart from an Argo CD Application and commits the `aws-secrets` ClusterSecretStore under `argocd/platform/`. The shop team commits the `db-creds` ExternalSecret into `apps/shop/overlays/prod/`. Argo CD syncs both. ESO fetches `shop/prod/db`, writes the `db-creds` Secret, and the Deployment mounts it. When security rotates the password in the store, the Secret updates within the hour, and the team triggers a rollout so pods read it.

## Try it

1. Install ESO in a test cluster with its Helm chart.
2. Create a `SecretStore` named `demo-store` in namespace `demo` using the `fake` provider, with one entry: key `demo/db`, value `not-a-real-password`.
3. Create an `ExternalSecret` in `demo` that copies `demo/db` into a Secret named `demo-db`, with `refreshInterval: 1m`.
4. Run `kubectl get externalsecret -n demo` and wait for it to show as ready, then check the `demo-db` Secret.
5. Change the `remoteRef.key` to a key that doesn't exist and look at the status: you'll see `SecretSyncedError`.
6. Clean up: delete the `demo` namespace and uninstall ESO if you don't need it.

## Common mistakes

- Giving the operator a long-lived cloud key when workload identity is available.
- Expecting pods to see a rotated value without a reload or restart.
- Letting application teams create their own ClusterSecretStore with broad store access.
- Using a wrong `remoteRef.key` or `property` and missing the `SecretSyncedError` condition.

## Key terms

- **SecretStore / ClusterSecretStore:** how ESO reaches one provider, for one namespace or for all.
- **ExternalSecret:** the mapping from store values to a Kubernetes Secret.
- **refreshInterval:** how often ESO re-reads the store.
- **PushSecret:** writes a Kubernetes Secret into a store.
- **Workload identity:** a pod's service account trusted by the cloud, instead of a stored key.
