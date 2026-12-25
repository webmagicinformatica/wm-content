# Lab: Guardrails with Kyverno: audit, enforce and explain

## Goal

Install Kyverno on your lab cluster and add three guardrails: every Deployment needs a `team` label, every container needs CPU and memory requests, and no image may use the `latest` tag. You'll roll them out the safe way (audit, read the reports, fix, then enforce) and add a generate policy that gives every new tenant namespace a default-deny NetworkPolicy and a ResourceQuota.

## Where and cost

- **Where:** your `platform-lab` Codespace and its kind cluster.
- **Time:** about 35 minutes.
- **Cost:** free within your Codespaces hours.

## Before you start

Continue in your `platform-lab` Codespace from the earlier labs. Make sure the cluster is up, and podinfo is running (re-apply it if you reset the cluster):

```bash
bash scripts/cluster.sh
kubectl apply -f apps/podinfo/podinfo.yaml
kubectl get pods -n demo
```

## Install Kyverno

```bash
helm repo add kyverno https://kyverno.github.io/kyverno/
helm repo update
helm install kyverno kyverno/kyverno -n kyverno --create-namespace --wait
kubectl get pods -n kyverno
```

After a minute or two, the Kyverno controller pods (admission, background, cleanup and reports) show `Running`.

## Apply the policies in Audit mode

The policies skip system and tool namespaces, so only your workloads are checked. Each rule has a message that tells people how to fix the problem.

```bash
mkdir -p policies
cat > policies/guardrails.yaml <<'YAML'
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: require-team-label
spec:
  background: true
  rules:
    - name: check-team-label
      match:
        any:
          - resources:
              kinds: [Deployment]
      exclude:
        any:
          - resources:
              namespaces: [kube-system, kyverno, monitoring, argocd, local-path-storage, chaos-mesh]
      validate:
        failureAction: Audit
        message: "Add a team label to the Deployment, for example team: platform-team."
        pattern:
          metadata:
            labels:
              team: "?*"
---
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: require-requests
spec:
  background: true
  rules:
    - name: check-requests
      match:
        any:
          - resources:
              kinds: [Pod]
      exclude:
        any:
          - resources:
              namespaces: [kube-system, kyverno, monitoring, argocd, local-path-storage, chaos-mesh]
      validate:
        failureAction: Audit
        message: "Set resources.requests.cpu and resources.requests.memory on every container."
        pattern:
          spec:
            containers:
              - resources:
                  requests:
                    cpu: "?*"
                    memory: "?*"
---
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: disallow-latest-tag
spec:
  background: true
  rules:
    - name: check-image-tag
      match:
        any:
          - resources:
              kinds: [Pod]
      exclude:
        any:
          - resources:
              namespaces: [kube-system, kyverno, monitoring, argocd, local-path-storage, chaos-mesh]
      validate:
        failureAction: Audit
        message: "Use a fixed image tag such as 7.1.0, not latest."
        pattern:
          spec:
            containers:
              - image: "!*:latest"
YAML
kubectl apply -f policies/guardrails.yaml
kubectl get clusterpolicy
```

The last command lists the three policies with `READY` `True`. Kyverno also applies the Pod rules to Deployments and other controllers automatically, so problems show up before any Pod is created. (Older guides put `validationFailureAction` under `spec` instead of `failureAction` under each rule; the per-rule field is the current one.)

## Read the reports and fix podinfo

1. Kyverno's background scan writes a PolicyReport per resource. After a minute, list the reports in the `demo` namespace:

```bash
kubectl get policyreports -n demo
```

Each row shows the resource with `PASS`, `FAIL`, `WARN`, `ERROR` and `SKIP` counts. The podinfo Deployment has one `FAIL`.

2. See which rule failed and why:

```bash
kubectl get policyreports -n demo -o yaml | grep -B3 -A3 "result: fail"
```

The output shows the `require-team-label` policy, the `check-team-label` rule and your message. podinfo already has requests and a fixed tag, so only the label is missing.

3. Fix the manifest: in `apps/podinfo/podinfo.yaml`, under the Deployment's `metadata.labels`, add `team: platform-team` below `app.kubernetes.io/name: podinfo`. Then apply it and check again after a minute:

```bash
kubectl apply -f apps/podinfo/podinfo.yaml
kubectl get policyreports -n demo
```

The podinfo Deployment's row now shows `FAIL` `0`.

## Enforce and read a rejection

1. Switch all three policies to Enforce:

```bash
sed -i 's/failureAction: Audit/failureAction: Enforce/' policies/guardrails.yaml
kubectl apply -f policies/guardrails.yaml
```

2. Try a Deployment that breaks every rule:

```bash
kubectl create deployment bad --image=nginx:latest -n demo
```

The request is rejected. The error says the Deployment was blocked by the admission webhook and lists each policy and rule with your message: the missing team label, the missing requests and the `latest` tag. That message is the guardrail explaining itself: a developer can fix all three without asking anyone.

## Generate tenant defaults

1. Kyverno needs permission to create NetworkPolicies and ResourceQuotas for you. This ClusterRole adds it to Kyverno's own roles through aggregation labels:

```bash
cat > policies/tenant-defaults.yaml <<'YAML'
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: kyverno-tenant-defaults
  labels:
    rbac.kyverno.io/aggregate-to-background-controller: "true"
    rbac.kyverno.io/aggregate-to-admission-controller: "true"
rules:
  - apiGroups: ["networking.k8s.io"]
    resources: ["networkpolicies"]
    verbs: ["get", "list", "watch", "create", "update", "patch", "delete"]
  - apiGroups: [""]
    resources: ["resourcequotas"]
    verbs: ["get", "list", "watch", "create", "update", "patch", "delete"]
---
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: tenant-defaults
spec:
  rules:
    - name: default-deny
      match:
        any:
          - resources:
              kinds: [Namespace]
              selector:
                matchExpressions:
                  - key: platform/tenant
                    operator: Exists
      generate:
        apiVersion: networking.k8s.io/v1
        kind: NetworkPolicy
        name: default-deny
        namespace: "{{request.object.metadata.name}}"
        synchronize: true
        data:
          spec:
            podSelector: {}
            policyTypes: [Ingress, Egress]
    - name: quota
      match:
        any:
          - resources:
              kinds: [Namespace]
              selector:
                matchExpressions:
                  - key: platform/tenant
                    operator: Exists
      generate:
        apiVersion: v1
        kind: ResourceQuota
        name: tenant-quota
        namespace: "{{request.object.metadata.name}}"
        synchronize: true
        data:
          spec:
            hard:
              requests.cpu: "2"
              requests.memory: 2Gi
              pods: "20"
YAML
kubectl apply -f policies/tenant-defaults.yaml || { sleep 10; kubectl apply -f policies/tenant-defaults.yaml; }
```

Kyverno checks that it has permission to create the generated kinds when you apply the policy. The ClusterRole in the same file grants that, but Kubernetes takes a few seconds to add it to Kyverno's roles, so the first apply can be rejected with a permissions error. The command retries once after ten seconds.

2. Create a tenant namespace with the label:

```bash
cat <<'YAML' | kubectl apply -f -
apiVersion: v1
kind: Namespace
metadata:
  name: team-a
  labels:
    platform/tenant: team-a
YAML
kubectl get networkpolicy,resourcequota -n team-a
```

Within a few seconds, the namespace has a NetworkPolicy `default-deny` and a ResourceQuota `tenant-quota`. Nobody ran a command to create them.

3. Commit the policies:

```bash
git add policies apps && git commit -m "Kyverno guardrails and tenant defaults" && git push
```

## Check your work

- `kubectl create deployment bad --image=nginx:latest -n demo` is rejected with your policies' messages.
- `kubectl get networkpolicy,resourcequota -n team-a` lists `default-deny` and `tenant-quota` in the namespace labelled `platform/tenant=team-a`.

## Clean up

Delete the test namespace, because the next lab creates `team-a` from Git:

```bash
kubectl delete namespace team-a
```

Keep Kyverno and the enforced policies: the next lab's tenant manifests are written to pass them. Stop the Codespace when you take a break; `scripts/reset.sh` deletes the kind cluster and everything the labs made.
