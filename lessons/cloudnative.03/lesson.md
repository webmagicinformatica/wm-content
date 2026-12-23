# Service mesh: what Istio and Linkerd add, sidecar and ambient modes

Imagine an application made of twenty services that call each other all day. The security team asks whether every call between them is encrypted. The checkout team adds retry code because the payment service sometimes times out, and the search team writes its own retry code in another language. Nobody can say which call is slow without adding logging everywhere. A service mesh is one answer to this problem.

## The problem a mesh solves

When many services talk over the network, each call needs the same things:

- **encryption and identity**, so services know who is calling and nobody can read the traffic;
- **retries and timeouts**, so one slow service doesn't stall everything;
- **traffic control**, such as sending 10% of requests to a new version;
- **telemetry**: how many calls, how many failures, and how long they take.

Writing this into every service, in every language, is repetitive and easy to get wrong. A **service mesh** moves it out of the application code and into the platform.

Think of a mesh as a team of interpreters and couriers. The services just talk, and the couriers handle the locks, the retries and the record of every message.

## How a mesh works

A mesh has two parts:

- a **data plane** of proxies that sit in the path of every call between services and carry the traffic;
- a **control plane** that configures those proxies, hands out certificates, and collects what they report.

Your service sends a normal request. A proxy intercepts it, applies the rules the control plane gave it, encrypts it, and sends it to the proxy in front of the other service, which checks it and passes it on.

## What a mesh gives you

| Feature | What it means |
|---|---|
| Mutual TLS (mTLS) | Both sides of each call prove their identity with certificates, and the traffic is encrypted. Each workload gets an identity from the mesh. Policies can then say which services may call which. |
| Traffic management | Retries, timeouts, circuit breaking (stop calling a failing service for a while) and weighted splits for canary releases. |
| Observability | Metrics such as request rate, error rate and latency (golden signals) for every call, plus trace data, without code changes. |

The key point: you get these **without changing application code**. Distributed tracing still works best when applications pass trace headers along, so check the mesh's documentation for what it needs.

## Sidecar mode

In **sidecar mode**, the mesh adds a proxy container to every Pod. All traffic in and out of the Pod goes through that proxy.

- **Istio** uses **Envoy** as its sidecar proxy.
- **Linkerd** uses its own lightweight proxy, **linkerd2-proxy**, written in Rust.

Sidecars are well understood and give full layer-7 (HTTP-level) features in every Pod. The cost is one extra container per Pod, using CPU and memory, and Pods usually need a restart to get or update their proxy.

## Istio ambient mode

**Ambient mode** in Istio removes the sidecars. It is generally available since Istio 1.24. It splits the work into two layers:

- a **ztunnel** ("zero-trust tunnel") runs once per node and handles mTLS and layer-4 (TCP-level) features for every ambient-enrolled Pod on that node;
- optional **waypoint proxies**, based on Envoy, handle layer-7 features such as HTTP routing, retries and authorisation policies, only for the services that need them.

Because there is no proxy in each Pod, ambient mode usually uses fewer resources, and Pods join or leave the mesh without a restart.

## The main meshes

- **Istio**: feature-rich, with sidecar and ambient modes. A CNCF graduated project.
- **Linkerd**: focused on simplicity and low overhead, with a sidecar data plane. A CNCF graduated project.
- **Cilium**: its service mesh uses eBPF in the Linux kernel for much of the work, with a shared proxy per node for layer-7 features.

The **Gateway API**, best known for traffic coming into a cluster, is also used for routing inside a mesh. The GAMMA initiative defines how. Routes attach to a Service instead of a gateway, and several meshes support it:

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: reviews-split
spec:
  parentRefs:
  - group: ""
    kind: Service
    name: reviews
  rules:
  - backendRefs:
    - name: reviews-v1
      port: 8080
      weight: 90
    - name: reviews-v2
      port: 8080
      weight: 10
```

This sends 90% of calls to `reviews` on to version 1 and 10% to version 2: a canary release, with no change to the callers.

## Worked example: adding a namespace to a mesh

With Istio or Linkerd installed, you usually add workloads by labelling or annotating their namespace:

```bash
# Istio, sidecar mode: new Pods get an Envoy sidecar
kubectl label namespace shop istio-injection=enabled
kubectl rollout restart deployment -n shop

# Istio, ambient mode: no sidecars and no restart
kubectl label namespace shop istio.io/dataplane-mode=ambient

# Linkerd: new Pods get a linkerd2-proxy sidecar
kubectl annotate namespace shop linkerd.io/inject=enabled
```

In sidecar mode, existing Pods need a restart so the proxy can be added. In ambient mode, the ztunnel on each node starts handling the Pods' traffic straight away.

## The cost

A mesh adds moving parts to install, upgrade and debug. Each proxy hop adds some latency, and the proxies use CPU and memory. Adopt a mesh when you need what it offers, such as mTLS everywhere or fine-grained traffic control, not by default.

## Try it

You need a kind cluster and kubectl. Installing a full mesh takes time, so this exercise only looks at the pieces.

1. Create a cluster: `kind create cluster`.
2. List the containers in one Pod: `kubectl get pods -n kube-system -o wide`, then `kubectl get pod <pod-name> -n kube-system -o jsonpath='{.spec.containers[*].name}'`. Without a mesh, each Pod has only its own containers, with no proxy.
3. Read the Istio getting-started guide for ambient mode and note which components run per node and which run per namespace.
4. Clean up: `kind delete cluster`.

## Exam tips

- Exam questions often describe a need (mTLS between all services, retries, traffic splits, per-call metrics) and expect "service mesh" as the answer.
- Data plane = the proxies that carry traffic; control plane = what configures them.
- Sidecar mode puts a proxy in every Pod (Envoy for Istio, linkerd2-proxy for Linkerd). Istio ambient mode uses a ztunnel per node, plus optional waypoint proxies for layer 7.
- Istio and Linkerd are both CNCF graduated projects.
- A mesh adds cost and complexity; it is not required for every cluster.

## Key terms

- **Service mesh**: a platform layer that handles service-to-service traffic, security and telemetry.
- **Sidecar**: a helper container in the same Pod as the application.
- **mTLS**: mutual TLS, where both client and server present certificates.
- **ztunnel**: Istio ambient mode's per-node proxy for mTLS and layer 4.
- **Waypoint proxy**: an optional Envoy-based proxy for layer-7 features in ambient mode.
- **GAMMA**: the Gateway API initiative for routing inside a mesh.
