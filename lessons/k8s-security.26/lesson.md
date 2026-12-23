# Kubernetes Secrets: where they live, who can read them, and what base64 is not

A developer opens a Secret with `kubectl get secret db -o yaml`, sees `cGFzc3dvcmQ=` and feels reassured: it looks scrambled. One `base64 -d` later, the database password is on the screen. Secrets are useful, but only when you know what they do and do not protect.

## What a Secret is

A **Secret** is an object for small pieces of sensitive data: passwords, tokens, keys. It keeps them out of images and pod specs. But:

- Values in `data` are **base64-encoded**. Encoding is a reversible format change, not encryption. Anyone who can read the object can decode it.
- By default the API server stores Secrets in **etcd** without encryption. Anyone with etcd access, or a copy of its data or backups, reads them.

So the protection of a Secret comes from who can reach it: RBAC on the API, access to etcd, and encryption at rest, which you turn on separately.

## Creating a Secret

```bash
kubectl create secret generic db --from-literal=username=app --from-literal=password='S3cr3t-example'
kubectl get secret db -o jsonpath='{.data.password}' | base64 -d
```

In YAML, `data` takes base64 values and `stringData` takes plain text, which the API server encodes and merges into `data` for you. `stringData` is handy for writing; it is never shown when you read the object back.

## Using a Secret: volumes or environment variables

| | Volume mount | Environment variable |
|---|---|---|
| Where the value lives | A file in a memory-backed volume | The process environment |
| Updated when the Secret changes | Yes, after a short delay (not with `subPath`) | No, only on restart |
| Leaks through | File reads by the app | Process listings of the environment, crash dumps, apps that log their environment, child processes |

Volume mounts are the safer default: mount the Secret read-only, at a path only the app reads.

## Who can read Secrets

RBAC decides who can call `get`, `list` or `watch` on `secrets`. All three return the values: `list` on secrets in a namespace means reading every Secret in it. Two less obvious paths:

- **Creating pods** in a namespace means reading its Secrets: the new pod can mount any Secret in that namespace and print it.
- Roles that allow `*` on resources include secrets.

Give `get` on named Secrets (`resourceNames`) where you can, and review who has `list` and `watch`.

## Immutable Secrets

Set `immutable: true` on a Secret that should never change. The data can no longer be edited, only deleted and created again, which protects against accidental or malicious updates and reduces the load of watching it.

## A worked example: reading a Secret from etcd

On a kubeadm control-plane node, the API server's own client certificate lets you query etcd directly:

```bash
sudo ETCDCTL_API=3 etcdctl \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/apiserver-etcd-client.crt \
  --key=/etc/kubernetes/pki/apiserver-etcd-client.key \
  get /registry/secrets/default/db | hexdump -C
```

Secrets are stored under `/registry/secrets/<namespace>/<name>`. Without encryption at rest, the output shows `username`, `app`, `password` and `S3cr3t-example` as readable text among the bytes. No RBAC check happened: etcd does not know about Kubernetes users. This is why etcd access and its certificates must be protected, and why encryption at rest matters. (`ETCDCTL_API=3` is already the default in current etcdctl versions; setting it does no harm.)

## Try it

1. Create the `db` Secret above in the `default` namespace and decode its password with `base64 -d`.
2. Run `kubectl auth can-i list secrets --as=system:serviceaccount:default:default` to see whether the default service account can read it.
3. On the control-plane node, run the `etcdctl` command and find the password in the output.
4. Clean up with `kubectl delete secret db`.

## Exam tips

- `base64 -d` is how you read a Secret's value in a task; `echo -n 'value' | base64` creates one by hand without a trailing newline.
- The etcd certificate paths are in the kube-apiserver manifest's `--etcd-cafile`, `--etcd-certfile` and `--etcd-keyfile` flags: copy them from there.
- When a task asks who can read Secrets, check `get`, `list`, `watch` and `create pods` in that namespace.
- Prefer volume mounts over environment variables when a task asks you to make a pod use a Secret safely.

## Key terms

- **Secret**: a Kubernetes object for small pieces of sensitive data.
- **base64**: a reversible encoding, not encryption.
- **stringData**: a write-only field that takes plain text and is merged into `data`.
- **Immutable Secret**: a Secret whose data cannot be changed after creation.
- **etcd**: the database where the API server stores every object.
