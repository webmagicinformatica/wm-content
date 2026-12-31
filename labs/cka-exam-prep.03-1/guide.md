# Lab: Build a three-node cluster with kubeadm

**Goal**

Turn your three VMs into a working Kubernetes cluster: prepare every node, install kubeadm, the kubelet and kubectl, create the control plane on `cp1`, install Calico, and join `w1` and `w2`. You install **v1.36** on purpose: the upgrade lab later moves the cluster to v1.37, as the exam asks you to.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer.
- **Time:** about 45 minutes.
- **Cost:** free. Everything downloads from public package repositories and GitHub.

**Before you start**

- Start the VMs: `multipass start --all`, and check `multipass list` shows all three Running.
- Have the three addresses in `/etc/hosts` on every VM (previous lab). From `cp1`, `ping -c1 w1` must work.
- Open three terminals: `multipass shell cp1`, `multipass shell w1` and `multipass shell w2`. The first three parts run on **all three** VMs; do each step in every terminal.

## Prepare every node (cp1, w1 and w2)

1. Load the kernel modules and set the network sysctls, now and after every reboot:

   ```bash
   cat <<'EOF' | sudo tee /etc/modules-load.d/k8s.conf
   overlay
   br_netfilter
   EOF
   sudo modprobe overlay
   sudo modprobe br_netfilter

   cat <<'EOF' | sudo tee /etc/sysctl.d/k8s.conf
   net.ipv4.ip_forward = 1
   net.bridge.bridge-nf-call-iptables = 1
   net.bridge.bridge-nf-call-ip6tables = 1
   EOF
   sudo sysctl --system | grep -E 'ip_forward|bridge-nf-call-iptables'
   ```

   The last command prints both settings `= 1`.

2. Turn swap off, now and for good. Multipass images usually have no swap, but check:

   ```bash
   sudo swapoff -a
   sudo sed -i '/\sswap\s/ s/^/#/' /etc/fstab
   swapon --show
   ```

   `swapon --show` prints nothing.

3. Confirm cgroup v2:

   ```bash
   stat -fc %T /sys/fs/cgroup/
   ```

   It prints `cgroup2fs`.

## Install containerd 2 (cp1, w1 and w2)

Kubernetes v1.36 and later need containerd 2, and Ubuntu 24.04's own `containerd` package is the older 1.7 line, so use the official release binaries. Open the containerd and runc release pages on GitHub and set the latest versions (containerd 2.3 or 2.4):

1. Download and install containerd, its systemd unit and runc:

   ```bash
   CONTAINERD_VERSION=2.3.8
   RUNC_VERSION=1.6.1
   ARCH=$(dpkg --print-architecture)
   curl -LO "https://github.com/containerd/containerd/releases/download/v${CONTAINERD_VERSION}/containerd-${CONTAINERD_VERSION}-linux-${ARCH}.tar.gz"
   sudo tar Cxzf /usr/local "containerd-${CONTAINERD_VERSION}-linux-${ARCH}.tar.gz"
   sudo mkdir -p /usr/local/lib/systemd/system
   sudo curl -L -o /usr/local/lib/systemd/system/containerd.service \
     https://raw.githubusercontent.com/containerd/containerd/main/containerd.service
   curl -L -o runc "https://github.com/opencontainers/runc/releases/download/v${RUNC_VERSION}/runc.${ARCH}"
   sudo install -m 755 runc /usr/local/sbin/runc
   ```

2. Generate the default configuration and turn on the systemd cgroup driver:

   ```bash
   sudo mkdir -p /etc/containerd
   containerd config default | sudo tee /etc/containerd/config.toml > /dev/null
   sudo sed -i 's/SystemdCgroup = false/SystemdCgroup = true/' /etc/containerd/config.toml
   grep -n SystemdCgroup /etc/containerd/config.toml
   ```

   `grep` shows `SystemdCgroup = true`. If it prints nothing, open the file, find the section `[plugins.'io.containerd.cri.v1.runtime'.containerd.runtimes.runc.options]` and add the line `SystemdCgroup = true` under it.

3. Start containerd and check it:

   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable --now containerd
   systemctl is-active containerd
   containerd --version
   ```

   You see `active` and a `containerd github.com/containerd/containerd/v2 v2.x.y` version line.

## Install kubeadm, the kubelet and kubectl v1.36 (cp1, w1 and w2)

1. Add the v1.36 package repository:

   ```bash
   sudo apt-get update
   sudo apt-get install -y apt-transport-https ca-certificates curl gpg
   sudo mkdir -p -m 755 /etc/apt/keyrings
   curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.36/deb/Release.key | \
     sudo gpg --dearmor -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg
   echo 'deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring.gpg] https://pkgs.k8s.io/core:/stable:/v1.36/deb/ /' | \
     sudo tee /etc/apt/sources.list.d/kubernetes.list
   sudo apt-get update
   ```

2. List the patch versions and pick the newest, for example `1.36.4-1.1`:

   ```bash
   apt-cache madison kubeadm | head -3
   ```

3. Install the same version of all three and hold them, so routine updates never move them:

   ```bash
   V=1.36.4-1.1
   sudo apt-get install -y kubelet=$V kubeadm=$V kubectl=$V
   sudo apt-mark hold kubelet kubeadm kubectl
   kubeadm version -o short
   ```

   You see `v1.36.4` (or the patch you chose). Use the **same** `V` on all three VMs.

## Create the control plane (cp1 only)

1. Find `cp1`'s address and run `kubeadm init`. On `cp1` itself, `/etc/hosts` also maps `cp1` to the loopback address `127.0.1.1`, so skip that line. The Pod network `10.244.0.0/16` doesn't overlap the VMs' addresses on any platform:

   ```bash
   CP_IP=$(awk '$2=="cp1" && $1 !~ /^127\./ {print $1}' /etc/hosts)
   echo $CP_IP
   sudo kubeadm init \
     --kubernetes-version=v1.36.4 \
     --pod-network-cidr=10.244.0.0/16 \
     --apiserver-advertise-address=$CP_IP
   ```

   `echo` must print `cp1`'s address from `multipass list`. Set `--kubernetes-version` to the patch in `V`, so the control plane matches the packages you installed.

   After a minute or two it prints `Your Kubernetes control-plane has initialized successfully` and a `kubeadm join` command. Copy that join command somewhere safe.

2. Set up kubectl for your user:

   ```bash
   mkdir -p $HOME/.kube
   sudo cp /etc/kubernetes/admin.conf $HOME/.kube/config
   sudo chown $(id -u):$(id -g) $HOME/.kube/config
   kubectl get nodes
   ```

   `cp1` shows `NotReady`: no network plugin yet. That's expected.

3. Add the speed kit from the first lab to `~/.bashrc` on `cp1` (the `k` alias, completion and `$do`).

## Install Calico (cp1 only)

1. Install Helm, Calico's custom resource definitions and then the operator chart. Recent Calico charts no longer include the definitions, so they are applied first:

   ```bash
   sudo snap install helm --classic
   helm repo add projectcalico https://docs.tigera.io/calico/charts
   helm template calico-crds projectcalico/crd.projectcalico.org.v1 --version v3.33.1 | \
     kubectl apply --server-side -f -
   helm install calico projectcalico/tigera-operator --version v3.33.1 \
     --namespace tigera-operator --create-namespace
   ```

   The operator reads the Pod CIDR, `10.244.0.0/16`, from the kubeadm configuration and creates Calico's IP pool to match.

2. Watch Calico and CoreDNS start:

   ```bash
   kubectl get pods -n calico-system -w
   ```

   Press Ctrl+C once every Pod is `Running` (two to four minutes). Then `kubectl get nodes` shows `cp1` `Ready`, and `kubectl get pods -n kube-system` shows both `coredns` Pods `Running`.

## Join the workers (w1 and w2)

1. On `cp1`, print a fresh join command (tokens last 24 hours):

   ```bash
   sudo kubeadm token create --print-join-command
   ```

2. On `w1`, then on `w2`, run that command with `sudo`. It looks like this:

   ```bash
   sudo kubeadm join 192.168.64.5:6443 --token abcdef.0123456789abcdef \
     --discovery-token-ca-cert-hash sha256:<hash>
   ```

   Each ends with `This node has joined the cluster`.

3. On `cp1`, watch them become Ready:

   ```bash
   kubectl get nodes -o wide
   ```

   After a minute, all three are `Ready` with VERSION `v1.36.x`.

## Run a test application

1. On `cp1`:

   ```bash
   kubectl create deployment test --image=nginx:1.27 --replicas=3
   kubectl get pods -o wide
   ```

   The three Pods are `Running`, on `w1` and `w2` only: `cp1` carries the control plane taint, so ordinary Pods stay off it.

2. Check that Pods on different nodes can talk. Note one Pod's IP from the output above, then:

   ```bash
   kubectl run tmp --rm -it --image=busybox:1.36 --restart=Never -- wget -qO- http://<pod-ip>
   ```

   You see the nginx welcome page HTML.

**Check your work**

- `kubectl get nodes` shows `cp1`, `w1` and `w2` all `Ready` at `v1.36.x`.
- `kubectl get pods -A` shows the control plane Pods, the Calico Pods in `calico-system` and the CoreDNS Pods all `Running`.
- The `test` Pods run on both `w1` and `w2`.

**Clean up**

1. Delete the test Deployment:

   ```bash
   kubectl delete deployment test
   ```

2. Keep the cluster: every later lab uses it. Stop the VMs with `multipass stop --all` between sessions; the cluster comes back by itself after `multipass start --all`.
