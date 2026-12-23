# A method for troubleshooting Kubernetes: from symptom to cause

"The app is down." That's often all you get. You could start editing YAML at random, restarting Pods and hoping. Or you could follow the same short routine every time, the way a doctor checks temperature and pulse before ordering a scan. This page gives you that routine: start wide, narrow down layer by layer, change one thing at a time, and know when to move on.

## Start wide

Three commands give you the state of the whole cluster in under a minute:

```bash
kubectl get nodes
kubectl get pods -A
kubectl get events -A --sort-by=.lastTimestamp
```

- **Nodes**: is every node `Ready`? A `NotReady` node explains many Pod problems at once.
- **Pods in all namespaces**: look for anything not `Running` or `Completed`, and for high restart counts. Include `kube-system`: a broken CoreDNS or kube-proxy breaks many apps.
- **Events, sorted by time**: the newest warnings are at the bottom, and they often name the cause directly.

## Then narrow

Once you know which object is unhappy, go deeper in a fixed order:

1. **Describe** it: `kubectl describe pod <name> -n <ns>`. Read the conditions and the events at the bottom.
2. **Logs**: `kubectl logs <pod> -n <ns>`, adding `-c <container>` for one container and `--previous` for the container that crashed before the current one.
3. **Configuration**: `kubectl get <kind> <name> -o yaml` to compare what you meant with what is really there.

## Think in layers

Most problems live in one layer. Knowing the layers tells you which commands to use:

| Layer | Typical symptoms | Where to look |
|---|---|---|
| App | Errors in responses, crashes | Logs, liveness and readiness probes |
| Pod | Pending, ImagePullBackOff, OOMKilled | Events, scheduling, image name, requests and limits |
| Service | Connection refused or timeouts by name or IP | Selectors, EndpointSlices, ports |
| Node | Pods stuck on one node, node NotReady | kubelet, container runtime, disk and memory |
| Control plane | kubectl fails, nothing gets scheduled | Static Pods in `/etc/kubernetes/manifests`, etcd |

Work from the layer the symptom points to. If a Service doesn't answer but its Pods are `Running` and their logs are clean, the Service layer is the next suspect, not the app.

## Let kubectl's errors guide you

kubectl's own error messages are evidence too:

- **"The connection to the server ... was refused"**: the API server isn't answering. Look at the control plane on the control plane node, not at your app.
- **"Forbidden" ... "cannot list resource"**: the request reached the API server but RBAC refused it. Check the user or service account and its roles.
- **"Unauthorized"**: the credentials in the kubeconfig were not accepted.
- **"NotFound"**: check the namespace first; a missing `-n` is the most common cause.

## Change one thing, then verify

When you find a likely cause, fix one thing, then check the result before doing anything else. If you change three things at once and it starts working, you don't know which one mattered, and you may have broken something else. Write down each change, so you can undo it.

## Time-box

Give a stuck problem a fixed amount of time. When it runs out, write down what you know, move on to other work, and come back with fresh eyes. In a timed exam, this matters even more: an unfinished hard task costs less than three easy tasks you never reached.

## Worked example: a Deployment with no running Pods

```bash
kubectl get pods -n shop
# web-5c7d9-abcde   0/1   ImagePullBackOff   0   3m

kubectl describe pod web-5c7d9-abcde -n shop
# Events: ... Failed to pull image "nginx:1.277": ... not found

kubectl set image deployment/web nginx=nginx:1.27 -n shop
kubectl rollout status deployment/web -n shop
```

Wide: one Pod in `shop` isn't running. Narrow: its events show a pull failure for a tag that doesn't exist. Layer: Pod (image). One change: fix the tag. Verify: the rollout completes and the Pod is `Running`.

## Try it

1. Create a namespace: `kubectl create namespace shop`.
2. Create a broken Deployment: `kubectl create deployment web --image=nginx:1.277 -n shop`.
3. Find the cause using only the wide commands, then `describe`.
4. Fix it with `kubectl set image` and verify with `kubectl rollout status`.
5. Clean up: `kubectl delete namespace shop`.

## Exam tips

- Start every troubleshooting task with nodes, Pods in all namespaces and sorted events.
- Read the events at the bottom of `kubectl describe` before anything else.
- Use `kubectl logs --previous` for containers that keep restarting.
- Verify after every fix; tasks are graded on the end state.
- Time-box stuck tasks and come back to them.

## Key terms

- **Event**: a short record of something that happened to an object, such as a failed pull.
- **Condition**: a named status on an object, such as a node's `Ready` or a Pod's `PodScheduled`.
- **Layer**: one part of the stack (app, Pod, Service, node, control plane) where a fault can live.
- **Time-box**: a fixed limit on how long you spend before moving on.
