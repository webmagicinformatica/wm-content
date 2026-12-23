# Pod admission: admission controllers and Pod Security Admission

When you run `kubectl apply`, your request doesn't go straight into etcd. It passes a series of checks in the API server, and some of them can change the object or refuse it outright. Those checks are **admission controllers**. Knowing where they sit explains many surprises: a Pod that gains a service account you never wrote, a namespace that refuses privileged Pods, or a Deployment that's created but never gets any Pods.

## The path of a request

1. **Authentication**: who are you? (a certificate, a token)
2. **Authorization**: are you allowed to do this? (RBAC)
3. **Mutating admission**: plug-ins and webhooks that may change the object, for example adding defaults.
4. **Schema validation**: is the object well formed?
5. **Validating admission**: plug-ins, webhooks and policies that accept or refuse the object, without changing it.
6. **Persisted to etcd.**

A refusal at any step returns an error to the client and nothing is stored.

## Built-in admission plug-ins

The API server ships with many plug-ins, and a sensible set is on by default. A few you'll meet:

| Plug-in | What it does |
|---|---|
| `NamespaceLifecycle` | refuses new objects in a namespace that's being deleted, and protects `default`, `kube-system` and `kube-public` |
| `LimitRanger` | applies a namespace's LimitRange defaults and limits to Pods |
| `ServiceAccount` | adds the `default` service account and its token volume to Pods |
| `DefaultStorageClass` | sets the default StorageClass on PVCs that don't name one |
| `ResourceQuota` | refuses objects that would exceed a namespace's quota |
| `PodSecurity` | enforces Pod Security Standards (below) |
| `NodeRestriction` | limits what a kubelet may change to its own node and Pods |

To turn on an extra plug-in, edit the API server's static Pod manifest on the control plane node:

```yaml
# /etc/kubernetes/manifests/kube-apiserver.yaml
    - --enable-admission-plugins=NodeRestriction,AlwaysPullImages
```

The default set stays on; the flag adds to it. `--disable-admission-plugins` turns one off. The kubelet restarts the API server when you save, so check it comes back with `kubectl get nodes`.

## Pod Security Standards

Kubernetes defines three levels of Pod security:

| Level | Allows |
|---|---|
| **privileged** | anything: no restrictions |
| **baseline** | blocks the known privilege escalations: privileged containers, host namespaces (`hostNetwork`, `hostPID`), `hostPath` volumes, host ports, added capabilities beyond a safe list |
| **restricted** | baseline plus hardening: must run as non-root, `allowPrivilegeEscalation: false`, drop `ALL` capabilities, a `RuntimeDefault` seccomp profile |

## Pod Security Admission

The `PodSecurity` plug-in enforces those levels per namespace, using labels:

```bash
kubectl label namespace team-a \
  pod-security.kubernetes.io/enforce=restricted \
  pod-security.kubernetes.io/enforce-version=v1.37 \
  pod-security.kubernetes.io/warn=restricted \
  pod-security.kubernetes.io/audit=restricted
```

`enforce-version` pins the rules of one Kubernetes release, so an upgrade doesn't tighten them under running workloads; `latest` (the default) follows each upgrade.

There are three modes, and you can use different levels for each:

- **enforce**: Pods that break the level are refused.
- **warn**: the client sees a warning, but the Pod is admitted.
- **audit**: the violation is recorded in the API server's audit log, and the Pod is admitted.

A common rollout is `warn=restricted` and `audit=restricted` first, while `enforce=baseline`, then raise enforce once the warnings stop.

## What a refusal looks like

A bare Pod that breaks the enforce level fails immediately:

```text
Error from server (Forbidden): pods "web" is forbidden: violates PodSecurity "restricted:v1.37": allowPrivilegeEscalation != false ...
```

A **Deployment** is different. The Deployment and its ReplicaSet are admitted, because they aren't Pods. The ReplicaSet controller then tries to create Pods, and those are refused. `kubectl get deploy` shows 0/3 ready, and the reason is in the ReplicaSet's events: `kubectl describe rs`. With `warn` set, `kubectl apply` of the Deployment prints the warning up front.

## Dynamic admission in one paragraph

Beyond the built-in plug-ins you can add your own rules. **Admission webhooks** (MutatingWebhookConfiguration and ValidatingWebhookConfiguration) call an HTTPS service you run; tools like Kyverno and OPA Gatekeeper work this way. **ValidatingAdmissionPolicy** expresses rules in CEL directly in the API server, with no webhook to run.

## Try it

1. Create namespace `psa-lab` and label it `enforce=baseline`.
2. Try to run a Pod with `securityContext.privileged: true`: it's refused.
3. Add `warn=restricted` and run a plain `nginx` Pod: it's admitted with a warning listing what restricted would block.

## Key terms

- **Admission controller**: a step in the API server that may change or refuse a request after authorization.
- **Pod Security Standards**: the privileged, baseline and restricted levels.
- **Pod Security Admission**: the built-in plug-in that enforces those levels per namespace with labels.
