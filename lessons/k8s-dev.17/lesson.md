# Troubleshooting access to an app: Service selectors, ports, EndpointSlices and DNS

The frontend logs say `connection refused` when it calls `http://api:8080`. The API Pods are running, their logs look healthy, and yet nothing gets through. Guessing wastes time here. A request to a Service passes through a short, fixed chain of steps, and checking them in order finds the broken one in a few minutes.

## The path of a request

1. The client resolves a **DNS name** such as `api` or `api.shop.svc.cluster.local` to the Service's ClusterIP.
2. It connects to the **Service port** (`port`).
3. The Service forwards to one of its **endpoints**, the IP addresses of ready Pods that match its selector, recorded in **EndpointSlices**.
4. Traffic arrives at the Pod on the **targetPort**.
5. A **process in the container** must be listening on that port.

Any step can break. The fault is almost always in one of three places: the selector, the ports, or readiness.

## Step 1: does the Service have endpoints?

```bash
kubectl get svc api -o wide                                    # shows the SELECTOR
kubectl get endpointslices -l kubernetes.io/service-name=api   # the ready Pod IPs
kubectl get pods -l app=api --show-labels                      # do Pods match the selector?
```

An EndpointSlice with no addresses means no Pod is both **matching** and **ready**:

- **Selector mismatch**: the Service selects `app=api`, but the Pods are labelled `app=api-server`. Fix the Service's selector (`kubectl edit svc api`) or the Pod labels in the Deployment's template.
- **Not ready**: the Pods match but fail their readiness probe, so they are left out on purpose. `kubectl describe pod` shows the failing probe.

The older Endpoints API (`kubectl get endpoints`) is deprecated since Kubernetes v1.33 and prints a warning; EndpointSlices are the current source of truth.

## Step 2: are the ports right?

| Field | Where | Meaning |
|---|---|---|
| `port` | Service | The port clients connect to |
| `targetPort` | Service | The port on the Pod that traffic is sent to; can be a number or a container port's **name** |
| `containerPort` | Pod | Documents the port and gives it a name; it doesn't open or block anything |
| `nodePort` | Service, NodePort type | The port opened on every node (30000-32767 by default) |

The classic bug: the app listens on 80, but the Service's `targetPort` is 8080. The Service has endpoints, yet connections are refused. Check what the process really listens on, for example with `kubectl exec <pod> -- netstat -tlnp` if the image has it, or the app's own configuration, and set `targetPort` to match.

## Step 3: does the name resolve?

Service names resolve inside the cluster:

| From | Name to use |
|---|---|
| The same namespace | `api` |
| Another namespace | `api.shop` |
| Anywhere, fully | `api.shop.svc.cluster.local` |

Test from a temporary Pod:

```bash
kubectl run tmp --rm -it --image=busybox:1.37 --restart=Never -- nslookup api.shop.svc.cluster.local
kubectl run tmp --rm -it --image=busybox:1.37 --restart=Never -- wget -qO- -T 3 http://api.shop:8080
```

`--rm` deletes the Pod when you exit. If the name resolves but `wget` times out, look at ports, readiness and NetworkPolicies. If the name doesn't resolve, check the spelling and the namespace first, then whether the cluster DNS Pods are running.

## Step 4: test from outside the chain

`kubectl port-forward svc/api 8080:8080` uses the Service's selector and targetPort to pick one Pod and connects to it directly (it doesn't go through the ClusterIP), and `kubectl port-forward pod/<name> 8080:8080` skips the Service entirely. If the Pod answers but the Service doesn't, the fault is in the Service (selector or ports). If neither answers, the fault is in the app.

Finally, if a NetworkPolicy selects the Pods, traffic that it doesn't allow is dropped, which looks like a timeout. List policies with `kubectl get networkpolicy -n <namespace>`.

## Try it

1. Create `kubectl create deployment api --image=nginx:1.27 --replicas=2` and `kubectl expose deployment api --port=8080 --target-port=8080`.
2. Test with a temporary busybox Pod and `wget`: it fails, because nginx listens on 80.
3. Check `kubectl get endpointslices -l kubernetes.io/service-name=api`: the endpoints exist, so the selector is fine.
4. Fix the port: `kubectl patch svc api -p '{"spec":{"ports":[{"port":8080,"targetPort":80}]}}'` and test again.
5. Clean up: `kubectl delete deployment,svc api`.

## Exam tips

- Work the chain in order: endpoints (selector and readiness), then ports, then DNS, then NetworkPolicies.
- `kubectl expose` copies the selector from the Deployment; a hand-written Service is where selectors go wrong.
- `targetPort` must match what the container listens on, not the Service's `port`.
- Use `kubectl run tmp --rm -it --image=busybox:1.37 --restart=Never -- ...` for one-off tests from inside the cluster.

## Key terms

- **EndpointSlice**: the list of ready Pod addresses behind a Service.
- **Selector**: the labels a Service uses to find its Pods.
- **targetPort**: the Pod port a Service forwards to.
- **ClusterIP**: the stable virtual IP address of a Service inside the cluster.
