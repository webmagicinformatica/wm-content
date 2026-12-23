# Open standards that make cloud native portable: OCI, CRI, CNI, CSI and OpenTelemetry

You build a container image on your laptop, push it to one registry, and run it on a cluster from a different vendor. Nobody rewrote anything. That works because the pieces agree on a handful of **open standards**: published specifications that say how two pieces of software talk to each other, or what a file must look like.

## Why standards matter

A standard fixes the **interface** and leaves the **implementation** open. That gives you three things:

- **Swappable parts.** You can replace one implementation with another without rewriting the rest of the system.
- **Less vendor lock-in.** If a product stops suiting you, you change the product, not your applications or pipelines.
- **An ecosystem that fits together.** Tools from different projects and companies work with each other, which is why the cloud native world can offer so many choices.

## The four plugs

| Standard | Between | What it makes interchangeable |
|---|---|---|
| **OCI** (Open Container Initiative) | Builders, registries and runtimes | Images, registries and low-level runtimes |
| **CRI** (Container Runtime Interface) | The kubelet and a container runtime | containerd, CRI-O |
| **CNI** (Container Network Interface) | The container runtime and network plugins | Calico, Cilium, Flannel and others |
| **CSI** (Container Storage Interface) | Kubernetes and storage drivers | Cloud disks, Ceph run by Rook, and others |

### OCI: images, runtimes and registries

The **Open Container Initiative** is a Linux Foundation project started in 2015. It publishes three specifications:

- The **image spec**: how an image and its layers are packaged and described.
- The **runtime spec**: how a container is created and run from an unpacked image. runc is the reference implementation.
- The **distribution spec**: the API registries use to store and serve images.

So any compliant builder (Docker, Podman, Buildah, BuildKit), any compliant registry and any compliant runtime can work with the same image.

### CRI: the kubelet and the runtime

The **Container Runtime Interface** is a gRPC API between the kubelet and a container runtime. The kubelet asks the runtime to pull images and to start and stop containers; it doesn't care which runtime answers. **containerd** and **CRI-O** both implement the CRI. This is why Kubernetes could remove dockershim in v1.24 without breaking images built with Docker.

### CNI: Pod networking

The **Container Network Interface** is a CNCF project: a specification plus libraries for configuring network interfaces in containers. When a Pod starts, the container runtime calls the configured CNI plugin, which gives the Pod its network interface and IP address. **Calico**, **Cilium** and **Flannel** are common plugins. Your workloads don't change when the plugin does, although features such as NetworkPolicy enforcement depend on the plugin you choose.

### CSI: storage drivers

The **Container Storage Interface** lets a storage vendor write one driver that Kubernetes (and other orchestrators) can use to create, attach and mount volumes. A StorageClass names the CSI driver as its provisioner, and PersistentVolumeClaims get volumes from it. Cloud block storage, file storage and Ceph run by **Rook** all have CSI drivers.

## Beyond the node

- **Gateway API**: a standard Kubernetes API for routing traffic into and within a cluster (GatewayClass, Gateway, HTTPRoute and more). Many controllers implement it, so your routes are portable between them.
- **OpenTelemetry**: a CNCF graduated project that standardises telemetry. It provides **APIs** and **SDKs** for many languages, the **OTLP** protocol for sending data, and the **Collector**, which receives, processes and exports traces, metrics and logs to almost any backend, for example Jaeger or Prometheus.
- **CloudEvents**: a CNCF graduated specification for describing event data in a common way, so event producers and consumers don't need custom formats.
- **Service Mesh Interface (SMI)**: an earlier attempt at a standard mesh API, archived in 2023. The Gateway API's **GAMMA** initiative now covers routing inside a service mesh. Standards evolve, and some are replaced.

## Worked example: one change, no code changes

Your services send traces through an OpenTelemetry Collector to Jaeger. The team now wants a different tracing backend. Because every service speaks OTLP to the Collector, you only change the Collector's exporter:

```yaml
receivers:
  otlp:
    protocols:
      grpc:
      http:

processors:
  batch:

exporters:
  otlp:
    endpoint: traces.example.com:4317

service:
  pipelines:
    traces:
      receivers: [otlp]
      processors: [batch]
      exporters: [otlp]
```

Point `endpoint` at the new backend's OTLP address (4317 is the usual OTLP gRPC port) and reload the Collector. No service is rebuilt. The same idea applies to the other standards: swap containerd for CRI-O on your nodes, and your Deployments don't change.

## Try it

You need a running cluster (a local kind cluster is fine) and kubectl.

1. Run `kubectl get nodes -o wide`. The `CONTAINER-RUNTIME` column shows the CRI runtime on each node, for example `containerd://` followed by a version.
2. Run `kubectl get pods -n kube-system`. Look for the CNI plugin's Pods; they usually run as a DaemonSet, one per node.
3. Run `kubectl get csidrivers` and `kubectl get storageclass`. The first lists installed CSI drivers; on a small local cluster it may be empty.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- Match each standard to what it connects: OCI (images, runtimes, registries), CRI (kubelet to runtime), CNI (Pod networking), CSI (storage). Exam questions often describe the job and ask for the interface.
- OpenTelemetry standardises telemetry: APIs, SDKs, OTLP and the Collector. It is a CNCF graduated project, not a storage backend.
- CloudEvents standardises event data; the Gateway API standardises traffic routing.
- SMI was archived in 2023; mesh routing work continues in the Gateway API's GAMMA initiative.

## Key terms

- **Open standard**: a published specification anyone can implement.
- **OCI**: Open Container Initiative; image, runtime and distribution specs.
- **CRI**: Container Runtime Interface; the kubelet's API to container runtimes.
- **CNI**: Container Network Interface; plugins that wire up Pod networking.
- **CSI**: Container Storage Interface; drivers that provide volumes.
- **OTLP**: the OpenTelemetry Protocol for sending telemetry.
- **Vendor lock-in**: being unable to change supplier without large rework.
