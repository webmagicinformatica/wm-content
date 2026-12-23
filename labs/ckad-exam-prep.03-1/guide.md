# Lab: Build a multi-stage non-root image and run it on kind

**Goal:** write a two-stage Dockerfile for a small Go web app that runs as a non-root user, build and inspect two versions of the image, save one to a file, load the other into the kind cluster and run it in a Pod without pulling from any registry.

**Where and cost:** your own computer, with Docker or Podman and the kind cluster from lab 01-1. Free. About 20 minutes; the first build downloads the Go base image.

**Before you start:** continue on the `ckad` kind cluster from lab 01-1. Commands are shown for Docker; where Podman differs, the Podman form follows in a comment.

## Step 1: Write the app and the Dockerfile

1. Make a folder and the app. It answers every request with its colour, read from the `APP_COLOR` variable:

   ```bash
   mkdir -p ~/ckad/lab03 && cd ~/ckad/lab03
   cat > main.go <<'EOF'
   package main

   import (
   	"fmt"
   	"net/http"
   	"os"
   )

   func main() {
   	color := os.Getenv("APP_COLOR")
   	if color == "" {
   		color = "none"
   	}
   	http.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
   		host, _ := os.Hostname()
   		fmt.Fprintf(w, "color=%s host=%s uid=%d\n", color, host, os.Getuid())
   	})
   	http.ListenAndServe(":8080", nil)
   }
   EOF
   ```

2. Write the two-stage Dockerfile:

   ```bash
   cat > Dockerfile <<'EOF'
   # Stage 1: compile a static binary
   FROM golang:1.26 AS build
   WORKDIR /src
   COPY main.go .
   RUN CGO_ENABLED=0 go build -o /out/app main.go

   # Stage 2: only the binary, no shell, no package manager
   FROM scratch
   COPY --from=build /out/app /app
   USER 10001:10001
   EXPOSE 8080
   ENTRYPOINT ["/app"]
   EOF
   ```

   The first stage has the whole Go toolchain. The second starts from `scratch`, an empty image, and copies in only the binary, so the final image is a few megabytes. `USER 10001:10001` makes the process run as that user ID; a numeric ID works even though `scratch` has no user database.

## Step 2: Build app:1.0, inspect it and save it

1. Build and inspect:

   ```bash
   docker build -t app:1.0 .          # podman build -t app:1.0 .
   docker image ls app                # podman image ls app
   docker history app:1.0             # podman history app:1.0
   ```

   The image list shows `app` with tag `1.0` and a size of only a few MB, far smaller than the `golang` image. `history` shows just a few layers from the final stage: the copied binary plus metadata steps such as `USER` and `ENTRYPOINT`. The build stage's layers are not in the final image. With Podman the name is `localhost/app`, because Podman prefixes local images with `localhost/`.

2. Save it to a file:

   ```bash
   docker save -o ~/app-1.0.tar app:1.0
   # Podman, in OCI format as an exam task might ask:
   # podman save --format oci-archive -o ~/app-1.0-oci.tar localhost/app:1.0
   ls -lh ~/app-1.0.tar
   ```

   You see the archive, about the size of the image. You could copy this file to a machine with no registry access and load it there.

## Step 3: Build app:1.1 with APP_COLOR=blue and load it into kind

1. Add the variable to the final stage, just after `FROM scratch`:

   ```bash
   awk '{print} /^FROM scratch$/{print "ENV APP_COLOR=blue"}' Dockerfile > Dockerfile.new && mv Dockerfile.new Dockerfile
   grep -A1 'FROM scratch' Dockerfile
   ```

   The output shows `FROM scratch` followed by `ENV APP_COLOR=blue`. `awk` works the same on Linux and macOS; you can also add the line by hand in vim.

2. Rebuild as 1.1 and load it into every node of the cluster:

   ```bash
   docker build -t app:1.1 .
   kind load docker-image app:1.1 --name ckad
   # Podman:
   # podman build -t app:1.1 .
   # podman save -o /tmp/app-1.1.tar localhost/app:1.1     # default docker-archive format, which kind loads cleanly
   # kind load image-archive /tmp/app-1.1.tar --name ckad
   ```

   kind prints that it is loading the image onto `ckad-control-plane`, `ckad-worker` and `ckad-worker2`. The second build is quick because the build stage is reused from the cache.

## Step 4: Run it in a Pod and curl it

1. Create a namespace and a Pod that uses the loaded image and never tries to pull it:

   ```bash
   k create namespace images-lab
   k config set-context --current --namespace=images-lab
   k run app --image=app:1.1 --image-pull-policy=IfNotPresent --port=8080
   # Podman: k run app --image=localhost/app:1.1 --image-pull-policy=IfNotPresent --port=8080
   k get pod app
   ```

   The Pod reaches `Running` within seconds. `IfNotPresent` matters: the kubelet uses the copy already on the node. If you see `ErrImagePull`, the image name in the Pod does not match the loaded name exactly; check it with `docker exec ckad-worker crictl images | grep app` (Podman: `podman exec ckad-worker crictl images | grep app`).

2. Forward a port and curl it (the port-forward keeps running, so use a second terminal for curl, or run it in the background as shown):

   ```bash
   k port-forward pod/app 8080:8080 &
   sleep 2
   curl localhost:8080
   ```

   The answer is `color=blue host=app uid=10001`: the new variable, the Pod name as host name, and the non-root user ID.

3. Stop the port-forward with `kill %1`.

## Check your work

```bash
ls -lh ~/app-1.0.tar
k get pod app -o jsonpath='{.status.phase} {.spec.containers[0].image}{"\n"}'
```

- `~/app-1.0.tar` exists.
- The second command prints `Running app:1.1` (or `Running localhost/app:1.1` with Podman).
- `curl localhost:8080`, with the port-forward running, answered `color=blue`.

## Clean up

```bash
kubectl delete pod app
k delete namespace images-lab
k config set-context --current --namespace=default
```

Keep the images, `~/app-1.0.tar` and the `~/ckad/lab03` folder for later labs, and keep the `ckad` cluster.
