# Execution environments: Ansible in a container

A playbook that works on your laptop fails on a teammate's: they have a different ansible-core, an older collection, or a missing Python library. In CI it's different again. An **execution environment** (EE) fixes this by packing everything Ansible needs into one container image. It's a lunchbox packed the same way every day: wherever you open it, the same food is inside.

## The problem

A playbook depends on more than its YAML:

- the **ansible-core** version, which decides syntax and behaviour;
- **collections** and their versions, which provide the modules;
- **Python libraries** that modules and plugins import on the control node, such as `requests` for the Docker inventory plugin, or a cloud SDK;
- **system tools**, such as an SSH client or `git`.

Each person and each CI runner installs these separately, and they drift apart. "Works on my laptop" becomes "works on my laptop with my exact pip history".

## What an EE contains

An EE is an ordinary container image, built in layers:

1. a **base image**, such as Fedora or Red Hat Universal Base Image;
2. **Python** and system packages;
3. **ansible-core** and **ansible-runner**, the library that tools use to run Ansible and collect results;
4. the **collections** your content needs, with their Python dependencies.

Your playbooks, inventory and roles are **not** baked in. They're mounted from your project when the EE runs, so you change content without rebuilding the image.

## Where an EE runs

The same image runs everywhere:

- on a laptop, with **ansible-navigator**;
- in a CI pipeline, with ansible-navigator or `docker run`;
- in **AWX** or **Red Hat Ansible Automation Platform**, where every job runs in an EE.

A container engine runs it: **Podman** or **Docker**. Inside, the playbook still connects **out** to your managed nodes over SSH (or WinRM, or an API) exactly as before; the servers don't know or care that Ansible ran in a container.

## Ready-made images

- **Community**: `ghcr.io/ansible/community-ansible-dev-tools` is ansible-navigator's default image. It contains ansible-core, the development tools and a few collections. It's a good start for learning, but it's large and its collection list isn't yours.
- **Red Hat**: subscribers get supported `ee-minimal` (ansible-core and runner only) and `ee-supported` (with Red Hat's certified collections) images from the Red Hat registry.
- **Your own**: built with **ansible-builder** from a short definition file, with exactly the collections you pin. This is what most teams end up with.

## Practical details

- **SSH keys and secrets** aren't in the image. Mount them in at run time (ansible-navigator does this for your SSH agent and lets you add volume mounts), or pass them as CI secrets.
- **Network**: the container needs to reach your servers. On a laptop that's usually automatic; for hosts published only on the laptop's own loopback address, run the container on the host network.
- **Inventory plugins and lookups** run inside the EE, so their Python libraries must be in the image.

## Versioning EEs

Treat an EE like any other image:

- give each build a **tag**, such as `fleet-ee:1.3`, and avoid relying on `latest` in production;
- push it to a **registry**, such as GitHub Container Registry or a private hub, so CI and controllers can pull it;
- **rebuild** when you change a collection version, and when the base image gets security fixes;
- keep the definition file in Git next to your playbooks.

## Try it

1. Run `docker run --rm ghcr.io/ansible/community-ansible-dev-tools ansible --version` and compare it with your local `ansible --version`.
2. List the image's collections with `ansible-galaxy collection list` inside it.
3. Note one collection your project needs that the image doesn't have.

## Common mistakes

- Baking playbooks or secrets into the image.
- Using `latest` everywhere, so two runs a week apart use different EEs.
- Forgetting the Python library an inventory plugin needs.
- A huge EE with every collection "just in case".

## Key terms

- **Execution environment**: a container image with everything Ansible needs to run your content.
- **ansible-runner**: the library tools use to run Ansible and collect results.
- **Base image**: the operating system layer an EE is built on.
