# Building your own execution environment with ansible-builder

Ready-made execution environments rarely hold exactly what your project needs. **ansible-builder** builds your own from a short definition file: it writes a Containerfile and builds the image with Podman or Docker. It's a recipe-to-meal machine: give it the shopping list and the steps, and it packs the same lunchbox every time.

## The definition file

`execution-environment.yml`, version 3:

```yaml
---
version: 3

images:
  base_image:
    name: quay.io/fedora/fedora:45

dependencies:
  python_interpreter:
    package_system: python3
    python_path: /usr/bin/python3
  ansible_core:
    package_pip: ansible-core==2.22.1
  ansible_runner:
    package_pip: ansible-runner
  galaxy: requirements.yml
  python: requirements.txt
  system: bindep.txt

options:
  package_manager_path: /usr/bin/dnf
  tags:
    - fleet-ee:1.0
```

- **images.base_image**: the operating system to build on. Pin a version tag.
- **dependencies.python_interpreter**: the Python package to install and its path, if the base image doesn't have one.
- **ansible_core** and **ansible_runner**: pinned with pip-style specifiers.
- **galaxy**: a `requirements.yml` with your collections, the same file your project already uses.
- **python**: a `requirements.txt` with Python libraries, such as `requests` for the Docker inventory plugin.
- **system**: a `bindep.txt` with operating system packages, one per line, such as `openssh-clients [platform:rpm]`.
- **options**: the package manager's path in the base image, the image tags, and more.

Collections can declare their own Python and system dependencies; ansible-builder collects those too, so you often need fewer lines than you'd expect.

## Extra build steps

For anything the dependency sections don't cover, `additional_build_steps` adds Containerfile lines at fixed points: `prepend_base`, `append_base`, `prepend_galaxy`, `append_galaxy`, `prepend_builder`, `append_builder`, `prepend_final` and `append_final`. `additional_build_files` copies files, such as a company CA certificate, into the build context so those steps can use them:

```yaml
additional_build_files:
  - src: files/company-ca.crt
    dest: configs
additional_build_steps:
  prepend_base:
    - COPY _build/configs/company-ca.crt /etc/pki/ca-trust/source/anchors/
    - RUN update-ca-trust
```

## create and build

```bash
ansible-builder create                                   # write context/ only
ansible-builder build --container-runtime docker -v 2    # write context/ and build the image
ansible-builder build -t fleet-ee:1.1                    # override the tag
```

`create` writes a `context/` folder with the generated `Containerfile` and build files, useful for reviewing or for a CI system that builds images its own way. `build` does the same and then runs the container engine: Podman or Docker, whichever is installed, or the one you name with `--container-runtime`. With Docker the generated file is called `Dockerfile` instead of `Containerfile`. The build has several stages: a **galaxy** stage installs collections, a **builder** stage works out Python and system dependencies, and the **final** image contains only what's needed to run.

## Checking the result

```bash
ansible-navigator images --mode stdout
ansible-navigator collections --eei fleet-ee:1.0 --pull-policy never --mode stdout
docker run --rm fleet-ee:1.0 ansible --version
```

Check that the ansible-core version and the collection list are exactly what you pinned, then run your playbooks with the new image.

A good first test is the run you already trust: point `ansible-navigator.yml` at the new image and run `site.yml`. On servers that are already configured, it should report `changed=0`, exactly like your local install. Any difference points to a missing collection, library or setting in the image.


## Publishing

To use the image in CI or a controller, push it to a registry:

```bash
docker tag fleet-ee:1.0 ghcr.io/your-org/fleet-ee:1.0
docker push ghcr.io/your-org/fleet-ee:1.0
```

Log in to the registry with a token from your CI secrets or your own account, never one written in a file. Many teams build and push the EE in a pipeline whenever `execution-environment.yml` or `requirements.yml` changes.

## Keep it small

- Only the collections you use. The full `ansible` package is convenient but adds hundreds of megabytes.
- A slim base image, pinned to a version.
- No playbooks, inventory or secrets in the image.
- Rebuild regularly, so the base image's security fixes reach you.

Size matters more than it seems: every CI job and every controller node pulls the image, and a two-gigabyte image adds minutes to cold starts. A focused EE with four collections is often around half a gigabyte.


## Try it

1. Write an `execution-environment.yml` with one collection.
2. Run `ansible-builder create` and read `context/Containerfile`.
3. Build it and list its collections with `ansible-navigator collections`.

## Common mistakes

- A base image without a package manager path set in `options`, so system packages can't be installed.
- Unpinned ansible-core, so each build differs.
- Forgetting a Python library that a plugin imports.
- Baking credentials into the image to "make CI easier".

## Key terms

- **ansible-builder**: builds execution environment images from a definition file.
- **execution-environment.yml**: the definition file, version 3.
- **bindep.txt**: the list of system packages to install.
