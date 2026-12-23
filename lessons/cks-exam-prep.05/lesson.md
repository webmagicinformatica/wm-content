# Domain review: Microservice Vulnerabilities, Supply Chain and Runtime Security

These three domains carry 60% of the marks, 20% each. Work through this checklist and mark anything you can't do from memory; that's the lab to repeat.

## Minimize Microservice Vulnerabilities (20%)

**Pod Security Admission.** Label the namespace; nothing else is needed.

```bash
kubectl label ns team-a pod-security.kubernetes.io/enforce=restricted \
  pod-security.kubernetes.io/warn=restricted
```

- Labels apply to **new** pods. Existing pods keep running, so restart the Deployment and read the warnings.
- A pod passes `restricted` with: `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `capabilities: {drop: ["ALL"]}`, and `seccompProfile: {type: RuntimeDefault}`.

**Security contexts.** Set them in the Deployment's pod template: `runAsUser`, `readOnlyRootFilesystem: true` (add an `emptyDir` for paths that must be writable), and no `privileged: true`.

**Admission policies.** `ValidatingAdmissionPolicy` uses CEL expressions and needs a `ValidatingAdmissionPolicyBinding` with `validationActions: [Deny]` before it blocks anything. OPA Gatekeeper uses ConstraintTemplates and Constraints.

**Secrets.**

- Encryption at rest: an `EncryptionConfiguration` with `aescbc`, `aesgcm`, `secretbox` or `kms` **first** and `identity: {}` last, the `--encryption-provider-config` flag, and the file mounted into the API server pod.
- Existing secrets stay plain until rewritten: `kubectl get secrets -A -o json | kubectl replace -f -`.
- Prove it: `etcdctl get /registry/secrets/<ns>/<name>` with the etcd certificates should show `k8s:enc:` and no readable value.

**Isolation.** A `RuntimeClass` with `handler: runsc` (gVisor) and `runtimeClassName` in the pod spec. Check with `kubectl exec ... -- dmesg`, which shows gVisor's own messages.

**Pod-to-pod encryption.** Cilium transparent encryption (WireGuard or IPsec) or Istio with `PeerAuthentication` in `STRICT` mode.

## Supply Chain Security (20%)

- **Base images**: small (distroless or Alpine), pinned by digest, no shells or package managers you don't need, non-root `USER`.
- **Scanning**: `trivy image --severity HIGH,CRITICAL nginx:1.27`; find which images in a namespace have a given CVE.
- **SBOM**: `bom generate --image <image> --format json` or `trivy image --format cyclonedx`; know SPDX and CycloneDX.
- **Static analysis**: `kubesec scan pod.yaml` and reading manifests for risky fields; Dockerfiles for `latest`, `ADD` from URLs and secrets in layers.
- **Allowed registries**: a ValidatingAdmissionPolicy or Gatekeeper constraint that checks each `image` starts with your registry, or the `ImagePolicyWebhook` admission plugin with an `AdmissionConfiguration` (`defaultAllow: false`).
- **Signatures**: verify signed images with tools such as cosign before they're admitted.

## Monitoring, Logging and Runtime Security (20%)

**Audit logging.** A `Policy` file (rules match top to bottom, first match wins), plus `--audit-policy-file`, `--audit-log-path`, `--audit-log-maxage`, `--audit-log-maxbackup` and `--audit-log-maxsize`, with **both** the policy and the log folder mounted.

```yaml
apiVersion: audit.k8s.io/v1
kind: Policy
rules:
- level: Metadata
  resources: [{group: "", resources: ["secrets"]}]
- level: None
```

**Falco.** Read alerts (`journalctl -u` with the Falco service name, or `kubectl logs` for a Helm install), and edit rules in `/etc/falco/falco_rules.local.yaml` or `rules.d`, never the shipped file. Change an output format, add a condition, then restart Falco.

**Investigation.** From an alert, find the pod and container (`crictl ps`, `crictl inspect`), the process and its PID, then remove or scale the offending workload. Look in `/proc/<pid>/` and use `nsenter -t <pid> -n ss -tnp` for a container's connections.

**Immutability.** `readOnlyRootFilesystem: true`, no `privileged`, no writable host paths. Find pods that break the rule with `kubectl get pods -o yaml` and `yq`.

## Try it

1. Label a namespace `restricted` and fix a Deployment until its pods start.
2. Turn on encryption at rest and prove it with etcdctl.
3. Scan two images with Trivy and list their critical CVEs.
4. Write an audit policy that logs secrets at Metadata, apply it, and find an event in the log.
5. Trigger a Falco alert with a shell in a container, and change the rule's output.
6. Clean up: remove test namespaces and confirm the API server is healthy.

## Exam tips

- Pod Security labels only affect new pods; restart and read the warnings.
- The first provider in an EncryptionConfiguration encrypts; `identity` last.
- Every new file an API server flag points to needs a volume and volumeMount.
- Audit rules: first match wins, so put specific rules first.
- Never edit Falco's shipped rules file; use the local file.

## Key terms

- **Pod Security Admission**: the built-in admission controller that enforces the Pod Security Standards per namespace.
- **RuntimeClass**: selects a container runtime handler, such as gVisor, for a pod.
- **SBOM**: a software bill of materials, the list of components in an image.
- **Audit policy**: rules that decide which API requests are logged, and in how much detail.
