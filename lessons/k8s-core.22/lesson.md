# ConfigMaps and Secrets: configuring applications

Your API image works on your laptop. In the test environment it needs a different database host, in production a different log level and a real password. Building one image per environment means the image you tested is not the image you ship, and a password baked into an image is readable by anyone who can pull it. The answer is to keep the image the same everywhere and **inject the configuration when the container starts**.

Think of the image as a new phone: ConfigMaps are your settings and Secrets are your passwords, added after you unbox it.

## One image, configuration at runtime

The twelve-factor app approach says configuration that varies between environments belongs outside the code, usually in environment variables or files. Kubernetes has two objects for it:

- A **ConfigMap** holds **non-secret** data: key/value pairs or whole files, such as a log level or a properties file.
- A **Secret** holds **sensitive** data: passwords, tokens, keys and certificates.

Both are limited to 1 MiB, and both live in a namespace: a Pod can only use those in its own namespace.

## Creating them

```bash
kubectl create configmap api-config --from-literal=LOG_LEVEL=info --from-file=app.properties
kubectl create secret generic api-secret --from-literal=DB_PASSWORD=change-me
```

Or as manifests:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: api-config
data:
  LOG_LEVEL: info
  FEATURE_SEARCH: "true"
  app.properties: |
    page.size=20
    cache.ttl=60
---
apiVersion: v1
kind: Secret
metadata:
  name: api-secret
type: Opaque
stringData:
  DB_PASSWORD: change-me
```

`stringData` takes plain text and the API server stores it base64-encoded under `data`. Common Secret types:

| Type | For |
|---|---|
| `Opaque` | Any key/value data (the default) |
| `kubernetes.io/tls` | A TLS certificate and key (`tls.crt`, `tls.key`) |
| `kubernetes.io/dockerconfigjson` | Credentials to pull images from a private registry |
| `kubernetes.io/service-account-token` | A long-lived service account token (rarely needed now) |

## Base64 is not encryption

The values in a Secret's `data` are **base64-encoded**. That is an encoding, not protection:

```bash
kubectl get secret api-secret -o jsonpath='{.data.DB_PASSWORD}' | base64 -d
```

prints the password to anyone allowed to read the Secret. Real protection comes from:

- **RBAC**: let only the workloads and people who need a Secret read it, and remember that anyone who can create Pods in a namespace can mount its Secrets.
- **Encryption at rest**: configure the API server to encrypt Secrets in etcd; without it they are stored unencrypted.
- **External secret stores**: keep the real value in a cloud secret manager or a vault and sync or mount it with the **External Secrets Operator** or the **Secrets Store CSI Driver**.

## Using them in a Pod

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 1
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
    spec:
      containers:
      - name: api
        image: busybox:1.37
        command: ["sh", "-c", "env | grep -E 'LOG_LEVEL|FEATURE|DB_'; cat /etc/api/app.properties; sleep 3600"]
        envFrom:
        - configMapRef:
            name: api-config
        env:
        - name: DB_PASSWORD
          valueFrom:
            secretKeyRef:
              name: api-secret
              key: DB_PASSWORD
        volumeMounts:
        - name: config
          mountPath: /etc/api
          readOnly: true
      volumes:
      - name: config
        configMap:
          name: api-config
          items:
          - key: app.properties
            path: app.properties
```

- **`env` with `valueFrom`** sets one variable from one key.
- **`envFrom`** turns every key into a variable.
- A **volume** turns each key into a file; here only `app.properties` is mounted, as `/etc/api/app.properties`.

## What happens when the data changes

- **Mounted files update** on their own after a short delay, because the kubelet refreshes them. The app still has to notice and re-read the file.
- **Environment variables never change** in a running container. They are read once, at start.
- Files mounted with **`subPath`** don't update either.

Changing a ConfigMap therefore **doesn't restart Pods**. To roll out new values, run `kubectl rollout restart deployment/api`, or put a checksum of the configuration in a Pod template annotation (a common Helm pattern), so a change to the data changes the template and starts a rollout.

## Immutable ConfigMaps and Secrets

Set `immutable: true` and the data can no longer be changed, only the object deleted. This protects against an accidental edit taking down every Pod at once, and the kubelet stops watching the object, which reduces load on the API server. To change the values, create a new object with a new name, such as `api-config-v2`, and point the Deployment at it: that change is a normal, reversible rollout.

## Secrets and Git

Never commit plaintext Secrets, or their base64 form, to Git. In a GitOps workflow, commit **sealed secrets** (encrypted so that only a controller in the cluster can decrypt them) or **ExternalSecret** objects that point to a secret store, never the values.

## Also worth knowing

Use files for anything long, or anything an app might re-read while it runs. If a Pod refers to a ConfigMap or key that doesn't exist, its container won't start until the object exists (unless the reference is marked `optional: true`).

## Try it

You need a cluster and kubectl.

1. Save the ConfigMap and Secret manifest as `config.yaml` and apply it.
2. Save the Deployment as `api.yaml`, apply it, and read its output: `kubectl logs deployment/api`. You see the variables and the file.
3. Decode the Secret: `kubectl get secret api-secret -o jsonpath='{.data.DB_PASSWORD}' | base64 -d`.
4. Run `kubectl edit configmap api-config` and change both `LOG_LEVEL` and `cache.ttl`. After a minute or so, `kubectl exec deployment/api -- cat /etc/api/app.properties` shows the new `cache.ttl`, but `kubectl exec deployment/api -- printenv LOG_LEVEL` still shows the old value.
5. Run `kubectl rollout restart deployment/api`, then check `printenv LOG_LEVEL` again: the new value.
6. Clean up: `kubectl delete deployment api`, `kubectl delete configmap api-config` and `kubectl delete secret api-secret`.

## Common mistakes

- Treating base64 as encryption.
- Expecting a ConfigMap change to reach environment variables without a restart.
- Mounting with `subPath` and wondering why the file never updates.
- Committing Secret manifests to Git.

## Key terms

- **ConfigMap**: non-secret configuration as key/value pairs or files.
- **Secret**: sensitive data, base64-encoded, protected by RBAC and encryption at rest.
- **envFrom**: loads every key of a ConfigMap or Secret as environment variables.
- **Immutable**: a ConfigMap or Secret whose data can't be changed.
- **Encryption at rest**: encrypting Secrets where the API server stores them.
