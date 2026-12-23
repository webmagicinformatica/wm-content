# Lab: Enforce restricted Pod Security and fix a workload to pass it

## Goal

Label a `prod` namespace so Pod Security Admission enforces the `restricted` profile, watch an insecure deployment get warned and blocked, and fix its `securityContext` until its pods are admitted. Then check from inside the container that it runs as a non-root user, has no capabilities and cannot write to its root filesystem.

## Where and cost

- **Where**: your two-node practice cluster. Run every command on cp1 (`multipass shell cp1`).
- **Time**: about 35 minutes.
- **Cost**: free; it runs on your own computer.

## Before you start

- Both nodes are Ready.
- Pod Security Admission is built into the API server; there is nothing to install. It is configured with namespace labels: `enforce` rejects pods that break the profile, `warn` shows warnings to the user, `audit` records violations in the audit log.

## Label the namespace

1. Create `prod` and label it for all three modes at the `restricted` level, using the latest version of the standard:

   ```bash
   kubectl create namespace prod
   kubectl label namespace prod \
     pod-security.kubernetes.io/enforce=restricted \
     pod-security.kubernetes.io/enforce-version=latest \
     pod-security.kubernetes.io/warn=restricted \
     pod-security.kubernetes.io/audit=restricted
   kubectl get namespace prod --show-labels
   ```

   The labels column shows the four `pod-security.kubernetes.io` labels.

## Try the insecure deployment

2. Save this as `web-insecure.yaml`. It runs nginx as root, privileged:

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: web
     namespace: prod
   spec:
     replicas: 1
     selector:
       matchLabels:
         app: web
     template:
       metadata:
         labels:
           app: web
       spec:
         containers:
         - name: web
           image: nginx
           ports:
           - containerPort: 80
           securityContext:
             privileged: true
   ```

3. Apply it:

   ```bash
   kubectl apply -f web-insecure.yaml
   ```

   The deployment is created, but kubectl prints a warning: `would violate PodSecurity "restricted:latest"`, followed by each problem: `privileged`, `allowPrivilegeEscalation != false`, `unrestricted capabilities` (must drop `ALL`), `runAsNonRoot != true`, and `seccompProfile` (must be `RuntimeDefault` or `Localhost`). Read each one: it names the field to fix.

4. Check whether pods exist:

   ```bash
   kubectl -n prod get deployment,pods
   kubectl -n prod describe replicaset -l app=web | tail -5
   ```

   The deployment shows `0/1` ready and there are no pods. The ReplicaSet's events show `FailedCreate` with `forbidden: violates PodSecurity "restricted:latest"`. Enforcement happens when the pod is created, so the Deployment object itself is accepted; that's why the warning mode matters, because it tells you at `apply` time.

## Fix the deployment

5. The standard nginx image needs root to bind port 80 and write its cache, so switch to the unprivileged nginx image, which listens on 8080 as user 101. Save this as `web-fixed.yaml`:

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: web
     namespace: prod
   spec:
     replicas: 1
     selector:
       matchLabels:
         app: web
     template:
       metadata:
         labels:
           app: web
       spec:
         securityContext:
           runAsNonRoot: true
           runAsUser: 101
           runAsGroup: 101
           seccompProfile:
             type: RuntimeDefault
         containers:
         - name: web
           image: nginxinc/nginx-unprivileged:1.27
           ports:
           - containerPort: 8080
           securityContext:
             allowPrivilegeEscalation: false
             readOnlyRootFilesystem: true
             capabilities:
               drop: ["ALL"]
           volumeMounts:
           - name: tmp
             mountPath: /tmp
         volumes:
         - name: tmp
           emptyDir: {}
   ```

   What each part does:

   | Field | Why |
   |---|---|
   | `runAsNonRoot: true`, `runAsUser: 101` | The kubelet refuses to start the container as root. |
   | `seccompProfile: RuntimeDefault` | Applies the runtime's default system call filter. |
   | `allowPrivilegeEscalation: false` | Blocks setuid programs from gaining more privileges. |
   | `capabilities.drop: ["ALL"]` | Removes every Linux capability. |
   | `readOnlyRootFilesystem: true` | Not required by `restricted`, but makes the container immutable. |
   | `emptyDir` at `/tmp` | The one writable place nginx needs for its pid file and temporary files. |

6. Apply it and watch the rollout:

   ```bash
   kubectl apply -f web-fixed.yaml
   kubectl -n prod rollout status deployment/web
   kubectl -n prod get pods
   ```

   This time there is no warning, the rollout finishes and the pod is `Running`. If a pod crashes, `kubectl -n prod logs deploy/web` names the path nginx couldn't write; mount an `emptyDir` there.

## Check inside the container

7. Check the user, capabilities and filesystem:

   ```bash
   kubectl -n prod exec deploy/web -- id
   kubectl -n prod exec deploy/web -- grep CapEff /proc/1/status
   kubectl -n prod exec deploy/web -- touch /test-file
   kubectl -n prod exec deploy/web -- touch /tmp/test-file
   ```

   - `id` prints `uid=101(nginx) gid=101(nginx)`.
   - `CapEff` is all zeros: no effective capabilities.
   - Writing to `/` fails with `Read-only file system`.
   - Writing to `/tmp` works, because it is the `emptyDir` volume.

8. Check the app still serves pages, from a throwaway pod in the `default` namespace (which has no Pod Security labels):

   ```bash
   POD_IP=$(kubectl -n prod get pod -l app=web -o jsonpath='{.items[0].status.podIP}')
   kubectl run web-test --image=busybox:1.36 --rm -it --restart=Never -- wget -qO- http://$POD_IP:8080 | grep title
   ```

   It prints `<title>Welcome to nginx</title>`.

## Check your work

- `kubectl apply -f web-fixed.yaml` prints no warnings and the pod in `prod` is `Running`.
- `id` shows a non-root user (uid 101).
- `touch /test-file` fails with `Read-only file system`.

## Clean up

Delete the namespace; the deployment goes with it.

```bash
kubectl delete namespace prod
rm -f web-insecure.yaml web-fixed.yaml
```
