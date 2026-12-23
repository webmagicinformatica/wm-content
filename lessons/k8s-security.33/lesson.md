# Allowing only trusted registries and pinned images

Someone types `ngnix` instead of `nginx` in a deployment. The image exists on a public registry, published by a stranger, and the cluster pulls it and runs it with the deployment's permissions. Another team uses `my-app:latest`, and one day the tag points at a build nobody reviewed. Both are supply chain problems, and both can be stopped at admission.

## Why it matters

Every image name in a pod spec is an instruction: download this code and run it inside the cluster, with this pod's service account, network access and mounted Secrets. If any name is accepted, then a typo, a compromised public account or a tag that moved can all put someone else's code in that position. Two controls close most of the gap: only accept registries you trust, and pin the exact image you reviewed.

## Image references: tags move, digests don't

A full image reference has these parts:

```
registry.example.com/shop/api:1.4.2@sha256:<64 hex characters>
└── registry ──────┘ └ repo ┘ └tag┘ └──────── digest ────────┘
```

- The **registry** is the server the image comes from. A short name such as `nginx` means `docker.io/library/nginx`.
- A **tag** such as `1.4.2` or `latest` is a label that can be moved to a different image at any time.
- A **digest** (`sha256:...`) is the hash of the image's content. It always refers to exactly the same image.

When a reference has both a tag and a digest, the digest decides what is pulled. Find a running image's digest with:

```bash
kubectl get pod web -o jsonpath='{.status.containerStatuses[*].imageID}'
```

## An allow-list with ValidatingAdmissionPolicy

The API server can refuse pods whose images come from anywhere else, with no extra software:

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
      resources: ["pods"]
  validations:
  - expression: >-
      object.spec.containers.all(c,
        c.image.startsWith('registry.k8s.io/') ||
        c.image.startsWith('registry.example.com/'))
    message: "images must come from registry.k8s.io or registry.example.com"
---
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata:
  name: trusted-registries
spec:
  policyName: trusted-registries
  validationActions: ["Deny"]
  matchResources:
    namespaceSelector:
      matchExpressions:
      - key: kubernetes.io/metadata.name
        operator: NotIn
        values: ["kube-system"]
```

Details that matter:

- Keep the **trailing slash** in each prefix. Without it, `registry.example.com.attacker.example` would also match.
- Init containers and ephemeral containers have their own lists. A complete policy checks them too, guarded with `has()`, and also matches the `pods/ephemeralcontainers` subresource, because `kubectl debug` adds ephemeral containers through it.
- To require digests as well, add a rule such as `c.image.contains('@sha256:')`.
- The policy matches **pods**. A deployment with a bad image is accepted, but its ReplicaSet cannot create pods: look for `FailedCreate` in `kubectl describe replicaset` or `kubectl get events`.

## A worked example

With the policy and binding applied:

- `kubectl run ok --image=registry.k8s.io/pause:3.10` is admitted.
- `kubectl run bad --image=nginx` is rejected with the policy's message, because `nginx` means Docker Hub.
- A pod pinned by digest, `registry.example.com/shop/api@sha256:...`, is admitted, and with the digest rule added only pinned images are.

## The same with Kyverno or Gatekeeper

Kyverno policies can match image patterns in a validate rule, and OPA Gatekeeper's policy library has an allowed repositories template (`K8sAllowedRepos`) that takes a list of prefixes. Use them when the cluster already runs those tools.

## Pull policy and private registries

- `imagePullPolicy: Always` makes the kubelet check with the registry every time a container starts, using the pod's credentials. A pod then cannot simply reuse a private image another tenant already pulled to the node. (The registry still serves cached layers efficiently.)
- Private registries need credentials, given to pods with `imagePullSecrets` or attached to the service account.

## Signed images

An allow-list says where an image came from, not who built it. **Signing** adds that: `cosign sign` signs an image by digest, and `cosign verify` checks the signature against a key or an identity. An admission controller that verifies signatures, such as a Kyverno `verifyImages` rule, can refuse unsigned images. The built-in ValidatingAdmissionPolicy cannot check signatures by itself.

## Try it

1. On a test cluster, apply the policy and binding above (change `registry.example.com` to a registry you use).
2. Run the three pods from the worked example and read the results.
3. Create a deployment with `--image=nginx` and find the `FailedCreate` event.
4. Clean up: delete the pods, the deployment, the binding and the policy.

## Exam tips

- Match `pods` in the policy, and remember that a blocked deployment shows up as `FailedCreate` on its ReplicaSet.
- Use `startsWith` with a trailing slash; a short name like `nginx` is a Docker Hub image.
- Exclude `kube-system` in the binding if the task says so, with `kubernetes.io/metadata.name` and `NotIn`.
- A digest pins content; a tag does not.

## Key terms

- **Registry**: the server that stores and serves images.
- **Tag**: a movable name for an image version.
- **Digest**: a content hash that always identifies the same image.
- **Allow-list**: a list of what is permitted; everything else is refused.
