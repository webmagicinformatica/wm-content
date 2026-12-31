# Lab: Build a container image and look inside it: layers, tags, digests, namespaces and cgroups

**Goal:** build a small image, see the layers it is made of, tell a tag from a digest, look at the OCI index behind a multi-platform image, then run a container with limits and see the Linux namespaces and cgroups that make it a container.

**Where and cost:** a GitHub Codespace in your browser (or your own computer with Docker). No cloud account and no card. Personal GitHub accounts get a monthly free Codespaces allowance; check the current GitHub Codespaces billing page. About 20 minutes.

## Before you start

- A GitHub account, signed in at github.com, and a desktop browser.
- Watch the lessons "How containers work inside: images, namespaces and cgroups" and "Images, layers, tags and digests" first.

## 1. Open a Codespace

1. Go to github.com/codespaces, select **Explore templates** (or **Templates** in the left menu), choose **Blank** and select **Use this template**. VS Code opens in the browser after a minute or so; the blank template's image already includes Docker. You use this same Codespace for every lab in the course.
2. If no terminal is open, use **Terminal > New Terminal** from the menu (the three-line icon at the top left). Make the lab folder and check Docker:

   ```bash
   mkdir -p kcna-lab && cd kcna-lab
   docker version --format '{{.Server.Version}}'
   ```

   The second command prints a Docker Engine version number. Run every command in these labs from the `kcna-lab` folder.

## 2. Build an image and read its layers

3. Write a web page and a Dockerfile:

   ```bash
   mkdir -p hello-image
   echo '<h1>Hello from KCNA</h1>' > hello-image/index.html
   cat > hello-image/Dockerfile <<'EOF'
   FROM nginx:1.28-alpine
   COPY index.html /usr/share/nginx/html/index.html
   EOF
   docker build -t hello:v1 hello-image
   ```

   The build pulls `nginx:1.28-alpine` and ends with a line naming `hello:v1`.
4. List the layers:

   ```bash
   docker image history hello:v1
   ```

   The top row is your `COPY index.html` step, a few bytes in size. The rows below it come from the base image. Each instruction that changes files adds a read-only layer; a container adds one thin writable layer on top when it runs. Images that share a base share those layers on disk.

## 3. Tags and digests

5. Give the same image a second tag and compare:

   ```bash
   docker tag hello:v1 hello:latest
   docker image ls hello
   ```

   Both rows show the same IMAGE ID. A tag is a movable name; anyone can point `latest` (or `v1`) at a different image later.
6. The build kept the base image in its own cache, so pull it into your local images, read its digest, then run it by digest:

   ```bash
   docker pull -q nginx:1.28-alpine
   DIGEST=$(docker image inspect nginx:1.28-alpine --format '{{index .RepoDigests 0}}')
   echo "$DIGEST"
   docker run --rm --entrypoint nginx "$DIGEST" -v
   ```

   The digest looks like `nginx@sha256:` followed by 64 hex characters, and the container prints `nginx version: nginx/1.28.x`. A digest is the hash of the content, so it always means exactly the same image. Production manifests often pin images by digest for that reason.
7. Look at the OCI index behind the tag:

   ```bash
   docker buildx imagetools inspect nginx:1.28-alpine | grep -E "MediaType|Platform"
   ```

   The first `MediaType` is an OCI image index (or a Docker manifest list), followed by one manifest per platform: `linux/amd64`, `linux/arm64/v8` and more (`unknown/unknown` entries are build attestations). One tag, many platform images: your machine pulls the one that matches it. The OCI image and distribution specifications define these formats, so any registry and runtime can use them.

## 4. Namespaces and cgroups

8. Run the image with a memory and a CPU limit and call it:

   ```bash
   docker run -d --name hello -p 8080:80 --memory 64m --cpus 0.5 hello:v1
   sleep 2
   curl -s localhost:8080
   ```

   You see `<h1>Hello from KCNA</h1>`.
9. See the namespaces at work:

   ```bash
   docker exec hello ps
   docker exec hello hostname
   docker top hello
   ```

   Inside, `ps` shows `nginx: master process` as PID `1` and only the container's own processes (the PID namespace). `hostname` prints the container's short ID, not the Codespace's name (the UTS namespace). `docker top` shows the same processes from the host, with different, higher PIDs.
10. See the cgroup limits the kernel enforces:

    ```bash
    docker exec hello cat /sys/fs/cgroup/memory.max
    docker exec hello cat /sys/fs/cgroup/cpu.max
    ```

    `memory.max` prints `67108864` (64 MiB) and `cpu.max` prints `50000 100000`: 50 ms of CPU time in every 100 ms, half a CPU. These are the same cgroup settings the kubelet writes when you give a Pod limits.

## Check your work

- `docker image history hello:v1` shows your `COPY` layer on top of the base layers.
- You ran an image by its `sha256` digest.
- Inside the container, nginx is PID 1, and `memory.max` reads `67108864`.

## Clean up

```bash
docker rm -f hello
```

Keep the images and the `kcna-lab` folder. The next lab installs kind and kubectl in this Codespace and creates the course cluster. Stop the Codespace when you take a break (github.com/codespaces, **...** next to it, **Stop codespace**).

## Troubleshooting

- **`cat: can't open '/sys/fs/cgroup/memory.max'`.** Your Docker host uses cgroup v1 (older Linux on your own computer). Read `/sys/fs/cgroup/memory/memory.limit_in_bytes` instead; Codespaces use cgroup v2.
- **`docker buildx: command not found`.** On your own computer, install the Docker Buildx plugin, or skip step 7; Codespaces include it.
- **Port 8080 is already in use.** Use another port, for example `-p 8090:80` and `curl -s localhost:8090`.
