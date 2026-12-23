# Cilium network policies: L7 HTTP rules and cluster-wide policies

Your backend exposes `GET /products` for the frontend and `POST /admin/reset` for operators. A standard NetworkPolicy can only say "frontend may reach backend on port 8080", which includes the admin endpoint. Cilium can go further and allow the frontend to make only `GET` requests to `/products`.

## What it is and why it matters

**Cilium** is a CNI plugin built on eBPF. It enforces standard `NetworkPolicy` objects, and it adds two custom resources (CRDs) of its own:

- **CiliumNetworkPolicy** (`cilium.io/v2`, namespaced): like NetworkPolicy, plus layer 7 (HTTP, Kafka, DNS) rules, DNS-name egress and more.
- **CiliumClusterwideNetworkPolicy**: the same rules, applied across all namespaces, and able to select nodes.

Both kinds work together with standard NetworkPolicies: once any policy selects an endpoint in a direction, that direction becomes default deny, and all policies that select it add up.

## How a CiliumNetworkPolicy is written

```yaml
apiVersion: cilium.io/v2
kind: CiliumNetworkPolicy
metadata:
  name: backend-l7
  namespace: shop
spec:
  endpointSelector:
    matchLabels:
      app: backend
  ingress:
  - fromEndpoints:
    - matchLabels:
        app: frontend
    toPorts:
    - ports:
      - port: "8080"
        protocol: TCP
      rules:
        http:
        - method: GET
          path: "/products.*"
```

- `endpointSelector` chooses the pods (Cilium calls them endpoints) the policy applies to.
- `fromEndpoints` and `toEndpoints` select peers by label. To select pods in another namespace, add the label `k8s:io.kubernetes.pod.namespace: <name>` to the selector.
- `toPorts` lists ports, and `rules.http` adds layer 7 conditions. The `path` is a regular expression.

With an HTTP rule in place, Cilium's proxy checks each request. Allowed requests pass; others get **HTTP 403 Access denied**, while the TCP connection itself still works. That is a useful clue when testing.

## DNS-aware egress

Instead of IP ranges, Cilium can allow egress to DNS names with `toFQDNs`:

```yaml
  egress:
  - toEndpoints:
    - matchLabels:
        k8s:io.kubernetes.pod.namespace: kube-system
        k8s-app: kube-dns
    toPorts:
    - ports:
      - port: "53"
        protocol: ANY
      rules:
        dns:
        - matchPattern: "*"
  - toFQDNs:
    - matchName: api.example.com
```

Cilium learns the IP addresses from the DNS answers it sees, so the DNS rule (with `rules.dns`) is required for `toFQDNs` to work.

## Cluster-wide policies

A **CiliumClusterwideNetworkPolicy** has no namespace. Use it for rules that must hold everywhere, for example:

- deny egress to the cloud metadata address from every pod (with `egressDeny` and `toCIDR`),
- protect nodes with a `nodeSelector` (host policies, when host firewall is enabled),
- a baseline that individual teams cannot delete from their namespaces.

Cilium policies also support explicit **deny rules** (`ingressDeny`, `egressDeny`), which take precedence over allows. Standard NetworkPolicy has no deny.

## Standard NetworkPolicy or a Cilium policy?

Both are enforced by the same agent, so the choice is about what you need to express:

| Need | Use |
|---|---|
| Allow pods, namespaces and ports, portable to any enforcing plugin | Standard `NetworkPolicy` |
| Allow only some HTTP methods or paths | `CiliumNetworkPolicy` with `rules.http` |
| Allow egress to a DNS name that changes address | `CiliumNetworkPolicy` with `toFQDNs` |
| An explicit deny that always wins | `ingressDeny` or `egressDeny` in a Cilium policy |
| One rule for every namespace, or for nodes | `CiliumClusterwideNetworkPolicy` |

Prefer the standard object when it is enough: it is portable, and every Kubernetes engineer can read it. Reach for the Cilium kinds when the rule needs application awareness, DNS names, explicit deny or cluster-wide scope. Remember that layer 7 rules route traffic through a proxy on the node, which adds a little latency, so apply them where they protect something that matters.

A common layering is: standard default-deny and allow policies in each namespace, written by the app team; a cluster-wide Cilium policy written by the platform team that denies the metadata address and other sensitive destinations everywhere; and a few layer 7 rules on the services that expose sensitive endpoints.

## Checking what is enforced

- `kubectl get cnp -A` and `kubectl get ccnp` list the policies (short names for the two kinds).
- `cilium status` shows the agent's health; inside an agent pod, `cilium-dbg policy get` shows the policy it has loaded and `cilium-dbg endpoint list` shows whether enforcement is on for each endpoint.
- Where Hubble is installed, `hubble observe --verdict DROPPED` shows dropped flows and why.

## A worked example

With the `backend-l7` policy above applied:

```bash
kubectl exec -n shop deploy/frontend -- curl -s -o /dev/null -w "%{http_code}\n" http://backend:8080/products
# 200
kubectl exec -n shop deploy/frontend -- curl -s -o /dev/null -w "%{http_code}\n" -X POST http://backend:8080/admin/reset
# 403
```

The first request matches the method and path; the second is refused by the layer 7 rule.

## Try it

1. On a cluster running Cilium, deploy two pods labelled `app=frontend` and `app=backend` (an nginx image is enough for the backend).
2. Apply a CiliumNetworkPolicy that allows only `GET` on `/` from the frontend.
3. From the frontend, send a `GET` and a `POST` with curl and compare the status codes.
4. Clean up: delete the policy and the two pods.

## Exam tips

- Read the `apiVersion` and `kind`: `cilium.io/v2` with `CiliumNetworkPolicy` uses `endpointSelector`, not `podSelector`.
- A layer 7 denial is an HTTP 403, not a timeout. A timeout means layer 3 or 4 blocked it.
- `toFQDNs` needs a DNS rule that lets Cilium see the lookups.
- The Cilium documentation's policy language pages are a good place to copy examples from.

## Key terms

- **Endpoint**: Cilium's name for a pod (or other workload) it manages.
- **Layer 7 (L7) rule**: a rule about the application protocol, such as HTTP method and path.
- **toFQDNs**: egress allowed by DNS name.
- **CiliumClusterwideNetworkPolicy**: a Cilium policy without a namespace that applies across the cluster.
