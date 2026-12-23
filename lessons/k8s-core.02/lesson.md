# Kubernetes versions and where clusters run: kind, minikube and managed services

You want to practise Kubernetes tonight on your laptop. Next month your team needs a test cluster in the pipeline, and next year a production cluster that has to stay up. These are three different jobs, and Kubernetes comes in shapes to fit each. The version you run matters too, because Kubernetes moves quickly and older versions stop getting fixes.

## Three ways to run a cluster

Think of cars. **kind** is a go-kart for practice. **kubeadm** is a kit car you build and maintain yourself. A **managed service** is a leased car with servicing included.

### Local clusters, for learning and testing

- **kind** (Kubernetes in Docker): each node is a container. A cluster takes about a minute to create and seconds to throw away, which makes it ideal for labs and for CI pipelines.
- **minikube**: a single-node cluster in a VM or a container, with built-in add-ons you can switch on.
- **k3d** and **K3s**: K3s is a lightweight Kubernetes distribution; k3d runs it in Docker.
- **Docker Desktop** and **Rancher Desktop**: desktop apps that can switch on a local cluster for you.

### Self-managed clusters

**kubeadm** bootstraps a conformant cluster on machines you provide. It gets the control plane running, but after that the work is yours: upgrades, **etcd backups**, certificate renewals, and replacing failed machines.

### Managed services

**Amazon EKS**, **Azure Kubernetes Service (AKS)** and **Google Kubernetes Engine (GKE)** run the control plane for you. You still own a lot:

- your workloads and their configuration,
- the choice of nodes (sizes and how many),
- **when** to upgrade, within the provider's calendar,
- security settings such as access control and network rules.

| | Local (kind, minikube) | Self-managed (kubeadm) | Managed (EKS, AKS, GKE) |
|---|---|---|---|
| Best for | Learning, CI, quick tests | Full control, own hardware | Production with less operations work |
| Who runs the control plane | You, on your laptop | You | The provider |
| Who runs upgrades | You recreate the cluster | You | You choose when; the provider does the work |

## How versions work

Kubernetes versions look like **v1.38.2**: **major.minor.patch**. Minor versions bring new features and deprecations; patch versions bring bug and security fixes.

The project ships about **three minor versions a year**: v1.36 in April 2026, v1.37 in August 2026 and v1.38 in December 2026. It maintains the most recent minor versions, roughly the latest three, and each minor gets patches for about **14 months**. In December 2026, v1.35 to v1.38 receive patches, because v1.35 is still inside its window. Once a version leaves its window, it gets no more security fixes, so plan to upgrade at least once a year.

## Version skew: which versions work together

Components of different versions can work together, within limits:

- **kubectl** works with an API server **one minor version older or newer** than itself. kubectl v1.38 works with API servers v1.37, v1.38 and v1.39.
- The **kubelet** on a node may be **up to three minor versions older** than the API server, **never newer**. With an API server at v1.38, kubelets from v1.35 to v1.38 are supported.

This is why you upgrade the control plane first, then the nodes.

## Conformance

Certified Kubernetes distributions all pass the same conformance tests. That's why a manifest that works on kind also works on EKS, AKS or GKE. What differs is the parts around it: load balancers, storage classes and identity.

## Worked example: check what you run

```bash
kubectl version
kubectl get nodes -o wide
```

`kubectl version` prints two lines: the **Client Version** (your kubectl) and the **Server Version** (the API server). If they are more than one minor apart, kubectl prints a warning. `kubectl get nodes -o wide` adds columns to the node list, including **VERSION** (each node's kubelet version), the OS image, the kernel version and the **container runtime**. Comparing VERSION with the server version tells you whether your nodes are inside the skew limit.

## Try it

You need Docker, kind and kubectl.

1. Create a cluster: `kind create cluster --name versions`.
2. Run `kubectl version` and note the client and server minor versions.
3. Run `kubectl get nodes -o wide` and read the VERSION and CONTAINER-RUNTIME columns.
4. List your kind clusters: `kind get clusters`.
5. Clean up: `kind delete cluster --name versions`.

## Common mistakes

- Using a local cluster as if it were production. kind and minikube are for learning and testing.
- Thinking a managed service does everything. You still choose when to upgrade and you still own workloads and security settings.
- Letting a cluster fall behind. Unsupported versions get no security fixes, and skipping several minors makes upgrades harder, because you upgrade one minor at a time.
- Upgrading nodes before the control plane. A kubelet must never be newer than the API server.
- Ignoring the kubectl warning about version skew. Install a kubectl within one minor of your cluster.

## Key terms

- **kind**: Kubernetes in Docker, where each node is a container.
- **minikube**: a single-node local cluster in a VM or container.
- **kubeadm**: a tool that bootstraps a cluster on your own machines.
- **Managed service**: a cloud service that runs the control plane for you, such as EKS, AKS or GKE.
- **Minor version**: the middle number in v1.38.2; about three a year.
- **Version skew**: the supported difference in versions between components.
- **Conformance**: passing the project's tests, so manifests are portable.
