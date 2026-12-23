# Lab: A 40-minute mini mock exam

**Goal:** work eight exam-style tasks against a timer, the way the real exam runs: set the namespace, generate YAML, verify, move on, and flag what takes too long. Then score yourself with check commands and write a gap list by domain to guide your next week of practice.

**Where and cost:** your own computer, on the kind cluster from lab 01-1, with the Traefik Ingress controller from the Ingress lab still installed. Free. About 40 minutes for the tasks, plus 10 to 15 minutes to set up, score and review.

**Before you start:** continue on the `ckad` kind cluster from lab 01-1. Have one browser tab open on https://kubernetes.io/docs, the kind of documentation access the exam allows, and nothing else. If you removed Traefik, task 7 can still be done; check it with `kubectl describe ingress` instead of curl.

## Set up (before the timer)

Create the eight namespaces and the objects some tasks start from:

```bash
mkdir -p ~/ckad/mock/answers && cd ~/ckad/mock
for i in 1 2 3 4 5 6 7 8; do kubectl create namespace mock-$i; done
cat > setup.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata: {name: api, namespace: mock-2}
spec:
  replicas: 3
  selector: {matchLabels: {app: api}}
  template:
    metadata: {labels: {app: api}}
    spec:
      containers:
      - name: nginx
        image: nginx:1.26
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: health, namespace: mock-3}
spec:
  selector: {matchLabels: {app: health}}
  template:
    metadata: {labels: {app: health}}
    spec:
      containers:
      - name: nginx
        image: nginx:1.27
        readinessProbe:
          httpGet: {path: /readyz, port: 80}
          periodSeconds: 5
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: shop, namespace: mock-7}
spec:
  replicas: 2
  selector: {matchLabels: {app: shop}}
  template:
    metadata: {labels: {app: shop}}
    spec:
      containers:
      - name: nginx
        image: nginx:1.27
EOF
kubectl apply -f setup.yaml
```

You see eight namespaces created and three Deployments. Don't read the setup file for clues beyond what each task says; on the exam you only get the task text.

## The tasks

Start a 40-minute timer now. Work in any order. Each task has a time budget; if one passes **6 minutes**, write its number on a "flagged" list and move on. Come back to flagged tasks at the end. Every task names its namespace: set it first with `k config set-context --current --namespace=<ns>`.

| # | Domain | Budget |
|---|---|---|
| 1 | D1 Application Design and Build | 5 min |
| 2 | D2 Application Deployment | 5 min |
| 3 | D3 Application Observability and Maintenance | 5 min |
| 4 | D4 Application Environment, Configuration and Security | 5 min |
| 5 | D4 Application Environment, Configuration and Security | 5 min |
| 6 | D4 Application Environment, Configuration and Security | 5 min |
| 7 | D5 Services and Networking | 5 min |
| 8 | D1 Application Design and Build | 5 min |

**Task 1 (namespace `mock-1`).** Create a Pod `logger`. Its container `app` (image `busybox:1.37`) appends the output of `date` to `/var/log/app.log` every 5 seconds. Add a native sidecar container `tailer` (image `busybox:1.37`) that follows that file and prints it to its standard output. Share the folder through an emptyDir volume `logs`.

**Task 2 (namespace `mock-2`).** The Deployment `api` runs `nginx:1.26`. Change its rolling update so that no Pod is ever unavailable during an update and at most one extra Pod is created. Then update it to `nginx:1.27` and record the change cause `bump to 1.27`.

**Task 3 (namespace `mock-3`).** The Deployment `health` never becomes ready. Find the cause, write it in one sentence to `~/ckad/mock/answers/3.txt`, and fix it so the Deployment is fully available. The app serves its page on `/`.

**Task 4 (namespace `mock-4`).** Create a ConfigMap `web-cfg` with the key `MODE=prod` and a Secret `web-sec` with the key `API_KEY=example-key`. Create a Pod `web` (image `nginx:1.27`) that gets the variable `MODE` from the ConfigMap and mounts the Secret read-only at `/etc/sec`.

**Task 5 (namespace `mock-5`).** Create a ServiceAccount `deployer` that can `get`, `list` and `create` Deployments in `mock-5` and nothing else. Use a Role named `deploy-manager` and a RoleBinding named `deployer-binding`.

**Task 6 (namespace `mock-6`).** Create a Pod `secure` (image `busybox:1.37`, command `sleep 3600`) that runs as user 2000, cannot gain privileges, drops all capabilities, requests 100m CPU and 64Mi memory, and is limited to 128Mi memory.

**Task 7 (namespace `mock-7`).** Expose the Deployment `shop` with a ClusterIP Service `shop` on port 8080 (the containers listen on 80). Create an Ingress `shop` with the class `traefik` that sends every path of the host `shop.mock.local` to that Service.

**Task 8 (namespace `mock-8`).** Create a CronJob `backup` (image `busybox:1.37`, command `echo backup done`) that runs every 30 minutes, never runs two Jobs at once, and keeps only 1 successful Job. Then run it once now as a Job named `backup-now`.

## Check your work

Stop when the timer ends. Run each check; a task scores only if every line matches.

```bash
# 1: READY 2/2, and dates in the sidecar's log
k -n mock-1 get pod logger
k -n mock-1 logs logger -c tailer | tail -2
# 2: prints "nginx:1.27 1 0", and the history shows "bump to 1.27"
k -n mock-2 get deploy api -o jsonpath='{.spec.template.spec.containers[0].image} {.spec.strategy.rollingUpdate.maxSurge} {.spec.strategy.rollingUpdate.maxUnavailable}{"\n"}'
k -n mock-2 rollout history deploy/api
# 3: READY 1/1, and your sentence names the wrong probe path
k -n mock-3 get deploy health
cat ~/ckad/mock/answers/3.txt
# 4: prints "prod" then "example-key"
k -n mock-4 exec web -- sh -c 'echo $MODE; cat /etc/sec/API_KEY; echo'
# 5: yes, yes, no
k -n mock-5 auth can-i create deployments --as=system:serviceaccount:mock-5:deployer
k -n mock-5 auth can-i list deployments --as=system:serviceaccount:mock-5:deployer
k -n mock-5 auth can-i delete deployments --as=system:serviceaccount:mock-5:deployer
# 6: uid=2000, then "false", then the requests and limits
k -n mock-6 exec secure -- id
k -n mock-6 get pod secure -o jsonpath='{.spec.containers[0].securityContext.allowPrivilegeEscalation}{"\n"}{.spec.containers[0].resources}{"\n"}'
# 7: two endpoints on port 80, and the nginx welcome page through the Ingress
k -n mock-7 get endpointslices -l kubernetes.io/service-name=shop
curl -s -H "Host: shop.mock.local" http://localhost/ | grep -o "Welcome to nginx"
# 8: prints "*/30 * * * * Forbid 1", and the Job log says "backup done"
k -n mock-8 get cronjob backup -o jsonpath='{.spec.schedule} {.spec.concurrencyPolicy} {.spec.successfulJobsHistoryLimit}{"\n"}'
k -n mock-8 logs job/backup-now
```

Score one point per passing task. Six or more out of eight is a good result at this stage; the exam's pass mark is set by the Linux Foundation, so check the current candidate handbook.

## Worked solutions

Read these only after scoring. Each is one fast way; others can be equally correct.

**Task 1.** Generate a Pod with `k run logger --image=busybox:1.37 $do > 1.yaml`, then edit it to:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: logger
  namespace: mock-1
spec:
  initContainers:
  - name: tailer
    image: busybox:1.37
    restartPolicy: Always
    command: ["sh", "-c", "tail -F /var/log/app.log"]
    volumeMounts:
    - {name: logs, mountPath: /var/log}
  containers:
  - name: app
    image: busybox:1.37
    command: ["sh", "-c", "while true; do date >> /var/log/app.log; sleep 5; done"]
    volumeMounts:
    - {name: logs, mountPath: /var/log}
  volumes:
  - name: logs
    emptyDir: {}
```

`restartPolicy: Always` on an init container is what makes it a native sidecar. A plain second container would also work but is not what "native sidecar" asks for.

**Task 2.**

```bash
k config set-context --current --namespace=mock-2
k patch deployment api -p '{"spec":{"strategy":{"rollingUpdate":{"maxSurge":1,"maxUnavailable":0}}}}'
k set image deployment/api nginx=nginx:1.27
k annotate deployment api kubernetes.io/change-cause="bump to 1.27"
k rollout status deployment/api
```

**Task 3.**

```bash
k config set-context --current --namespace=mock-3
k describe pod -l app=health | grep -i readiness
echo "The readiness probe checks /readyz, which nginx does not serve (404), so the Pod never becomes ready." > ~/ckad/mock/answers/3.txt
k patch deployment health --type=json -p '[{"op":"replace","path":"/spec/template/spec/containers/0/readinessProbe/httpGet/path","value":"/"}]'
k rollout status deployment/health
```

**Task 4.**

```bash
k config set-context --current --namespace=mock-4
k create configmap web-cfg --from-literal=MODE=prod
k create secret generic web-sec --from-literal=API_KEY=example-key
k run web --image=nginx:1.27 $do > 4.yaml
```

Edit `4.yaml` so the Pod spec reads:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
  namespace: mock-4
spec:
  containers:
  - name: web
    image: nginx:1.27
    env:
    - name: MODE
      valueFrom:
        configMapKeyRef: {name: web-cfg, key: MODE}
    volumeMounts:
    - {name: sec, mountPath: /etc/sec, readOnly: true}
  volumes:
  - name: sec
    secret:
      secretName: web-sec
```

Then `k apply -f 4.yaml`.

**Task 5.**

```bash
k config set-context --current --namespace=mock-5
k create serviceaccount deployer
k create role deploy-manager --verb=get,list,create --resource=deployments
k create rolebinding deployer-binding --role=deploy-manager --serviceaccount=mock-5:deployer
```

**Task 6.** Generate with `k run secure --image=busybox:1.37 $do -- sleep 3600 > 6.yaml` and edit to:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: secure
  namespace: mock-6
spec:
  securityContext:
    runAsUser: 2000
  containers:
  - name: secure
    image: busybox:1.37
    args: ["sleep", "3600"]
    securityContext:
      allowPrivilegeEscalation: false
      capabilities:
        drop: ["ALL"]
    resources:
      requests: {cpu: 100m, memory: 64Mi}
      limits: {memory: 128Mi}
```

`k run ... -- sleep 3600` puts the command in `args`, which works because the busybox image has no entrypoint, only a default command that `args` replaces.

**Task 7.**

```bash
k config set-context --current --namespace=mock-7
k expose deployment shop --name=shop --port=8080 --target-port=80
k create ingress shop --class=traefik --rule="shop.mock.local/*=shop:8080"
k describe ingress shop
```

In `--rule`, a path ending in `*` becomes `pathType: Prefix`. `describe` shows the backend `shop:8080` with two Pod endpoints.

**Task 8.**

```bash
k config set-context --current --namespace=mock-8
k create cronjob backup --image=busybox:1.37 --schedule="*/30 * * * *" -- sh -c 'echo backup done'
k patch cronjob backup -p '{"spec":{"concurrencyPolicy":"Forbid","successfulJobsHistoryLimit":1}}'
k create job backup-now --from=cronjob/backup
k wait --for=condition=complete job/backup-now --timeout=60s
```

## Write your gap list

For every task you missed, flagged or finished over budget, write one line under its domain in `~/ckad/mock/gaps.md`: what slowed you down and what you will practise. For example:

```text
D1 Application Design and Build: native sidecar syntax, looked it up (task 1)
D2 Application Deployment:
D3 Application Observability and Maintenance:
D4 Application Environment, Configuration and Security: secret volume YAML from memory (task 4)
D5 Services and Networking: kubectl create ingress --rule format (task 7)
```

Practise the weakest domain first, weighted by its share of the exam: D4 carries the most marks. Then run this mock again in a few days with the tasks in a different order.

## Clean up

```bash
for i in 1 2 3 4 5 6 7 8; do kubectl delete namespace mock-$i; done
kubectl config set-context --current --namespace=default
```

Keep the `ckad` cluster if you want to repeat the drill. When you have finished practising, `kind delete cluster --name ckad` removes it, along with Traefik and metrics-server.
