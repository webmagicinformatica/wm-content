# Lab: RBAC, a service account and a restricted namespace

**Goal:** give a deploy pipeline a service account that can manage Deployments and Services but can't read Secrets, use its short-lived token from a separate kubeconfig context, and make the `tasklist` namespace enforce the `restricted` Pod Security Standard with the whole app still running.

**Where and cost:** your `k8s-lab` Codespace and kind cluster, namespace `tasklist`. No cost beyond Codespace time. About 30 minutes.

## Before you start

Continue from the previous lab: the Tasklist app (web, API with its HPA and PDB, Redis, Postgres and the `clear-done` CronJob) runs in `tasklist`. If you stopped the Codespace, start the cluster with `docker start lab-control-plane lab-worker lab-worker2`.

## 1. A service account for a deploy pipeline

1. Create `k8s/rbac-deployer.yaml`: a ServiceAccount, a Role that allows only what a deploy step needs, and a RoleBinding that joins them. There is no rule for Secrets, so the account gets no access to them:

   ```yaml
   apiVersion: v1
   kind: ServiceAccount
   metadata:
     name: deployer
   ---
   apiVersion: rbac.authorization.k8s.io/v1
   kind: Role
   metadata:
     name: deployer
   rules:
   - apiGroups: ["apps"]
     resources: ["deployments"]
     verbs: ["get", "list", "watch", "create", "update", "patch", "delete"]
   - apiGroups: ["apps"]
     resources: ["replicasets"]
     verbs: ["get", "list", "watch"]
   - apiGroups: [""]
     resources: ["services"]
     verbs: ["get", "list", "watch", "create", "update", "patch", "delete"]
   - apiGroups: [""]
     resources: ["pods"]
     verbs: ["get", "list", "watch"]
   ---
   apiVersion: rbac.authorization.k8s.io/v1
   kind: RoleBinding
   metadata:
     name: deployer
   subjects:
   - kind: ServiceAccount
     name: deployer
     namespace: tasklist
   roleRef:
     apiGroup: rbac.authorization.k8s.io
     kind: Role
     name: deployer
   ```

   ```bash
   kubectl apply -f k8s/rbac-deployer.yaml
   ```

2. Ask the API server what the account may do, without logging in as it:

   ```bash
   SA=system:serviceaccount:tasklist:deployer
   kubectl auth can-i patch deployments --as=$SA
   kubectl auth can-i create services --as=$SA
   kubectl auth can-i list secrets --as=$SA
   kubectl auth can-i create pods --as=$SA
   kubectl auth can-i delete deployments -n kube-system --as=$SA
   ```

   The answers are `yes`, `yes`, `no`, `no`, `no`. A Role is limited to its namespace, and RBAC has only allow rules: anything not listed is denied.

## 2. Use the account's short-lived token

3. Request a token that expires in one hour, and add a context that uses it:

   ```bash
   TOKEN=$(kubectl create token deployer --duration=1h)
   kubectl config set-credentials deployer --token="$TOKEN"
   kubectl config set-context deployer --cluster=kind-lab --user=deployer --namespace=tasklist
   kubectl --context deployer auth whoami
   ```

   `auth whoami` shows `system:serviceaccount:tasklist:deployer`. The token is not stored in any Secret in the cluster; it simply stops working when it expires. A real pipeline would request a fresh token for each run, or better, use its platform's workload identity.

4. Try allowed and forbidden actions:

   ```bash
   kubectl --context deployer get deployments
   kubectl --context deployer rollout restart deployment/web
   kubectl --context deployer rollout status deployment/web
   kubectl --context deployer get secrets
   kubectl --context deployer delete pvc data-postgres-0 --interactive=false
   ```

   The first three work. The last two fail with `Forbidden`, for example `User "system:serviceaccount:tasklist:deployer" cannot list resource "secrets" in API group "" in the namespace "tasklist"`. The message names the user, verb, resource and namespace, which is what you need to fix a Role.

## 3. Pod Security in warn mode

5. Label the namespace to warn about anything that breaks the `restricted` standard, then trigger a check:

   ```bash
   kubectl label ns tasklist pod-security.kubernetes.io/warn=restricted pod-security.kubernetes.io/warn-version=latest
   kubectl rollout restart deployment/api
   ```

   The restart works, but prints a warning: `would violate PodSecurity "restricted:latest"`, followed by four problems with the `api` container: `allowPrivilegeEscalation != false`, `unrestricted capabilities`, `runAsNonRoot != true` and `seccompProfile`.

6. Ask what enforce mode would do, without changing anything:

   ```bash
   kubectl label --dry-run=server --overwrite ns tasklist pod-security.kubernetes.io/enforce=restricted
   ```

   The warnings list existing Pods that would violate it: every Pod of the app. Enforce mode never deletes running Pods, but it would refuse every new one, so the next rollout or restart would fail.

## 4. Harden the manifests

7. Add a Pod-level and a container-level `securityContext` to each workload, and give each container writable `emptyDir` folders for the paths it writes to, because the root filesystem becomes read-only. In `k8s/api/deployment.yaml`, under the Pod template's `spec:`:

   ```yaml
         securityContext:
           runAsNonRoot: true
           seccompProfile:
             type: RuntimeDefault
   ```

   In the `api` container, just below `image:`:

   ```yaml
           securityContext:
             allowPrivilegeEscalation: false
             readOnlyRootFilesystem: true
             capabilities:
               drop: ["ALL"]
   ```

   Add a mount to the container's `volumeMounts` and a volume to the Pod's `volumes`:

   ```yaml
           volumeMounts:
           - name: tmp
             mountPath: /tmp
   ```

   ```yaml
         volumes:
         - name: tmp
           emptyDir: {}
   ```

8. Do the same for the other workloads:

   - `k8s/web/web.yaml`: the same two blocks and a `/tmp` `emptyDir`; nginx writes its PID file and temporary files there. The image already runs as user `101`.
   - `k8s/batch/clear-done-cronjob.yaml`: the same two blocks in the Job's Pod template (indented two more spaces); it writes nothing, so it needs no `emptyDir`.
   - `k8s/redis/redis.yaml` and `k8s/postgres/postgres.yaml`: the official images start as `root` and switch user in their entrypoint, which `runAsNonRoot` doesn't allow. Run them directly as the image's own user, `999`, by using this Pod-level block instead:

     ```yaml
           securityContext:
             runAsNonRoot: true
             runAsUser: 999
             runAsGroup: 999
             seccompProfile:
               type: RuntimeDefault
     ```

     Redis needs a `/tmp` `emptyDir`. Postgres needs two: `/tmp` and `/var/run/postgresql`, where it creates its socket. Their data folders already belong to user `999`, because the entrypoints set that up on first start.

   For reference, the complete hardened Postgres StatefulSet looks like this:

   ```yaml
   apiVersion: apps/v1
   kind: StatefulSet
   metadata:
     name: postgres
     labels:
       app.kubernetes.io/name: postgres
       app.kubernetes.io/part-of: tasklist
   spec:
     serviceName: postgres
     replicas: 1
     selector:
       matchLabels:
         app.kubernetes.io/name: postgres
     template:
       metadata:
         labels:
           app.kubernetes.io/name: postgres
           app.kubernetes.io/part-of: tasklist
       spec:
         securityContext:
           runAsNonRoot: true
           runAsUser: 999
           runAsGroup: 999
           seccompProfile:
             type: RuntimeDefault
         containers:
         - name: postgres
           image: postgres:18
           securityContext:
             allowPrivilegeEscalation: false
             readOnlyRootFilesystem: true
             capabilities:
               drop: ["ALL"]
           ports:
           - name: postgres
             containerPort: 5432
           env:
           - name: POSTGRES_USER
             value: tasklist
           - name: POSTGRES_DB
             value: tasklist
           - name: POSTGRES_PASSWORD
             valueFrom:
               secretKeyRef:
                 name: postgres-auth
                 key: POSTGRES_PASSWORD
           readinessProbe:
             exec:
               command: ["pg_isready", "-U", "tasklist", "-d", "tasklist"]
             periodSeconds: 5
           volumeMounts:
           - name: tmp
             mountPath: /tmp
           - name: run
             mountPath: /var/run/postgresql
           - name: data
             mountPath: /var/lib/postgresql
           resources:
             requests:
               cpu: 100m
               memory: 128Mi
             limits:
               memory: 512Mi
         volumes:
         - name: tmp
           emptyDir: {}
         - name: run
           emptyDir: {}
     volumeClaimTemplates:
     - metadata:
         name: data
       spec:
         accessModes: ["ReadWriteOnce"]
         resources:
           requests:
             storage: 1Gi
   ```

9. Apply everything and check that no warning appears and the app still works:

   ```bash
   kubectl apply -f k8s/api/deployment.yaml -f k8s/web/web.yaml -f k8s/redis/redis.yaml \
     -f k8s/postgres/postgres.yaml -f k8s/batch/clear-done-cronjob.yaml
   kubectl rollout status deployment/api
   kubectl rollout status deployment/web
   kubectl rollout status statefulset/redis
   kubectl rollout status statefulset/postgres
   kubectl get pods
   curl -s localhost:30080/api/tasks; echo
   ```

   Every Pod is `Running` and ready, and your tasks are still there. If a Pod is in `CrashLoopBackOff`, `kubectl logs` usually shows `Read-only file system` with the path that still needs an `emptyDir`.

## 5. Enforce and test

10. Switch on enforce mode, then try to create a privileged Pod:

    ```bash
    kubectl delete pods --field-selector=status.phase==Succeeded --interactive=false
    kubectl label ns tasklist pod-security.kubernetes.io/enforce=restricted pod-security.kubernetes.io/enforce-version=latest
    kubectl run priv --image=busybox:1.37 --privileged -- sleep 3600
    ```

    The first command removes finished Pods left by the CronJob's runs from before the hardening, which would otherwise trigger warnings. The label is then accepted without warnings, because every Pod now complies. The Pod is refused: `pods "priv" is forbidden: violates PodSecurity "restricted:latest"`, listing `privileged` and the other missing settings. Nothing was created.

11. Commit:

    ```bash
    git add k8s && git commit -m "RBAC deployer and restricted Pod Security" && git push
    ```

## Check your work

- `kubectl auth can-i patch deployments --as=system:serviceaccount:tasklist:deployer` says `yes`, and `kubectl --context deployer get secrets` is `Forbidden`.
- `kubectl get ns tasklist --show-labels` shows `pod-security.kubernetes.io/enforce=restricted`.
- Every Pod in `tasklist` is running under the hardened manifests, and the privileged Pod was refused.

## Clean up

Keep the namespace labels, the hardened manifests and the `deployer` service account. Remove the context with the token, which expires within the hour anyway:

```bash
kubectl config delete-context deployer
kubectl config delete-user deployer
```

From now on, any Pod you add to `tasklist`, including test Pods, must meet the `restricted` standard. Stop the Codespace when you take a break; the cluster comes back with `docker start lab-control-plane lab-worker lab-worker2`, or you can recreate it from `kind/cluster.yaml`.
