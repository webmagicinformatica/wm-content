# Lab: Reject risky objects with a ValidatingAdmissionPolicy

## Goal

Write a ValidatingAdmissionPolicy with two CEL rules: a deployment may have at most 5 replicas, and every container must set `runAsNonRoot: true`. Bind it to namespaces labelled `env=prod` so non-compliant deployments are rejected there with your messages and allowed everywhere else, then switch the binding to warn-only and see the difference.

## Where and cost

- **Where**: your two-node practice cluster. Run every command on cp1 (`multipass shell cp1`).
- **Time**: about 30 minutes.
- **Cost**: free; it runs on your own computer.

## Before you start

- Both nodes are Ready. ValidatingAdmissionPolicy is GA in `admissionregistration.k8s.io/v1` and built into the API server: no webhook or extra component to install.
- Check the API is served:

  ```bash
  kubectl api-resources | grep -i validatingadmissionpolic
  ```

  It lists `validatingadmissionpolicies` and `validatingadmissionpolicybindings`.

- Create two test namespaces, one labelled as production:

  ```bash
  kubectl create namespace shop-prod
  kubectl label namespace shop-prod env=prod
  kubectl create namespace shop-dev
  ```

## Write the policy

1. Save this as `policy.yaml`. The policy says **what** to check; the binding, later, says **where**. `object` is the incoming Deployment. Replicas are filled with a default before validation, but the `has()` check keeps the rule safe either way.

   ```yaml
   apiVersion: admissionregistration.k8s.io/v1
   kind: ValidatingAdmissionPolicy
   metadata:
     name: prod-deployment-rules
   spec:
     failurePolicy: Fail
     matchConstraints:
       resourceRules:
       - apiGroups: ["apps"]
         apiVersions: ["v1"]
         operations: ["CREATE", "UPDATE"]
         resources: ["deployments"]
     validations:
     - expression: "!has(object.spec.replicas) || object.spec.replicas <= 5"
       message: "prod deployments may have at most 5 replicas"
     - expression: >-
         object.spec.template.spec.containers.all(c,
           (has(c.securityContext) && has(c.securityContext.runAsNonRoot) && c.securityContext.runAsNonRoot == true) ||
           (has(object.spec.template.spec.securityContext) &&
            has(object.spec.template.spec.securityContext.runAsNonRoot) &&
            object.spec.template.spec.securityContext.runAsNonRoot == true))
       message: "every container must set runAsNonRoot: true (in the container or the pod securityContext)"
   ```

   The second rule accepts `runAsNonRoot` set on each container or once for the whole pod, which is how the field works in Kubernetes.

2. Apply it:

   ```bash
   kubectl apply -f policy.yaml
   kubectl get validatingadmissionpolicy prod-deployment-rules
   ```

   On its own, the policy does nothing: it needs a binding.

## Bind it to env=prod namespaces

3. Save this as `binding.yaml` and apply it. `validationActions: [Deny]` rejects requests that fail a rule.

   ```yaml
   apiVersion: admissionregistration.k8s.io/v1
   kind: ValidatingAdmissionPolicyBinding
   metadata:
     name: prod-deployment-rules-binding
   spec:
     policyName: prod-deployment-rules
     validationActions: [Deny]
     matchResources:
       namespaceSelector:
         matchLabels:
           env: prod
   ```

   ```bash
   kubectl apply -f binding.yaml
   ```

## Test compliant and non-compliant deployments

4. Save three test deployments. `good.yaml` follows both rules:

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: good
   spec:
     replicas: 2
     selector:
       matchLabels: {app: good}
     template:
       metadata:
         labels: {app: good}
       spec:
         securityContext:
           runAsNonRoot: true
           runAsUser: 1000
         containers:
         - name: app
           image: busybox:1.36
           command: ["sleep", "3600"]
   ```

   `too-many.yaml` is the same but with 8 replicas:

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: too-many
   spec:
     replicas: 8
     selector:
       matchLabels: {app: too-many}
     template:
       metadata:
         labels: {app: too-many}
       spec:
         securityContext:
           runAsNonRoot: true
           runAsUser: 1000
         containers:
         - name: app
           image: busybox:1.36
           command: ["sleep", "3600"]
   ```

   `root.yaml` doesn't set `runAsNonRoot`:

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: root
   spec:
     replicas: 1
     selector:
       matchLabels: {app: root}
     template:
       metadata:
         labels: {app: root}
       spec:
         containers:
         - name: app
           image: busybox:1.36
           command: ["sleep", "3600"]
   ```

5. Apply all three to the production namespace:

   ```bash
   kubectl -n shop-prod apply -f good.yaml
   kubectl -n shop-prod apply -f too-many.yaml
   kubectl -n shop-prod apply -f root.yaml
   ```

   - `good` is created.
   - `too-many` is rejected: the error says ValidatingAdmissionPolicy `prod-deployment-rules` with binding `prod-deployment-rules-binding` denied the request, followed by your message `prod deployments may have at most 5 replicas`.
   - `root` is rejected with `every container must set runAsNonRoot: true ...`.

6. Apply the same files to the namespace without the label:

   ```bash
   kubectl -n shop-dev apply -f too-many.yaml
   kubectl -n shop-dev apply -f root.yaml
   ```

   Both are created: the binding only matches `env=prod`.

7. Try raising the good deployment past the limit. An UPDATE is checked too.

   ```bash
   kubectl -n shop-prod patch deployment good -p '{"spec":{"replicas":9}}'
   ```

   It is denied with the replicas message. Note that `kubectl scale` goes through the `deployments/scale` subresource, which this policy doesn't match; a production policy would match that subresource as well.

## Switch the binding to Warn

8. Change the action and try the rejected deployments again:

   ```bash
   kubectl patch validatingadmissionpolicybinding prod-deployment-rules-binding --type=merge -p '{"spec":{"validationActions":["Warn"]}}'
   kubectl -n shop-prod apply -f too-many.yaml
   kubectl -n shop-prod apply -f root.yaml
   ```

   Both are now **created**, and kubectl prints a `Warning:` line for each with the same message. `Warn` is useful to roll a policy out safely: you see who would be blocked before you enforce it. `Audit` records violations in the audit log instead.

9. Set it back to `Deny` so the binding matches the done-when:

   ```bash
   kubectl patch validatingadmissionpolicybinding prod-deployment-rules-binding --type=merge -p '{"spec":{"validationActions":["Deny"]}}'
   kubectl -n shop-prod delete deployment too-many root
   kubectl -n shop-prod apply -f root.yaml
   ```

   The last command is denied again.

## Check your work

- In `shop-prod` (labelled `env=prod`), `too-many.yaml` and `root.yaml` are rejected with your two messages, while `good.yaml` is created.
- In `shop-dev`, the same non-compliant deployments are allowed.
- With `Warn`, they were created with a warning instead.

## Clean up

Delete the binding, the policy and the test namespaces.

```bash
kubectl delete validatingadmissionpolicybinding prod-deployment-rules-binding
kubectl delete validatingadmissionpolicy prod-deployment-rules
kubectl delete namespace shop-prod shop-dev
rm -f policy.yaml binding.yaml good.yaml too-many.yaml root.yaml
```
