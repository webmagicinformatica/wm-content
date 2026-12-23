# Pod-to-pod encryption: Cilium transparent encryption and Istio mutual TLS

A payments service on one node calls a ledger service on another. The request carries card references and account numbers, and it travels across the data centre network as plain text. Anyone who can capture packets on that network, or on a compromised node, can read it. Kubernetes does not encrypt pod traffic by default. Two common ways to add it are Cilium's transparent encryption and Istio's mutual TLS.

## Cilium transparent encryption

Cilium, acting as the cluster's network plugin, can encrypt all pod traffic that leaves a node, with no change to the applications. It supports two types:

- **WireGuard**: a modern, simple encrypted tunnel between nodes. Each node gets a key pair and Cilium manages the peers.
- **IPsec**: the older standard, which needs a pre-shared key stored in a Kubernetes Secret before you turn it on.

Turn it on at install or upgrade time with Helm values or the Cilium CLI:

```bash
cilium install --set encryption.enabled=true --set encryption.type=wireguard
# or, on an existing Helm install:
helm upgrade cilium cilium/cilium -n kube-system --reuse-values \
  --set encryption.enabled=true --set encryption.type=wireguard
```

Check it:

```bash
cilium encrypt status
kubectl -n kube-system exec ds/cilium -- cilium-dbg status | grep Encryption
```

The output names Wireguard and shows the interface `cilium_wg0` with its number of peers. WireGuard uses a UDP port between the nodes (51871 by default), so host and cloud firewalls must allow it.

Cilium encryption protects traffic between nodes. Traffic between two pods on the same node never leaves the node.

## Istio mutual TLS

**Istio** is a service mesh. It places a proxy in the path of each workload's traffic, either as a **sidecar** container in every pod or, in **ambient mode**, through a per-node component called ztunnel. The proxies give each workload a certificate that identifies it and set up **mutual TLS (mTLS)**: both sides prove who they are, and the traffic is encrypted.

To add workloads to the mesh:

- Sidecar mode: `kubectl label namespace payments istio-injection=enabled`, then restart the pods so they get the sidecar.
- Ambient mode: `kubectl label namespace payments istio.io/dataplane-mode=ambient`.

## PeerAuthentication: PERMISSIVE and STRICT

A **PeerAuthentication** policy (`security.istio.io/v1`) sets what a workload accepts:

| Mode | Accepts |
|---|---|
| `PERMISSIVE` | Both mTLS and plain text (the default, useful while migrating) |
| `STRICT` | mTLS only; plain-text clients are refused |

```yaml
apiVersion: security.istio.io/v1
kind: PeerAuthentication
metadata:
  name: default
  namespace: payments
spec:
  mtls:
    mode: STRICT
```

A policy named `default` in a namespace applies to the whole namespace. The same policy in Istio's root namespace (usually `istio-system`) applies to the whole mesh.

## A worked example: proving STRICT

1. Apply the policy above to `payments`, where the pods are in the mesh.
2. From a pod in a namespace outside the mesh, run `curl http://ledger.payments:8080/`. The connection fails, because the client cannot speak mTLS.
3. From a pod inside the mesh, the same call works: the proxies handle mTLS for it.
4. Change the mode to `PERMISSIVE`: the outside call works again, in plain text.

## Choosing between them

- **Cilium encryption** encrypts every packet between nodes, for every workload, without a mesh. It is about the network path.
- **Istio mTLS** encrypts between workloads and also proves their identity, which Istio's authorization policies can use to allow only named callers.

Many clusters use one; some use both. The exam may ask for either, so know how to turn each on and check it.

## Try it

1. On a test cluster with Cilium, enable WireGuard encryption with `helm upgrade` as above and wait for the Cilium pods to restart.
2. Run `cilium encrypt status` and find the encryption type and peers.
3. If Istio is installed, add a namespace to the mesh, apply a STRICT PeerAuthentication and test from outside the mesh.
4. Clean up: delete the PeerAuthentication and remove the namespace label. Leave encryption on or turn it off with `--set encryption.enabled=false`.

## Exam tips

- Cilium: `encryption.enabled=true` and `encryption.type=wireguard` (or `ipsec`), then `cilium encrypt status` to verify.
- Istio: PeerAuthentication `mtls.mode: STRICT`, in the namespace for one namespace or in the root namespace for the mesh.
- `PERMISSIVE` still accepts plain text. A task that says "only encrypted traffic" means `STRICT`.
- Sidecar injection only applies to pods created after the label: restart the workloads.

## Key terms

- **Transparent encryption**: encryption the network layer adds without changes to the application.
- **WireGuard**: a modern encrypted tunnel protocol.
- **Service mesh**: proxies that handle traffic between workloads.
- **Mutual TLS**: TLS where both client and server present certificates.
- **PeerAuthentication**: the Istio policy that sets which traffic a workload accepts.
