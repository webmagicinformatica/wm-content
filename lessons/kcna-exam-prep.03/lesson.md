# Rapid review: Container Orchestration

A Pod sits in Pending. A Service answers nobody. A Secret turns out to be readable by anyone who can read the object. Questions like these make up the Container Orchestration domain, 28% of the KCNA exam, or roughly 17 of about 60 questions. Use this review to check that you can recall each fact quickly, and to spot the traps before they catch you.

## Networking

- Every Pod gets its own IP address and can reach every other Pod **without NAT**. A **CNI plugin** implements this network model.
- A **Service** gives a set of Pods, chosen by a label selector, a stable virtual IP and DNS name. **kube-proxy** programs the rules on each node that send Service traffic to the Pods.
- **DNS name**: `my-svc.my-ns.svc.cluster.local`, where `cluster.local` is the default cluster domain. Inside the same namespace, `my-svc` alone works.
- **Ingress** and the **Gateway API** route HTTP traffic from outside to Services. Ingress needs an Ingress controller; the community Ingress NGINX controller has been retired, so use another controller or the Gateway API.
- **NetworkPolicies** limit traffic to and from Pods, but only when the CNI plugin enforces them.

| Service type | What it does |
|---|---|
| ClusterIP (default) | A virtual IP reachable only inside the cluster |
| NodePort | Opens the same port on every node |
| LoadBalancer | Asks the cloud provider for an external load balancer |
| Headless (`clusterIP: None`) | No cluster IP; DNS returns the Pod addresses directly |

A **service mesh** adds mutual TLS (mTLS), traffic management (retries, timeouts, traffic splits) and telemetry. It runs as a **sidecar** proxy in each Pod, or in **ambient** mode without sidecars.

## Security

- **The 4Cs**: cloud, cluster, container and code, each layer protecting the one inside it. Current Kubernetes docs describe security by lifecycle phase instead: develop, distribute, deploy and runtime.
- Every API request passes **authentication** (who are you?), then **authorization** (are you allowed?, usually RBAC), then **admission control** (should this object be changed or allowed?).
- People come from outside the cluster (certificates, OIDC). Workloads use **service accounts**, with short-lived tokens.
- **Pod Security Standards** define three levels: **privileged** (unrestricted), **baseline** (blocks known privilege escalations) and **restricted** (hardened). **Pod Security Admission** enforces them through namespace labels such as `pod-security.kubernetes.io/enforce: restricted`.
- A **Secret** is only base64-encoded. It is not encrypted in etcd unless encryption at rest is configured, so limit who can read Secrets with RBAC.

## Troubleshooting

Work in order: `kubectl get`, `kubectl describe` (read the Events), `kubectl logs` (add `--previous` for the container that crashed), `kubectl exec`, then `kubectl debug`. `kubectl debug` adds an ephemeral container, useful when the image has no shell.

| Symptom | Usual cause |
|---|---|
| Pending | No node fits: not enough CPU or memory, a taint with no toleration, or an unbound PersistentVolumeClaim |
| ImagePullBackOff | Wrong image name or tag, or a private registry without credentials |
| CrashLoopBackOff | The container starts and keeps exiting; read the previous logs |
| OOMKilled | The container went over its memory limit |
| Service with no endpoints | The selector doesn't match the Pod labels, or no Pods are ready |

## Storage

- An **ephemeral volume**, such as `emptyDir`, lives and dies with its Pod.
- A **PersistentVolume (PV)** is a cluster-scoped resource; a **PersistentVolumeClaim (PVC)** is a namespaced request for one.
- A **StorageClass** provisions volumes on demand through a **CSI** (Container Storage Interface) driver.
- **Access modes**: ReadWriteOnce (RWO, one node), ReadOnlyMany (ROX), ReadWriteMany (RWX) and ReadWriteOncePod (RWOP, one Pod).
- **Reclaim policies**: Retain keeps the volume and its data after the claim is deleted; Delete removes it. Dynamically provisioned volumes default to Delete. Recycle is deprecated.

## Worked example: a Service with no endpoints

```bash
kubectl get endpointslices -l kubernetes.io/service-name=web
kubectl get service web -o jsonpath='{.spec.selector}'
kubectl get pods --show-labels
```

1. The first command shows the Service's EndpointSlices with no addresses.
2. The second shows the selector, for example `{"app":"web"}`.
3. The third shows the Pods labelled `app=webapp`. The labels don't match, so the Service selects nothing. Fix the selector or the labels, and the endpoints appear.

## Try it

On a kind cluster (`kcna`) in your `kcna-lab/` folder:

```bash
kind create cluster --name kcna
kubectl create deployment web --image=nginx:1.27
kubectl expose deployment web --port=80
kubectl run tmp --rm -it --image=busybox:1.36 --restart=Never -- nslookup web.default.svc.cluster.local
```

1. Create the cluster, a Deployment and a ClusterIP Service for it.
2. Run a temporary Pod and look up the Service's full DNS name: you should see the Service's cluster IP in the answer.
3. Run `kubectl get endpointslices -l kubernetes.io/service-name=web` and see the Pod's IP listed.
4. Clean up: `kind delete cluster --name kcna`.

## Common mistakes

- Believing Secrets are encrypted by default. They are only encoded.
- Expecting a NetworkPolicy to work with any CNI plugin. The object is accepted, but traffic still flows if the plugin doesn't enforce it.
- Reading "no endpoints" as "the Pods are down". Check the selector against the Pod labels first.
- Thinking ReadWriteOnce means one Pod. It means one node; ReadWriteOncePod means one Pod.
- Mixing up the stage order: authentication comes before authorization, and admission comes last.

## Key terms

- **CNI**: Container Network Interface, the plugin API for Pod networking.
- **Headless Service**: a Service with no cluster IP, whose DNS name returns Pod addresses.
- **Pod Security Admission**: the built-in admission controller that enforces Pod Security Standards.
- **EndpointSlice**: the object that lists the Pod addresses behind a Service.
- **CSI**: Container Storage Interface, the plugin API for storage drivers.
