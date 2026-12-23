# Protecting node metadata and endpoints: cloud metadata, kubelet and component ports

An attacker who gets a shell in a pod does not start by attacking your app. They look around: what can this pod reach? On a cloud node, one HTTP request to `169.254.169.254` may return the node's cloud credentials. Another to the node's port 10250 may let them run commands in every pod on it. Protecting a cluster means knowing these endpoints and closing each one.

## The cloud instance metadata service

Cloud providers give every virtual machine a **metadata service** at the link-local address `169.254.169.254`. It returns the machine's configuration and, importantly, **temporary credentials for the node's cloud identity** (an AWS instance role, an Azure managed identity, a Google Cloud service account). Any process on the node can ask, and by default that includes pods.

Protect it in layers:

- **Kubernetes**: an egress NetworkPolicy that excludes `169.254.169.254/32` (with `ipBlock.except`), or a cluster-wide Cilium policy that denies it for every pod.
- **Cloud side**: on AWS, require IMDSv2 session tokens and set the hop limit to 1, so requests from containers (one network hop further away) fail. Google Kubernetes Engine and Azure offer their own metadata protection for pods; check your provider's documentation.
- **Workload identity**: give pods their own narrowly scoped cloud identity, so they never need the node's.

Test from a pod: `kubectl exec <pod> -- wget -qO- -T 3 http://169.254.169.254/` should time out.

## The kubelet API

Each kubelet listens on **10250** with a full API: list pods, read logs, and run commands in containers (`exec`). Lock it down in `/var/lib/kubelet/config.yaml`:

- `authentication.anonymous.enabled: false` and `authentication.webhook.enabled: true`;
- `authorization.mode: Webhook`, so the API server decides each request with RBAC;
- `readOnlyPort: 0`, so the old unauthenticated read-only port **10255** is closed.

Test from another machine: `curl -sk https://<node-ip>:10250/pods` should return `401 Unauthorized`, not a list of pods. Permissions such as `nodes/proxy` let a user reach the kubelet API through the API server, so treat them as highly privileged in RBAC.

## Control plane ports

| Port | Component | Who needs to reach it |
|---|---|---|
| 6443 | kube-apiserver | Users, nodes and pods that call the API |
| 2379-2380 | etcd | Only the API server and other etcd members |
| 10257 | kube-controller-manager | Only the node itself (bind to 127.0.0.1) |
| 10259 | kube-scheduler | Only the node itself (bind to 127.0.0.1) |
| 10250 | kubelet | The API server (and monitoring that authenticates) |

Use host firewalls and cloud security groups so each port is reachable only from the sources in the right-hand column.

## Finding what a node exposes

On the node, list listening sockets and the process behind each:

```bash
ss -tlnp
# LISTEN 0 4096   *:10250   *:*   users:(("kubelet",pid=812,fd=24))
# LISTEN 0 4096   127.0.0.1:10259 *:* users:(("kube-scheduler",pid=1532,fd=3))
```

A local address of `*` or `0.0.0.0` means every interface; `127.0.0.1` means only the node itself. Anything you don't recognise deserves a closer look: find the package or service that started it and decide whether it belongs on a node at all.

## Node labels and NodeRestriction

Nodes are also an endpoint for privilege: a kubelet's credentials can modify its own Node object. The **NodeRestriction** admission plugin limits each kubelet to its own Node and the pods bound to it, and stops it from setting labels with the `node-restriction.kubernetes.io/` prefix. Use that prefix for labels that steer sensitive workloads to trusted nodes, so a compromised node can't label itself into the trusted pool.

## Web dashboards

The Kubernetes Dashboard and similar web UIs should never be exposed to the internet without strong authentication, and should run with minimal RBAC permissions. Many real incidents started with an open dashboard.

## A worked example

A pod in namespace `web` can read the node's cloud credentials. You apply an egress policy to every pod in `web` that allows DNS and `0.0.0.0/0` except `169.254.169.254/32`, then confirm with `wget -T 3` from the pod that the metadata request times out while a public site still loads. Next, `ss -tlnp` on the node shows `*:10255`; you set `readOnlyPort: 0`, restart the kubelet, and the listener is gone.

## Try it

1. On a test node, run `ss -tlnp` and match every listening port to a component from the table.
2. From a pod, try `wget -qO- -T 3 http://169.254.169.254/` (on a cloud VM this may answer; on a local VM it times out).
3. Apply an egress policy that excludes the metadata address and try again.
4. Clean up: delete the policy and the test pod.

## Exam tips

- "Protect node metadata" usually means an egress NetworkPolicy with `ipBlock.except: [169.254.169.254/32]` for the pods named in the task.
- Check `readOnlyPort`, anonymous auth and authorization mode in the kubelet config, then restart the kubelet.
- `ss -tlnp` shows the process behind a port; use it before you close anything.
- Labels with the `node-restriction.kubernetes.io/` prefix can't be set by kubelets themselves.

## Key terms

- **Instance metadata service**: the cloud endpoint at 169.254.169.254 that serves a VM's configuration and credentials.
- **IMDSv2**: AWS's session-token version of the metadata service.
- **Kubelet API**: the per-node API on port 10250.
- **NodeRestriction**: the admission plugin that limits what a kubelet can change.
