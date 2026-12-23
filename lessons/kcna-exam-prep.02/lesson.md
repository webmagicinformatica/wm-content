# Rapid review: Kubernetes Fundamentals

Kubernetes Fundamentals is the largest KCNA domain, at 44% of the exam. On about 60 questions, that is roughly 26 questions, so fast, sure recall here pays off more than anywhere else. Read each part below as a set of fact cards: if you can say the answer before you read it, move on.

## Architecture in one breath

| Component | Where | Job |
|---|---|---|
| kube-apiserver | Control plane | The front door: every request goes through it, and it is the only component that talks to etcd |
| etcd | Control plane | Consistent key-value store that holds all cluster state |
| kube-scheduler | Control plane | Picks a node for each new Pod |
| kube-controller-manager | Control plane | Runs the controllers that reconcile actual state with desired state |
| cloud-controller-manager | Control plane | Links the cluster to a cloud provider, for nodes, routes and load balancers |
| kubelet | Every node | Starts and watches the node's Pods through the container runtime |
| kube-proxy | Every node | Programs the network rules that make Services work |
| Container runtime | Every node | Pulls images and runs containers (containerd or CRI-O) |

## Objects and workloads

- **Pod**: the smallest unit you deploy; one or more containers that share a network and storage.
- **ReplicaSet**: keeps a set number of identical Pods running.
- **Deployment**: manages ReplicaSets to give you rolling updates and rollbacks.
- **DaemonSet**: one Pod on each node (or each matching node), for agents such as log shippers.
- **StatefulSet**: stable Pod names (`db-0`, `db-1`), stable storage per Pod and ordered start-up.
- **Job** runs Pods to completion; **CronJob** runs Jobs on a schedule.

Every manifest has `apiVersion`, `kind`, `metadata` and `spec`. You write the spec (desired state); Kubernetes writes `status` (actual state).

**Namespaces** divide a cluster for names, quotas and access. **Labels** are key-value tags, and **selectors** find objects by label: that is how a Service or a Deployment finds its Pods. Some objects are **cluster-scoped**, not namespaced: nodes, PersistentVolumes, StorageClasses, ClusterRoles and namespaces themselves.

## Scheduling and resources

- The scheduler places a Pod using its **requests**. **Limits** cap use: a container over its memory limit is OOMKilled, and one over its CPU limit is throttled.
- Requests and limits set the **quality of service (QoS) class**:

| QoS class | When |
|---|---|
| Guaranteed | Every container has CPU and memory requests and limits, with requests equal to limits |
| Burstable | At least one container has a request or limit, but the Pod is not Guaranteed |
| BestEffort | No container has any request or limit; evicted first under memory pressure |

- **nodeSelector** and **node affinity** attract Pods to nodes. A **taint** on a node repels Pods unless they have a matching **toleration**. A toleration allows a Pod onto a tainted node; it does not attract it there.
- The **Horizontal Pod Autoscaler (HPA)** changes the number of Pods. The **Vertical Pod Autoscaler (VPA)**, an add-on, adjusts requests. Node autoscalers, such as Cluster Autoscaler or Karpenter, add and remove nodes.

## Containers and runtimes

- Containers are Linux processes: **namespaces** isolate what they can see, **cgroups** limit what they can use.
- The **Open Container Initiative (OCI)** has three specifications: image, runtime and distribution.
- The kubelet talks to **containerd** or **CRI-O** through the **Container Runtime Interface (CRI)**. They call an OCI runtime such as **runc** to create the container.
- A **RuntimeClass** sends chosen Pods to a sandboxed runtime such as **gVisor** or **Kata Containers** for stronger isolation.

## Administration

- `kubectl` reads your **kubeconfig** file. A **context** pairs a cluster with a user (and a default namespace); `kubectl config use-context` switches between them.
- **Managed services** run the control plane for you; **kubeadm** builds your own cluster; **kind** and **minikube** run small local clusters for learning.
- Kubernetes ships about **three minor releases a year**.
- **Custom resource definitions (CRDs)** add new object types to the API; **operators** pair them with controllers that run software for you.

## Worked example: four traps

| If the question says... | Think... |
|---|---|
| Each Pod needs a stable name and its own disk | StatefulSet, not Deployment |
| Route HTTP paths from outside to several Services | Ingress (with an Ingress controller) or the Gateway API, not a Service alone |
| Restart the container when the app hangs | Liveness probe; a readiness probe only removes the Pod from Service traffic |
| Keep ordinary Pods off a special node | Taint the node; give the chosen Pods a toleration |

## Try it

On a kind cluster (`kcna`) in your `kcna-lab/` folder:

```bash
kind create cluster --name kcna
kubectl get pods -n kube-system
kubectl api-resources --namespaced=false
kubectl run qos-test --image=nginx:1.27
kubectl get pod qos-test -o jsonpath='{.status.qosClass}'
```

1. Create the cluster and list the `kube-system` Pods: you should see the API server, etcd, the scheduler, the controller manager, kube-proxy and CoreDNS.
2. List the cluster-scoped resource types and find nodes, persistentvolumes and storageclasses.
3. Run the `qos-test` Pod with no requests or limits and check its QoS class: the output is `BestEffort`.
4. Clean up: `kubectl delete pod qos-test`, then `kind delete cluster --name kcna`.

## Common mistakes

- Thinking the scheduler or the kubelet reads etcd directly. Only the API server does.
- Saying a toleration attracts a Pod to a node. It only allows it; use affinity to attract.
- Mixing up which value the scheduler uses. It places Pods by requests, not limits.
- Choosing a Deployment for a database that needs stable names and its own storage per Pod.
- Calling a Pod with requests lower than limits Guaranteed. It is Burstable.

## Key terms

- **Control plane**: the components that run the cluster (API server, etcd, scheduler, controller managers).
- **Desired state**: what the spec asks for; controllers work to make actual state match it.
- **QoS class**: Guaranteed, Burstable or BestEffort, set by requests and limits.
- **Taint and toleration**: a node's repel rule and a Pod's permission to ignore it.
- **CRD**: a custom resource definition that extends the Kubernetes API.
