# Lab: Launch cp1, w1 and w2 and practise kubectl speed on kind

**Goal**

Create the three Ubuntu virtual machines you'll use for the rest of the course: `cp1` (the control plane), `w1` and `w2` (the workers). Make sure they can reach each other by name. Then set up a kubectl "speed kit" and practise it on a small throwaway kind cluster, so that typing commands fast feels normal before Kubernetes is even installed on your VMs.

**Where and cost**

- **Environment:** your own computer (Windows, macOS or Linux) with Multipass. A temporary fourth VM, `kindvm`, runs kind.
- **Time:** about 25 minutes.
- **Cost:** free. You need about 12 GB of free memory while all four VMs run and about 80 GB of free disk. If your computer has 8 GB of memory, give `cp1` 3 GB and the workers 1.5 GB each, and stop `kindvm` before starting the others.

**Before you start**

- Install Multipass from multipass.run (Windows and macOS installers; on Linux `sudo snap install multipass`).
- Check it works: `multipass version` prints a client and a daemon version.
- Kubernetes needs at least 2 CPUs on the control plane node, so don't go below 2 CPUs for `cp1`.

## Launch the three VMs

1. On your computer, launch the control plane VM and the two workers on Ubuntu 24.04:

   ```bash
   multipass launch 24.04 --name cp1 --cpus 2 --memory 4G --disk 20G
   multipass launch 24.04 --name w1 --cpus 2 --memory 2G --disk 20G
   multipass launch 24.04 --name w2 --cpus 2 --memory 2G --disk 20G
   ```

   Each command downloads the image the first time, then prints `Launched: cp1` (and so on) after a minute or two.

2. List them and note their addresses:

   ```bash
   multipass list
   ```

   You see three rows with State `Running` and an IPv4 address each, for example `192.168.64.5`. Your addresses will be different.

## Make the VMs reach each other by name

1. Open a shell on `cp1`:

   ```bash
   multipass shell cp1
   ```

2. Add all three names to `/etc/hosts`. Multipass VMs rebuild that file from a cloud-init template at every boot, so first tell cloud-init to leave it alone, or your lines vanish after a restart. Replace the addresses with the ones from `multipass list`:

   ```bash
   echo 'manage_etc_hosts: false' | sudo tee /etc/cloud/cloud.cfg.d/99-keep-hosts.cfg
   sudo tee -a /etc/hosts <<'EOF'
   192.168.64.5 cp1
   192.168.64.6 w1
   192.168.64.7 w2
   EOF
   ```

3. Type `exit`, then repeat steps 1 and 2 on `w1` and on `w2`, with the same three lines.

4. Back on `cp1`, check that names resolve and answer:

   ```bash
   ping -c1 w1
   ping -c1 w2
   ```

   Each prints `1 packets transmitted, 1 received`. If a ping fails, check the address in `/etc/hosts` against `multipass list`.

Multipass keeps the same address for a VM across restarts in most setups. If an address ever changes, update `/etc/hosts` on all three VMs.

## Create a throwaway kind cluster

Kubernetes isn't on `cp1`, `w1` and `w2` yet; the kubeadm installation lab installs it. To practise kubectl now, run kind in a separate VM, so its Docker installation never touches the VMs you'll use for kubeadm.

1. On your computer, launch the temporary VM and open a shell:

   ```bash
   multipass launch 24.04 --name kindvm --cpus 2 --memory 4G --disk 15G
   multipass shell kindvm
   ```

2. Install Docker and kubectl, and let your user run Docker:

   ```bash
   sudo apt-get update
   sudo apt-get install -y docker.io
   sudo usermod -aG docker ubuntu
   sudo snap install kubectl --classic
   ```

   Type `exit` and run `multipass shell kindvm` again, so the new group applies.

3. Install kind. Open the kind Quick Start page (kind.sigs.k8s.io, "Installation"), note the latest release (for example `v0.30.0`), and set it below:

   ```bash
   KIND_VERSION=v0.30.0
   ARCH=$(dpkg --print-architecture)
   curl -Lo kind "https://kind.sigs.k8s.io/dl/${KIND_VERSION}/kind-linux-${ARCH}"
   sudo install -m 0755 kind /usr/local/bin/kind
   kind version
   ```

4. Create a one-node cluster:

   ```bash
   kind create cluster --name speed
   kubectl get nodes
   ```

   After a minute you see one node, `speed-control-plane`, with Status `Ready`. kind writes the kubeconfig for you, so kubectl already points at it.

## Set up the speed kit

1. Add these lines to the end of `~/.bashrc` on `kindvm`:

   ```bash
   cat >> ~/.bashrc <<'EOF'
   alias k=kubectl
   source <(kubectl completion bash)
   complete -o default -F __start_kubectl k
   export do='--dry-run=client -o yaml'
   export now='--force --grace-period 0'
   EOF
   source ~/.bashrc
   ```

   `k` is now kubectl, Tab completes names for `k` too, `$do` turns any create or run command into YAML, and `$now` deletes a Pod without waiting.

2. Make vim friendly for YAML:

   ```bash
   cat >> ~/.vimrc <<'EOF'
   set expandtab tabstop=2 shiftwidth=2 autoindent
   EOF
   ```

3. Test completion: type `k get no` and press Tab. It completes to `nodes`.

You'll add the same lines on `cp1` once kubectl is installed there. The exam terminal usually has the `k` alias and completion already; check with `alias` at the start of the exam and add only what's missing.

## Practise: YAML in seconds

1. Generate a Deployment manifest without creating anything:

   ```bash
   k create deployment web --image=nginx --replicas=2 $do > web.yaml
   cat web.yaml
   ```

   You see a complete Deployment with `replicas: 2`, a selector and a Pod template with one `nginx` container.

2. Create it, then scale it:

   ```bash
   k apply -f web.yaml
   k scale deployment web --replicas=3
   k get deploy web
   ```

   After a few seconds, READY shows `3/3`.

3. Try the other generators you'll use most. Each prints YAML and creates nothing:

   ```bash
   k run tmp --image=busybox:1.36 $do -- sleep 3600
   k create service clusterip web --tcp=80:80 $do
   k create configmap app --from-literal=LOG_LEVEL=debug $do
   k create role reader --verb=get,list --resource=pods $do
   ```

4. Time yourself: delete `web`, then recreate it with three replicas from memory, without looking at this page. Aim for under 30 seconds.

**Check your work**

- On your computer, `multipass list` shows `cp1`, `w1` and `w2` Running.
- On `cp1`, `ping -c1 w2` gets a reply.
- On `kindvm`, `k get deploy web` shows `3/3` ready.

**Clean up**

1. On `kindvm`, delete the kind cluster:

   ```bash
   kind delete cluster --name speed
   ```

2. On your computer, remove the temporary VM:

   ```bash
   multipass delete kindvm
   multipass purge
   ```

3. Keep `cp1`, `w1` and `w2`: the kubeadm installation lab installs Kubernetes on them. Between study sessions, stop them with `multipass stop --all` and start them again with `multipass start --all`.
