# The ImagePolicyWebhook admission controller: configure it and fail closed

Your security team runs a service that knows which images have passed scanning and review. They want the cluster to ask it before any pod starts, and they want one more thing: if the service is down, no pod with an unchecked image should start. That is exactly what the **ImagePolicyWebhook** admission plugin does, when it is configured to **fail closed**.

## What it is

ImagePolicyWebhook is an admission plugin built into the API server. When a pod is created, the API server sends an **ImageReview** request to an external HTTPS service, listing the pod's container images, its namespace and some annotations. The service answers `allowed: true` or `allowed: false` with a reason. If it says no, the pod is rejected.

You write and run the checking service yourself, or use one your organisation provides. Kubernetes only defines the request and the answer.

## The three pieces

1. **An AdmissionConfiguration file** that configures the plugin.
2. **A kubeconfig file** that tells the API server how to reach the service.
3. **Flags and a mount** in the kube-apiserver static pod manifest.

Because it only looks at image names, it is a focused control: other admission rules still check the rest of the pod spec. Answers are cached for the TTLs below, so a cached "allowed" can still admit a matching pod for a short time after the service goes down.

Keep all files in one directory on the control-plane node, for example `/etc/kubernetes/admission/`.

### The AdmissionConfiguration

```yaml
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
      defaultAllow: false
```

| Setting | Meaning |
|---|---|
| `kubeConfigFile` | Path to the kubeconfig for the service |
| `allowTTL` | Seconds to cache an "allowed" answer |
| `denyTTL` | Seconds to cache a "denied" answer |
| `retryBackoff` | Milliseconds to wait between retries |
| `defaultAllow` | What to do when the service cannot be reached |

### The kubeconfig

This is an ordinary kubeconfig, but read in reverse: the **cluster** is the remote service, and the **user** is the API server's own credentials for calling it.

```yaml
apiVersion: v1
kind: Config
clusters:
- name: image-checker
  cluster:
    certificate-authority: /etc/kubernetes/admission/webhook-ca.crt
    server: https://image-checker.example.com/image_policy
users:
- name: api-server
  user:
    client-certificate: /etc/kubernetes/admission/apiserver-client.crt
    client-key: /etc/kubernetes/admission/apiserver-client.key
contexts:
- name: image-checker
  context:
    cluster: image-checker
    user: api-server
current-context: image-checker
```

### The API server

Back up `/etc/kubernetes/manifests/kube-apiserver.yaml`, then add:

```yaml
    - --enable-admission-plugins=NodeRestriction,ImagePolicyWebhook
    - --admission-control-config-file=/etc/kubernetes/admission/admission-config.yaml
# volumeMounts:
    - name: admission
      mountPath: /etc/kubernetes/admission
      readOnly: true
# volumes:
  - name: admission
    hostPath:
      path: /etc/kubernetes/admission
      type: DirectoryOrCreate
```

Add `ImagePolicyWebhook` to the existing list of plugins; do not replace the list.

## Fail open or fail closed

`defaultAllow` decides what happens when the service does not answer:

- `true`: **fail open**. Pods are admitted without a check. The cluster keeps working, but an attacker who can take the service down can bypass it.
- `false`: **fail closed**. Pods are rejected. Nothing unchecked runs, at the cost of blocking deployments while the service is down.

For a security control, fail closed is usually what a task asks for.

## A worked example: proving it fails closed

With `defaultAllow: false` and the service URL pointing at a host that is not running, run `kubectl run test --image=nginx`. The request is refused with a `Forbidden` error whose reason shows that the backend could not be reached. Change `defaultAllow` to `true`, let the API server restart, and the same pod is admitted. Change it back.

## When the API server does not come back

A wrong path or a missing mount stops the API server from starting, and `kubectl` stops answering. On the control-plane node:

```bash
sudo crictl ps -a | grep kube-apiserver
sudo crictl logs <container-id>
sudo journalctl -u kubelet --since "5 min ago"
```

The log usually names the file it could not read. Fix the manifest or the file, or restore your backup.

## Try it

1. On a test control-plane node, create `/etc/kubernetes/admission/` with the two files above.
2. Back up the kube-apiserver manifest and add the flags, volume and mount.
3. Wait for the API server, then run a test pod and read the error.
4. Clean up: restore the manifest from your backup, wait for the API server, and delete the test pod if it was created.

## Exam tips

- Three changes: add the plugin to `--enable-admission-plugins`, set `--admission-control-config-file`, and mount the directory.
- Paths inside the config files are paths as the API server container sees them, so mount the directory at the same path.
- `defaultAllow: false` means fail closed.
- If `kubectl` stops answering, use `crictl ps -a` and `crictl logs` on the node.

## Key terms

- **Admission plugin**: code in the API server that can accept, reject or change requests.
- **ImageReview**: the request the API server sends to the image policy service.
- **Fail closed**: deny when the check cannot be made.
- **TTL**: how long an answer is cached.
