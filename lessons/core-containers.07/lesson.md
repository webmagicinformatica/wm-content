# Beyond Docker: OCI, containerd, Podman and orchestration

You build an image with Docker on your laptop, push it to a registry, and it runs on a Kubernetes cluster that has no Docker installed at all. That works because "Docker" is not one single thing, and because the industry agreed on open standards for images and runtimes. Once you see the layers, the container world becomes much easier to follow.

## Docker is a toolset

When people say Docker, they usually mean several parts working together:

- the **Docker CLI**, the `docker` command you type;
- the **Docker daemon** (`dockerd`), a background service that receives those commands;
- **BuildKit**, the engine that builds images from a Dockerfile.

Underneath, the daemon hands the work of running containers to lower-level parts: **containerd** and **runc**. Docker made containers easy to use, but the images it builds are not tied to Docker. Any tool that follows the same standards can store and run them.

## The Open Container Initiative (OCI)

The **Open Container Initiative (OCI)** is a project under the Linux Foundation that publishes open specifications for containers. There are three:

| Specification | What it defines |
|---|---|
| Image spec | What an image is: its layers, its configuration and its manifest |
| Runtime spec | How to run a container from an unpacked image (a "bundle") |
| Distribution spec | How registries store images and serve them over HTTP |

Because of these specs, any compliant tool can build an image, any compliant registry can store it, and any compliant runtime can run it. That is why one image works across Docker, Podman, containerd and CRI-O.

## High-level and low-level runtimes

Container runtimes come in two layers.

**High-level runtimes** manage the whole life of containers on a machine: pulling images from a registry, storing them, unpacking them, and starting, stopping and deleting containers.

- **containerd** is used by Docker and by many Kubernetes clusters. It is a CNCF graduated project.
- **CRI-O** was built only for Kubernetes and does nothing else. It is also a CNCF graduated project.

**Low-level runtimes** do one job: create a single container according to the OCI runtime spec, using Linux kernel features. **Namespaces** give the container its own view of processes, network and file system, and **cgroups** limit how much CPU and memory it can use.

- **runc** is the OCI reference runtime and the most common one.
- **crun**, written in C, is a lighter alternative that follows the same spec.

A simple way to remember it: the high-level runtime is the manager that prepares everything, and the low-level runtime is the worker that actually creates the container, then steps aside.

```
Docker CLI -> dockerd -> containerd -> runc -> Linux kernel
Kubernetes -> kubelet -> containerd or CRI-O -> runc or crun -> Linux kernel
Podman  ->  runc or crun  ->  Linux kernel
```

## Podman and other build tools

**Podman** is a container engine with a command line that is compatible with Docker's: `podman run`, `podman build` and `podman push` work like their Docker versions. Two differences matter:

- **Daemonless**: there is no long-running background service. Each Podman command starts the container processes directly.
- **Rootless-friendly**: ordinary users can run containers without root privileges, which reduces the damage a compromised container can do.

For building images, **Buildah** builds OCI images without a daemon (Podman uses it for `podman build`), and **BuildKit** is the builder behind `docker build`. Both produce standard OCI images.

## Registries speak one language

Image registries all speak the OCI distribution spec, so the same image can live in any of them: **Docker Hub**, **GitHub Container Registry**, the registries of the big cloud providers, or **Harbor**, a CNCF graduated registry you can run yourself.

## Worked example: one image, three tools

```bash
docker build -t ghcr.io/my-org/web:1.0 .
docker push ghcr.io/my-org/web:1.0

podman pull ghcr.io/my-org/web:1.0
podman run -d -p 8080:80 ghcr.io/my-org/web:1.0

kubectl create deployment web --image=ghcr.io/my-org/web:1.0
```

Docker builds the image and pushes it to a registry. Podman pulls and runs exactly the same image with no conversion. Kubernetes runs it too, through containerd or CRI-O on its nodes. (Pushing needs you to log in to the registry first.)

## Why one host is not enough

Running containers on one machine is easy. Running an application in production raises harder questions:

- Which machine should each container run on, given its free CPU and memory?
- Who restarts a container that crashes, or moves it when a machine fails?
- How do you scale from two copies to twenty, and back?
- How do containers on different machines find and reach each other?
- How do you roll out a new version without downtime, and roll back if it fails?

An **orchestrator** answers these across a cluster of machines. **Kubernetes** became the standard orchestrator. Docker Swarm and HashiCorp Nomad also exist, but Kubernetes is by far the most widely used.

## Kubernetes and Docker today

Kubernetes talks to runtimes through the Container Runtime Interface. Docker's daemon never implemented that interface, so Kubernetes used an adapter called **dockershim**. That adapter was **removed in Kubernetes v1.24**. Clusters now run containerd or CRI-O directly. Images built with Docker still run unchanged, because they are OCI images. Only the node's runtime changed.

## Try it

You need Docker or Podman installed.

1. Pull a small image: `docker pull alpine:3.23` (or `podman pull alpine:3.23`).
2. Look at its details: `docker image inspect alpine:3.23`. Note the layers and the configuration, which come from the OCI image spec.
3. If you have both tools, run the same image with each one: `docker run --rm alpine:3.23 echo hello` and `podman run --rm alpine:3.23 echo hello`.
4. Clean up: `docker image rm alpine:3.23` (and `podman image rm alpine:3.23`).

## Exam tips

- Exam questions often ask what each OCI spec covers: image, runtime and distribution.
- containerd and CRI-O are high-level runtimes; runc and crun are low-level OCI runtimes that create the container.
- runc is the OCI reference runtime.
- Podman is daemonless and rootless-friendly, with a Docker-compatible command line.
- dockershim was removed in v1.24: nodes use containerd or CRI-O, and Docker-built images keep working.

## Key terms

- **OCI**: Open Container Initiative, which publishes the image, runtime and distribution specs.
- **High-level runtime**: manages images and container lifecycles (containerd, CRI-O).
- **Low-level runtime**: creates a container from a bundle (runc, crun).
- **Daemonless**: runs without a long-running background service.
- **Orchestrator**: software that runs and manages containers across many machines.
- **dockershim**: the removed adapter that let Kubernetes use the Docker daemon.
