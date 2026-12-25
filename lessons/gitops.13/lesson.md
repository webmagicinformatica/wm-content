# Secrets in GitOps: the options and the trade-offs

A team has just moved its deployments to Git. Everything the cluster runs now comes from a repository, and that works well until the application needs a database password. Someone suggests committing the Secret manifest "just for now", because it looks scrambled anyway. That single commit is how many credential leaks start.

## The rule: no plain secrets in Git, ever

A Kubernetes Secret manifest stores its values in base64. Base64 is an **encoding**, not encryption: anyone can reverse it with one command.

```bash
echo 'bm90LWEtcmVhbC1wYXNzd29yZA==' | base64 -d
# not-a-real-password
```

Git makes the problem worse, because **history keeps everything**. Deleting the file in a later commit doesn't remove it from earlier commits, from every clone, from forks or from CI caches. If a real credential has ever been pushed, treat it as leaked: rotate it at the source, then clean up the history.

So the rule is simple: Git may hold secrets only in a form that is useless to a reader. There are two ways to do that.

## Two families: a locked box or a cloakroom ticket

**Encrypt in Git** is like posting a locked box: the secret travels with your manifests, but only the holder of the key can open it.

- **Sealed Secrets**: a controller in the cluster holds a private key. You encrypt a Secret with its public key using the `kubeseal` tool and commit the result, a `SealedSecret` resource. Only that controller can turn it back into a Secret.
- **SOPS**: encrypts the values inside YAML files with an **age** key or a cloud KMS key, leaving the keys and structure readable. Argo CD can't decrypt SOPS files on its own, so you add a decrypting tool, such as **KSOPS** (a Kustomize plugin) or a config management plugin.

**Reference from Git** is like posting a cloakroom ticket: Git holds only a pointer, and the real value stays in a secret store.

- **External Secrets Operator** (ESO): you commit an `ExternalSecret` that names a secret in a store such as AWS Secrets Manager, Azure Key Vault, Google Secret Manager or HashiCorp Vault. The operator fetches the value and creates a normal Kubernetes Secret.
- **Secrets Store CSI Driver**: mounts secrets from the store into the pod as files, through a volume. It can optionally sync them into a Kubernetes Secret too.

## Why Argo CD shouldn't inject secrets itself

Some tools, such as **argocd-vault-plugin**, replace placeholders with real secret values while Argo CD renders the manifests. The secret values then become part of the **rendered manifests**, which Argo CD caches and can show in diffs to anyone allowed to view the application. A change to the secret also doesn't show up as a change in Git.

The Argo CD documentation recommends the other approach: let Argo CD deploy only the encrypted resource or the reference, and let an **operator in the destination cluster** create the Secret. Argo CD then never sees a plain value.

## The trade-offs

| Question | Sealed Secrets | SOPS | External Secrets Operator | CSI driver |
|---|---|---|---|---|
| Where is the value? | Git, encrypted | Git, encrypted | The store | The store |
| Who can decrypt? | The controller's key | Holders of the age or KMS key | The store's access policies | The store's access policies |
| Rotation | Seal a new value, commit | Re-encrypt, commit | Change it in the store | Change it in the store |
| Audit | Git history | Git history and KMS logs | The store's audit log | The store's audit log |
| New cluster | Restore the controller's keys | Give it the key | Grant it access to the store | Grant it access to the store |
| What you must protect | The sealing keys | The age or KMS key | Store credentials | Store credentials |

Every option has one thing you must back up or protect. With encryption in Git it is a **key**; with a store it is **access to the store**, ideally through workload identity rather than a long-lived password.

## A common choice

- If your organisation already has a cloud secret store or Vault, use **External Secrets Operator**. Rotation and auditing stay with the store, and Git holds no ciphertext.
- For small teams, labs and clusters with no store, **Sealed Secrets** is quick to set up and needs nothing outside the cluster.
- Choose **SOPS** when the team already uses it, and the **CSI driver** when the application must read secrets as files.

## Worked example

Two teams decide. Team A runs on a managed Kubernetes service in a cloud where the security group already keeps database passwords in the cloud's secret store. Their decision tree says: is there a secret store? Yes, so they install External Secrets Operator and commit one `ExternalSecret` per application. Team B runs a single cluster in a small office with no store. The answer is no, so they install Sealed Secrets, commit `SealedSecret` files, and put a backup of the controller's keys in their password manager. Both teams add a CI check that fails any pull request containing `kind: Secret`.

## Try it

1. Create a Secret manifest without applying it: `kubectl create secret generic demo --from-literal=password=not-a-real-password --dry-run=client -o yaml > demo.yaml`.
2. Copy the `password` value from `demo.yaml` and decode it with `base64 -d`. Notice that nothing was protected.
3. List the secret stores your team can already use (a cloud secret manager, Vault, or none) and follow the decision tree to pick an option.
4. Write down the one key or credential your choice would make you back up.
5. Clean up: delete `demo.yaml`. Nothing was created in a cluster.

## Common mistakes

- Treating base64 as encryption and committing a Secret manifest.
- Deleting a leaked secret from the latest commit and forgetting that history and clones still hold it.
- Using a plugin that puts secret values into Argo CD's rendered manifests.
- Choosing Sealed Secrets or SOPS and never backing up the decryption key.

## Key terms

- **Base64:** a reversible encoding used for Secret values; it provides no secrecy.
- **SealedSecret:** an encrypted resource that only one Sealed Secrets controller can decrypt.
- **SOPS:** a tool that encrypts values inside files with age or KMS keys.
- **ExternalSecret:** a resource that tells External Secrets Operator which store value to copy into a Secret.
- **Secret store:** a service that holds secrets centrally, such as a cloud secret manager or HashiCorp Vault.
