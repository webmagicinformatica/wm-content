# Policy as code and guardrails: Kyverno, OPA Gatekeeper and ValidatingAdmissionPolicy

A platform team writes a wiki page of rules: every workload needs an owner label, no container runs as root, images come only from the company registry. Six months later, a third of the cluster breaks at least one rule, and nobody noticed. Rules on a wiki are suggestions. **Policy as code** turns them into automatic checks that run every time something changes.

## Guardrails, not gates

A **gate** is a manual review: a person reads every change and approves it, so work queues up behind them. A **guardrail** is an automatic check that stops an unsafe change and explains why, while everything safe passes straight through. Guardrails on a mountain road don't stop you driving; they stop you going over the edge.

## Where policies run

Run the same rules at three points:

| Where | When | Why |
|---|---|---|
| **CI** | On manifests and Terraform plans in a pull request | Fastest feedback; the developer fixes it before merging (shift left) |
| **Admission** | When the Kubernetes API server receives a request | The last line: nothing unsafe gets in, whatever route it took |
| **Audit** | Continuously, on what already runs | Finds old workloads that break new rules |

## Kyverno

**Kyverno** is a CNCF policy engine whose policies are plain Kubernetes YAML, so there is no new language to learn. A policy can:

- **validate** resources and reject or report bad ones;
- **mutate** resources to add defaults, such as a missing label or resource limits;
- **generate** new resources, such as a default NetworkPolicy in every new namespace;
- **verify images**, checking signatures before a pod may run.

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: require-team-label
spec:
  validationFailureAction: Audit
  rules:
    - name: check-team-label
      match:
        any:
          - resources:
              kinds: [Deployment]
      validate:
        message: "Add a team label. See https://docs.example.com/labels"
        pattern:
          metadata:
            labels:
              team: "?*"
```

The **kyverno CLI** runs the same policy in CI: `kyverno apply` checks manifests against policies, and `kyverno test` runs test cases for the policies themselves. In the cluster, Kyverno writes results to **PolicyReports** you can query and display.

## OPA Gatekeeper

**OPA Gatekeeper** uses the Open Policy Agent and its language, **Rego**. You write a **ConstraintTemplate** that holds the Rego logic, then a **Constraint** that applies it to chosen resources with parameters:

```rego
package requiredteam

violation[{"msg": msg}] {
  not input.review.object.metadata.labels.team
  msg := "Add a team label. See https://docs.example.com/labels"
}
```

Gatekeeper also audits existing resources. Because OPA is general-purpose, the same skills check files outside Kubernetes: **Conftest** runs Rego policies against Terraform plans, Dockerfiles and other configuration in CI.

## ValidatingAdmissionPolicy

**ValidatingAdmissionPolicy** is built into Kubernetes and stable since Kubernetes 1.30. Rules are **CEL** (Common Expression Language) expressions, and a **ValidatingAdmissionPolicyBinding** says where the policy applies and whether to deny, warn or audit. Nothing extra to install:

```yaml
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicy
metadata:
  name: require-team-label
spec:
  failurePolicy: Fail
  matchConstraints:
    resourceRules:
      - apiGroups: ["apps"]
        apiVersions: ["v1"]
        operations: ["CREATE", "UPDATE"]
        resources: ["deployments"]
  validations:
    - expression: "has(object.metadata.labels) && 'team' in object.metadata.labels"
      message: "Add a team label. See https://docs.example.com/labels"
```

It suits simple checks. For mutation, generation, image verification or reports, you still want Kyverno or Gatekeeper. A built-in **MutatingAdmissionPolicy** is following the same path for mutations; check the Kubernetes documentation for its current status.

## Common platform policies

- Require **owner and team labels**.
- Require **resource requests and limits**.
- Disallow the **latest** image tag.
- Disallow **privileged** pods and running as root.
- Allow images only from **approved registries**.
- Require **signed images**.

## Rolling out without breaking teams

1. Start every new policy in **audit mode** (Kyverno `Audit`, a Gatekeeper `dryrun` enforcement action, or an `Audit` binding).
2. **Publish the reports**, so each team sees what it needs to fix, ideally on its page in the portal.
3. Give teams time, then switch to **enforce**.
4. Give every rejection a **clear message and a link to the fix**. "Denied by policy" teaches nothing; "Add a team label: see this page" fixes the problem in a minute.

## Try it

1. Install the kyverno CLI on your laptop.
2. Save the ClusterPolicy above as `policy.yaml` and a Deployment without a `team` label as `deploy.yaml`.
3. Run `kyverno apply policy.yaml --resource deploy.yaml` and read the failure message.
4. Add the label and run it again; it passes.

## Common mistakes

- Enforcing a new policy on day one and breaking running deployments.
- Writing rejection messages that don't say how to fix the problem.
- Checking only at admission, so developers find out after they merge.
- Running two engines with overlapping rules and conflicting messages.

## Key terms

- **Policy as code**: rules written as code, versioned and checked automatically.
- **Admission control**: checks the Kubernetes API server runs before storing an object.
- **Kyverno**: a Kubernetes-native policy engine using YAML policies.
- **Rego**: the policy language of Open Policy Agent.
- **CEL**: the Common Expression Language used by ValidatingAdmissionPolicy.
