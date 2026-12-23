# Lab: A timed mini CKS exam on your cluster

## Goal

Work through ten exam-style tasks in 60 minutes, covering all six CKS domains, on the cluster you have built and hardened in the earlier labs. Each task names the host to work on and what must be true at the end. When time is up, run a check script, score one point per task, and turn the tasks you missed into a revision list.

## Where and cost

- **Where**: your two-node practice cluster. Each task names the host: cp1 (`multipass shell cp1`) or worker1 (`multipass shell worker1`).
- **Time**: 60 minutes for the tasks, plus about 15 minutes for setup, checking and review.
- **Cost**: free; it runs on your own computer.

## Before you start

- Both nodes are Ready on v1.37. These labs' leftovers are expected: the AppArmor profile `k8s-deny-write` on worker1, the RuntimeClass `gvisor` with runsc on worker1, Falco on worker1, and `jq` on cp1. If you restored an older snapshot, a task may take longer because you have to recreate one of these; that is realistic.
- Take a snapshot now, from your own computer, so you can reset afterwards:

  ```bash
  multipass stop cp1 worker1
  multipass snapshot --name pre-mock cp1
  multipass snapshot --name pre-mock worker1
  multipass start cp1 worker1
  ```

- Exam habits to practise: back up every file before you edit it (`sudo cp <file> /root/`), never leave backups inside `/etc/kubernetes/manifests`, check which host you are on before each task, and verify each task the way it asks before moving on. Skip a task that is taking too long and come back to it.
- You may use the Kubernetes documentation (kubernetes.io/docs), the Falco docs and the Cilium docs, as in the exam.

### Set up the starting state

On **cp1**, save this as `mock-setup.sh` and run it with `bash mock-setup.sh`. Treat what it creates as the exam's starting state: don't study it to find answers.

```bash
#!/usr/bin/env bash
set -e
sudo apt-get install -y jq > /dev/null
for ns in mock-net mock-rbac mock-sh mock-psa mock-iso mock-scs mock-mon; do
  kubectl create namespace "$ns" --dry-run=client -o yaml | kubectl apply -f -
done

kubectl -n mock-rbac create serviceaccount deployer --dry-run=client -o yaml | kubectl apply -f -
kubectl create clusterrolebinding mock-legacy --clusterrole=cluster-admin \
  --serviceaccount=mock-rbac:deployer --dry-run=client -o yaml | kubectl apply -f -

cat <<'EOF' | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata: {name: app, namespace: mock-psa}
spec:
  replicas: 1
  selector: {matchLabels: {app: app}}
  template:
    metadata: {labels: {app: app}}
    spec:
      containers:
      - name: app
        image: busybox:1.36
        command: ["sleep", "86400"]
        securityContext:
          privileged: true
EOF

kubectl label namespace mock-scs mock-scs=enforced --overwrite
kubectl -n mock-scs create deployment pinned --image=registry.k8s.io/pause:3.10 --dry-run=client -o yaml | kubectl apply -f -

for d in alpha bravo charlie; do
  if [ "$d" = charlie ]; then EXTRA='httpd -f -p 4444 -h /tmp & '; else EXTRA=''; fi
  cat <<EOF | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata: {name: $d, namespace: mock-mon}
spec:
  replicas: 1
  selector: {matchLabels: {app: $d}}
  template:
    metadata: {labels: {app: $d}}
    spec:
      nodeSelector: {kubernetes.io/hostname: worker1}
      containers:
      - name: worker
        image: busybox:1.36
        command: ["sh", "-c", "${EXTRA}while true; do date > /tmp/beat; sleep 30; done"]
EOF
done

cat <<'EOF' | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata: {name: web, namespace: mock-mon}
spec:
  replicas: 1
  selector: {matchLabels: {app: web}}
  template:
    metadata: {labels: {app: web}}
    spec:
      nodeSelector: {kubernetes.io/hostname: worker1}
      containers:
      - name: web
        image: busybox:1.36
        command: ["sh", "-c", "mkdir -p /tmp/www && echo ok > /tmp/www/index.html && httpd -f -p 8080 -h /tmp/www"]
EOF

F=/etc/kubernetes/manifests/kube-apiserver.yaml
sudo cp "$F" /root/kube-apiserver.yaml.pre-mock
sudo sed -i '/--profiling=/d' "$F"
sudo sed -i 's/^\(\s*\)- kube-apiserver$/&\n\1- --profiling=true/' "$F"
echo "Setup done. Wait about a minute for the API server to restart, then start your timer."
```

Wait until `kubectl get nodes` answers again, then set a 60-minute timer.

## The tasks

Each task is worth one point and is scored all or nothing.

### Task 1: Default deny and one allowed path (Cluster Setup)

Host: cp1. Namespace: `mock-net`.

- A NetworkPolicy named `default-deny` selects every pod in `mock-net` and denies all ingress and all egress.
- A NetworkPolicy named `allow-api` lets pods labelled `app=api` receive TCP traffic on port 8080 only from pods labelled `app=web` in the same namespace.

### Task 2: Turn off API server profiling (Cluster Setup)

Host: cp1.

- The kube-apiserver runs with `--profiling=false`, as the CIS Benchmark recommends, and the API server is healthy.

### Task 3: Least-privilege service account (Cluster Hardening)

Host: cp1. Namespace: `mock-rbac`.

- The service account `deployer` can `create`, `get` and `list` Deployments in `mock-rbac`.
- It cannot delete Deployments, cannot read Secrets, and has no permissions in any other namespace. Remove whatever gives it more.

### Task 4: No unnecessary tokens (Cluster Hardening)

Host: cp1. Namespace: `mock-rbac`.

- The `default` service account in `mock-rbac` does not automount its token.
- A pod named `report` (image `busybox:1.36`, command `sleep 86400`) runs in `mock-rbac` with no service account token mounted.

### Task 5: AppArmor and seccomp (System Hardening)

Hosts: worker1 and cp1. Namespace: `mock-sh`.

- The AppArmor profile `k8s-deny-write` (it denies all file writes) is loaded in enforce mode on worker1.
- A pod named `hardened` (image `busybox:1.36`, command `sleep 86400`) runs on worker1 with that AppArmor profile and the `RuntimeDefault` seccomp profile.

### Task 6: Restricted Pod Security (Minimize Microservice Vulnerabilities)

Host: cp1. Namespace: `mock-psa`.

- The namespace enforces the `restricted` Pod Security Standard.
- The existing deployment `app` complies with `restricted` and has a ready pod running the compliant spec.

### Task 7: Sandbox an untrusted pod (Minimize Microservice Vulnerabilities)

Host: cp1. Namespace: `mock-iso`.

- A pod named `sandboxed` (image `busybox:1.36`, command `sleep 86400`) runs under gVisor through the RuntimeClass `gvisor`.

### Task 8: Trusted registries and pinned images (Supply Chain Security)

Host: cp1. Namespace: `mock-scs`.

- A ValidatingAdmissionPolicy `mock-registries` and a binding `mock-registries-binding` with `Deny` reject any pod whose containers use an image not from `registry.k8s.io/`, in namespaces labelled `mock-scs=enforced` only.
- The deployment `pinned` in `mock-scs` uses its image by digest (`@sha256:`) and is ready.

### Task 9: A custom Falco rule (Monitoring, Logging and Runtime Security)

Host: worker1, then cp1.

- `/etc/falco/falco_rules.local.yaml` contains a rule named `Mock shell in container` that fires when `sh`, `bash` or `ash` starts in a container in namespace `mock-mon`, with an output that begins with `Mock shell in container` and includes the pod name and namespace.
- Falco (`falco-modern-bpf`) is running, and the rule has fired at least once (trigger it with any shell command in a `mock-mon` pod).

### Task 10: Stop a suspicious workload and lock down another (Monitoring, Logging and Runtime Security)

Host: cp1 (worker1 if you need it). Namespace: `mock-mon`.

- One of the deployments `alpha`, `bravo` and `charlie` has a pod listening on TCP port 4444. Scale that deployment to 0 replicas and leave the other two at 1.
- The deployment `web` has a read-only root filesystem and still has a ready pod.

## Check and score

When the timer ends, stop working. On **cp1**, save this as `mock-check.sh` and run it with `bash mock-check.sh`:

```bash
#!/usr/bin/env bash
score=0
ok()  { echo "PASS  Task $1"; score=$((score+1)); }
bad() { echo "FAIL  Task $1"; }
k()   { kubectl "$@" 2>/dev/null; }

# Task 1
if k -n mock-net get netpol default-deny -o json | jq -e '.spec.podSelector == {} and (.spec.policyTypes|sort) == ["Egress","Ingress"] and (.spec.ingress // []) == [] and (.spec.egress // []) == []' >/dev/null \
 && k -n mock-net get netpol allow-api -o json | jq -e '.spec.podSelector.matchLabels.app == "api" and ([.spec.ingress[].from[].podSelector.matchLabels.app] | any(. == "web")) and ([.spec.ingress[].ports[].port] | any(. == 8080))' >/dev/null
then ok 1; else bad 1; fi

# Task 2
if sudo grep -q -- '--profiling=false' /etc/kubernetes/manifests/kube-apiserver.yaml \
 && k -n kube-system get pod kube-apiserver-cp1 -o json | jq -e 'any(.spec.containers[0].command[]; . == "--profiling=false")' >/dev/null \
 && [ "$(k get --raw=/readyz)" = "ok" ]
then ok 2; else bad 2; fi

# Task 3
SA=system:serviceaccount:mock-rbac:deployer
c() { k auth can-i "$@" --as=$SA; }
if [ "$(c create deployments -n mock-rbac)" = yes ] && [ "$(c get deployments -n mock-rbac)" = yes ] \
 && [ "$(c list deployments -n mock-rbac)" = yes ] && [ "$(c delete deployments -n mock-rbac)" = no ] \
 && [ "$(c list secrets -n mock-rbac)" = no ] && [ "$(c create deployments -n default)" = no ]
then ok 3; else bad 3; fi

# Task 4
if k -n mock-rbac get sa default -o json | jq -e '.automountServiceAccountToken == false' >/dev/null \
 && k -n mock-rbac get pod report -o json | jq -e '.status.phase == "Running"' >/dev/null \
 && ! k -n mock-rbac exec report -- ls /var/run/secrets/kubernetes.io/serviceaccount >/dev/null
then ok 4; else bad 4; fi

# Task 5
if k -n mock-sh get pod hardened -o json | jq -e '.spec.nodeName == "worker1" and ((.spec.securityContext.seccompProfile.type // .spec.containers[0].securityContext.seccompProfile.type) == "RuntimeDefault")' >/dev/null \
 && k -n mock-sh exec hardened -- cat /proc/1/attr/current | grep -q 'k8s-deny-write (enforce)'
then ok 5; else bad 5; fi

# Task 6
if k get ns mock-psa -o json | jq -e '.metadata.labels["pod-security.kubernetes.io/enforce"] == "restricted"' >/dev/null \
 && k -n mock-psa get deploy app -o json | jq -e '(.status.readyReplicas // 0) >= 1 and .status.updatedReplicas == .spec.replicas' >/dev/null \
 && k -n mock-psa get deploy app -o json | jq '{apiVersion: "v1", kind: "Pod", metadata: {name: "psa-probe", namespace: "mock-psa"}, spec: .spec.template.spec}' | kubectl create --dry-run=server -f - >/dev/null 2>&1
then ok 6; else bad 6; fi

# Task 7
if k -n mock-iso get pod sandboxed -o json | jq -e '.spec.runtimeClassName == "gvisor" and .status.phase == "Running"' >/dev/null \
 && k -n mock-iso exec sandboxed -- dmesg | grep -qi gvisor
then ok 7; else bad 7; fi

# Task 8
if [[ "$(kubectl -n mock-scs run probe --image=nginx --dry-run=server 2>&1)" == *mock-registries* ]] \
 && kubectl -n mock-scs run probe --image=registry.k8s.io/pause:3.10 --dry-run=server >/dev/null 2>&1 \
 && kubectl -n mock-mon run probe --image=nginx --dry-run=server >/dev/null 2>&1 \
 && k get validatingadmissionpolicybinding mock-registries-binding -o json | jq -e '.spec.validationActions == ["Deny"]' >/dev/null \
 && k -n mock-scs get deploy pinned -o json | jq -e '(.spec.template.spec.containers[0].image | contains("@sha256:")) and (.status.readyReplicas // 0) >= 1' >/dev/null
then ok 8; else bad 8; fi

# Task 9 is checked on worker1 (see below).
echo "INFO  Task 9: run the worker1 check and add 1 point if it passes"

# Task 10
if [ "$(k -n mock-mon get deploy charlie -o jsonpath='{.spec.replicas}')" = 0 ] \
 && [ "$(k -n mock-mon get deploy alpha -o jsonpath='{.spec.replicas}')" = 1 ] \
 && [ "$(k -n mock-mon get deploy bravo -o jsonpath='{.spec.replicas}')" = 1 ] \
 && k -n mock-mon get deploy web -o json | jq -e '.spec.template.spec.containers[0].securityContext.readOnlyRootFilesystem == true and (.status.readyReplicas // 0) >= 1 and .status.updatedReplicas == .spec.replicas' >/dev/null \
 && ! k -n mock-mon exec deploy/web -- touch /bin/probe
then ok 10; else bad 10; fi

echo "Score on cp1: $score of 9 (plus Task 9 from worker1)"
```

Then on **worker1**, check Task 9:

```bash
if sudo grep -q 'rule: Mock shell in container' /etc/falco/falco_rules.local.yaml \
 && systemctl is-active --quiet falco-modern-bpf \
 && sudo journalctl -u falco-modern-bpf --since "-2 hours" | grep 'Mock shell in container' | grep -q 'mock-mon'
then echo "PASS  Task 9"; else echo "FAIL  Task 9"; fi
```

Add the two results together for your score out of 10. Each script line says `PASS` or `FAIL` per task.

## Model solutions

Read these after scoring. Each ends with how to verify it.

### Task 1

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: {name: default-deny, namespace: mock-net}
spec:
  podSelector: {}
  policyTypes: [Ingress, Egress]
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: {name: allow-api, namespace: mock-net}
spec:
  podSelector:
    matchLabels: {app: api}
  policyTypes: [Ingress]
  ingress:
  - from:
    - podSelector:
        matchLabels: {app: web}
    ports:
    - {protocol: TCP, port: 8080}
```

Apply with `kubectl apply -f`. Verify with `kubectl -n mock-net describe netpol`: `default-deny` shows both policy types and no allowed traffic; `allow-api` shows one ingress rule from `app=web` on 8080/TCP.

### Task 2

```bash
sudo cp /etc/kubernetes/manifests/kube-apiserver.yaml /root/kube-apiserver.yaml.task2
sudo sed -i 's/--profiling=true/--profiling=false/' /etc/kubernetes/manifests/kube-apiserver.yaml
watch -n 2 sudo crictl ps --name kube-apiserver
```

Verify: the container restarts within a minute, `kubectl -n kube-system get pod kube-apiserver-cp1 -o yaml | grep profiling` shows `--profiling=false`, and `kubectl get --raw=/readyz` prints `ok`.

### Task 3

```bash
kubectl get clusterrolebindings -o custom-columns='NAME:.metadata.name,ROLE:.roleRef.name,SUBJECT:.subjects[*].name' | grep deployer
kubectl delete clusterrolebinding mock-legacy
kubectl -n mock-rbac create role deployer --verb=create,get,list --resource=deployments
kubectl -n mock-rbac create rolebinding deployer --role=deployer --serviceaccount=mock-rbac:deployer
```

Verify: `kubectl auth can-i create deployments -n mock-rbac --as=system:serviceaccount:mock-rbac:deployer` is `yes`; the same for `delete deployments`, `list secrets`, or `create deployments -n default` is `no`.

### Task 4

```bash
kubectl -n mock-rbac patch serviceaccount default -p '{"automountServiceAccountToken": false}'
kubectl -n mock-rbac run report --image=busybox:1.36 -- sleep 86400
```

The pod uses the `default` service account, which no longer automounts. Verify: `kubectl -n mock-rbac exec report -- ls /var/run/secrets/kubernetes.io/serviceaccount` fails with `No such file or directory`. Setting `automountServiceAccountToken: false` in the pod spec as well is also correct.

### Task 5

On **worker1**, if the profile file is missing, create it as in the AppArmor lab (`/etc/apparmor.d/k8s-deny-write` with `deny /** w,`), then load it:

```bash
sudo apparmor_parser -r /etc/apparmor.d/k8s-deny-write
sudo aa-status | grep k8s-deny-write
```

On **cp1**:

```yaml
apiVersion: v1
kind: Pod
metadata: {name: hardened, namespace: mock-sh}
spec:
  nodeSelector:
    kubernetes.io/hostname: worker1
  securityContext:
    appArmorProfile:
      type: Localhost
      localhostProfile: k8s-deny-write
    seccompProfile:
      type: RuntimeDefault
  containers:
  - name: app
    image: busybox:1.36
    command: ["sleep", "86400"]
```

Verify: `kubectl -n mock-sh exec hardened -- cat /proc/1/attr/current` prints `k8s-deny-write (enforce)` and `kubectl -n mock-sh exec hardened -- grep Seccomp /proc/1/status` shows `2`.

### Task 6

```bash
kubectl label namespace mock-psa pod-security.kubernetes.io/enforce=restricted pod-security.kubernetes.io/warn=restricted
```

The label prints a warning that the existing `app` pod violates `restricted`; it keeps running until replaced, which is why the deployment must be fixed too:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata: {name: app, namespace: mock-psa}
spec:
  replicas: 1
  selector: {matchLabels: {app: app}}
  template:
    metadata: {labels: {app: app}}
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 1000
        seccompProfile: {type: RuntimeDefault}
      containers:
      - name: app
        image: busybox:1.36
        command: ["sleep", "86400"]
        securityContext:
          allowPrivilegeEscalation: false
          capabilities: {drop: ["ALL"]}
```

Verify: `kubectl apply -f` prints no warnings, `kubectl -n mock-psa rollout status deployment/app` completes, and the old privileged pod is gone.

### Task 7

If the RuntimeClass is missing, create it (`handler: runsc`) as in the gVisor lab.

```yaml
apiVersion: v1
kind: Pod
metadata: {name: sandboxed, namespace: mock-iso}
spec:
  runtimeClassName: gvisor
  nodeSelector:
    kubernetes.io/hostname: worker1
  containers:
  - name: app
    image: busybox:1.36
    command: ["sleep", "86400"]
```

Verify: `kubectl -n mock-iso exec sandboxed -- dmesg` shows gVisor's boot messages.

### Task 8

```yaml
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicy
metadata: {name: mock-registries}
spec:
  failurePolicy: Fail
  matchConstraints:
    resourceRules:
    - apiGroups: [""]
      apiVersions: ["v1"]
      operations: ["CREATE", "UPDATE"]
      resources: ["pods"]
  validations:
  - expression: >-
      object.spec.containers.all(c, c.image.startsWith('registry.k8s.io/')) &&
      (!has(object.spec.initContainers) || object.spec.initContainers.all(c, c.image.startsWith('registry.k8s.io/')))
    message: "images must come from registry.k8s.io"
---
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata: {name: mock-registries-binding}
spec:
  policyName: mock-registries
  validationActions: [Deny]
  matchResources:
    namespaceSelector:
      matchLabels: {mock-scs: enforced}
```

Pin the image to the digest the node actually pulled:

```bash
DIGEST=$(kubectl -n mock-scs get pod -l app=pinned -o jsonpath='{.items[0].status.containerStatuses[0].imageID}')
echo $DIGEST
kubectl -n mock-scs set image deployment/pinned pause=$DIGEST
kubectl -n mock-scs rollout status deployment/pinned
```

Verify: `kubectl -n mock-scs run t --image=nginx --dry-run=server` is denied by `mock-registries`; the same in `mock-mon` is accepted; the deployment's image ends in `@sha256:` and a digest.

### Task 9

On **worker1**:

```bash
sudo tee -a /etc/falco/falco_rules.local.yaml > /dev/null <<'EOF'

- rule: Mock shell in container
  desc: A shell started in a container in namespace mock-mon
  condition: spawned_process and container and proc.name in (sh, bash, ash) and k8s.ns.name = "mock-mon"
  output: "Mock shell in container (pod=%k8s.pod.name ns=%k8s.ns.name command=%proc.cmdline)"
  priority: NOTICE
  tags: [mock]
EOF
sudo systemctl restart falco-modern-bpf
systemctl is-active falco-modern-bpf
```

On **cp1**, trigger it: `kubectl -n mock-mon exec deploy/alpha -- sh -c 'echo test'`. Verify on worker1: `sudo journalctl -u falco-modern-bpf --since "-5 min" | grep "Mock shell"` shows the alert with `ns=mock-mon` and the pod name.

### Task 10

Find the listener. The quick way uses busybox's `netstat` in each pod:

```bash
for d in alpha bravo charlie; do echo "== $d"; kubectl -n mock-mon exec deploy/$d -- netstat -tln; done
kubectl -n mock-mon scale deployment charlie --replicas=0
```

Only `charlie` shows `:4444`. Without tools in the image, use worker1: `sudo crictl ps`, `sudo crictl inspect --output go-template --template '{{.info.pid}}' <id>`, then `sudo nsenter -t <pid> -n ss -tlnp`. Then make `web` read-only:

```bash
kubectl -n mock-mon patch deployment web --type=json -p '[
  {"op":"add","path":"/spec/template/spec/containers/0/securityContext","value":{"readOnlyRootFilesystem":true}},
  {"op":"add","path":"/spec/template/spec/containers/0/volumeMounts","value":[{"name":"tmp","mountPath":"/tmp"}]},
  {"op":"add","path":"/spec/template/spec/volumes","value":[{"name":"tmp","emptyDir":{}}]}
]'
kubectl -n mock-mon rollout status deployment/web
```

Verify: `kubectl -n mock-mon get deploy` shows `charlie` 0/0 and the others 1/1, and `kubectl -n mock-mon exec deploy/web -- touch /bin/x` fails with `Read-only file system`.

## Review your result

1. Write down your score out of 10. The target is **7 or more**.
2. For each task you missed, note what went wrong (didn't know the field, ran out of time, wrong host, didn't verify) and the topic to revise:

   | Task | Revise |
   |---|---|
   | 1 | NetworkPolicy fundamentals: default deny, selectors and how policies add up |
   | 2 | The CIS Kubernetes Benchmark with kube-bench; hardening the API server, kubelet and etcd |
   | 3 | RBAC in practice: Roles, ClusterRoles, bindings and kubectl auth can-i |
   | 4 | Service accounts with care: default accounts, token automount and bound tokens |
   | 5 | AppArmor profiles for pods; seccomp for pods |
   | 6 | Pod Security Standards and Pod Security Admission; securityContext in depth |
   | 7 | Isolation and multi-tenancy: sandboxed runtimes with RuntimeClass |
   | 8 | Allowing only trusted registries and pinned images; ValidatingAdmissionPolicy |
   | 9 | Writing and tuning Falco rules: conditions, macros, lists and outputs |
   | 10 | Investigating a suspicious pod; immutable containers at runtime |

3. Repeat the missed tasks on a fresh state a few days later, without the model solutions.

## Check your work

- `mock-check.sh` on cp1 and the Task 9 check on worker1 together show at least 7 `PASS` lines.
- You have a written revision list with a topic for every task you missed.

## Clean up

Delete what the mock exam created. The fixes to the API server (profiling off) and Falco can stay.

```bash
kubectl delete namespace mock-net mock-rbac mock-sh mock-psa mock-iso mock-scs mock-mon
kubectl delete clusterrolebinding mock-legacy --ignore-not-found
kubectl delete validatingadmissionpolicybinding mock-registries-binding --ignore-not-found
kubectl delete validatingadmissionpolicy mock-registries --ignore-not-found
rm -f mock-setup.sh mock-check.sh
```

On worker1 you can leave the `Mock shell in container` rule or remove it from `/etc/falco/falco_rules.local.yaml` and restart `falco-modern-bpf`. To get back exactly to the state before the exam, stop both VMs and restore the snapshots from your own computer: `multipass restore --destructive cp1.pre-mock` and `multipass restore --destructive worker1.pre-mock`.
