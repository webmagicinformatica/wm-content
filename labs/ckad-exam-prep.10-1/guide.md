# Lab: Configure an app with ConfigMaps and Secrets every way

**Goal:** create ConfigMaps from a literal, a file and an env file, and a Secret; feed them to an app as single variables, as a prefixed set of variables and as mounted files; then change the configuration and see which of those ways picks up the change by itself.

**Where and cost:** your own computer, on the kind cluster from lab 01-1. Free. About 20 minutes.

**Before you start:** continue on the `ckad` kind cluster from lab 01-1. Then:

```bash
mkdir -p ~/ckad/lab10 && cd ~/ckad/lab10
k create namespace config-lab
k config set-context --current --namespace=config-lab
```

The app runs as a one-replica Deployment rather than a bare Pod, so that Step 4 can restart it with one command.

## Step 1: Create the ConfigMaps and the Secret

1. Write the two input files:

   ```bash
   printf 'log_level=info\ncache_size=64\n' > app.conf
   printf 'COLOR=blue\nREGION=example-west\n' > app.env
   ```

2. Create the ConfigMaps. `--from-env-file` cannot be combined with `--from-literal` or `--from-file` in one command, so the literal and the file go into `app-config`, and the env file gets its own ConfigMap:

   ```bash
   k create configmap app-config --from-literal=MODE=dev --from-file=app.conf
   k create configmap app-env --from-env-file=app.env
   k describe configmap app-config app-env
   ```

   `app-config` has two keys: `MODE` and `app.conf` (the whole file is the value). `app-env` has one key per line of the env file: `COLOR` and `REGION`.

3. Create the Secret. The value here is a placeholder for practice, not a real password:

   ```bash
   k create secret generic db-secret --from-literal=DB_PASSWORD=practice-only-pass
   k get secret db-secret -o jsonpath='{.data.DB_PASSWORD}{"\n"}'
   ```

   You see the value base64-encoded. Base64 is an encoding, not encryption: anyone who can read the Secret can decode it with `base64 -d`.

## Step 2 and Step 3: The app, with variables and mounted files

Save as `app.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: cfg-app
spec:
  replicas: 1
  selector:
    matchLabels: {app: cfg-app}
  template:
    metadata:
      labels: {app: cfg-app}
    spec:
      containers:
      - name: app
        image: busybox:1.37
        command: ["sleep", "86400"]
        env:
        - name: MODE
          valueFrom:
            configMapKeyRef:
              name: app-config
              key: MODE
        - name: DB_PASSWORD
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: DB_PASSWORD
        envFrom:
        - prefix: CFG_
          configMapRef:
            name: app-env
        volumeMounts:
        - name: conf
          mountPath: /etc/app
        - name: secret
          mountPath: /etc/secret
          readOnly: true
      volumes:
      - name: conf
        configMap:
          name: app-config
          items:
          - key: app.conf
            path: app.conf
      - name: secret
        secret:
          secretName: db-secret
          defaultMode: 0400
```

- `configMapKeyRef` and `secretKeyRef` pick one key each.
- `envFrom` with `prefix: CFG_` turns every key of `app-env` into a variable: `CFG_COLOR` and `CFG_REGION`.
- `items` mounts only the `app.conf` key, as the file `/etc/app/app.conf`. Without `items`, `MODE` would appear as a file too.
- The Secret volume is read-only, and `defaultMode: 0400` makes each file readable by its owner only.

```bash
k apply -f app.yaml
k rollout status deployment/cfg-app
```

Check what the container sees:

```bash
k exec deploy/cfg-app -- sh -c 'env | grep -E "^(MODE|CFG_|DB_)" | sort'
k exec deploy/cfg-app -- cat /etc/app/app.conf
k exec deploy/cfg-app -- ls -lL /etc/secret
```

- The variables are `CFG_COLOR=blue`, `CFG_REGION=example-west`, `DB_PASSWORD=practice-only-pass` and `MODE=dev`.
- The file shows `log_level=info` and `cache_size=64`.
- `/etc/secret/DB_PASSWORD` has the permissions `-r--------`. (`-L` follows the symbolic links Kubernetes uses for mounted keys.)

## Step 4: Change the ConfigMap and compare

1. Change both keys of `app-config` by regenerating it and applying over the old one:

   ```bash
   printf 'log_level=debug\ncache_size=64\n' > app.conf
   k create configmap app-config --from-literal=MODE=prod --from-file=app.conf $do | k apply -f -
   ```

   kubectl may warn about a missing `last-applied-configuration` annotation, because the ConfigMap was first made with `create`. That warning is harmless; the update goes through.

2. Wait about a minute (the kubelet refreshes mounted ConfigMaps periodically), then look again:

   ```bash
   k exec deploy/cfg-app -- cat /etc/app/app.conf
   k exec deploy/cfg-app -- sh -c 'echo MODE=$MODE'
   ```

   The file now says `log_level=debug`, but the variable still says `MODE=dev`. Environment variables are set once, when the container starts. (A key mounted with `subPath` would not update either.)

3. Restart the Deployment so new Pods read the new values:

   ```bash
   k rollout restart deployment/cfg-app
   k rollout status deployment/cfg-app
   k exec deploy/cfg-app -- sh -c 'echo MODE=$MODE; cat /etc/app/app.conf'
   ```

   Now both match: `MODE=prod` and `log_level=debug`.

## Check your work

- `kubectl exec` showed `MODE`, the two `CFG_` variables, `DB_PASSWORD`, the mounted `app.conf` and the 0400 Secret file.
- The mounted file changed after the edit while the variable did not.
- After the restart, the variable shows `MODE=prod`.

## Clean up

```bash
k delete deployment cfg-app
k delete configmap app-config app-env
k delete secret db-secret
k delete namespace config-lab
k config set-context --current --namespace=default
```

Keep the `ckad` cluster for the next lab.
