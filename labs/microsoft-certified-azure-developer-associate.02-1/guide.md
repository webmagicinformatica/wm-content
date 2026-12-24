# Lab: Build, tag and lock an image with ACR Tasks

**Goal:** create a registry, build a small Python web app image in Azure with ACR Tasks (no Docker on your machine), give it a unique run-ID tag, lock a tag so it can't change, and import a public image.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash). About 20 minutes. A Basic registry is billed per day (a few cents) and build minutes for these tiny images cost very little. Keep the registry for the next labs and delete everything when you finish them.

**Before you start:**

- You need the resource group `rg-ai200-labs` and an open Cloud Shell (Bash).
- Register the provider once (it waits until it's done): `az provider register -n Microsoft.ContainerRegistry --wait`
- Choose a globally unique registry name and note it (if Cloud Shell reconnects, set it again to the same value):

```bash
ACR=acrai200$RANDOM
echo $ACR
```

- ACR Tasks (`az acr build`) doesn't run on some free-trial, student or credit-only subscriptions. If step 3 fails with `TasksOperationsNotAllowed`, follow the fallback in that step.

## 1. Create a Basic registry

```bash
az acr create -g rg-ai200-labs -n $ACR --sku Basic
```

The output shows `"loginServer": "<name>.azurecr.io"`. The admin user stays disabled, which is the default.

## 2. Write a tiny Python web app and Dockerfile

```bash
mkdir -p ~/hello && cd ~/hello
cat > app.py <<'PY'
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

class Hello(BaseHTTPRequestHandler):
    def do_GET(self):
        body = os.environ.get("GREETING", "Hello from a container").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(body)

HTTPServer(("", 8080), Hello).serve_forever()
PY
cat > Dockerfile <<'DOCKER'
FROM python:3.12-slim
WORKDIR /app
COPY app.py .
USER 1000
EXPOSE 8080
CMD ["python", "app.py"]
DOCKER
```

The app listens on port 8080, reads an optional `GREETING` environment variable and runs as a non-root user.

## 3. Build in Azure with ACR Tasks

```bash
az acr build --registry $ACR --image hello:v1 .
```

The build log streams to your shell: it uploads the folder, pulls `python:3.12-slim`, builds and pushes, and ends with **Run ID: ... was successful**.

**Fallback** if you see `TasksOperationsNotAllowed`: import a ready-made sample image under the same name and skip the run-ID build in step 4 (you'll still do the lock and import steps):

```bash
az acr import -n $ACR --source mcr.microsoft.com/k8se/quickstart:latest --image hello:v1
```

## 4. Build with a unique run-ID tag

```bash
az acr build --registry $ACR --image "hello:{{.Run.ID}}" .
az acr repository show-tags -n $ACR --repository hello -o table
az acr manifest list-metadata -r $ACR -n hello -o table
```

ACR Tasks replaces `{{.Run.ID}}` with the run's ID (for example `ca2`). The tags list shows `v1` and the run ID; the manifest list shows each image's digest (`sha256:...`) and its tags. The quotes stop the shell from changing the braces.

## 5. Lock hello:v1

```bash
az acr repository update -n $ACR --image hello:v1 --write-enabled false --delete-enabled false
az acr build --registry $ACR --image hello:v1 .
```

The second command fails when it tries to push, with an error that the image is locked or write is disabled. `hello:v1` now always means the same image.

If you used the fallback, test the lock with an import instead; it fails because the tag is write-disabled:

```bash
az acr import -n $ACR --source mcr.microsoft.com/k8se/quickstart:latest --image hello:v1 --force
```

## 6. Import a public image

```bash
az acr import -n $ACR --source mcr.microsoft.com/k8se/quickstart:latest --image quickstart:latest
az acr repository list -n $ACR -o table
```

The import copies the image from Microsoft Container Registry straight into your registry, with no Docker. The list shows `hello` and `quickstart`.

## Check your work

- `az acr repository show-tags -n $ACR --repository hello -o table` lists `v1` and a run-ID tag (only `v1` if you used the fallback).
- Building `hello:v1` again is refused.
- `quickstart:latest` is in the registry.

## Clean up

Keep the registry and `~/hello`: the App Service, Container Apps and AKS labs use them. When you've finished all the labs, deleting `rg-ai200-labs` removes the registry. If you stop here, delete it now:

```bash
az acr delete -n $ACR -g rg-ai200-labs --yes
```
