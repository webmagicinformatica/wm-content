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

Each guardrail is a `ValidatingPolicy`: its check is written in CEL, the same expression language the Kubernetes API server uses. The policies skip system and tool namespaces, so only your workloads are checked, and each has a message that tells people how to fix the problem.

```bash
mkdir -p policies
cat > policies/guardrails.yaml <<'YAML'
apiVersion: policies.kyverno.io/v1
kind: ValidatingPolicy
metadata:
  name: require-team-label
spec:
  validationActions: [Audit]
  matchConstraints:
    namespaceSelector:
      matchExpressions:
        - key: kubernetes.io/metadata.name
          operator: NotIn
          values: [kube-system, kyverno, monitoring, argocd, local-path-storage, chaos-mesh]
    resourceRules:
      - apiGroups: [apps]
        apiVersions: [v1]
        operations: [CREATE, UPDATE]
        resources: [deployments]
  validations:
    - message: "Add a team label to the Deployment, for example team: platform-team."
      expression: >-
        object.metadata.?labels[?'team'].orValue('') != ''
---
apiVersion: policies.kyverno.io/v1
kind: ValidatingPolicy
metadata:
  name: require-requests
spec:
  validationActions: [Audit]
  matchConstraints:
    namespaceSelector:
      matchExpressions:
        - key: kubernetes.io/metadata.name
          operator: NotIn
          values: [kube-system, kyverno, monitoring, argocd, local-path-storage, chaos-mesh]
    resourceRules:
      - apiGroups: [""]
        apiVersions: [v1]
        operations: [CREATE, UPDATE]
        resources: [pods]
  validations:
    - message: "Set resources.requests.cpu and resources.requests.memory on every container."
      expression: >-
        object.spec.containers.all(c,
          has(c.resources) && has(c.resources.requests) &&
          has(c.resources.requests.cpu) && has(c.resources.requests.memory))
---
apiVersion: policies.kyverno.io/v1
kind: ValidatingPolicy
metadata:
  name: disallow-latest-tag
spec:
  validationActions: [Audit]
  matchConstraints:
    namespaceSelector:
      matchExpressions:
        - key: kubernetes.io/metadata.name
          operator: NotIn
          values: [kube-system, kyverno, monitoring, argocd, local-path-storage, chaos-mesh]
    resourceRules:
      - apiGroups: [""]
        apiVersions: [v1]
        operations: [CREATE, UPDATE]
        resources: [pods]
  validations:
    - message: "Use a fixed image tag such as 7.1.0, not latest."
      expression: >-
        object.spec.containers.all(c, !c.image.endsWith(':latest'))
YAML
kubectl apply -f policies/guardrails.yaml
kubectl get validatingpolicy
```

The last command lists the three policies with `READY` `true`. Kyverno also applies the Pod policies to Deployments and other controllers automatically, so problems show up before any Pod is created. (Older guides use `kind: ClusterPolicy`; Kyverno 1.20 no longer accepts it.)

## Read the reports and fix podinfo

1. Kyverno's background scan writes a PolicyReport per resource. After a minute, list the reports in the `demo` namespace:

```bash
kubectl get policyreports -n demo
```

Each row shows the resource with `PASS`, `FAIL`, `WARN`, `ERROR` and `SKIP` counts. The podinfo Deployment has one `FAIL`.

2. See which rule failed and why:

```bash
kubectl get policyreports -n demo -o yaml | grep -B5 -A3 "result: fail"
```

The output shows the `require-team-label` policy and your message. podinfo already has requests and a fixed tag, so only the label is missing.

3. Fix the manifest: in `apps/podinfo/podinfo.yaml`, under the Deployment's `metadata.labels`, add `team: platform-team` below `app.kubernetes.io/name: podinfo`. Then apply it and check again after a minute:

```bash
kubectl apply -f apps/podinfo/podinfo.yaml
kubectl get policyreports -n demo
```

The podinfo Deployment's row now shows `FAIL` `0`.

## Enforce and read a rejection

1. Switch all three policies from `Audit` to `Deny`, which enforces them:

```bash
sed -i 's/validationActions: \[Audit\]/validationActions: [Deny]/' policies/guardrails.yaml
kubectl apply -f policies/guardrails.yaml
```

2. Try a Deployment that breaks every rule:

```bash
kubectl create deployment bad --image=nginx:latest -n demo
```

The request is rejected. The error says the Deployment was blocked by the admission webhook and lists each policy that failed with your message: the missing team label, the missing requests and the `latest` tag. That message is the guardrail explaining itself: a developer can fix all three without asking anyone.

## Generate tenant defaults

1. A `GeneratingPolicy` creates resources when something else appears: here, a NetworkPolicy and a ResourceQuota for every namespace with the `platform/tenant` label. `synchronize` puts them back if someone deletes them. Kyverno's Helm chart already lets it create these two kinds.

```bash
cat > policies/tenant-defaults.yaml <<'YAML'
apiVersion: policies.kyverno.io/v1
kind: GeneratingPolicy
metadata:
  name: tenant-defaults
spec:
  evaluation:
    synchronize:
      enabled: true
  matchConstraints:
    objectSelector:
      matchExpressions:
        - key: platform/tenant
          operator: Exists
    resourceRules:
      - apiGroups: [""]
        apiVersions: [v1]
        operations: [CREATE, UPDATE]
        resources: [namespaces]
  variables:
    - name: namespace
      expression: object.metadata.name
    - name: defaults
      expression: >-
        [
          {
            "apiVersion": dyn("networking.k8s.io/v1"),
            "kind": dyn("NetworkPolicy"),
            "metadata": dyn({"name": "default-deny", "namespace": variables.namespace}),
            "spec": dyn({"podSelector": {}, "policyTypes": ["Ingress", "Egress"]})
          },
          {
            "apiVersion": dyn("v1"),
            "kind": dyn("ResourceQuota"),
            "metadata": dyn({"name": "tenant-quota", "namespace": variables.namespace}),
            "spec": dyn({"hard": {"requests.cpu": "2", "requests.memory": "2Gi", "pods": "20"}})
          }
        ]
  generate:
    - expression: generator.Apply(variables.namespace, variables.defaults)
YAML
kubectl apply -f policies/tenant-defaults.yaml
kubectl get generatingpolicy
```

The policy is listed as `tenant-defaults`.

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
