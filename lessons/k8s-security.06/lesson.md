# NetworkPolicy fundamentals: default deny, selectors and how policies add up

An attacker gets a shell in your public web frontend through an application bug. From there, can they connect straight to your database pod? In a default Kubernetes cluster, yes. Every pod can reach every other pod, in every namespace. NetworkPolicy is how you change that.

## What it is and why it matters

A **NetworkPolicy** is a Kubernetes object that says which traffic may reach a group of pods (ingress) and which traffic those pods may send (egress). Two facts matter before anything else:

- **Pods accept all traffic until a policy selects them.** A pod that no policy selects is wide open.
- **Policies are enforced by the network plugin (CNI)**, not by Kubernetes itself. Cilium and Calico enforce them. A plugin that doesn't support them silently ignores them: the objects are accepted, and nothing changes.

## How a policy selects pods

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
  namespace: shop
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  - Egress
```

- `podSelector` chooses the pods the policy applies to, by label, in the policy's own namespace. The **empty selector `{}` selects every pod** in the namespace.
- `policyTypes` says which directions the policy controls. Once a pod is selected for a direction, only traffic that some policy allows in that direction gets through.
- This policy lists no rules at all, so it allows nothing: it is a **default deny for ingress and egress**. Leave out `Egress` to deny only incoming traffic.

## Allow rules: from, to and ports

Ingress rules list allowed sources under `from`; egress rules list destinations under `to`. Each entry is one of:

- `podSelector`: pods with these labels in the policy's namespace.
- `namespaceSelector`: all pods in namespaces with these labels. Every namespace has the automatic label `kubernetes.io/metadata.name: <name>`, so you can select a namespace by name.
- `ipBlock`: an address range, mainly for traffic to or from outside the cluster.

`ports` limits the rule to protocols and ports. A port can be a number or a **named port** from the container spec, such as `http`.

### AND versus OR

This is the most common trap:

```yaml
# AND: pods labelled app=frontend in the namespace named web
- from:
  - namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: web
    podSelector:
      matchLabels:
        app: frontend

# OR: any pod in namespace web, or any frontend pod in this namespace
- from:
  - namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: web
  - podSelector:
      matchLabels:
        app: frontend
```

One list item with both selectors means both must match. Two list items (each starting with `-`) mean either one is enough. The only visible difference is one dash.

## Policies add up

There is no "deny" rule in NetworkPolicy. Each policy is an **allow-list**, and when several policies select the same pod, the pod accepts the **union** of everything they allow. That is why the pattern is always: one default-deny policy for the namespace, then small policies that each open one path. Removing a path means deleting or narrowing the policy that opened it.

## A worked example

A namespace `shop` runs `frontend`, `backend` and `db` pods. After the default-deny policy above, nothing can talk. Open the backend to the frontend on port 8080:

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: backend-from-frontend
  namespace: shop
spec:
  podSelector:
    matchLabels:
      app: backend
  policyTypes:
  - Ingress
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: frontend
    ports:
    - protocol: TCP
      port: 8080
```

Because the default-deny policy also blocks egress, the frontend needs a matching egress policy to send that traffic, and every pod needs DNS egress to resolve names. Opening DNS and other egress paths is a topic of its own. Repeat the same pattern for backend to db on port 5432.

## Try it

1. Create a namespace `np-test` and run two pods: `kubectl run web --image=nginx -n np-test --labels=app=web` and `kubectl run client --image=busybox -n np-test --labels=app=client -- sleep 3600`.
2. Check the client can reach the web pod: `kubectl exec -n np-test client -- wget -qO- -T 2 <web-pod-ip>`.
3. Apply a default-deny ingress policy (`podSelector: {}`, `policyTypes: [Ingress]`) in `np-test` and repeat: the request now times out.
4. Add a policy that allows ingress to `app=web` from `app=client` on port 80, and repeat: it works again.
5. Clean up: `kubectl delete namespace np-test`.

## Exam tips

- Read the task for direction: "incoming" means ingress, "outgoing" means egress. Set `policyTypes` to match.
- Check AND versus OR carefully: count the dashes under `from` or `to`.
- Select a namespace by name with `kubernetes.io/metadata.name`; don't add labels to namespaces unless the task asks.
- Test with `kubectl exec ... -- wget -T 2` or `nc -zv -w 2`. Blocked traffic usually times out instead of being refused.
- Copy policy examples from the NetworkPolicy page of the Kubernetes documentation, then edit them.

## Key terms

- **NetworkPolicy**: an object that allows ingress and egress traffic for the pods it selects.
- **Default deny**: a policy that selects all pods and allows nothing, so only later policies open paths.
- **podSelector / namespaceSelector**: label selectors for pods and namespaces.
- **CNI plugin**: the network plugin that implements pod networking and enforces policies.
