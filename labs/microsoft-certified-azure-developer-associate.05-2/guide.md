# Lab: Troubleshoot broken deployments on AKS with events, logs and connectivity checks

**Goal:** practise the troubleshooting loop for containers on AKS: deploy three broken workloads (a bad image tag, a crashing container and a service that selects no pods), find each cause with `kubectl get`, `describe`, events and logs, test connectivity from inside the cluster, and fix them.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash). About 40 minutes. A Free-tier AKS cluster with one `Standard_B2s` node costs about 10 US cents an hour with its disk, load balancer and public IP. Delete the cluster the same day.

**Before you start:**

- You need `rg-ai200-labs` and an open Cloud Shell. You did the AKS manifest lab of this course.
- Register the provider once: `az provider register -n Microsoft.ContainerService --wait`

## 1. Create a small cluster

```bash
az aks create -g rg-ai200-labs -n aks-ai200t --tier free --node-count 1 --node-vm-size Standard_B2s \
  --generate-ssh-keys --location eastus
az aks get-credentials -g rg-ai200-labs -n aks-ai200t --overwrite-existing
kubectl get nodes
```

Creation takes about five minutes. Expected: one node with status `Ready`.

## 2. Deploy three broken workloads

```bash
cat > broken.yaml <<'YAML'
apiVersion: apps/v1
kind: Deployment
metadata: {name: web-badtag}
spec:
  replicas: 1
  selector: {matchLabels: {app: web-badtag}}
  template:
    metadata: {labels: {app: web-badtag}}
    spec:
      containers:
      - name: web
        image: mcr.microsoft.com/azuredocs/aks-helloworld:v99
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: worker-crash}
spec:
  replicas: 1
  selector: {matchLabels: {app: worker-crash}}
  template:
    metadata: {labels: {app: worker-crash}}
    spec:
      containers:
      - name: worker
        image: mcr.microsoft.com/azurelinux/base/core:3.0
        command: ["sh", "-c", "echo starting worker; echo ERROR: DB_URL is not set >&2; exit 1"]
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: api}
spec:
  replicas: 2
  selector: {matchLabels: {app: api}}
  template:
    metadata: {labels: {app: api}}
    spec:
      containers:
      - name: api
        image: mcr.microsoft.com/azuredocs/aks-helloworld:v1
        ports: [{containerPort: 80}]
---
apiVersion: v1
kind: Service
metadata: {name: api}
spec:
  selector: {app: api-v2}
  ports: [{port: 80, targetPort: 80}]
YAML
kubectl apply -f broken.yaml
sleep 60
kubectl get pods
```

Expected: `web-badtag` in `ErrImagePull` or `ImagePullBackOff`, `worker-crash` in `Error` or `CrashLoopBackOff` with a growing restart count, and two `api` pods `Running`.

## 3. Diagnose the image problem

```bash
kubectl describe pod -l app=web-badtag | sed -n '/Events:/,$p'
```

Expected: events `Pulling image ".../aks-helloworld:v99"`, then `Failed to pull image ... not found` and `Back-off pulling image`. The cause is a tag that doesn't exist. (If the registry needed credentials, the event would say `unauthorized` instead; on AKS you'd attach the ACR with `az aks update --attach-acr`.)

Fix it:

```bash
kubectl set image deployment/web-badtag web=mcr.microsoft.com/azuredocs/aks-helloworld:v1
kubectl rollout status deployment/web-badtag
```

## 4. Diagnose the crash

```bash
kubectl logs deploy/worker-crash
kubectl logs deploy/worker-crash --previous
kubectl get events --field-selector reason=BackOff,involvedObject.kind=Pod --sort-by=.lastTimestamp | grep worker-crash | tail -5
```

Expected: the logs show `starting worker` and `ERROR: DB_URL is not set` (`--previous` shows the last crashed container if the current one has just restarted), and the events show `Back-off restarting failed container`. The container starts and exits with code 1: an application error, not a platform one. `kubectl describe pod -l app=worker-crash` also shows **Last State: Terminated, Exit Code: 1**.

Fix it by giving the worker what it needs (here, a command that keeps running once the variable is set):

```bash
kubectl set env deployment/worker-crash DB_URL=postgres://example
kubectl patch deployment worker-crash --type=json -p='[{"op":"replace","path":"/spec/template/spec/containers/0/command","value":["sh","-c","echo worker ready with $DB_URL; sleep 3600"]}]'
kubectl rollout status deployment/worker-crash
kubectl logs deploy/worker-crash
```

## 5. Diagnose the service that reaches nothing

The `api` pods run, but test the service from inside the cluster:

```bash
kubectl run curl --image=mcr.microsoft.com/azurelinux/base/core:3.0 --restart=Never --rm -i -- \
  sh -c "curl -s -m 5 -o /dev/null -w '%{http_code}\n' http://api || echo connection failed"
kubectl get endpointslices -l kubernetes.io/service-name=api
kubectl get pods -l app=api --show-labels
```

Expected: `000` and/or `connection failed`, an EndpointSlice with no endpoints, and pods labelled `app=api`, while the service selects `app=api-v2`. A service routes only to pods whose labels match its selector.

Fix it and test again:

```bash
kubectl patch service api -p '{"spec":{"selector":{"app":"api"}}}'
kubectl get endpointslices -l kubernetes.io/service-name=api
kubectl run curl --image=mcr.microsoft.com/azurelinux/base/core:3.0 --restart=Never --rm -i -- \
  sh -c "curl -s -m 5 -o /dev/null -w '%{http_code}\n' http://api"
```

Expected: two endpoint addresses and `200`.

## 6. Where else to look

- `kubectl top pods` (needs the metrics server, installed on AKS) and **Insights** in the portal for CPU and memory.
- **Container insights** (Azure Monitor) collects container logs and Kubernetes events into a Log Analytics workspace for KQL queries across restarts.
- For Container Apps, the same loop uses `az containerapp logs show --type console` (your app) and `--type system` (platform events such as image pull failures), and `az containerapp revision list` for revision health.

## Check your work

- `kubectl get pods` shows all pods `Running` with no growing restart counts.
- The `api` service has two endpoints and returns `200` from inside the cluster.

## Clean up

```bash
az aks delete -g rg-ai200-labs -n aks-ai200t --yes --no-wait
rm -f broken.yaml
```

The node resource group (`MC_rg-ai200-labs_aks-ai200t_eastus`) is deleted with the cluster. Check later with `az group list -o table`.

## Troubleshooting

- **`az aks create` fails with a quota or size error:** use another small size, for example `--node-vm-size Standard_B2ms`, or another region.
- **`kubectl run` hangs:** the image is still being pulled the first time; wait and try again. Add `--pod-running-timeout=2m` if needed.
- **`kubectl` says `the server has asked for the client to provide credentials`:** run `az aks get-credentials` again.
