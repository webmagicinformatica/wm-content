# Lab: Build a kind practice cluster and set up exam-speed kubectl

**Goal:** build the practice cluster you will use for every lab that follows, and set up your shell the way you will on exam day: the `k` alias, completion, two time-saving variables and vim settings for YAML. Then generate, apply and change a small app without writing YAML by hand.

**Where and cost:** your own computer, with kind (Kubernetes in Docker) running a cluster inside Docker or Podman containers. Free. About 20 minutes, most of it waiting for downloads the first time.

**Before you start:**

- A computer with at least 8 GB of RAM and about 10 GB of free disk space.
- A terminal running Bash. On macOS the default shell is zsh and the built-in Bash is version 3.2, too old for kubectl completion: run `brew install bash bash-completion@2`, then start the newer `bash` for these labs, because the exam terminal uses Bash. (Or skip completion on macOS; the alias still works.)
- Close anything that already listens on ports 80 and 443 on your computer. The cluster maps those ports for the Ingress lab later.

## Step 1: Install the tools and create the cluster

1. Install a container engine. Use **Docker** (Docker Desktop on macOS and Windows, Docker Engine on Linux) or **Podman**. Check it runs:

   ```bash
   docker version        # or: podman version
   ```

   You should see both a client and a server (or engine) version. An error about the daemon means the engine is not started yet.

2. Install **kubectl** and **kind**. With Homebrew (macOS or Linux) or winget (Windows):

   ```bash
   brew install kubectl kind
   # Windows: winget install Kubernetes.kubectl  and  winget install Kubernetes.kind
   ```

   For other ways (a single binary download), follow the install pages at https://kubernetes.io/docs/tasks/tools/ and https://kind.sigs.k8s.io/docs/user/quick-start/. Then check:

   ```bash
   kubectl version --client
   kind version
   ```

   Each prints a version line.

3. Make a working folder and write the kind config file:

   ```bash
   mkdir -p ~/ckad/lab01 && cd ~/ckad/lab01
   cat > kind-ckad.yaml <<'EOF'
   kind: Cluster
   apiVersion: kind.x-k8s.io/v1alpha4
   name: ckad
   nodes:
   - role: control-plane
     extraPortMappings:
     - containerPort: 30080
       hostPort: 80
       protocol: TCP
     - containerPort: 30443
       hostPort: 443
       protocol: TCP
   - role: worker
   - role: worker
   EOF
   ```

   This asks for one control-plane node and two workers. The two port mappings send ports 80 and 443 on your computer to NodePorts 30080 and 30443 in the cluster, which the Ingress lab uses. Port mappings can only be set when a cluster is created, so they go in now.

4. Create the cluster:

   ```bash
   kind create cluster --config kind-ckad.yaml
   # With Podman instead of Docker:
   # KIND_EXPERIMENTAL_PROVIDER=podman kind create cluster --config kind-ckad.yaml
   ```

   kind pulls a node image, starts three containers and prints "Set kubectl context to "kind-ckad"". It takes a minute or two. kind uses the Kubernetes version its release ships with; to match the exam's version exactly, add `--image kindest/node:<tag>` with a tag listed in the kind release notes.

   If rootless Podman refuses ports 80 and 443, change `hostPort` to `8000` and `8443`, delete the cluster with `kind delete cluster --name ckad` and create it again. Use those ports in the Ingress lab.

5. Check the nodes:

   ```bash
   kubectl get nodes
   ```

   You should see `ckad-control-plane`, `ckad-worker` and `ckad-worker2`, all `Ready` (wait a few seconds and repeat if one says `NotReady`).

## Step 2: Set up the shell for speed

1. Add the alias, completion and variables to `~/.bashrc`:

   ```bash
   cat >> ~/.bashrc <<'EOF'
   source <(kubectl completion bash)
   alias k=kubectl
   complete -o default -F __start_kubectl k
   export do="--dry-run=client -o yaml"
   export now="--force --grace-period 0"
   EOF
   source ~/.bashrc
   ```

   `$do` turns any create command into YAML on screen without sending anything to the cluster. `$now` deletes a Pod at once instead of waiting for a graceful stop. Completion needs the `bash-completion` package; install it with your package manager if Tab does nothing.

2. Type `k get no` and press Tab. It completes to `nodes`.

3. Set vim up for YAML (two-space indents, spaces instead of tabs):

   ```bash
   cat >> ~/.vimrc <<'EOF'
   set expandtab
   set tabstop=2
   set shiftwidth=2
   EOF
   ```

## Step 3: Create a namespace and generate YAML

1. Create the namespace and make it the default for your current context:

   ```bash
   k create namespace ckad-lab
   k config set-context --current --namespace=ckad-lab
   k config view --minify | grep namespace
   ```

   The last command prints `namespace: ckad-lab`. Setting the namespace first is the habit that saves the most marks on the exam.

2. Generate three files without creating anything:

   ```bash
   k create deployment web --image=nginx:1.26 --replicas=2 --port=80 $do > web-deploy.yaml
   k create service clusterip web --tcp=80:80 $do > web-svc.yaml
   k create configmap web-config --from-literal=MODE=dev $do > web-cm.yaml
   ls
   ```

   You see `web-deploy.yaml`, `web-svc.yaml` and `web-cm.yaml` next to the kind config. Open one with `cat web-svc.yaml`: the Service's selector is `app: web`, the same label the Deployment puts on its Pods.

## Step 4: Apply and change the app

1. Apply all three files:

   ```bash
   k apply -f web-deploy.yaml -f web-svc.yaml -f web-cm.yaml
   k get deploy,svc,cm
   ```

   You see `deployment.apps/web` with `2/2` ready after a few seconds, `service/web` with a cluster IP, and `configmap/web-config`.

2. Change the image. The container is named `nginx`, after the image, because `kubectl create deployment` names it that way:

   ```bash
   k set image deployment/web nginx=nginx:1.27
   k rollout status deployment/web
   ```

   The rollout status ends with "successfully rolled out".

3. Change the replica count:

   ```bash
   k scale deployment web --replicas=3
   ```

## Check your work

```bash
kubectl get nodes
k get deploy -n ckad-lab -o wide
ls ~/ckad/lab01/*.yaml
```

- `kubectl get nodes` shows three nodes, all `Ready`.
- `k get deploy -n ckad-lab -o wide` shows `web` with `3/3` ready and `nginx:1.27` in the IMAGES column.
- The three YAML files exist in `~/ckad/lab01` (plus `kind-ckad.yaml`).

## Clean up

Keep the cluster: every lab uses it. Keep your `~/.bashrc` and `~/.vimrc` settings too. You can remove this lab's app and set the context back to the default namespace:

```bash
k delete namespace ckad-lab
k config set-context --current --namespace=default
```

When you finish all the labs, `kind delete cluster --name ckad` removes the cluster.
