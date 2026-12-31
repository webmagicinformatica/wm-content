# Lab: Configure the app with ConfigMaps and Secrets

**Goal:** move the API's settings out of the manifest into ConfigMaps, protect Redis with a password kept in a Secret, consume them as environment variables and as a mounted file, see how each reacts to a change, roll the Deployment automatically when config changes, and make a ConfigMap immutable.

**Where and cost:** your `k8s-lab` Codespace and kind cluster, namespace `tasklist`. No cost beyond Codespace time. About 25 minutes.

## Before you start

Continue from the previous lab: `web`, `api` (v2), the `redis` StatefulSet, the CronJob, the Gateway and the NetworkPolicies run in `tasklist`. If you stopped the Codespace, start the cluster with `docker start lab-control-plane lab-worker lab-worker2`.

## 1. ConfigMaps for settings

1. Create `k8s/api/config.yaml` with two ConfigMaps: `api-env` holds values the API reads as environment variables, and `api-files` holds a whole settings file:

   ```yaml
   apiVersion: v1
   kind: ConfigMap
   metadata:
     name: api-env
     labels:
       app.kubernetes.io/name: api
   data:
     REDIS_HOST: redis
     TASKLIST_BANNER: "Welcome to Tasklist"
   ---
   apiVersion: v1
   kind: ConfigMap
   metadata:
     name: api-files
     labels:
       app.kubernetes.io/name: api
   data:
     settings.ini: |
       [tasks]
       max_title_length = 120
       page_size = 50
   ```

## 2. A Secret for the Redis password

2. Create the Secret with kubectl, so the password never lands in a file in your repository. Choose your own password instead of the example:

   ```bash
   kubectl create secret generic redis-auth --from-literal=REDIS_PASSWORD='change-me-7f3k'
   kubectl get secret redis-auth -o yaml
   ```

   The output shows `type: Opaque` and `REDIS_PASSWORD:` followed by a base64 string.

3. Decode it, to see why base64 is not protection:

   ```bash
   kubectl get secret redis-auth -o jsonpath='{.data.REDIS_PASSWORD}' | base64 -d; echo
   ```

   It prints the password. Anyone allowed to read Secrets in the namespace can do the same, which is why access to Secrets is limited with RBAC, why clusters encrypt Secrets at rest in etcd, and why many teams keep the real values in an external secret store. Never commit a Secret manifest with real values to Git.

## 3. Use them in Redis and the API

4. Make Redis require the password. In `k8s/redis/redis.yaml`, change the `redis` container's `args` and add an `env` entry that reads the Secret. Kubernetes replaces `$(REDIS_PASSWORD)` in `args` with the variable's value:

   ```yaml
           args: ["--appendonly", "yes", "--requirepass", "$(REDIS_PASSWORD)"]
           env:
           - name: REDIS_PASSWORD
             valueFrom:
               secretKeyRef:
                 name: redis-auth
                 key: REDIS_PASSWORD
   ```

5. In `k8s/api/deployment.yaml`, replace the container's `env` block (the one setting `REDIS_HOST`) with `envFrom` and a volume mount, add a `volumes` entry at the Pod level, and add an annotation to the Pod template that you will use later. The relevant parts of the template look like this:

   ```yaml
     template:
       metadata:
         labels:
           app.kubernetes.io/name: api
           app.kubernetes.io/part-of: tasklist
           app.kubernetes.io/version: v2
           tier: backend
         annotations:
           tasklist.example.com/config-hash: "none"
       spec:
         containers:
         - name: api
           image: tasklist-api:v2
           ports:
           - name: http
             containerPort: 8080
           envFrom:
           - configMapRef:
               name: api-env
           - secretRef:
               name: redis-auth
           volumeMounts:
           - name: config
             mountPath: /etc/tasklist
             readOnly: true
           startupProbe:
             httpGet:
               path: /healthz
               port: http
             periodSeconds: 2
             failureThreshold: 30
           readinessProbe:
             httpGet:
               path: /readyz
               port: http
             periodSeconds: 5
             failureThreshold: 2
           livenessProbe:
             httpGet:
               path: /healthz
               port: http
             periodSeconds: 10
             failureThreshold: 3
           resources:
             requests:
               cpu: 100m
               memory: 128Mi
             limits:
               cpu: 500m
               memory: 256Mi
         volumes:
         - name: config
           configMap:
             name: api-files
   ```

   `envFrom` turns every key of `api-env` and `redis-auth` into an environment variable. The `config` volume puts each key of `api-files` into a file under `/etc/tasklist`.

6. Apply everything and wait:

   ```bash
   kubectl apply -f k8s/api/config.yaml -f k8s/redis/redis.yaml -f k8s/api/deployment.yaml
   kubectl rollout status statefulset/redis
   kubectl rollout status deployment/api
   curl -s localhost:30080/api/tasks; echo
   ```

   Both roll out and the app answers. Your tasks from earlier are still there: they are in the Redis volume.

7. Look inside an API Pod. The command picks the newest one, because old Pods can still be `Terminating` for up to 30 seconds after a rollout:

   ```bash
   POD=$(kubectl get pods -l app.kubernetes.io/name=api --sort-by=.metadata.creationTimestamp -o jsonpath='{.items[-1:].metadata.name}')
   kubectl exec $POD -c api -- printenv REDIS_HOST TASKLIST_BANNER
   kubectl exec $POD -c api -- cat /etc/tasklist/settings.ini
   kubectl exec redis-0 -- redis-cli PING
   ```

   You see `redis` and `Welcome to Tasklist`, then the settings file. `redis-cli PING` without a password now answers `NOAUTH Authentication required.`: Redis is protected, and the API authenticates with the value from the Secret.

## 4. What happens when config changes

8. Change both ConfigMaps in `k8s/api/config.yaml`: set `TASKLIST_BANNER` to `"Tasklist, now configurable"` and `page_size` to `25`. Apply, then check the same Pod over about a minute:

   ```bash
   kubectl apply -f k8s/api/config.yaml
   kubectl exec $POD -c api -- printenv TASKLIST_BANNER
   sleep 90
   kubectl exec $POD -c api -- cat /etc/tasklist/settings.ini
   kubectl exec $POD -c api -- printenv TASKLIST_BANNER
   ```

   The mounted file changes on its own, typically within a minute (the kubelet refreshes ConfigMap volumes periodically). The environment variable still shows the old banner: environment variables are set only when a container starts. (Files mounted with `subPath` don't update either.)

9. Restart the Pods to pick up the new environment:

   ```bash
   kubectl rollout restart deployment/api
   kubectl rollout status deployment/api
   POD=$(kubectl get pods -l app.kubernetes.io/name=api --sort-by=.metadata.creationTimestamp -o jsonpath='{.items[-1:].metadata.name}')
   kubectl exec $POD -c api -- printenv TASKLIST_BANNER
   ```

   It now prints `Tasklist, now configurable`.

## 5. Roll out automatically when config changes

10. A config change doesn't change the Pod template, so it doesn't start a rollout. A common fix is a hash of the config in a Pod template annotation: when the config changes, the hash changes, and so does the template. Set it from the file and apply:

    ```bash
    HASH=$(sha256sum k8s/api/config.yaml | cut -c1-16)
    sed -i "s/tasklist.example.com\/config-hash: .*/tasklist.example.com\/config-hash: \"$HASH\"/" k8s/api/deployment.yaml
    grep config-hash k8s/api/deployment.yaml
    kubectl apply -f k8s/api/deployment.yaml
    kubectl rollout status deployment/api
    ```

    Change the banner once more, run the same three commands from `HASH=` to `kubectl apply` again (with `kubectl apply -f k8s/api/config.yaml` first), and a new rollout starts by itself. Helm charts usually do this for you with a checksum annotation.

## 6. An immutable ConfigMap

11. Create a ConfigMap that can't be changed, then try to change it:

    ```bash
    kubectl create configmap release-info --from-literal=RELEASE=2026-12 --dry-run=client -o yaml \
      | sed 's/^kind: ConfigMap/kind: ConfigMap\nimmutable: true/' | kubectl apply -f -
    kubectl patch configmap release-info -p '{"data":{"RELEASE":"2027-01"}}'
    ```

    The patch fails with ``field is immutable when `immutable` is set``. To change an immutable ConfigMap you create a new one with a new name (for example `release-info-2027-01`) and point the Deployment at it, which also triggers a rollout. Immutable ConfigMaps and Secrets also save the API server work, because kubelets don't need to watch them.

12. Commit (the Secret is not in a file, on purpose):

    ```bash
    git add k8s && git commit -m "ConfigMaps, Secret and Redis password" && git push
    ```

## Check your work

- The API gets `REDIS_HOST` and `TASKLIST_BANNER` from `api-env`, its password from `redis-auth`, and `/etc/tasklist/settings.ini` from `api-files`; no setting is baked into the image.
- `redis-cli PING` without a password is refused, and the app still works.
- Changing `config.yaml` and updating the hash annotation starts a rollout.

## Clean up

Delete the test ConfigMap. Keep the other ConfigMaps, the Secret and the rest:

```bash
kubectl delete configmap release-info --interactive=false
```

If you recreate the cluster later, create the `redis-auth` Secret again with the same command before applying `k8s/`. Stop the Codespace when you take a break; the cluster comes back with `docker start lab-control-plane lab-worker lab-worker2`.
