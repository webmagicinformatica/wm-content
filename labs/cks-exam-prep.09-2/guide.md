# Lab: Allow only trusted registries with an admission policy

## Goal

Write a ValidatingAdmissionPolicy that admits pods only if every image comes from `registry.k8s.io` or your private registry, `registry.example.com`. Bind it with `Deny` to every namespace except `kube-system`, test it with allowed and disallowed images, then prepare an ImagePolicyWebhook configuration that fails closed with `defaultAllow: false`.

## Where and cost

- **Where**: your two-node practice cluster. Run every command on cp1 (`multipass shell cp1`).
- **Time**: about 30 minutes.
- **Cost**: free; it runs on your own computer.

## Before you start

- Both nodes are Ready.
- `registry.example.com` stands for your organisation's private registry. It doesn't exist, so pods using it would be admitted but fail to pull; this lab only tests admission.
- While the binding is in place, **any** new pod outside `kube-system` using another registry is refused, including pods from earlier labs that get recreated. Remove the policy at the end as the Clean up says.

## Write the policy

1. Save this as `registries.yaml`. A variable collects the images of all containers, init containers and ephemeral containers. The rule also matches the `pods/ephemeralcontainers` subresource, because `kubectl debug` adds ephemeral containers through it rather than through the pod itself, so no container type slips through. Each image must start with an allowed registry **followed by a slash**, so a look-alike such as `registry.k8s.io.example.com/app` is refused.

   ```yaml
   apiVersion: admissionregistration.k8s.io/v1
   kind: ValidatingAdmissionPolicy
   metadata:
     name: trusted-registries
   spec:
     failurePolicy: Fail
     matchConstraints:
       resourceRules:
       - apiGroups: [""]
         apiVersions: ["v1"]
         operations: ["CREATE", "UPDATE"]
         resources: ["pods", "pods/ephemeralcontainers"]
     variables:
     - name: images
       expression: >-
         object.spec.containers.map(c, c.image) +
         (has(object.spec.initContainers) ? object.spec.initContainers.map(c, c.image) : []) +
         (has(object.spec.ephemeralContainers) ? object.spec.ephemeralContainers.map(c, c.image) : [])
     validations:
     - expression: >-
         variables.images.all(i,
           i.startsWith('registry.k8s.io/') || i.startsWith('registry.example.com/'))
       message: "images must come from registry.k8s.io or registry.example.com"
   ```

   An image written without a registry, such as `nginx`, means Docker Hub, so it fails the check as it should.

2. Apply it:

   ```bash
   kubectl apply -f registries.yaml
   ```

## Bind it to every namespace except kube-system

3. Save this as `registries-binding.yaml` and apply it. Every namespace carries the automatic label `kubernetes.io/metadata.name`, so `NotIn` excludes `kube-system` by name. System pods such as Cilium and CoreDNS keep working.

   ```yaml
   apiVersion: admissionregistration.k8s.io/v1
   kind: ValidatingAdmissionPolicyBinding
   metadata:
     name: trusted-registries-binding
   spec:
     policyName: trusted-registries
     validationActions: [Deny]
     matchResources:
       namespaceSelector:
         matchExpressions:
         - key: kubernetes.io/metadata.name
           operator: NotIn
           values: ["kube-system"]
   ```

   ```bash
   kubectl apply -f registries-binding.yaml
   ```

## Test allowed and disallowed images

4. Run a pod from an allowed registry:

   ```bash
   kubectl run allowed --image=registry.k8s.io/pause:3.10
   kubectl get pod allowed
   ```

   It is created and becomes `Running`.

5. Try three disallowed images:

   ```bash
   kubectl run denied-hub --image=nginx
   kubectl run denied-full --image=docker.io/library/nginx:latest
   kubectl run denied-lookalike --image=registry.k8s.io.example.com/pause:3.10
   ```

   Each is refused with `The pods "..." is invalid: : ValidatingAdmissionPolicy 'trusted-registries' with binding 'trusted-registries-binding' denied request: images must come from registry.k8s.io or registry.example.com`.

6. Check that a bad init container is caught too. Save this as `sneaky.yaml`:

   ```yaml
   apiVersion: v1
   kind: Pod
   metadata:
     name: sneaky
   spec:
     initContainers:
     - name: setup
       image: busybox:1.36
       command: ["true"]
     containers:
     - name: app
       image: registry.k8s.io/pause:3.10
   ```

   ```bash
   kubectl apply -f sneaky.yaml
   ```

   It is refused with the same message.

7. Check that `kube-system` is excluded, using a server-side dry run so nothing is created:

   ```bash
   kubectl -n kube-system run probe --image=nginx --dry-run=server
   ```

   It prints `pod/probe created (server dry run)`: the policy doesn't apply there.

## Set up ImagePolicyWebhook to fail closed

The ImagePolicyWebhook admission plugin asks an external service to approve each image. Its configuration decides what happens when that service can't be reached: `defaultAllow: true` lets every pod in (fails open), `defaultAllow: false` refuses them (fails closed).

8. Create the configuration folder and the admission configuration you have been given. It currently fails open:

   ```bash
   sudo mkdir -p /etc/kubernetes/admission
   sudo tee /etc/kubernetes/admission/admission-config.yaml > /dev/null <<'EOF'
   apiVersion: apiserver.config.k8s.io/v1
   kind: AdmissionConfiguration
   plugins:
   - name: ImagePolicyWebhook
     configuration:
       imagePolicy:
         kubeConfigFile: /etc/kubernetes/admission/imagepolicy.kubeconfig
         allowTTL: 50
         denyTTL: 50
         retryBackoff: 500
         defaultAllow: true
   EOF
   ```

9. Make it fail closed and check:

   ```bash
   sudo sed -i 's/defaultAllow: true/defaultAllow: false/' /etc/kubernetes/admission/admission-config.yaml
   sudo grep defaultAllow /etc/kubernetes/admission/admission-config.yaml
   ```

   It prints `defaultAllow: false`.

10. Know how it would be switched on. These are the API server flags, plus a `hostPath` volume and mount for `/etc/kubernetes/admission`, the same pattern as other API server files:

    ```yaml
        - --enable-admission-plugins=NodeRestriction,ImagePolicyWebhook
        - --admission-control-config-file=/etc/kubernetes/admission/admission-config.yaml
    ```

    **Don't add them in this lab.** There is no webhook service behind `imagepolicy.kubeconfig`, so with `defaultAllow: false` every new pod would be refused. In an exam task the webhook backend and kubeconfig are provided; you set `defaultAllow: false`, add the flags, volume and mount, and wait for the API server to restart.

## Check your work

- Pods with images from `nginx`, `docker.io` or a look-alike host are rejected with your message; `registry.k8s.io/pause:3.10` runs.
- `sudo grep defaultAllow /etc/kubernetes/admission/admission-config.yaml` prints `defaultAllow: false`.

## Clean up

Delete the binding, the policy and the test pod, and remove the practice files. Deleting the binding first stops it blocking other labs straight away.

```bash
kubectl delete validatingadmissionpolicybinding trusted-registries-binding
kubectl delete validatingadmissionpolicy trusted-registries
kubectl delete pod allowed
sudo rm -rf /etc/kubernetes/admission
rm -f registries.yaml registries-binding.yaml sneaky.yaml
```
