# How containers work inside: images, namespaces and cgroups

Start a container and run `ps` inside it. You see one or two processes, and your app is PID 1, the first process on the system. Now run `ps` on the host. The same app is there, with a different, much larger PID, next to everything else the machine is running. Both views are true. A container is not a tiny virtual machine. It is an ordinary Linux process that the kernel shows a restricted view of the system and holds to limits.

## What a container really is

Two Linux kernel features do most of the work:

- **Namespaces** control what a process can **see**.
- **Control groups (cgroups)** control how much a process can **use**.

Think of a horse in a race. Namespaces are the blinkers that limit what it can see. Cgroups are the reins that limit how fast it can go.

On top of that, the image's files are stacked into one filesystem for the process. A container runtime sets all of this up and then starts your process.

## Namespaces: a private view

Each namespace type gives the process its own copy of one part of the system:

| Namespace | What the process gets |
|---|---|
| PID | Its own process IDs: the app sees itself as PID 1 |
| Network | Its own interfaces, IP addresses and ports |
| Mount | Its own filesystem tree |
| UTS | Its own hostname |
| IPC | Its own inter-process communication resources, such as shared memory |
| User | Its own user IDs: root inside can map to an unprivileged user outside |

The user namespace matters for security. A process can be root inside the container while the host treats it as an ordinary user without special rights.

## Cgroups: limits and accounting

Control groups limit and measure the resources a group of processes uses: **CPU**, **memory** and **I/O** (disk reads and writes). If a container is limited to 256 MiB of memory and tries to use more, the kernel stops it, usually by killing the process. If it is limited to half a CPU, the kernel slows it down instead.

**cgroup v2** is the unified hierarchy: one tree for all resource types, instead of the separate trees of the older version. Modern Linux distributions and Kubernetes use cgroup v2.

## Layers: the image's filesystem

An image is made of read-only **layers**, each holding the changes from one build step. When a container starts, a union filesystem, usually **overlayfs**, stacks the layers so they look like one folder tree. On top it adds a thin **writable layer** for anything the container changes. When the container is removed, that writable layer is removed with it. This is why many containers can share one image on disk, and why data you want to keep belongs in a volume, not inside the container.

## The runtime chain

Several programs take part when you start a container:

1. A tool such as **Docker**, or the kubelet on a Kubernetes node, asks a high-level runtime to run a container.
2. The high-level runtime, **containerd** or **CRI-O**, pulls the image and prepares the layers.
3. It calls a low-level runtime, usually **runc**, which creates the namespaces and cgroups and starts the process.

So the chain is Docker, then containerd, then runc, then your process. On a Kubernetes node, the kubelet talks to containerd or CRI-O directly.

## Why this matters later

When you set CPU and memory limits for a Kubernetes container, they become cgroup settings. When containers in one Pod share an IP address, it is because they share one network namespace. Knowing the kernel features makes those behaviours unsurprising.

## Worked example

On a Linux host with Docker, start a small container with limits:

```bash
docker run -d --name demo --memory 256m --cpus 0.5 alpine:3.20 sleep 3600
docker exec demo ps
docker inspect -f '{{.State.Pid}}' demo
```

Inside, `ps` shows `sleep 3600` as PID 1. `docker inspect` prints the PID of the same process on the host, a much larger number. Now read the cgroup v2 limits from inside the container:

```bash
docker exec demo cat /sys/fs/cgroup/memory.max
docker exec demo cat /sys/fs/cgroup/cpu.max
docker exec demo hostname
```

`memory.max` shows `268435456`, which is 256 MiB in bytes. `cpu.max` shows `50000 100000`: 50,000 microseconds of CPU time in every 100,000, half a CPU. `hostname` prints the container's own name from its UTS namespace, not the host's.

## Try it

You need Docker on a Linux machine. On a Mac or Windows laptop, Docker Desktop runs containers inside a Linux VM, so the host steps show the VM, not your laptop.

1. Run the `docker run` command from the worked example.
2. Run `docker exec demo ps` and note that `sleep` is PID 1.
3. On the host, run `ps -ef | grep "sleep 3600"` and find the same process with its host PID.
4. List its namespaces: `sudo ls -l /proc/$(docker inspect -f '{{.State.Pid}}' demo)/ns`.
5. Read `memory.max` and `cpu.max` as shown above.
6. Clean up: `docker rm -f demo`.

## Common mistakes

- Thinking a container has its own kernel. Every container on a host shares the host kernel.
- Writing important data into the container's filesystem. The writable layer is removed with the container.
- Confusing the two features: namespaces limit what a process sees; cgroups limit what it uses.
- Assuming root in a container is always root on the host. With a user namespace it can be an unprivileged user; without one it is real root, so avoid running as root.

## Key terms

- **Namespace**: a kernel feature that gives a process its own view of one part of the system.
- **Control group (cgroup)**: a kernel feature that limits and accounts for CPU, memory and I/O.
- **cgroup v2**: the unified cgroup hierarchy used by modern Linux and Kubernetes.
- **Layer**: a read-only set of filesystem changes in an image.
- **overlayfs**: the union filesystem that stacks layers into one view.
- **containerd / CRI-O**: high-level container runtimes that manage images and containers.
- **runc**: a low-level runtime that creates namespaces and cgroups and starts the process.
