# Sealed Secrets: encrypting Secrets that are safe to commit

A small team runs one cluster with no cloud secret store. They still want every resource, including the database password, to come from Git, and they want a reviewer to see when that password changes. Sealed Secrets was built for exactly this: it turns a Kubernetes Secret into an encrypted resource that is safe to commit, and that only your cluster can open.

Think of it as a letterbox. Anyone can post a letter through the slot, but only the owner, who has the key, can open the box and read it.

## How it works

Sealed Secrets has two parts:

- A **controller** that runs in the cluster. When it starts for the first time it creates a key pair and keeps the private key as a Secret in its own namespace.
- A command-line tool, **kubeseal**, that you run on your laptop or in CI. It fetches the controller's public key (or reads a saved copy) and encrypts a normal Secret into a **SealedSecret** resource.

You commit the SealedSecret. Argo CD applies it like any other resource. The controller sees it, decrypts it with the private key and creates the real Secret, which your pods use as usual. Nobody, including you, can decrypt the SealedSecret without that controller's private key.

## Scopes

A SealedSecret is bound to where it may be used, so a copy can't be replayed somewhere else:

| Scope | What must match to decrypt | When to use |
|---|---|---|
| `strict` (default) | The same name and namespace | Almost always |
| `namespace-wide` | The same namespace, any name | When you need to rename the Secret |
| `cluster-wide` | Nothing: any name, any namespace | Rarely; anyone who can create a SealedSecret anywhere can reuse it |

Choose a scope with `kubeseal --scope namespace-wide` or `--scope cluster-wide`. Stay with `strict` unless you have a reason.

## The workflow

Create the Secret locally without applying it, pipe it through kubeseal and save the result:

```bash
kubectl create secret generic db-creds -n shop \
  --from-literal=password='not-a-real-password' \
  --dry-run=client -o yaml \
| kubeseal --controller-namespace kube-system \
    --controller-name sealed-secrets-controller \
    -o yaml > db-creds-sealed.yaml
```

The output looks like this (shortened):

```yaml
apiVersion: bitnami.com/v1alpha1
kind: SealedSecret
metadata:
  name: db-creds
  namespace: shop
spec:
  encryptedData:
    password: AgBy8hCi...
  template:
    metadata:
      name: db-creds
      namespace: shop
```

Commit `db-creds-sealed.yaml` into the application's folder. Argo CD syncs it, and the controller creates the `db-creds` Secret in `shop`. The plain value never touched Git, and it never needs to exist as a file on disk if you pipe it as shown.

The `--controller-namespace` and `--controller-name` flags tell kubeseal where to find the controller. They must match how you installed it. To seal without access to the cluster (for example in CI), save the public certificate once with `kubeseal --fetch-cert > pub-cert.pem` and use `kubeseal --cert pub-cert.pem`. The certificate is public, so it can live in Git.

## Key renewal

By default the controller creates a **new key pair every 30 days**. New SealedSecrets use the newest key. Old keys are **kept**, so everything sealed earlier still decrypts.

Renewal is not the same as rotation. Existing SealedSecrets stay encrypted with the old key until you **re-seal** them, for example with `kubeseal --re-encrypt < old.yaml > new.yaml`, which asks the controller to re-encrypt with the latest key without revealing the value.

## Back up the sealing keys

The private keys are Secrets in the controller's namespace, labelled `sealedsecrets.bitnami.com/sealed-secrets-key`. If the cluster is lost and you didn't keep them, a new controller will create new keys, and **nothing in Git can be decrypted**. Back them up and store the backup somewhere safe and encrypted, such as a password manager or a secret store:

```bash
kubectl get secret -n kube-system \
  -l sealedsecrets.bitnami.com/sealed-secrets-key -o yaml > sealing-keys-backup.yaml
```

On a rebuilt cluster, apply the backup before (or just after) installing the controller, then restart the controller so it loads them. Take a fresh backup after each renewal, or back up on a schedule.

## Updating and rotating values

To change a value, seal the new value and commit the new SealedSecret. The pull request shows that the secret changed and who changed it, though not the value. Remember that Sealed Secrets only protects the value in Git: **rotating the real credential** (changing the database password itself) is still your job.

## Installing the controller

Sealed Secrets is maintained by Bitnami (part of Broadcom). Install the controller with its Helm chart or its release manifest, ideally as an Argo CD Application so it is managed from Git like everything else. Check the project's README for the current chart repository and version. Whatever name and namespace you choose, pass the same values to kubeseal.

## Worked example

A team stores `apps/shop/overlays/prod/db-creds-sealed.yaml` in Git. The database password changes. A developer seals the new value with the saved public certificate, opens a pull request that replaces the encrypted data, and a reviewer approves. Argo CD syncs, the controller updates the Secret, and the team restarts the Deployment so pods read the new value. A month later the platform team re-runs their key backup, because the controller has created a new key.

## Try it

1. Install the controller in a test cluster with its Helm chart, and install `kubeseal`.
2. Create a namespace `demo` and seal a Secret `demo-secret` into `sealed.yaml` using the pipeline above, with `-n demo`.
3. Apply `sealed.yaml` and run `kubectl get secret demo-secret -n demo` to see the Secret the controller created.
4. Back up the sealing keys with the label selector and look at the file's labels.
5. Clean up: delete the `demo` namespace, the local files and the key backup, and uninstall the controller if you don't need it.

## Common mistakes

- Never backing up the sealing keys, then rebuilding the cluster.
- Sealing for the wrong namespace or name, so a strict SealedSecret can't decrypt.
- Passing a controller name or namespace that doesn't match the installation.
- Committing the temporary plain Secret file along with the sealed one.
- Thinking key renewal rotates the credential itself.

## Key terms

- **SealedSecret:** an encrypted resource that only one controller's private key can turn into a Secret.
- **kubeseal:** the command-line tool that encrypts Secrets with the controller's public key.
- **Scope:** what must match for decryption: strict, namespace-wide or cluster-wide.
- **Key renewal:** the controller's creation of a new key pair, every 30 days by default.
- **Re-seal:** encrypting an existing SealedSecret again with the newest key.
