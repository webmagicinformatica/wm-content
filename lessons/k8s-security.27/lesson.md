# Encrypting Secrets at rest in etcd: EncryptionConfiguration and KMS v2

You read a Secret straight out of etcd and the password is sitting there in plain text. Anyone who gets a copy of etcd's data directory, or one of its backups, gets every Secret in the cluster. Encryption at rest means the API server encrypts Secrets before writing them to etcd, so the copy is useless without the key.

## What it is and why it matters

The API server reads an **EncryptionConfiguration** file at start-up. For each resource type you list (usually `secrets`), it names one or more **providers**:

- The **first provider encrypts** every new write.
- **All listed providers can decrypt**, so data written with an older key or no key can still be read.

Encryption happens inside the API server. Clients still see normal Secrets through `kubectl`; only the bytes in etcd change. Keep a safe copy of every key: if a key is lost, every Secret encrypted with it is lost too.

## Providers

| Provider | What it does |
|---|---|
| `identity` | No encryption. Writes plain data; reads plain data |
| `aescbc`, `aesgcm`, `secretbox` | Encrypt with a key written in the configuration file |
| `kms` (v2) | Envelope encryption with a key held in an external key management service |

The trap is order. If `identity` is first, new Secrets are written unencrypted even though an `aescbc` key is listed. Put your encryption provider first and `identity` last, so existing plain data can still be read.

With `aescbc` and similar providers, the key sits in a file on the control-plane node. That is better than nothing, but anyone with root on that node has the key. **KMS v2** keeps the key encryption key in an external service: the API server encrypts each object with a data encryption key and asks the KMS plugin to protect that key. KMS v2 is the current version; KMS v1 is deprecated. The Kubernetes documentation recommends a KMS provider for production.

## A worked example

1. Create a 32-byte random key:

```bash
head -c 32 /dev/urandom | base64
```

2. Write `/etc/kubernetes/enc/enc.yaml` on the control-plane node:

```yaml
apiVersion: apiserver.config.k8s.io/v1
kind: EncryptionConfiguration
resources:
  - resources:
      - secrets
    providers:
      - aescbc:
          keys:
            - name: key1
              secret: <the base64 key from step 1>
      - identity: {}
```

3. Edit `/etc/kubernetes/manifests/kube-apiserver.yaml` (back it up first): add the flag, a volume and a mount.

```yaml
    - --encryption-provider-config=/etc/kubernetes/enc/enc.yaml
# under the container's volumeMounts:
    - name: enc
      mountPath: /etc/kubernetes/enc
      readOnly: true
# under the pod's volumes:
  - name: enc
    hostPath:
      path: /etc/kubernetes/enc
      type: DirectoryOrCreate
```

The kubelet restarts the static pod on its own. Wait until `kubectl get pods -n kube-system` answers again.

4. Existing Secrets are still stored in plain text: they are only encrypted when written. Rewrite them all:

```bash
kubectl get secrets -A -o json | kubectl replace -f -
```

5. Check in etcd:

```bash
sudo etcdctl --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/apiserver-etcd-client.crt \
  --key=/etc/kubernetes/pki/apiserver-etcd-client.key \
  get /registry/secrets/default/db | hexdump -C
```

The value now starts with `k8s:enc:aescbc:v1:key1:` followed by unreadable bytes. `kubectl get secret db -o yaml` still shows the normal value.

## Rotating a key

1. Add `key2` as the **second** key under `aescbc` and restart every API server, so they can all decrypt with it.
2. Move `key2` to the **first** position and restart again, so new writes use it.
3. Rewrite all Secrets with the `kubectl replace` command above.
4. Remove `key1` and restart.

With a single API server, steps 1 and 2 can be combined.

## Try it

1. On a test cluster, create a Secret and read it from etcd: it is readable.
2. Follow steps 1 to 5 above.
3. Create a new Secret and check that it is encrypted too.
4. Keep encryption on for later practice, but store a copy of the key somewhere safe. Clean up any test Secrets with `kubectl delete secret`.

## Exam tips

- The first provider encrypts. A configuration with `identity` first encrypts nothing new.
- Without a volume and mount for the config directory, the API server cannot find the file and will not start. Check with `crictl ps -a` and `crictl logs`.
- Only new writes are encrypted. Run `kubectl get secrets -A -o json | kubectl replace -f -` after enabling.
- Prove the result with `etcdctl get` and the `k8s:enc:` prefix.

## Key terms

- **Encryption at rest**: data encrypted where it is stored, here in etcd.
- **EncryptionConfiguration**: the API server file that lists resources and providers.
- **Provider**: an encryption method, such as `aescbc` or `kms`.
- **Envelope encryption**: data encrypted with a data key, which is itself encrypted by a key held elsewhere.
- **KMS v2**: the current Kubernetes interface to an external key management service.
