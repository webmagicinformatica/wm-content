# Kubernetes architecture: the control plane, nodes and the reconcile loop

You type one command asking for three copies of a web server. A few seconds later three containers are running, on machines you never named. Delete one, and another appears. Nothing in your command said "restart it if it dies". Something in the cluster did that on its own. Knowing which parts do what, and how they talk, makes the rest of Kubernetes much easier to understand and to debug.

## A cluster has two halves

A Kubernetes **cluster** is a set of machines split into two roles:

- The **control plane** makes decisions and stores the state of the cluster.
- The **worker nodes** run your containers. A node is one machine, physical or virtual.

In a small learning cluster the control plane may run on one node. In production it usually runs on several machines for availability, and on a managed service the provider runs it for you.

## The control plane components

| Component | What it does |
|---|---|
| **kube-apiserver** | The front door. Every read and every write goes through its REST API: from you, from tools and from the other components |
| **etcd** | A consistent key-value store that holds all cluster state: every object you create and its status |
| **kube-scheduler** | Chooses a node for each new Pod that doesn't have one yet |
| **kube-controller-manager** | Runs the built-in controllers, such as the Deployment controller and the Node controller |
| **cloud-controller-manager** | On cloud providers, links the cluster to the cloud: load balancers, routes and node details |

Two rules hold everything together:

- **Only the API server talks to etcd.** No other component reads or writes etcd directly.
- **Components talk to each other only through the API server.** The scheduler doesn't call the kubelet; it writes its decision to the API, and the kubelet reads it from there.

## What runs on every node

- **kubelet**: the node's agent. It talks to the API server, finds the Pods assigned to its node, and makes them match their specs. It starts containers through the **Container Runtime Interface (CRI)**, a standard API for runtimes, and reports status back.
- **A container runtime**, such as **containerd** or **CRI-O**, which pulls images and runs the containers.
- **kube-proxy**, usually: it programs the routing rules that make Services work on that node. Some network plugins replace it with their own implementation.

## Add-ons

A working cluster also needs some add-ons, which run as ordinary workloads:

- **Cluster DNS**, usually **CoreDNS**, so Pods can find Services by name.
- **A CNI network plugin**, which gives each Pod its network.
- **metrics-server**, for current CPU and memory figures.
- **An Ingress or Gateway controller**, to route traffic from outside into the cluster.

## The reconcile loop: desired state vs current state

You don't tell Kubernetes what to do step by step. You declare **desired state** as objects: "a Deployment called web with three replicas of `nginx:1.27`". The **current state** is what is actually running.

**Controllers** watch the API. Each one compares desired with current for the objects it owns, and acts to close the gap. Then it does it again, forever: **observe, compare, act**. That loop never stops, which is why Kubernetes self-heals. If a Pod dies, current state drops to two, the controller sees the difference, and it creates a new Pod.

A thermostat works the same way. You set 21 degrees. It keeps measuring the room and switching the heating on and off until the room matches, and it keeps checking after that.

## Worked example: one Deployment, step by step

```bash
kubectl create deployment web --image=nginx:1.27 --replicas=3
```

1. **kubectl** sends the Deployment to the **API server**, which checks you are allowed, validates the object and stores it in **etcd**.
2. The **Deployment controller** sees a new Deployment and creates a **ReplicaSet** for it.
3. The **ReplicaSet controller** sees that the ReplicaSet wants three Pods and none exist, so it creates three Pod objects.
4. The **scheduler** sees three Pods with no node, picks a node for each, and **binds** them by writing the node name through the API.
5. On each chosen node, the **kubelet** sees a Pod assigned to it, asks the container runtime to pull the image and start the container, and **reports status** back to the API server.

Every step is a component watching the API and writing back to it. No component calls another directly.

## Try it

You need a cluster, such as a local kind cluster, and kubectl.

1. List the control plane Pods: `kubectl get pods -n kube-system`. On a kind or kubeadm cluster you see the API server, etcd, the scheduler and the controller manager, plus CoreDNS and kube-proxy.
2. Create a Deployment: `kubectl create deployment web --image=nginx:1.27 --replicas=3`.
3. See the chain of objects: `kubectl get deployment,replicaset,pods -l app=web`.
4. See where the scheduler put them: `kubectl get pods -l app=web -o wide`.
5. Read what happened, in order: `kubectl events`.
6. Delete one Pod with `kubectl delete pod <pod-name>` and list the Pods again to watch the loop replace it.
7. Clean up: `kubectl delete deployment web`.

## Common mistakes

- Thinking `kubectl` talks to nodes. It only talks to the API server.
- Expecting the scheduler to start containers. It only picks a node; the kubelet starts them.
- Deleting a Pod to stop an app. The ReplicaSet recreates it; scale or delete the Deployment instead.
- Treating etcd as an ordinary database for other tools. Only the API server should use it, and it needs backups.

## Key terms

- **Control plane**: the components that store cluster state and make decisions.
- **Node**: a machine that runs Pods.
- **kube-apiserver**: the API every component and user goes through.
- **etcd**: the key-value store holding all cluster state.
- **Controller**: a loop that moves current state towards desired state.
- **kubelet**: the agent on each node that runs its Pods.
- **Desired state**: what you declared in your objects.
- **Reconcile loop**: observe, compare, act, repeated forever.
