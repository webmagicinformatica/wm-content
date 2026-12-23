# ConfigMaps and Secrets in depth: envFrom, keys as files, updates and immutable objects

You change a value in a ConfigMap, and half of your app sees it and half doesn't. One container reads the new setting from a file; another still has the old value in an environment variable. That isn't a bug. It follows from how each way of consuming configuration works. Knowing the create options, the consume options and the update rules lets you pick the right one on purpose.

## Creating ConfigMaps

```bash
kubectl create configmap app --from-literal=MODE=prod --from-literal=LOG_LEVEL=info
kubectl create configmap app-files --from-file=app.conf --from-file=settings=./config/settings.json
kubectl create configmap app-env --from-env-file=app.env
```

- `--from-literal=KEY=value` adds one key.
- `--from-file=path` adds a key named after the file, with the file's content as the value; `--from-file=newname=path` chooses the key name; `--from-file=dir/` adds every file in a folder.
- `--from-env-file=app.env` reads `KEY=value` lines, one key per line. It can't be combined with `--from-literal` or `--from-file` in the same command, so create a separate ConfigMap or merge the values into one env file.

## Creating Secrets

```bash
kubectl create secret generic db --from-literal=username=app --from-literal=password='S3cure-example'
kubectl create secret tls shop-tls --cert=tls.crt --key=tls.key
kubectl create secret docker-registry regcred --docker-server=registry.example.com \
  --docker-username=robot --docker-password='example-token'
```

`generic` takes the same `--from-*` options as a ConfigMap. `tls` creates a Secret of type `kubernetes.io/tls` with the keys `tls.crt` and `tls.key`. `docker-registry` creates the credentials a Pod uses in `imagePullSecrets` to pull from a private registry. Secret values are stored base64-encoded, which is an encoding, not encryption.

## Consuming as environment variables

One key at a time:

```yaml
env:
- name: MODE
  valueFrom:
    configMapKeyRef: {name: app, key: MODE}
- name: DB_PASSWORD
  valueFrom:
    secretKeyRef: {name: db, key: password}
```

Every key at once, with an optional prefix:

```yaml
envFrom:
- configMapRef: {name: app-env}
  prefix: CFG_
- secretRef: {name: db}
```

With `envFrom`, every key becomes a variable on current Kubernetes (relaxed variable names are GA since v1.34), so use a prefix to keep them apart from the app's own, or pick single keys with `configMapKeyRef`.

## Consuming as files

```yaml
volumes:
- name: config
  configMap:
    name: app-files
    items:
    - key: app.conf
      path: app.conf
- name: creds
  secret:
    secretName: db
    defaultMode: 0400
containers:
- name: app
  volumeMounts:
  - {name: config, mountPath: /etc/app}
  - {name: creds, mountPath: /etc/creds, readOnly: true}
```

Without `items`, every key becomes a file named after the key. With `items`, only the listed keys appear, at the paths you choose. `defaultMode` sets the file permissions. Mounting a volume at a folder hides whatever the image had in that folder; to place one file into an existing folder, use `subPath`.

## What happens when the data changes

| How it is consumed | Sees the change? |
|---|---|
| Environment variable (`env`, `envFrom`) | **No.** Values are fixed when the container starts |
| Mounted volume | **Yes, after a short delay** (the kubelet refreshes it periodically) |
| Mounted with `subPath` | **No** |

To push new values into environment variables, restart the Pods: `kubectl rollout restart deployment/web` creates new Pods that read the current values. Your app must also re-read a mounted file to use the new content.

## Immutable and optional

- `immutable: true` on a ConfigMap or Secret blocks any change to its data. It protects against accidental edits, and the kubelet stops watching it, which lightens the load on the API server in big clusters. To change it, create a new object with a new name and point the Pods at it.
- `optional: true` on a `configMapKeyRef`, `secretKeyRef`, `configMapRef` or volume lets the Pod start even when the object or key is missing. Without it, a missing env reference leaves the container in `CreateContainerConfigError`, and a missing volume leaves the Pod in `ContainerCreating` with a `FailedMount` event.

## Try it

1. Create `app` from two literals and `app-env` from an env file with `CFG=1` and `COLOR=blue`.
2. Run a Pod that reads `MODE` with `configMapKeyRef`, all of `app-env` with `envFrom` and the prefix `CFG_`, and mounts `app` at `/etc/app`.
3. `kubectl exec` into it: run `env | grep CFG_` and `ls /etc/app`.
4. Change `MODE` with `kubectl edit configmap app`. After a minute, `cat /etc/app/MODE` shows the new value, but `echo $MODE` still shows the old one.
5. Clean up: delete the Pod and both ConfigMaps.

## Exam tips

- Read whether the task wants a variable, all keys as variables, or files, and whether it names the key or the file path.
- `--from-env-file` can't be mixed with `--from-literal` in one command.
- A Pod stuck in `CreateContainerConfigError` usually points at a missing ConfigMap, Secret or key: check `kubectl describe pod`.
- To make running Pods pick up new variable values, use `kubectl rollout restart`.

## Key terms

- **configMapKeyRef / secretKeyRef**: take one key's value into one environment variable.
- **envFrom**: take every key of a ConfigMap or Secret as variables.
- **items**: choose which keys a volume shows, and their file paths.
- **Immutable**: a ConfigMap or Secret whose data can't be changed after creation.
