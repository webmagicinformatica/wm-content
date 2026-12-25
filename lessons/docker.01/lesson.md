# Installing Docker in 2026: Docker Desktop, Docker Engine or a Codespace

You want to run your first container. A quick search offers Docker Desktop, Docker Engine, a one-line install script, Podman and a browser-based option, and each guide assumes a different machine. The choice is simpler than it looks: it depends on the computer you use and on whether you use it for work.

## What you are actually installing

"Docker" is a set of parts that work together:

| Part | What it does |
|---|---|
| `docker` CLI | The command-line client you type commands into |
| Docker Engine (`dockerd`) | The daemon: a background service that builds images and manages containers, networks and volumes |
| containerd | The lower-level runtime that the engine asks to pull images and run containers |
| BuildKit and `docker buildx` | The image builder, and the CLI plugin that drives it |
| Docker Compose (`docker compose`) | The plugin that runs multi-container apps from one file |

The CLI talks to the daemon through an API. That split matters: the client and the server can be different versions, and they can even be on different machines.

Current versions in December 2026: **Docker Engine 29.10**, **Docker Compose v5.8**, **Buildx 0.39** and **Docker Desktop 4.96**. New installs of Engine 29 use the **containerd image store** by default, so images are stored by containerd rather than by Docker's older storage drivers.

## Three ways to get Docker

### Docker Desktop (Windows and macOS)

Containers need a Linux kernel. On Windows and macOS, Docker Desktop runs a small Linux virtual machine for you (on Windows, through **WSL 2**, the Windows Subsystem for Linux) and installs the CLI, the engine, BuildKit and Compose inside one app. It adds a graphical dashboard, Docker Scout for image analysis, `docker debug` for inspecting containers, an optional single-node Kubernetes cluster, and extensions.

The licence matters at work. Docker Desktop is free for personal use, education, non-commercial open source projects and small businesses, meaning **fewer than 250 employees and less than US$10 million in annual revenue**. A company above either limit needs a paid Docker subscription for each user. Check the current Docker pricing page for plan details.

### Docker Engine (Linux)

On a Linux laptop or server you install Docker Engine directly, with no virtual machine in between:

- Add **Docker's own apt or dnf repository** and install the packages from it. Distribution packages are often older.
- The `get.docker.com` convenience script is fine for a throwaway test machine, not for servers you care about.
- To run `docker` without `sudo`, add your user to the `docker` group, or use **rootless mode**, where the daemon itself runs as your user.

Be careful with the `docker` group. Anyone in it can start a container that mounts the host's root filesystem, so membership is **root-equivalent**. Only add people you would trust with root.

### A GitHub Codespace

A Codespace is a cloud development machine that opens VS Code in your browser. A dev container file with the **Docker-in-Docker** feature gives it its own Docker Engine, so you install nothing on your computer. Personal GitHub accounts get a free monthly Codespaces allowance; check the current GitHub billing page for the amount, and stop the Codespace when you take a break.

A simple rule: Docker Desktop on a Windows or Mac laptop, Docker Engine on Linux and on servers, and a Codespace when you can't install anything or want an identical setup for everyone.

## Checking the install

Three commands tell you whether everything works.

```bash
docker version
```

The output has two parts. **Client** is the CLI on your machine. **Server** is the engine, with containerd and runc listed under it. If the Server part is missing and you see "Cannot connect to the Docker daemon", the CLI is installed but the engine isn't running or you lack permission to reach it.

```bash
docker info
```

This shows the engine's view: how many containers and images it has, the storage driver, the cgroup version, and the operating system it runs on.

```bash
docker run hello-world
```

Its message lists four steps, and each is something the engine did:

1. The Docker client contacted the Docker daemon.
2. The daemon pulled the `hello-world` image from Docker Hub, because it wasn't on your machine yet.
3. The daemon created a new container from that image and ran its program.
4. The daemon streamed the program's output back to the client, which printed it in your terminal.

If you see that message, the client, the daemon, the network path to Docker Hub and the runtime all work.

## Worked example: a fresh Linux server

Suppose you have a new Ubuntu server. You follow Docker's install guide for Ubuntu, which adds Docker's apt repository and installs `docker-ce`, `docker-ce-cli`, `containerd.io`, `docker-buildx-plugin` and `docker-compose-plugin`. Then:

```bash
sudo docker version      # Client and Server, both 29.x
sudo docker run hello-world
```

You decide that only you will manage containers on this server, so you add yourself to the `docker` group (`sudo usermod -aG docker $USER`), log out and back in, and run `docker version` without `sudo`.

## Alternatives

Podman, Rancher Desktop, Colima and OrbStack also run OCI images, so the images you build with Docker run there too. Commands and features differ in places, so check each tool's documentation.

## Try it

1. Open a terminal where Docker is installed (Docker Desktop, Docker Engine or a Codespace).
2. Run `docker version` and find the Server section and the engine version.
3. Run `docker info` and note the storage driver and the cgroup version.
4. Run `docker run hello-world` and match its four steps to the list above.
5. Clean up: `docker rm $(docker ps -aq --filter ancestor=hello-world)` removes the stopped hello-world containers.

## Common mistakes

- Installing Docker Desktop at a large company without a subscription: check the licence first.
- Using the `get.docker.com` script on a production server instead of the package repository.
- Adding people to the `docker` group without realising it gives them root on the host.
- Reading only the Client version and assuming the engine is running: look for the Server section.

## Key terms

- **Docker Engine (dockerd)**: the daemon that builds, runs and manages containers.
- **Docker Desktop**: the Windows and macOS app with a Linux VM, the engine and a dashboard.
- **containerd**: the runtime underneath the engine.
- **Rootless mode**: running the daemon and containers as an ordinary user.
- **Docker-in-Docker**: a Docker Engine running inside a container, as in a Codespace.
