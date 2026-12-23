# Why containers: 'works on my machine', containers vs VMs

A developer finishes a feature. The tests pass on their laptop. The same code fails on the test server with an error about a missing library, and in production it behaves differently again. Everyone has heard the reply: "It works on my machine." Containers exist to make that sentence disappear.

## What problem containers solve

An application never runs alone. It needs an operating system's packages, a particular language version, libraries, environment settings and configuration files. Each machine it runs on can differ in any of these:

- Your laptop has Python 3.12; the test server has an older version.
- A system library was updated on one server but not another.
- A configuration file exists in one place and not in another.

Every difference is a chance for the app to break, and the breakages are hard to find because the code itself didn't change.

## What a container is

A **container** packages an application together with its dependencies: the runtime, libraries and files it needs. That package is called an **image**. The image runs the same way anywhere a **container runtime** runs, whether that's your laptop, a CI server or a production cluster.

Two words are worth separating from the start:

- An **image** is the read-only template: the files and settings needed to run the app.
- A **container** is a running (or stopped) instance of an image. You can start many containers from one image, just as you can open many documents from one template.

## How containers differ from virtual machines

A **virtual machine (VM)** virtualises hardware. A layer called a hypervisor gives each VM its own virtual CPU, memory and disk, and each VM runs a full guest operating system with its own kernel. The kernel is the core of the operating system that manages processes, memory and devices.

A container does not have its own kernel. Containers **share the host's kernel** and isolate processes from each other. Because there's no operating system to boot, a container starts in seconds or less, and its image is much smaller than a VM image.

Think of housing. A VM is a whole house for each family: its own foundations, walls and plumbing. Containers are flats in one building: each family has its own front door, but they share the foundations and the plumbing.

| | Virtual machines | Containers |
|---|---|---|
| What is virtualised | Hardware | The operating system's view for a process |
| Kernel | One guest kernel per VM | Shared host kernel |
| Start time | Usually much slower: a full OS boots | Seconds or less |
| Size | Large: a whole OS | Much smaller |
| Isolation | Stronger | Weaker, but good with the right settings |

## Trade-offs

VMs give **stronger isolation**: a separate kernel is a high wall between workloads. Containers give **density and speed**: you can fit many more on one machine and start them quickly. This isn't an either-or choice. Many platforms run containers inside VMs, so you get the VM's isolation between customers or teams and the container's speed inside each VM. Most managed Kubernetes services work this way.

## Where containers fit in delivery

Containers change how software moves from a laptop to production:

1. **Build once.** A CI pipeline builds the image from your code.
2. **Push** the image to a registry, a server that stores images.
3. **Run the same image** in test, staging and production. Only configuration changes between environments, never the image.

Because every environment runs the same image, "works on my machine" turns into "works in the image", and the image is what you ship.

## A short history in one line

**Docker** made containers popular by making them easy to build and run. The **Open Container Initiative (OCI)** standardises the image format and how runtimes run containers, so images built with one tool run with many others.

## Worked example

Here is the delivery flow with Docker, using an example registry:

```bash
docker build -t registry.example.com/team/api:1.4.2 .
docker push registry.example.com/team/api:1.4.2
docker run -d --name api -p 8080:8080 registry.example.com/team/api:1.4.2
```

The first command builds an image from the `Dockerfile` in the current folder and tags it. The second pushes it to the registry. The third runs a container from it, on any machine with a container runtime that can reach the registry.

You can also see the shared kernel for yourself. On a Linux host, these two commands print the same kernel version, because the container uses the host's kernel:

```bash
uname -r
docker run --rm alpine:3.23 uname -r
```

On a Mac or Windows machine, Docker Desktop runs containers inside a small Linux VM, so the container reports that VM's kernel instead: a real example of containers inside VMs.

## Try it

You need Docker installed.

1. Run `docker run --rm alpine:3.23 cat /etc/os-release`. The container reports Alpine Linux, whatever your host runs.
2. Compare `uname -r` on the host with `docker run --rm alpine:3.23 uname -r`.
3. Start a web server: `docker run -d --name web -p 8080:80 nginx:1.29`, then open `http://localhost:8080` or run `curl http://localhost:8080`.
4. Stop it with `docker stop web`, then run `docker ps -a`. The container still exists, stopped: an instance of the image.
5. Clean up: `docker rm web`, then `docker rmi nginx:1.29 alpine:3.23`.

## Common mistakes

- Thinking a container is a small VM. It's an isolated process sharing the host kernel.
- Building a different image for each environment. Build once and change only the configuration.
- Mixing up image and container: you push images; you run, stop and delete containers.
- Assuming containers isolate as strongly as VMs. Use VMs where you need a hard boundary.

## Key terms

- **Image**: a read-only template with an app and its dependencies.
- **Container**: a running or stopped instance of an image.
- **Container runtime**: the software that runs containers from images.
- **Virtual machine (VM)**: a virtual computer with its own guest operating system and kernel.
- **Hypervisor**: the layer that creates and runs VMs.
- **Kernel**: the core of an operating system that manages processes, memory and devices.
- **Registry**: a server that stores and serves images.
- **OCI**: the Open Container Initiative, which standardises images and runtimes.
