# Domain review: Cluster Setup, Cluster Hardening and System Hardening

These three domains are worth 40% of the exam together. This review is a checklist: for each common task, the fastest way to do it, how to prove it, and what usually goes wrong. If any line makes you hesitate, repeat that lab before exam day.

## Cluster Setup (15%)

**Network policies.** Start every namespace with a default deny, then allow what's needed.

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: {name: default-deny, namespace: team-a}
spec:
  podSelector: {}
  policyTypes: [Ingress, Egress]
```

- With egress denied, **allow DNS** (UDP and TCP port 53 to the `kube-system` DNS pods) or names stop resolving.
- `namespaceSelector` and `podSelector` in **one** `from` entry mean AND; in two entries they mean OR.
- Namespaces carry the label `kubernetes.io/metadata.name`, so you can select a namespace by name.
- Verify with `kubectl exec` and `curl` or `nc -zv`, from an allowed and a blocked pod.

**CIS benchmark.** Run `kube-bench` (as a job or binary), read the FAIL lines and their remediation text, and fix the flag in the static pod manifest or in the kubelet's `/var/lib/kubelet/config.yaml` (then `systemctl restart kubelet`). Typical fixes: `--profiling=false`, `--authorization-mode=Node,RBAC`, kubelet `authentication.anonymous.enabled: false` and `authorization.mode: Webhook`, file permissions of `600` on manifests.

**Ingress TLS.** Create the secret with `kubectl create secret tls NAME --cert --key`, then reference it under `spec.tls` with the host. Check with `curl -kv https://host`, looking at the certificate subject.

**Node metadata and GUI elements.** Block `169.254.169.254` with an egress NetworkPolicy (`ipBlock` with `except`), and don't expose dashboards; reach them with `kubectl port-forward` if at all.

**Binaries.** Compare `sha512sum kubelet` with the published checksum for that exact version.

## Cluster Hardening (15%)

**RBAC.** Least privilege, namespaced where possible.

```bash
kubectl create role pod-reader -n team-a --verb=get,list --resource=pods
kubectl create rolebinding r1 -n team-a --role=pod-reader --serviceaccount=team-a:app
kubectl auth can-i list pods -n team-a --as=system:serviceaccount:team-a:app
```

- Look for wildcards (`*`), `escalate`, `bind`, `impersonate` and access to secrets or `pods/exec`.
- A ClusterRole bound with a RoleBinding gives rights in that namespace only.

**Service accounts.** Set `automountServiceAccountToken: false` on the service account or the pod, don't use `default` for workloads, and prefer short-lived projected tokens (`kubectl create token`).

**API access.** Anonymous auth off, no `AlwaysAllow`, the `NodeRestriction` admission plugin on, and the API server not exposed beyond what's needed. Client certificates go through a CertificateSigningRequest: create, `kubectl certificate approve`, fetch `.status.certificate`, build a kubeconfig.

**Upgrades.** One minor version at a time: control plane first (upgrade the kubeadm package, `kubeadm upgrade plan`, `kubeadm upgrade apply v1.37.x`, drain, upgrade kubelet and kubectl, restart the kubelet, uncordon), then each worker (upgrade kubeadm, `kubeadm upgrade node`, `kubectl drain`, kubelet and kubectl, `kubectl uncordon`).

## System Hardening (10%)

- **Footprint**: stop and disable services you don't need (`systemctl disable --now`), remove packages, close ports (`ss -tlnp`).
- **IAM**: give nodes and workloads the least cloud permissions, and block metadata access from pods.
- **Network**: host firewalls (`ufw`) and only the ports the cluster needs.
- **Kernel**: AppArmor (`apparmor_parser -q profile`, then `securityContext.appArmorProfile` with `type: Localhost`) and seccomp (`seccompProfile: {type: RuntimeDefault}` or a `Localhost` file under `/var/lib/kubelet/seccomp/`).

Check AppArmor with `aa-status` on the node and `cat /proc/1/attr/current` inside the container.

## A five-minute self-test

Read each prompt, say the command or field aloud, then check it in your cluster:

- Which label lets a NetworkPolicy select a namespace by its name? (`kubernetes.io/metadata.name`)
- Where do you turn off anonymous access to the kubelet? (`authentication.anonymous.enabled: false` in `/var/lib/kubelet/config.yaml`)
- Which three verbs in a Role should make you stop and look twice? (`escalate`, `bind`, `impersonate`)
- What does `kubeadm upgrade node` do that `kubeadm upgrade apply` doesn't? (It upgrades a node's local configuration, used on workers and on extra control plane nodes.)
- Where must a custom seccomp profile live for `type: Localhost`? (Under `/var/lib/kubelet/seccomp/`, with `localhostProfile` relative to that folder.)
- How do you prove a pod can't reach the metadata service? (`kubectl exec` and `curl -m 3 http://169.254.169.254`, which should time out.)

If you got all six without hesitating, move on. If not, repeating the matching lab is the fastest fix: an hour of hands-on practice beats a day of rereading.

## Try it

1. Without notes, write a default deny policy that still allows DNS. Apply it and test.
2. Run kube-bench on your control plane and fix two FAIL items.
3. Create a Role and RoleBinding for a service account, and prove it with `kubectl auth can-i`.
4. Load an AppArmor profile and attach it to a pod.
5. Clean up: delete what you created, and confirm `kubectl get nodes` shows Ready.

## Exam tips

- Default deny plus DNS is the most reused pattern in the exam.
- Kubelet settings live in `/var/lib/kubelet/config.yaml`; restart the kubelet after editing.
- Always prove RBAC with `kubectl auth can-i --as`.
- Upgrade one minor version, control plane before workers.
- AppArmor profiles must be loaded on the node the pod runs on.

## Key terms

- **Default deny**: a policy that selects every pod and allows nothing.
- **kube-bench**: a tool that checks a cluster against the CIS Kubernetes Benchmark.
- **RoleBinding**: grants a Role or ClusterRole inside one namespace.
- **AppArmor profile**: a kernel policy that limits what a program can access.
