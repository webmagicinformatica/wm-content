# Timed drill 2: configuration, security, observability and networking tasks

The first drill covered building and deploying. This one covers the other three domains: environment, configuration and security; observability and maintenance; and services and networking. Two of the five tasks start from something broken, which is how many real exam tasks feel: the fix is small, but finding it takes a calm, ordered look. Set a timer for 35 minutes, use the same routine as before (read, connect, context, namespace, generate, verify, exit), and try each task before reading the worked answer.

## Task 1: ConfigMap and Secret as env and files (weight 7%)

*In namespace `drill2`, create a ConfigMap `app-cfg` with `MODE=prod` and a Secret `app-sec` with `DB_PASSWORD=s3cret`. Deployment `shop` must read `MODE` as an environment variable and mount the Secret as files at `/etc/sec`. Then change `MODE` to `debug` and make the running Pods pick it up.*

```bash
k -n drill2 create configmap app-cfg --from-literal=MODE=prod
k -n drill2 create secret generic app-sec --from-literal=DB_PASSWORD=s3cret
k -n drill2 edit deploy shop
```

```yaml
    containers:
    - name: shop
      env:
      - name: MODE
        valueFrom:
          configMapKeyRef: {name: app-cfg, key: MODE}
      volumeMounts:
      - {name: sec, mountPath: /etc/sec, readOnly: true}
    volumes:
    - name: sec
      secret: {secretName: app-sec}
```

```bash
k -n drill2 patch configmap app-cfg -p '{"data":{"MODE":"debug"}}'
k -n drill2 rollout restart deploy shop
k -n drill2 rollout status deploy shop
k -n drill2 exec deploy/shop -- printenv MODE
k -n drill2 exec deploy/shop -- cat /etc/sec/DB_PASSWORD
```

Environment variables are read once, when the container starts, so a changed ConfigMap needs a restart. Mounted files do update in place after a short delay, unless they are mounted with `subPath`.

## Task 2: RBAC and a securityContext (weight 8%)

*Create ServiceAccount `reporter` in `drill2` that can only `get` and `list` Pods there. Run Pod `report` as that ServiceAccount, as user 1000, with all capabilities dropped and no privilege escalation.*

```bash
k -n drill2 create sa reporter
k -n drill2 create role pod-reader --verb=get,list --resource=pods
k -n drill2 create rolebinding reporter-pods --role=pod-reader --serviceaccount=drill2:reporter
k -n drill2 auth can-i list pods --as=system:serviceaccount:drill2:reporter     # yes
k -n drill2 auth can-i delete pods --as=system:serviceaccount:drill2:reporter   # no
```

In the Pod, set `serviceAccountName: reporter`, then on the container:

```yaml
      securityContext:
        runAsUser: 1000
        allowPrivilegeEscalation: false
        capabilities: {drop: ["ALL"]}
```

Note the `--serviceaccount` form is `namespace:name`, while `--as` needs the full `system:serviceaccount:namespace:name`.

## Task 3: a quota that blocks a Deployment (weight 6%)

*Deployment `batch` in namespace `limited` shows 0 of 2 Pods ready. Find out why and fix it without changing the quota.*

```bash
k -n limited get deploy batch
k -n limited describe rs -l app=batch | grep -i -A3 warning
k -n limited describe quota
```

The ReplicaSet events say the Pods are forbidden: the quota sets `limits.cpu` and `requests.memory`, so every Pod must declare them. Add requests and limits that fit inside what remains of the quota:

```bash
k -n limited set resources deploy batch --requests=cpu=100m,memory=64Mi --limits=cpu=200m,memory=128Mi
k -n limited get pods -l app=batch
```

The Deployment itself shows no error; the reason is on the ReplicaSet.

## Task 4: probes and a crashing Pod (weight 7%)

*Add a readiness probe on HTTP `/healthz` port 8080 and a liveness probe on TCP port 8080 to Deployment `api` in `drill2`. Then find out why Pod `worker` keeps restarting and write the reason to `/opt/answers/worker.txt`.*

```yaml
        readinessProbe:
          httpGet: {path: /healthz, port: 8080}
          periodSeconds: 5
        livenessProbe:
          tcpSocket: {port: 8080}
          initialDelaySeconds: 10
```

```bash
k -n drill2 get pod worker                       # CrashLoopBackOff, restarts climbing
k -n drill2 logs worker --previous               # output of the crashed run
k -n drill2 describe pod worker | tail -15      # last state, exit code, events
k -n drill2 get events --field-selector involvedObject.name=worker
```

`logs --previous` shows the last lines of the container that crashed, which is usually where the reason is. Exit code 137 means it was killed, often `OOMKilled`; exit code 1 is the application failing on its own.

## Task 5: a Service, a NetworkPolicy and an Ingress (weight 9%)

*Service `web` in `drill2` has no endpoints. Fix it. Then allow ingress to the `web` Pods only from Pods labelled `role=frontend`, and route `shop.example.com/` to the Service with an Ingress of class `nginx`.* (Use whatever class the task names; `kubectl get ingressclass` lists the ones the cluster has, and on your lab cluster it is `traefik`.)

```bash
k -n drill2 get endpointslices -l kubernetes.io/service-name=web
k -n drill2 get svc web -o jsonpath='{.spec.selector}'; echo
k -n drill2 get pods --show-labels
```

The selector says `app=web` but the Pods carry `app=webapp`: fix the Service selector (`k -n drill2 edit svc web`) so it matches, and check the EndpointSlice now lists addresses. Then:

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: {name: web-from-frontend, namespace: drill2}
spec:
  podSelector: {matchLabels: {app: webapp}}
  policyTypes: [Ingress]
  ingress:
  - from:
    - podSelector: {matchLabels: {role: frontend}}
```

```bash
k -n drill2 create ingress shop --class=nginx --rule="shop.example.com/*=web:80"
```

Test from a frontend Pod and from another Pod: `k -n drill2 run t --rm -it --image=busybox:1.37 -l role=frontend -- wget -qO- -T2 web`.

## After the drill: a gap list

Fill in a small scorecard: one row per domain, a tick for each task you finished inside its budget. Every red cell becomes a line on a gap list, written as a command to practise ("`create rolebinding` with `--serviceaccount`", "`set resources`"), not as a topic. Practise those commands again the next day from a clean cluster. Save both Killer.sh sessions for the last two weeks before the exam: each stays open for 36 hours, so plan to work the whole set once and then repeat the tasks you missed.

## Exam tips

- Read the reason where Kubernetes puts it: ReplicaSet events for quota errors, `logs --previous` for crashes, EndpointSlices for Services.
- `auth can-i --as` checks RBAC in seconds; run it before moving on.
- A Service with no endpoints almost always means a selector or port mismatch.
- Write the gap list as commands, not topics.

## Key terms

- **Gap list:** the short list of commands that cost you time or marks, to practise next.
- **EndpointSlice:** the object that lists the ready Pod addresses behind a Service.
- **OOMKilled:** a container stopped because it went over its memory limit.
