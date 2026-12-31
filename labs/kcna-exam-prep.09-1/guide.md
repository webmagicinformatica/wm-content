# Lab: Fix three broken workloads

**Goal:** diagnose and fix the three failures you will meet most often, ImagePullBackOff, CrashLoopBackOff and Pending, then a Service with no endpoints, and open an ephemeral debug container in a running Pod.

**Where and cost:** your Codespace and the `kcna` kind cluster, namespace `kcna`, with the `web` Deployment and Service. No cost beyond Codespace time. About 20 minutes.

## Before you start

Continue in the `kcna-lab` folder. `kubectl get deploy web` shows `3/3` ready, and `kubectl get svc web` exists from the networking lab. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first and wait until `kubectl get nodes` shows three `Ready` nodes.

## 1. Apply the broken workloads

1. Write all three into one file and apply it:

   ```bash
   cat > broken.yaml <<'YAML'
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: bad-image
   spec:
     replicas: 1
     selector:
       matchLabels:
         app: bad-image
     template:
       metadata:
         labels:
           app: bad-image
       spec:
         containers:
           - name: nginx
             image: nginx:9.99-no-such-tag
   ---
   apiVersion: v1
   kind: Pod
   metadata:
     name: crasher
   spec:
     containers:
       - name: app
         image: busybox:1.37
         command: ["sh", "-c", "echo starting; echo missing config file >&2; exit 1"]
   ---
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: hungry
   spec:
     replicas: 1
     selector:
       matchLabels:
         app: hungry
     template:
       metadata:
         labels:
           app: hungry
       spec:
         containers:
           - name: app
             image: busybox:1.37
             command: ["sh", "-c", "sleep 3600"]
             resources:
               requests:
                 cpu: "64"
   YAML
   kubectl apply -f broken.yaml
   sleep 30
   kubectl get pods
   ```

   STATUS shows `ErrImagePull` or `ImagePullBackOff` for `bad-image-...`, `CrashLoopBackOff` (or `Error`) for `crasher`, and `Pending` for `hungry-...`.

## 2. Find each cause

2. The image problem: read the events at the bottom of describe.

   ```bash
   kubectl describe pod -l app=bad-image | tail -6
   ```

   The events say `Failed to pull image "nginx:9.99-no-such-tag"` and `not found`. The kubelet keeps retrying with a growing delay, which is the back-off.
3. The crash: read the logs of the last failed run and the exit code.

   ```bash
   kubectl logs crasher --previous
   kubectl get pod crasher -o jsonpath='{.status.containerStatuses[0].lastState.terminated.exitCode}{"\n"}'
   ```

   The logs print `starting` and `missing config file`, and the exit code is `1`. The image is fine; the program exits, and the kubelet restarts it with a growing delay. (If `--previous` says there is no previous container yet, or `unable to retrieve container logs`, wait a few seconds and run it again.)
4. The scheduling problem: a Pending Pod has not been placed on any node.

   ```bash
   kubectl describe pod -l app=hungry | tail -4
   kubectl events --for pod/$(kubectl get pods -l app=hungry -o jsonpath='{.items[0].metadata.name}')
   ```

   The scheduler's event says `0/3 nodes are available` and `Insufficient cpu`: no node can offer 64 CPUs, and the control plane node is also excluded by its taint. `kubectl events` lists events with the newest last; here they show the `FailedScheduling` message on the Pod; with `--for deployment/hungry` you would only see the ReplicaSet being scaled.

## 3. Fix them

5. Correct the image, the command and the request:

   ```bash
   kubectl set image deployment/bad-image nginx=nginx:1.28
   kubectl delete pod crasher
   kubectl run crasher --image=busybox:1.37 -- sh -c "echo starting; sleep 3600"
   kubectl set resources deployment/hungry --requests=cpu=50m
   sleep 20
   kubectl get pods
   ```

   All three now show `Running`. A bare Pod's command can't be changed in place, so it is recreated; the two Deployments roll out new Pods.

## 4. A Service with no endpoints

6. Create a Service whose selector has a typo:

   ```bash
   kubectl create service clusterip web-bad --tcp=80:80
   kubectl patch service web-bad -p '{"spec":{"selector":{"app":"wbe"}}}'
   kubectl get endpointslices -l kubernetes.io/service-name=web-bad
   ```

   The EndpointSlice shows `<unset>` in ENDPOINTS: no Pod has the label `app=wbe`, so the Service has nowhere to send traffic. Calls to it would hang or be refused, even though the Pods are healthy.
7. Fix the selector and check again:

   ```bash
   kubectl patch service web-bad --type=json -p '[{"op":"replace","path":"/spec/selector","value":{"app":"web"}}]'
   kubectl get endpointslices -l kubernetes.io/service-name=web-bad
   ```

   Now it lists the three `web` Pod IPs on port 80. When a Service doesn't answer, compare `kubectl get svc -o wide` (its selector) with `kubectl get pods --show-labels`.

## 5. An ephemeral debug container

8. The nginx image has no `ps`. Add a temporary busybox container to a running `web` Pod that shares its process view:

   ```bash
   POD=$(kubectl get pods -l app=web -o jsonpath='{.items[0].metadata.name}')
   kubectl debug -it "$POD" --image=busybox:1.37 --target=nginx -- sh
   ```

   At the `/ #` prompt, run `ps`. You see the nginx master and worker processes from the other container. Type `exit` to leave. The ephemeral container stays in the Pod's spec, stopped, until the Pod is replaced; it is never restarted and can't be removed by editing.

## Check your work

- `bad-image`, `crasher` and `hungry` all run after your fixes.
- `web-bad` has three endpoints.
- You opened an ephemeral debug container in a `web` Pod and saw the nginx processes.

## Clean up

```bash
kubectl delete deployment bad-image hungry
kubectl delete pod crasher
kubectl delete service web-bad
```

Keep `web` and the cluster for the next lab. Stop the Codespace when you take a break; the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`.
