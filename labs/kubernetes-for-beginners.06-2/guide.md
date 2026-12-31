# Lab: Give the app persistent storage

**Goal:** run Postgres as a StatefulSet with a dynamically provisioned PersistentVolume, switch the API to store tasks in it, prove the data survives deleting the Pod and even the StatefulSet, and diagnose PersistentVolumeClaims stuck in `Pending`.

**Where and cost:** your `k8s-lab` Codespace and kind cluster, namespace `tasklist`. kind's `standard` StorageClass creates volumes in a folder on the node, so there is no cost beyond Codespace time. About 25 minutes.

## Before you start

Continue from the previous lab: `web`, `api` (reading `api-env`, `api-files` and `redis-auth`), Redis, the CronJob, the Gateway and the NetworkPolicies run in `tasklist`. If you stopped the Codespace, start the cluster with `docker start lab-control-plane lab-worker lab-worker2`.

## 1. The StorageClass

1. Look at how the cluster provides storage:

   ```bash
   kubectl get storageclass standard -o yaml | grep -E "provisioner|reclaimPolicy|volumeBindingMode|is-default-class"
   kubectl get pv
   ```

   The class is the default (`storageclass.kubernetes.io/is-default-class: "true"`), its provisioner is `rancher.io/local-path`, the reclaim policy is `Delete`, and the binding mode is `WaitForFirstConsumer`. `kubectl get pv` lists the volume Redis already uses, bound to `tasklist/data-redis-0`.

## 2. Postgres as a StatefulSet

2. Create the database password as a Secret (choose your own value):

   ```bash
   kubectl create secret generic postgres-auth --from-literal=POSTGRES_PASSWORD='pg-change-me-29x'
   ```

   Use only letters and digits in your own value: the password also goes into a connection URL, where characters such as `/`, `@` or `:` would break it.

3. Create `k8s/postgres/postgres.yaml`: a headless Service and a one-replica StatefulSet with a volume claim template. The official `postgres` image from version 18 keeps its data under `/var/lib/postgresql`, so the volume is mounted there:

   ```yaml
   apiVersion: v1
   kind: Service
   metadata:
     name: postgres
     labels:
       app.kubernetes.io/name: postgres
   spec:
     clusterIP: None
     selector:
       app.kubernetes.io/name: postgres
     ports:
     - name: postgres
       port: 5432
   ---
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
         containers:
         - name: postgres
           image: postgres:18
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
           - name: data
             mountPath: /var/lib/postgresql
           resources:
             requests:
               cpu: 100m
               memory: 128Mi
             limits:
               memory: 512Mi
     volumeClaimTemplates:
     - metadata:
         name: data
       spec:
         accessModes: ["ReadWriteOnce"]
         resources:
           requests:
             storage: 1Gi
   ```

4. The namespace denies incoming traffic by default (from the NetworkPolicy lab), so Postgres needs its own allow rule. Create `k8s/postgres/netpol.yaml`:

   ```yaml
   # Postgres accepts traffic only from the API Pods.
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: postgres-allow-api
   spec:
     podSelector:
       matchLabels:
         app.kubernetes.io/name: postgres
     policyTypes: ["Ingress"]
     ingress:
     - from:
       - podSelector:
           matchLabels:
             app.kubernetes.io/name: api
       ports:
       - port: 5432
   ```

   The API's egress policy must allow Postgres too. In `k8s/netpol/api-egress.yaml`, add a third rule under `egress`:

   ```yaml
     - to:
       - podSelector:
           matchLabels:
             app.kubernetes.io/name: postgres
       ports:
       - port: 5432
   ```

5. Apply and watch the claim and the volume appear:

   ```bash
   kubectl apply -f k8s/postgres/ -f k8s/netpol/api-egress.yaml
   kubectl rollout status statefulset/postgres
   kubectl get pvc data-postgres-0
   kubectl get pv
   ```

   `data-postgres-0` is `Bound` to a new volume named `pvc-<uid>` with capacity `1Gi`, access mode `RWO` and reclaim policy `Delete`. Nobody created that PV by hand: the provisioner made it when the Pod was scheduled.

## 3. Switch the API to Postgres

6. In `k8s/api/deployment.yaml`, add an `env` block to the `api` container, after `envFrom`. The API uses Postgres when `DATABASE_URL` is set. `$(POSTGRES_PASSWORD)` refers to the variable defined just above it, so the password comes from the Secret and never appears in the file:

   ```yaml
           env:
           - name: POSTGRES_PASSWORD
             valueFrom:
               secretKeyRef:
                 name: postgres-auth
                 key: POSTGRES_PASSWORD
           - name: DATABASE_URL
             value: "postgresql://tasklist:$(POSTGRES_PASSWORD)@postgres:5432/tasklist"
   ```

   ```bash
   kubectl apply -f k8s/api/deployment.yaml
   kubectl rollout status deployment/api
   curl -s localhost:30080/api/info; echo
   ```

   `info` now shows `"storage":"PostgresStore"`. The task list starts empty: this is a new database.

7. Add a few tasks:

   ```bash
   for t in "Back up the database" "Test a restore" "Write the runbook"; do
     curl -s -X POST -H 'Content-Type: application/json' -d "{\"title\":\"$t\"}" localhost:30080/api/tasks; echo
   done
   ```

## 4. The data outlives Pods and the StatefulSet

8. Delete the database Pod, wait for its replacement and read the tasks:

   ```bash
   kubectl delete pod postgres-0 --interactive=false
   kubectl wait --for=create pod/postgres-0 --timeout=60s
   kubectl wait --for=condition=Ready pod/postgres-0 --timeout=120s
   sleep 5
   curl -s localhost:30080/api/tasks; echo
   ```

   The three tasks are still there.

9. Now delete the whole StatefulSet, check that the claim stays, and create the StatefulSet again:

   ```bash
   kubectl delete statefulset postgres --interactive=false
   kubectl get pvc data-postgres-0
   kubectl apply -f k8s/postgres/postgres.yaml
   sleep 3
   kubectl wait --for=condition=Ready pod/postgres-0 --timeout=120s
   sleep 5
   curl -s localhost:30080/api/tasks; echo
   ```

   The claim is still `Bound` after the StatefulSet is gone: by default a StatefulSet keeps the claims its template created. The new `postgres-0` mounts the same claim, and the tasks are back. To see where the data really lives, look on the node that runs the Pod:

   ```bash
   NODE=$(kubectl get pod postgres-0 -o jsonpath='{.spec.nodeName}')
   docker exec $NODE ls /var/local-path-provisioner
   ```

   You see a folder per volume, such as `pvc-..._tasklist_data-postgres-0`. Because the data is on one node's disk, this kind of volume ties the Pod to that node; cloud CSI drivers attach network disks instead.

## 5. Claims stuck in Pending

10. Create `k8s/pvc-test.yaml`, a claim for a StorageClass that doesn't exist:

    ```yaml
    apiVersion: v1
    kind: PersistentVolumeClaim
    metadata:
      name: fast-data
    spec:
      storageClassName: fast-ssd
      accessModes: ["ReadWriteOnce"]
      resources:
        requests:
          storage: 1Gi
    ```

    ```bash
    kubectl apply -f k8s/pvc-test.yaml
    kubectl get pvc fast-data
    kubectl describe pvc fast-data | tail -3
    ```

    It stays `Pending`, and the events say `storageclass.storage.k8s.io "fast-ssd" not found`.

11. Now change `storageClassName` to `standard`, delete and re-create the claim, and check again:

    ```bash
    kubectl delete -f k8s/pvc-test.yaml --interactive=false
    sed -i 's/fast-ssd/standard/' k8s/pvc-test.yaml
    kubectl apply -f k8s/pvc-test.yaml
    kubectl describe pvc fast-data | tail -3
    ```

    It is still `Pending`, but for a different, harmless reason: `waiting for first consumer to be created before binding`. With `WaitForFirstConsumer` the volume is created only when a Pod uses the claim, so it lands where that Pod runs. The three usual causes of a `Pending` claim are a missing or wrong StorageClass (or no default class), no matching volume for a claim without a provisioner, and simply waiting for its first Pod.

12. Commit (the Secrets are not in files, on purpose):

    ```bash
    git add k8s/postgres k8s/api k8s/netpol && git commit -m "Postgres with persistent storage" && git push
    ```

## Check your work

- `kubectl get pvc data-postgres-0` shows `Bound` to a dynamically provisioned PV.
- `curl -s localhost:30080/api/info` shows `PostgresStore`, and your tasks survived deleting `postgres-0` and the whole StatefulSet.
- You can name the reason for each `Pending` claim you created.

## Clean up

Delete the test claim. Keep Postgres, its claim and everything else:

```bash
kubectl delete -f k8s/pvc-test.yaml --interactive=false
rm k8s/pvc-test.yaml
```

If you recreate the cluster later, create the `redis-auth` and `postgres-auth` Secrets again before applying `k8s/`. Stop the Codespace when you take a break; the cluster comes back with `docker start lab-control-plane lab-worker lab-worker2`.
