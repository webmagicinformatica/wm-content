# Lab: Roll out, roll back and configure an application

**Goal**

Run a Deployment with a safe rolling-update strategy, update it, break it with a bad image, and roll it back to a chosen revision. Then configure it from a ConfigMap and a Secret, add a readiness probe, and run a log-agent DaemonSet on every node, the control plane included.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 30 minutes.
- **Cost:** free.

**Before you start**

- All three nodes are `Ready`.
- Work in a folder on `cp1`: `mkdir -p ~/lab07 && cd ~/lab07`.

## Create the Deployment

1. Generate the manifest, then add the strategy:

   ```bash
   kubectl create deployment api --image=nginx:1.27 --replicas=4 \
     --dry-run=client -o yaml > api.yaml
   ```

2. Open `api.yaml` in vim and add a `strategy` block under `spec`, at the same level as `replicas`:

   ```yaml
   spec:
     replicas: 4
     strategy:
       type: RollingUpdate
       rollingUpdate:
         maxSurge: 1
         maxUnavailable: 0
   ```

   With `maxUnavailable: 0`, a rollout never drops below four ready Pods; with `maxSurge: 1`, it adds one new Pod at a time.

3. Apply it and record why:

   ```bash
   kubectl apply -f api.yaml
   kubectl annotate deployment api kubernetes.io/change-cause="initial release nginx 1.27"
   kubectl rollout status deployment api
   ```

   It ends with `deployment "api" successfully rolled out`.

## Update, then break it

1. Move to nginx 1.28 and watch the rollout:

   ```bash
   kubectl set image deployment api nginx=nginx:1.28
   kubectl annotate deployment api kubernetes.io/change-cause="update to nginx 1.28" --overwrite
   kubectl rollout status deployment api
   ```

   You see Pods replaced one at a time until it reports success.

2. Now update to a tag that doesn't exist:

   ```bash
   kubectl set image deployment api nginx=nginx:9.99-nope
   kubectl annotate deployment api kubernetes.io/change-cause="bad tag" --overwrite
   kubectl rollout status deployment api --timeout=60s
   ```

   After 60 seconds the command gives up with `error: timed out waiting for the condition`. The rollout is stuck, not failed.

3. Look at why:

   ```bash
   kubectl get pods -l app=api
   kubectl get deploy api
   ```

   One new Pod shows `ImagePullBackOff` or `ErrImagePull`; the four old Pods are still `Running`, so READY stays `4/4`. That's `maxUnavailable: 0` protecting you.

## Roll back to a chosen revision

1. Read the history:

   ```bash
   kubectl rollout history deployment api
   ```

   You see revisions 1, 2 and 3 with your change causes.

2. Check what revision 2 contains, then go back to it:

   ```bash
   kubectl rollout history deployment api --revision=2
   kubectl rollout undo deployment api --to-revision=2
   kubectl rollout status deployment api
   ```

   The first command shows the Pod template with `nginx:1.28`. After the undo, the rollout succeeds and the broken Pod is gone.

3. Check the history again:

   ```bash
   kubectl rollout history deployment api
   kubectl get deploy api -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
   ```

   Revision 2 has moved to the end as revision 4, and the image is `nginx:1.28`. An undo reuses an old template; it doesn't keep two copies of it.

## Configure it from a ConfigMap and a Secret

1. Create the ConfigMap from literals and the Secret from a file:

   ```bash
   kubectl create configmap api-config --from-literal=LOG_LEVEL=debug --from-literal=FEATURE_X=on
   echo -n 'example-password' > db-password.txt
   kubectl create secret generic api-db --from-file=password=db-password.txt
   ```

2. Write a patch that adds one variable from each, mounts the ConfigMap as files and adds a readiness probe:

   ```bash
   cat > api-patch.yaml <<'EOF'
   spec:
     template:
       spec:
         containers:
         - name: nginx
           env:
           - name: LOG_LEVEL
             valueFrom:
               configMapKeyRef:
                 name: api-config
                 key: LOG_LEVEL
           - name: DB_PASSWORD
             valueFrom:
               secretKeyRef:
                 name: api-db
                 key: password
           volumeMounts:
           - name: config
             mountPath: /etc/api
           readinessProbe:
             httpGet:
               path: /
               port: 80
             initialDelaySeconds: 3
             periodSeconds: 5
         volumes:
         - name: config
           configMap:
             name: api-config
   EOF
   kubectl patch deployment api --patch-file api-patch.yaml
   kubectl rollout status deployment api
   ```

   A strategic merge patch merges the container by its `name`, so only these fields change. The rollout replaces all four Pods.

3. Check inside a Pod:

   ```bash
   POD=$(kubectl get pods -l app=api -o jsonpath='{.items[0].metadata.name}')
   kubectl exec $POD -- printenv LOG_LEVEL DB_PASSWORD
   kubectl exec $POD -- ls /etc/api
   kubectl exec $POD -- cat /etc/api/FEATURE_X
   ```

   You see `debug` and `example-password`, the files `FEATURE_X` and `LOG_LEVEL`, and `on`.

4. Check the probe is in place:

   ```bash
   kubectl describe pod $POD | grep Readiness
   ```

   It shows `http-get http://:80/` with the delay and period you set.

## Run a log agent on every node

A DaemonSet runs one Pod per node. The control plane node is tainted, so the Pod needs a toleration to run there too.

```bash
cat <<'EOF' | kubectl apply -f -
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: log-agent
spec:
  selector:
    matchLabels:
      app: log-agent
  template:
    metadata:
      labels:
        app: log-agent
    spec:
      tolerations:
      - key: node-role.kubernetes.io/control-plane
        operator: Exists
        effect: NoSchedule
      containers:
      - name: agent
        image: busybox:1.36
        args: ["sh", "-c", "while true; do ls /var/log/pods | wc -l; sleep 30; done"]
        volumeMounts:
        - name: pods
          mountPath: /var/log/pods
          readOnly: true
      volumes:
      - name: pods
        hostPath:
          path: /var/log/pods
EOF
kubectl get ds log-agent
kubectl get pods -l app=log-agent -o wide
```

DESIRED and READY show `3`, with one Pod on each of `cp1`, `w1` and `w2`. Remove the toleration and re-apply to see DESIRED drop to `2`, then put it back.

**Check your work**

- `kubectl rollout history deploy/api` shows at least 3 revisions, and the running image is `nginx:1.28`.
- `kubectl exec` into an `api` Pod shows both variables and the mounted file.
- `kubectl get ds log-agent` shows 3 desired and 3 ready.

**Clean up**

```bash
kubectl delete deployment api
kubectl delete daemonset log-agent
kubectl delete configmap api-config
kubectl delete secret api-db
cd ~ && rm -rf ~/lab07
```
