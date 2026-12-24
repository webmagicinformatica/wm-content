# Lab: Look at the container runtime inside a node: containerd, crictl and a RuntimeClass

**Goal:** go inside a kind node, find containerd behind the Container Runtime Interface (CRI), list Pods and containers the way the kubelet sees them with `crictl`, and use a RuntimeClass to choose a runtime handler, including one the node doesn't have.

**Where and cost:** your Codespace and the `kcna` kind cluster, namespace `kcna`. No cost beyond Codespace time. About 15 minutes.

## Before you start

Continue in the `kcna-lab` folder after the lab "Create a kind cluster and tour the control plane": the cluster has three `Ready` nodes and your context's namespace is `kcna`. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first and wait until `kubectl get nodes` shows three `Ready` nodes. Watch the lesson "Container runtimes in Kubernetes: the CRI, containerd, CRI-O and sandboxed runtimes" first.

## 1. Which runtime does each node use?

1. Ask the API:

   ```bash
   kubectl get nodes -o custom-columns=NAME:.metadata.name,RUNTIME:.status.nodeInfo.containerRuntimeVersion,KUBELET:.status.nodeInfo.kubeletVersion
   ```

   Every node shows `containerd://2.` followed by a version. The kubelet doesn't run containers itself; it calls a runtime over the CRI, a gRPC API. containerd and CRI-O are the common CRI runtimes; Docker Engine is not one.

## 2. Look through the CRI with crictl

2. Run a Pod so there is something to find, and see which node it landed on:

   ```bash
   kubectl run rt-demo --image=nginx:1.28 --restart=Never
   kubectl wait --for=condition=Ready pod/rt-demo --timeout=120s
   NODE=$(kubectl get pod rt-demo -o jsonpath='{.spec.nodeName}')
   echo "$NODE"
   ```

   It prints `kcna-worker` or `kcna-worker2`.
3. A kind node is a Docker container, so `docker exec` takes you inside it. `crictl` is the CRI command-line client, and kind's node image includes it:

   ```bash
   docker exec "$NODE" crictl version
   docker exec "$NODE" crictl pods --name rt-demo
   docker exec "$NODE" crictl ps --name rt-demo
   docker exec "$NODE" crictl images | grep nginx
   ```

   `crictl version` shows `RuntimeName: containerd` and `RuntimeApiVersion: v1`. `crictl pods` shows the Pod sandbox for `rt-demo` with `NAMESPACE kcna`; `crictl ps` shows its `rt-demo` container, `Running`, with the Pod's ID in the POD ID column; `crictl images` shows the image the node pulled. These are the same calls the kubelet makes.
4. containerd keeps Kubernetes containers in its own namespace, `k8s.io`. See them with containerd's low-level client:

   ```bash
   docker exec "$NODE" ctr --namespace k8s.io containers ls | grep nginx
   ```

   You see the container with the image `docker.io/library/nginx:1.28` and the runtime `io.containerd.runc.v2`. containerd hands the actual start of the process to runc, the OCI runtime.

## 3. Choose a runtime with a RuntimeClass

5. Create two RuntimeClasses: one for the `runc` handler that kind's containerd has, and one for gVisor's `runsc` handler, which it doesn't:

   ```bash
   cat > runtimeclasses.yaml <<'YAML'
   apiVersion: node.k8s.io/v1
   kind: RuntimeClass
   metadata:
     name: standard
   handler: runc
   ---
   apiVersion: node.k8s.io/v1
   kind: RuntimeClass
   metadata:
     name: gvisor
   handler: runsc
   YAML
   kubectl apply -f runtimeclasses.yaml
   kubectl get runtimeclass
   ```

   Both show with their HANDLER. RuntimeClasses are cluster-scoped.
6. Run one Pod with each class:

   ```bash
   kubectl run rc-standard --image=nginx:1.28 --restart=Never --overrides='{"spec":{"runtimeClassName":"standard"}}'
   kubectl run rc-gvisor --image=nginx:1.28 --restart=Never --overrides='{"spec":{"runtimeClassName":"gvisor"}}'
   sleep 20
   kubectl get pods rc-standard rc-gvisor
   kubectl describe pod rc-gvisor | tail -5
   ```

   `rc-standard` is `Running`. `rc-gvisor` stays in `ContainerCreating`, and its events show `FailedCreatePodSandBox` with a message that no runtime for `runsc` is configured. On a cluster whose nodes have gVisor (or Kata Containers) installed, the same RuntimeClass runs the Pod in a sandbox with a stronger boundary than a plain container. The scheduler doesn't know which nodes have the handler unless the RuntimeClass has a `scheduling` section, so production clusters add one.

## Check your work

- `crictl ps` inside the node showed the `rt-demo` container.
- `kubectl get runtimeclass` lists `standard` and `gvisor`.
- `rc-standard` runs and `rc-gvisor` fails to create its sandbox.

## Clean up

```bash
kubectl delete pod rt-demo rc-standard rc-gvisor
kubectl delete -f runtimeclasses.yaml
```

Keep the cluster for the next lab; stop the Codespace when you take a break (the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`).

## Troubleshooting

- **`crictl pods` shows nothing.** The Pod is on the other worker. Check `echo "$NODE"`; if the variable is empty, run the `NODE=` line again after the Pod is `Ready`.
- **`rc-gvisor` stays `Pending` instead.** Check that you didn't add a `scheduling` section to the RuntimeClass; this lab's classes have none.
- **The `rc-gvisor` Pod won't delete quickly.** Add `--grace-period=0 --force` to the delete command.
