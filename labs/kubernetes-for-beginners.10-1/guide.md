# Lab: Troubleshooting drill

**Goal:** a script deploys a copy of the Tasklist app with five planted faults into a new `drill` namespace. Find each one with a fixed method (get, describe, events, logs, then dependencies), inspect a Pod that has no shell with `kubectl debug`, fix every fault in the manifest file and re-apply.

**Where and cost:** your `k8s-lab` Codespace and kind cluster. No cost beyond Codespace time. About 35 minutes.

## Before you start

Continue in your `k8s-lab` Codespace; the `tasklist` release and metrics-server from earlier labs are running. If you stopped the Codespace, start the cluster with `docker start lab-control-plane lab-worker lab-worker2`. The drill uses the `tasklist-api:v2` and `tasklist-web:v1` images already loaded into kind. Open a notes file, `drill/NOTES.md`, and write one line per fault: symptom, command that showed the cause, cause, fix.

## 1. Break things

1. Create `scripts/break.sh`. It writes the drill manifest to `drill/app.yaml` and applies it. Treat the YAML as a colleague's change you haven't reviewed: don't hunt for the faults by reading it, find them from the cluster.

   ```bash
   #!/usr/bin/env bash
   set -euo pipefail
   mkdir -p drill
   cat > drill/app.yaml <<'YAML'
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: default-deny-ingress
   spec:
     podSelector: {}
     policyTypes: ["Ingress"]
   ---
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: api
   spec:
     replicas: 2
     selector:
       matchLabels:
         app.kubernetes.io/name: api
     template:
       metadata:
         labels:
           app.kubernetes.io/name: api
       spec:
         containers:
         - name: api
           image: tasklist-api:v2.0
           command: ["gunicorn", "--bind", "0.0.0.0:8080", "--no-control-socket", "app:application"]
           ports:
           - name: http
             containerPort: 8080
           readinessProbe:
             httpGet:
               path: /readyz
               port: http
             periodSeconds: 5
           resources:
             requests:
               cpu: 50m
               memory: 64Mi
             limits:
               memory: 256Mi
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: api
   spec:
     selector:
       app: api
     ports:
     - name: http
       port: 8080
       targetPort: http
   ---
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: web
   spec:
     replicas: 2
     selector:
       matchLabels:
         app.kubernetes.io/name: web
     template:
       metadata:
         labels:
           app.kubernetes.io/name: web
       spec:
         containers:
         - name: web
           image: tasklist-web:v1
           ports:
           - name: http
             containerPort: 8080
           readinessProbe:
             httpGet:
               path: /healthz
               port: http
             periodSeconds: 5
           resources:
             requests:
               cpu: 50m
               memory: 64Gi
             limits:
               memory: 64Gi
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: web
   spec:
     selector:
       app.kubernetes.io/name: web
     ports:
     - name: http
       port: 80
       targetPort: http
   YAML
   kubectl create namespace drill --dry-run=client -o yaml | kubectl apply -f -
   kubectl -n drill apply -f drill/app.yaml
   echo "Drill deployed in namespace drill. Good luck."
   ```

   ```bash
   chmod +x scripts/break.sh
   ./scripts/break.sh
   kubectl config set-context --current --namespace=drill
   ```

   Every command below now runs in `drill`. You switch back at the end.

## 2. Work through the symptoms

2. Start wide, then narrow down. Always in this order:

   ```bash
   kubectl get pods -o wide
   kubectl get deploy,svc,endpointslices,networkpolicy
   ```

   You see `api` Pods in `ErrImagePull` or `ImagePullBackOff`, `web` Pods in `Pending`, and the `api` Service with an EndpointSlice that lists no addresses.

3. **The web Pods are Pending.** A Pending Pod has not been placed on a node yet, so there are no logs. Read the scheduler's events:

   ```bash
   kubectl describe $(kubectl get pods -l app.kubernetes.io/name=web -o name | head -1) | grep -A4 Events
   ```

   The `FailedScheduling` event says the worker nodes have `Insufficient memory`. Compare with what the Pod asks for and what a node has:

   ```bash
   kubectl get deploy web -o jsonpath='{.spec.template.spec.containers[0].resources}'; echo
   kubectl describe node lab-worker | grep -A6 Allocatable
   ```

   Write down the cause, then fix it in `drill/app.yaml` (not with `kubectl edit`) and apply:

   ```bash
   kubectl apply -f drill/app.yaml
   ```

4. **The API image can't be pulled.**

   ```bash
   kubectl describe $(kubectl get pods -l app.kubernetes.io/name=api -o name | head -1) | grep -E "Image:|Failed|Back-off" | head -6
   ```

   The events show the image name and an error that the repository doesn't exist or needs authorization. Compare the tag with the images loaded into kind:

   ```bash
   docker exec lab-worker crictl images | grep tasklist
   ```

   Fix the tag in `drill/app.yaml` and apply. Watch the Pods: `kubectl get pods -w` (press `Ctrl+C` to stop).

5. **The API now crashes.** With the right image, the API Pods go to `Error` and then `CrashLoopBackOff`, with `RESTARTS` climbing. This fault was hidden behind the previous one, which is common: fix one layer and the next appears. Read the logs, including the previous attempt's:

   ```bash
   POD=$(kubectl get pods -l app.kubernetes.io/name=api -o name | head -1)
   kubectl logs $POD --previous | tail -5
   kubectl describe $POD | grep -A3 "Last State"
   ```

   The logs say gunicorn failed to find an attribute in the `app` module, and `Last State` shows `Terminated` with exit code `4`. Compare the container's `command` with the image's own start command, `gunicorn ... app:app`. Fix and apply.

6. **The API Service has no endpoints.** The API Pods are `Running` and `1/1` ready, but the Service still sends traffic nowhere:

   ```bash
   kubectl get endpointslices -l kubernetes.io/service-name=api
   kubectl get svc api -o jsonpath='{.spec.selector}'; echo
   kubectl get pods --show-labels
   ```

   Compare the Service's selector with the Pods' labels. Fix the selector and apply; the EndpointSlice now lists two addresses.

7. **Check end to end, then check dependencies.** Call the API through the web front end:

   ```bash
   kubectl port-forward svc/web 8090:80 >/dev/null &
   sleep 2
   curl -s -m 10 localhost:8090/healthz; echo
   curl -s -m 10 localhost:8090/api/info; echo "exit code: $?"
   ```

   The front end answers `/healthz`, but `/api/info` times out (`curl` exit code `28`). Every Pod is healthy, so look at the path between them. Test from inside a web Pod, then look at what controls traffic:

   ```bash
   kubectl exec deploy/web -- wget -q -T 3 -O- http://api:8080/healthz; echo "exit code: $?"
   kubectl get networkpolicy
   kubectl describe networkpolicy default-deny-ingress
   ```

   The connection times out, and the namespace has a default-deny ingress policy with nothing that allows traffic to the API. Write down the cause. Create `drill/allow-web-to-api.yaml`:

   ```yaml
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: api-allow-web
   spec:
     podSelector:
       matchLabels:
         app.kubernetes.io/name: api
     policyTypes: ["Ingress"]
     ingress:
     - from:
       - podSelector:
           matchLabels:
             app.kubernetes.io/name: web
       ports:
       - port: 8080
   ```

   ```bash
   kubectl apply -f drill/allow-web-to-api.yaml
   curl -s -m 10 localhost:8090/api/info; echo
   kill %1
   ```

   `info` answers with `"version":"v2"` and `MemoryStore`: the drill app works end to end.

## 3. Debug a Pod that has no shell

8. Some images contain only the program, with no shell or tools. metrics-server is one. Try a shell, then attach an ephemeral debug container that shares the target container's process namespace:

   ```bash
   MS=$(kubectl -n kube-system get pod -l k8s-app=metrics-server -o name)
   kubectl -n kube-system exec $MS -- sh
   kubectl -n kube-system debug -it $MS --image=busybox:1.37 --target=metrics-server --profile=sysadmin -- sh
   ```

   The `exec` fails with `executable file not found`. The `debug` command adds a container to the running Pod, without restarting it, and opens a busybox shell. Inside it, run:

   ```sh
   ps
   netstat -tln
   ls /proc/1/root/
   ls /proc/1/root/tmp
   exit
   ```

   `ps` shows `/metrics-server` as process 1 with its flags. `netstat` shows it listening on port `10250`, the `--secure-port` you saw in its flags. Through `/proc/1/root/` you browse the target container's filesystem: only a handful of folders, and the certificates it generated in `/tmp`. The `sysadmin` profile makes the debug container privileged so it can read another user's files; use it only on clusters you own, and never in a namespace that enforces `restricted` (there, use `--profile=restricted`).

   Ephemeral containers can't be removed; the debug container stays in the Pod's spec, stopped, until the Pod is replaced. `kubectl -n kube-system get $MS -o jsonpath='{.spec.ephemeralContainers[*].name}'` lists it.

## 4. Finish

9. Switch back to your normal namespace and commit the fixed manifests and your notes:

   ```bash
   kubectl config set-context --current --namespace=tasklist
   git add scripts/break.sh drill && git commit -m "Troubleshooting drill: fixes and notes" && git push
   ```

## Check your work

- `kubectl -n drill get pods` shows every Pod `Running` and ready, and `/api/info` answers through the web front end.
- All five fixes are in `drill/app.yaml` and `drill/allow-web-to-api.yaml`, not live edits.
- `drill/NOTES.md` names the cause of each fault; compare it with the answer key below.

## Clean up

Delete the drill namespace. Keep the files in the repository:

```bash
kubectl delete namespace drill --interactive=false
```

Stop the Codespace when you take a break; the cluster comes back with `docker start lab-control-plane lab-worker lab-worker2`, or you can recreate it from `kind/cluster.yaml`.

## Answer key

| Symptom | Where the cause showed | Cause | Fix |
|---|---|---|---|
| `web` Pods `Pending` | `FailedScheduling` event: `Insufficient memory` | Memory request and limit of `64Gi`, more than any node has | `memory: 64Mi` |
| `api` Pods `ImagePullBackOff` | Pull error in the Pod's events | Tag `v2.0` doesn't exist; the loaded image is `tasklist-api:v2` | `image: tasklist-api:v2` |
| `api` Pods `CrashLoopBackOff` | `kubectl logs --previous`: failed to find attribute `application` | `command` points gunicorn at `app:application` | `app:app` (or remove `command` and use the image's own) |
| `api` Service has no endpoints | Service selector vs Pod labels | Selector `app: api`; the Pods are labelled `app.kubernetes.io/name: api` | Selector `app.kubernetes.io/name: api` |
| `/api/` through the front end times out | `kubectl get networkpolicy` | `default-deny-ingress` with no allow rule for the API | NetworkPolicy allowing `web` to reach `api` on 8080 |
