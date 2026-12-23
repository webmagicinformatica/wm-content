# OPA Gatekeeper: constraint templates and constraints

Your organisation wants every namespace to carry an `owner` label, so someone can be called when it breaks. Some namespaces were made months ago without one, and new ones keep appearing without it too. You need two things: a rule that refuses new namespaces without the label, and a list of the ones that already break it. OPA Gatekeeper gives you both.

## What it is and why it matters

**Open Policy Agent (OPA)** is a general policy engine whose rules are written in a language called **Rego**. **OPA Gatekeeper** runs OPA inside Kubernetes as a **validating admission webhook**: the API server sends each matching create or update request to Gatekeeper, and Gatekeeper answers allow or deny. Gatekeeper also has an **audit** process that checks objects already in the cluster against the same rules.

Gatekeeper is installed into the `gatekeeper-system` namespace. You don't usually write raw webhooks: you write two kinds of objects.

## Two objects: template and constraint

| Object | API | What it does |
|---|---|---|
| **ConstraintTemplate** | `templates.gatekeeper.sh/v1` | Defines a new kind (for example `K8sRequiredLabels`), the parameters it accepts, and the Rego that finds violations |
| **Constraint** | `constraints.gatekeeper.sh/v1beta1` | An object of that new kind: which resources it applies to (`match`) and the values to use (`parameters`) |

Think of the template as a function and the constraint as a call to it. One template, such as "required labels", can back many constraints: one for namespaces needing `owner`, another for deployments needing `app`.

The template's `metadata.name` must be the lowercase form of the kind it creates: `k8srequiredlabels` for `K8sRequiredLabels`.

## The Rego, line by line

```yaml
apiVersion: templates.gatekeeper.sh/v1
kind: ConstraintTemplate
metadata:
  name: k8srequiredlabels
spec:
  crd:
    spec:
      names:
        kind: K8sRequiredLabels
      validation:
        openAPIV3Schema:
          type: object
          properties:
            labels:
              type: array
              items:
                type: string
  targets:
  - target: admission.k8s.gatekeeper.sh
    rego: |
      package k8srequiredlabels

      violation[{"msg": msg}] {
        provided := {label | input.review.object.metadata.labels[label]}
        required := {label | label := input.parameters.labels[_]}
        missing := required - provided
        count(missing) > 0
        msg := sprintf("you must provide labels: %v", [missing])
      }
```

- `input.review.object` is the object being created or updated.
- `input.parameters` holds the constraint's parameters.
- Every `violation` the rule produces becomes a denial with its `msg`. No violation means the object is allowed.

## A worked example: the constraint

```yaml
apiVersion: constraints.gatekeeper.sh/v1beta1
kind: K8sRequiredLabels
metadata:
  name: ns-must-have-owner
spec:
  enforcementAction: deny
  match:
    kinds:
    - apiGroups: [""]
      kinds: ["Namespace"]
  parameters:
    labels: ["owner"]
```

Now `kubectl create namespace test` fails with an error from the webhook `validation.gatekeeper.sh` that names the constraint `ns-must-have-owner` and says the `owner` label is missing. Applying a Namespace manifest that sets the label `owner: team-a` succeeds.

## Enforcement actions

- `deny`: reject the request (the default).
- `dryrun`: allow it, and record the violation in audit results only.
- `warn`: allow it, and show the user a warning.

`dryrun` is how you roll out a new rule safely: see what would break first.

## Audit: what already breaks the rules

The audit process regularly checks existing objects. Results appear in the constraint's status:

```bash
kubectl get k8srequiredlabels
kubectl get k8srequiredlabels ns-must-have-owner -o yaml   # status.totalViolations and status.violations
```

`status.violations` lists the objects that break the rule, with their names and messages (a limited number per constraint).

## A second common template

The Gatekeeper policy library has an **allowed repositories** template (`K8sAllowedRepos`). Its constraint takes a list of registry prefixes in `parameters.repos` and denies pods whose images come from anywhere else.

## Troubleshooting

- Check the pods in `gatekeeper-system` are running; if the webhook is down, nothing is checked.
- Gatekeeper's webhook is installed with `failurePolicy: Ignore` by default, so if Gatekeeper is unavailable, requests are allowed (it fails open). Check the `ValidatingWebhookConfiguration` if a task asks you to fail closed.
- Check the template's `status` for Rego errors, and wait for the new kind's CRD to exist before creating a constraint.

## Try it

1. On a test cluster with Gatekeeper installed, apply the template, then the constraint above.
2. Run `kubectl create namespace test` and read the denial.
3. Change `enforcementAction` to `dryrun`, apply, and create the namespace again: it is allowed.
4. After a minute, read `status.violations` on the constraint and find `test` in it.
5. Clean up: `kubectl delete namespace test`, then delete the constraint and the template.

## Exam tips

- Template first, then constraint: the constraint's kind does not exist until the template creates it.
- Edit `parameters` or `match` on the constraint for most tasks; you rarely need to change the Rego.
- `enforcementAction: dryrun` allows but records; `deny` rejects.
- Look for existing violations in `status.violations` with `kubectl get <kind> <name> -o yaml`.

## Key terms

- **OPA**: Open Policy Agent, a general policy engine.
- **Rego**: OPA's policy language.
- **ConstraintTemplate**: defines a new constraint kind and its Rego.
- **Constraint**: an object of that kind, with match rules and parameters.
- **Audit**: Gatekeeper's regular check of objects already in the cluster.
