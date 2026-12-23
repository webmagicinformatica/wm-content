# Building, tagging, saving and loading images with Docker and Podman

A teammate asks you to build an image from a Dockerfile, tag it for the team registry, and hand it over as a single file because the build machine has no registry access. On another machine only Podman is installed, not Docker. The good news: the commands are almost the same, and once you know them, getting a local image into a test cluster is one more command.

## Docker and Podman side by side

**Docker** runs a background daemon that builds and runs containers. **Podman** is daemonless and runs rootless by default: each command runs as your user. Podman accepts the same command line, so most Docker commands work by changing the first word.

| Task | Docker | Podman |
|---|---|---|
| Build | `docker build -t app:1.0 .` | `podman build -t app:1.0 .` |
| List images | `docker images` | `podman images` |
| Tag | `docker tag app:1.0 registry.example.com/team/app:1.0` | `podman tag app:1.0 registry.example.com/team/app:1.0` |
| Push | `docker push registry.example.com/team/app:1.0` | `podman push registry.example.com/team/app:1.0` |
| Inspect | `docker image inspect app:1.0` | `podman image inspect app:1.0` |
| Layers | `docker history app:1.0` | `podman history app:1.0` |
| Save to a file | `docker save -o app.tar app:1.0` | `podman save -o app.tar app:1.0` |
| Load from a file | `docker load -i app.tar` | `podman load -i app.tar` |

One difference trips people up: Podman stores an image built as `app:1.0` under the full name `localhost/app:1.0`. Use that full name when you refer to it later, for example in a `podman save` or a Pod spec on a cluster that uses the same storage.

## Building and tagging

`-t` names the image. You can give several tags in one build (`-t app:1.0 -t app:latest`), and add more later with `tag`. To use a Dockerfile with another name or in another folder, add `-f path/to/Dockerfile`; the last argument is always the **build context**, the folder whose files `COPY` can see.

A tag for a registry has the form `registry/namespace/name:tag`. Pushing needs a login first: `docker login registry.example.com` or `podman login registry.example.com`.

## Saving and loading files

`save` writes one or more images, with all their layers and tags, into a tar archive; `load` reads it back on another machine. Tasks often ask for a particular format. Podman can write either:

```bash
podman save --format oci-archive -o app-oci.tar localhost/app:1.0      # OCI layout
podman save --format docker-archive -o app-docker.tar localhost/app:1.0 # Docker layout
```

Don't confuse `save` with `export`: `export` writes the **filesystem of a container** as one flat tar, with no layers, tags or image settings such as the entrypoint. For moving images, use `save` and `load`.

## Getting a local image into a test cluster

A cluster's nodes pull images from a registry. An image that exists only on your laptop is invisible to them, and the Pod ends in `ErrImagePull`. For a **kind** cluster, load it into the nodes directly:

```bash
kind load docker-image app:1.0 --name ckad           # from Docker's image store
kind load image-archive app.tar --name ckad           # from `podman save` or `docker save` (docker-archive format)
```

Then the Pod spec must not insist on pulling:

| imagePullPolicy | Behaviour |
|---|---|
| `IfNotPresent` | Pull only if the node doesn't have the image. Default for a specific tag |
| `Always` | Ask the registry every time a container starts. Default for `:latest` or no tag |
| `Never` | Never pull; the image must already be on the node |

So an image tagged `app:latest` that you loaded into kind still fails, because the default for `latest` is `Always` and there is no registry to ask. Use a real tag, or set `imagePullPolicy: IfNotPresent`.

## Try it

1. Build an image from any small Dockerfile: `docker build -t app:1.0 .` (or `podman build`).
2. Add a second tag: `docker tag app:1.0 registry.example.com/team/app:1.0`, and list both with `docker images`.
3. Save it in OCI format, as an exam task might ask: `podman save --format oci-archive -o app-oci.tar localhost/app:1.0`. For kind, also save it in the default format: `podman save -o app.tar localhost/app:1.0`, or `docker save -o app.tar app:1.0`.
4. Load it into a kind cluster with `kind load image-archive app.tar --name <cluster>`.
5. Run it: `kubectl run app --image=app:1.0 --image-pull-policy=IfNotPresent` and check `kubectl get pod app`. With Podman, the name inside the archive is `localhost/app:1.0`, so use that as the image.
6. Clean up: `kubectl delete pod app`, then remove the images with `docker rmi` or `podman rmi`.

## Exam tips

- Read which tool and which output format the task names, and save to the exact path it gives.
- `save` and `load` move images; `export` flattens a container and loses the image settings.
- Podman prefixes local images with `localhost/`.
- An image that exists only locally needs `imagePullPolicy: IfNotPresent` (or `Never`) and must be on the node.

## Key terms

- **Build context**: the folder sent to the builder; `COPY` can only see files inside it.
- **Rootless**: containers that run under your own user, without root privileges on the host.
- **OCI archive**: an image saved in the Open Container Initiative layout.
- **imagePullPolicy**: when the kubelet pulls an image for a container.
