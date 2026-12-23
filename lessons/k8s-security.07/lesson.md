# Egress NetworkPolicies: DNS, CIDR blocks and blocking the metadata endpoint

Your team applies a default-deny policy to a namespace, and within a minute every app in it starts failing with "could not resolve host". Nothing is wrong with DNS itself. The pods are simply no longer allowed to ask it anything. Egress policies are powerful, and they are easy to get slightly wrong.

## What it is and why it matters

**Egress** rules control the connections pods start: to other pods, to the API server, and to the internet. Limiting egress matters because a compromised pod usually wants to do three things: download tools, send data out, and steal credentials. The most valuable credential nearby is often the **cloud instance metadata service** at `169.254.169.254`, which hands out the node's cloud identity to anything that asks from that machine.

## Default deny egress breaks DNS

Once a policy selects a pod for `Egress`, only listed destinations are allowed. Name lookups go to the cluster DNS service (CoreDNS, behind the `kube-dns` Service in `kube-system`), so allow it explicitly:

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-dns
  namespace: shop
spec:
  podSelector: {}
  policyTypes:
  - Egress
  egress:
  - to:
    - namespaceSelector:
        matchLabels:
          kubernetes.io/metadata.name: kube-system
      podSelector:
        matchLabels:
          k8s-app: kube-dns
    ports:
    - protocol: UDP
      port: 53
    - protocol: TCP
      port: 53
```

Allow both UDP and TCP on port 53: large answers fall back to TCP. Note the AND: one list entry holds both selectors.

## ipBlock and except

`ipBlock` allows an address range in CIDR notation, with optional holes cut out by `except`:

```yaml
  egress:
  - to:
    - ipBlock:
        cidr: 0.0.0.0/0
        except:
        - 169.254.169.254/32
    ports:
    - protocol: TCP
      port: 443
```

This lets the selected pods reach any address on port 443 except the metadata service. Points to remember:

- `ipBlock` is meant for addresses **outside** the cluster. Pod IP addresses change all the time, so select pods by label, not by IP.
- `0.0.0.0/0` also covers pod and service ranges for many plugins, so a broad `ipBlock` can open more than the internet. Keep the port list tight.
- Blocking `169.254.169.254` complements cloud-side protection such as requiring session tokens and a hop limit of 1 on AWS (IMDSv2), so pods can't use the node's metadata at all.

## Other egress destinations

- **The API server**: pods that call the Kubernetes API need egress to the API server's address and port (often 6443 on the node, or 443 on the `kubernetes` Service). Many app pods don't need it at all.
- **Other namespaces**: use a `namespaceSelector`, ideally combined with a `podSelector` in the same entry.

## A worked example

The `shop` namespace has a default-deny-all policy. The `frontend` pods must resolve names, call the backend on 8080, and call a payment API on the internet over HTTPS, but never reach the metadata service. Three small policies do it: `allow-dns` (above) for every pod, an egress rule from `frontend` to `app=backend` on 8080, and the `ipBlock` rule with `except` on 443 for `frontend` only.

Test from inside the pod with short timeouts:

```bash
kubectl exec -n shop deploy/frontend -- nslookup kubernetes.default        # works
kubectl exec -n shop deploy/frontend -- wget -qO- -T 3 https://example.com  # works
kubectl exec -n shop deploy/frontend -- wget -qO- -T 3 http://169.254.169.254/  # times out
```

A blocked connection usually **hangs until the timeout** rather than failing fast, so always pass a timeout.

## Try it

1. In a test namespace, apply a default-deny egress policy and run `nslookup kubernetes.default` from a busybox pod: it fails.
2. Apply the `allow-dns` policy above (with your namespace) and try again: it resolves.
3. Add an `ipBlock` policy for `0.0.0.0/0` except `169.254.169.254/32` on port 80 and 443, and check that `wget -T 3 http://169.254.169.254/` times out.
4. Clean up: delete the test namespace.

## Exam tips

- After any default deny on egress, ask whether the task's pods still need DNS. Usually they do.
- Use the `kubernetes.io/metadata.name` label to select `kube-system`, and `k8s-app: kube-dns` for the DNS pods.
- "Block access to the metadata endpoint" means an egress rule with `except: [169.254.169.254/32]`, or a policy that never allows it.
- Verify with a timeout (`wget -T 2`, `nc -w 2`), and check the policy applies to the right pods with `kubectl describe networkpolicy`.

## Key terms

- **Egress**: traffic a pod starts.
- **ipBlock**: a CIDR range a rule allows, with optional `except` ranges removed.
- **Instance metadata service**: a cloud endpoint at 169.254.169.254 that gives a machine its configuration and credentials.
- **CoreDNS / kube-dns**: the cluster DNS server and the Service name it runs behind.
