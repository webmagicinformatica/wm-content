# ValidatingAdmissionPolicy: built-in admission rules with CEL

A team keeps deploying with 50 replicas "just to be safe", and another keeps shipping containers that run as root. You want the cluster to refuse both, with a clear message, in the production namespaces only. A few years ago that meant installing and running an admission webhook. Today the API server can do it on its own.

## What it is and why it matters

A **ValidatingAdmissionPolicy** is an admission rule built into the API server. It has been generally available since Kubernetes v1.30, in the `admissionregistration.k8s.io/v1` API group. Rules are written in **CEL**, the Common Expression Language: short expressions that return true (allow) or false (reject).

Because it runs inside the API server, there is no extra pod to deploy, no webhook certificate to manage and no network call that can time out. It is the quickest way to add a cluster rule, and you can write one with nothing but `kubectl`.

## How it works: two objects

A rule always needs two objects:

1. **The policy** says *what* to check: which resources and operations it matches (`matchConstraints`) and the `validations`, each with a CEL `expression` and a `message`.
2. **The binding** (ValidatingAdmissionPolicyBinding) says *where* and *how*: the `policyName`, the `validationActions`, and optionally `matchResources` with a `namespaceSelector` to limit it to some namespaces.

A policy with no binding does nothing. This catches people out in the exam.

## Validation actions

| Action | What happens when the expression is false |
|---|---|
| `Deny` | The request is rejected with the message |
| `Warn` | The request is allowed and the client sees a warning |
| `Audit` | The request is allowed and the failure is recorded in the audit event |

You can combine `Warn` and `Audit`, or `Deny` and `Audit`, but not `Deny` and `Warn`. A common rollout is to start with `Warn` and `Audit`, read the results, then switch to `Deny`.

## CEL expressions

In an expression, `object` is the incoming object and `oldObject` the existing one on an update. Some useful patterns:

- `object.spec.replicas <= 5`
- `object.spec.template.spec.containers.all(c, c.image.startsWith('registry.example.com/'))`
- `object.spec.template.spec.containers.all(c, has(c.securityContext) && has(c.securityContext.runAsNonRoot) && c.securityContext.runAsNonRoot == true)`

`all()` checks every item in a list, and `has()` tests whether an optional field is set before you read it. Reading a field that is not set makes the expression fail with an error, so guard optional fields with `has()`.

## Parameters

To keep a limit out of the CEL, the policy can declare a `paramKind`, for example a ConfigMap. The binding's `paramRef` names the actual object, and the expression reads it through `params`, for example `object.spec.replicas <= int(params.data.maxReplicas)`. Different bindings can then apply the same policy with different limits.

## A worked example

```yaml
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicy
metadata:
  name: max-replicas
spec:
  failurePolicy: Fail
  matchConstraints:
    resourceRules:
    - apiGroups: ["apps"]
      apiVersions: ["v1"]
      operations: ["CREATE", "UPDATE"]
      resources: ["deployments"]
  validations:
  - expression: "object.spec.replicas <= 5"
    message: "replicas must be 5 or fewer"
---
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata:
  name: max-replicas-prod
spec:
  policyName: max-replicas
  validationActions: ["Deny"]
  matchResources:
    namespaceSelector:
      matchLabels:
        env: prod
```

Label a namespace `env=prod` and create a deployment with 8 replicas in it. The API server refuses it with an error that names the policy, the binding and your message. The same deployment in an unlabelled namespace is accepted, because the binding does not match there.

## Mutating policies and other tools

**MutatingAdmissionPolicy** uses the same policy-and-binding model to change objects, for example to add default labels. It is newer: check its status in your Kubernetes version before relying on it. Kyverno and OPA Gatekeeper are admission webhooks you install. They add things built-in policies do not, such as generating resources, verifying image signatures and reporting on existing objects, but they are extra components to run and secure.

## Try it

1. Run `kubectl create namespace prod-test` and `kubectl label namespace prod-test env=prod`.
2. Apply the policy and binding above.
3. Run `kubectl create deployment web --image=nginx --replicas=8 -n prod-test` and read the error.
4. Run the same command in the `default` namespace and see that it is accepted.
5. Change `validationActions` to `["Warn"]`, apply, and try again in `prod-test`: the deployment is created with a warning.
6. Clean up: delete the binding, the policy, the `prod-test` namespace and the `web` deployment in `default`.

## Exam tips

- Always create both the policy and the binding, and check that `policyName` matches.
- Use `namespaceSelector` in the binding to limit the rule to labelled namespaces, and label the namespace if the task asks.
- `Deny` rejects, `Warn` only warns, `Audit` only records. `Deny` and `Warn` cannot be used together.
- For a deployment, containers are under `object.spec.template.spec.containers`; for a pod, `object.spec.containers`.

## Key terms

- **Admission control**: checks the API server runs after authentication and authorization, before saving an object.
- **CEL**: the Common Expression Language used to write the rules.
- **Binding**: the object that turns a policy on, for some resources, with chosen actions.
- **paramKind**: the kind of object that holds a policy's configurable values.
