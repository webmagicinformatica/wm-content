# Lab: Run, update and roll back a Deployment, and run a Job and a DaemonSet

**Goal:** run an app as a Deployment, watch Kubernetes keep it at the right size, roll a new version out and back, and see how Jobs, CronJobs and DaemonSets differ.

**Where and cost:** your Codespace and the `kcna` kind cluster from the previous lab, namespace `kcna`. No cost beyond Codespace time. About 25 minutes.

## Before you start

Continue in the `kcna-lab` folder of your Codespace. If you stopped it, run `docker start kcna-control-plane kcna-worker kcna-worker2` and wait until `kubectl get nodes` shows three `Ready` nodes.

## 1. Run a Deployment

1. Write and apply the Deployment. Later labs reuse it, so keep the file:

   ```bash
   cat > web.yaml <<'YAML'
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: web
     labels:
       app: web
   spec:
     replicas: 3
     selector:
       matchLabels:
         app: web
     template:
       metadata:
         labels:
           app: web
       spec:
         containers:
           - name: nginx
             image: nginx:1.27
             ports:
               - containerPort: 80
   YAML
   kubectl apply -f web.yaml
   kubectl get deploy,rs,pods -l app=web
   ```

   The Deployment shows `3/3` ready, one ReplicaSet named `web-<hash>` with 3 Pods, and three Pods named `web-<hash>-<suffix>`.
2. See who owns what:

   ```bash
   kubectl get pods -l app=web -o jsonpath='{.items[0].metadata.ownerReferences[0].kind}{"\n"}'
   kubectl get rs -l app=web -o jsonpath='{.items[0].metadata.ownerReferences[0].kind}{"\n"}'
   ```

   The first prints `ReplicaSet`, the second `Deployment`: the Deployment owns the ReplicaSet, which owns the Pods.

## 2. Watch the reconcile loop

3. Delete one Pod and list again straight away:

   ```bash
   kubectl delete pod "$(kubectl get pods -l app=web -o jsonpath='{.items[0].metadata.name}')"
   kubectl get pods -l app=web
   ```

   A new Pod with a new name appears within seconds: the ReplicaSet saw two Pods where three are wanted.
4. Scale up and back down:

   ```bash
   kubectl scale deployment web --replicas=5
   kubectl get pods -l app=web
   kubectl scale deployment web --replicas=3
   kubectl get pods -l app=web
   ```

   You see five Pods, then two of them terminating. `kubectl scale` is an imperative change: `web.yaml` still says 3, which happens to match.

## 3. Roll out and roll back

5. Change the image and follow the rollout:

   ```bash
   kubectl set image deployment/web nginx=nginx:1.28
   kubectl rollout status deployment/web
   kubectl get rs -l app=web
   ```

   The status reports new replicas being updated until `successfully rolled out`. There are now two ReplicaSets: the new one has 3 Pods and the old one 0, kept so you can roll back.
6. Read the history and roll back:

   ```bash
   kubectl rollout history deployment/web
   kubectl rollout undo deployment/web
   kubectl rollout status deployment/web
   kubectl get deployment web -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
   ```

   The history lists revisions 1 and 2. After the undo the image is `nginx:1.27` again, and the old ReplicaSet is scaled back up.

## 4. A Job and a CronJob

7. Run a Job that must succeed three times:

   ```bash
   cat > job.yaml <<'YAML'
   apiVersion: batch/v1
   kind: Job
   metadata:
     name: print-date
   spec:
     completions: 3
     template:
       spec:
         restartPolicy: Never
         containers:
           - name: date
             image: busybox:1.37
             command: ["sh", "-c", "date; sleep 2"]
   YAML
   kubectl apply -f job.yaml
   kubectl wait --for=condition=complete job/print-date --timeout=120s
   kubectl get job print-date
   kubectl logs job/print-date
   ```

   The Job shows `3/3` completions, its Pods show `Completed`, and the logs print a date. A Job's Pods run to completion; a Deployment's Pods are meant to keep running.
8. Run a CronJob every minute:

   ```bash
   kubectl create cronjob tick --image=busybox:1.37 --schedule="*/1 * * * *" -- date
   ```

   Wait a minute, then run `kubectl get cronjob tick` and `kubectl get jobs`. LAST SCHEDULE shows a time, and a Job named `tick-<number>` has completed.

## 5. A DaemonSet

9. Run one Pod on every node:

   ```bash
   kubectl create -f - <<'YAML'
   apiVersion: apps/v1
   kind: DaemonSet
   metadata:
     name: node-agent
   spec:
     selector:
       matchLabels:
         app: node-agent
     template:
       metadata:
         labels:
           app: node-agent
       spec:
         containers:
           - name: agent
             image: busybox:1.37
             command: ["sh", "-c", "sleep 3600"]
   YAML
   kubectl get pods -l app=node-agent -o wide
   kubectl describe node kcna-control-plane | grep Taints
   ```

   There are two Pods, one on each worker. The control plane node carries the taint `node-role.kubernetes.io/control-plane:NoSchedule`, and the DaemonSet has no matching toleration, so it is skipped. Real node agents, such as kube-proxy, carry tolerations so they run there too.

## Check your work

- `web` runs three Pods with `nginx:1.27`, the image you rolled back to.
- `kubectl get job print-date` shows `3/3` completions.
- The CronJob `tick` has created at least one Job.
- The DaemonSet `node-agent` shows one Pod per worker.

## Clean up

Delete the Job, the CronJob and the DaemonSet, and keep `web`:

```bash
kubectl delete job print-date
kubectl delete cronjob tick
kubectl delete daemonset node-agent
```

Keep the cluster for the next lab. Stop the Codespace when you take a break; the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`.
