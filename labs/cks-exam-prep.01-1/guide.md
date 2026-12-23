# Lab: Build the two-node practice cluster with kubeadm and Cilium

## Goal

Build the cluster you will use for every later lab: a control plane node `cp1` and a worker node `worker1`, both Ubuntu 24.04 virtual machines in Multipass, running Kubernetes v1.36 installed with kubeadm and Cilium as the network plugin. You finish with both nodes Ready, Cilium healthy, one pod fetching another pod's web page, and a snapshot you can roll back to.

## Where and cost

- **Where**: your own computer. Multipass runs the two VMs; everything else runs inside them.
- **Time**: about 50 minutes, most of it waiting for downloads.
- **Cost**: free. It uses only local resources: 4 CPUs, about 8 GB of free memory and 40 GB of disk for the two VMs together.

## Before you start

- A computer running Linux, macOS or Windows with virtualisation turned on and about 8 GB of memory to spare.
- An internet connection: the VMs download packages and container images.
- The cluster is installed at **v1.36**, one minor version behind the exam's v1.37, so you can practise the upgrade later. Keep it that way until the upgrade lab.
- Read the whole guide once before running anything.

## Install Multipass and launch the VMs

1. Install Multipass from the official download page (canonical.com/multipass). On Linux you can run:

   ```bash
   sudo snap install multipass
   ```

2. Check it works. The command prints the client and daemon versions.

   ```bash
   multipass version
   ```

3. Launch the two VMs. Each command takes a minute or two and ends with `Launched: cp1` or `Launched: worker1`.

   ```bash
   multipass launch 24.04 --name cp1 --cpus 2 --memory 4G --disk 20G
   multipass launch 24.04 --name worker1 --cpus 2 --memory 3G --disk 20G
   ```

4. List them. Both show `Running` with an IPv4 address. Note the addresses.

   ```bash
   multipass list
   ```

## Prepare both nodes

Do every step in this part on **cp1 and then again on worker1**. Open a shell with `multipass shell cp1` (later `multipass shell worker1`); you work as the `ubuntu` user, with `sudo` for root.

5. Turn off swap and keep it off after a reboot (Multipass images usually have no swap, so these may change nothing):

   ```bash
   sudo swapoff -a
   sudo sed -i '/ swap / s/^/#/' /etc/fstab
   ```

6. Load the kernel modules and set the network settings Kubernetes needs:

   ```bash
   cat <<EOF | sudo tee /etc/modules-load.d/k8s.conf
   overlay
   br_netfilter
   EOF
   sudo modprobe overlay
   sudo modprobe br_netfilter

   cat <<EOF | sudo tee /etc/sysctl.d/k8s.conf
   net.bridge.bridge-nf-call-iptables  = 1
   net.bridge.bridge-nf-call-ip6tables = 1
   net.ipv4.ip_forward                 = 1
   EOF
   sudo sysctl --system
   ```

   The last command prints each setting it applies, including the three lines above set to `1`.

7. Install containerd 2.x and switch it to the systemd cgroup driver, which the kubelet expects. Recent Kubernetes releases need containerd 2.x; Ubuntu 24.04's own `containerd` package is 1.7, so install the `containerd.io` package from Docker's apt repository instead:

   ```bash
   sudo apt-get update
   sudo apt-get install -y apt-transport-https ca-certificates curl gpg
   sudo install -m 0755 -d /etc/apt/keyrings
   curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
   echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
   sudo apt-get update
   sudo apt-get install -y containerd.io
   containerd --version
   sudo mkdir -p /etc/containerd
   containerd config default | sudo tee /etc/containerd/config.toml > /dev/null
   sudo sed -i 's/SystemdCgroup = false/SystemdCgroup = true/' /etc/containerd/config.toml
   sudo systemctl restart containerd
   grep SystemdCgroup /etc/containerd/config.toml
   ```

   `containerd --version` must print a version starting with `2.`; if it prints 1.x, the package source is wrong, so check the containerd and Kubernetes container runtime docs before you go on. The `grep` prints `SystemdCgroup = true`. If it prints nothing, add `SystemdCgroup = true` under the runc `options` section of the config by hand, as the Kubernetes container runtimes page shows, and restart containerd. Note the containerd version; the gVisor lab needs it.

8. Add the Kubernetes v1.36 package repository from pkgs.k8s.io, install the three tools and hold their versions so a routine `apt upgrade` doesn't move them:

   ```bash
   sudo mkdir -p -m 755 /etc/apt/keyrings
   curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.36/deb/Release.key | sudo gpg --dearmor -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg
   echo 'deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring.gpg] https://pkgs.k8s.io/core:/stable:/v1.36/deb/ /' | sudo tee /etc/apt/sources.list.d/kubernetes.list
   sudo apt-get update
   sudo apt-get install -y kubelet kubeadm kubectl
   sudo apt-mark hold kubelet kubeadm kubectl
   kubeadm version -o short
   ```

   The last line prints a v1.36 version.

9. Type `exit`, open a shell on worker1 and repeat steps 5 to 8.

## Create the cluster

10. On **cp1**, initialise the control plane. The pod network range must not overlap your VMs' network:

    ```bash
    sudo kubeadm init --pod-network-cidr=172.16.0.0/16
    ```

    After a few minutes it prints `Your Kubernetes control-plane has initialized successfully` and a `kubeadm join` command. Copy that join command into a text file.

11. Still on cp1, give the `ubuntu` user the admin kubeconfig:

    ```bash
    mkdir -p $HOME/.kube
    sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
    sudo chown $(id -u):$(id -g) $HOME/.kube/config
    kubectl get nodes
    ```

    `cp1` shows `NotReady`: there is no network plugin yet.

12. On **worker1**, run the join command you copied, with `sudo` in front. It looks like this, with your own values:

    ```bash
    sudo kubeadm join 10.0.0.5:6443 --token abcdef.0123456789abcdef --discovery-token-ca-cert-hash sha256:<hash>
    ```

    It ends with `This node has joined the cluster`. If the token has expired, print a new command on cp1 with `sudo kubeadm token create --print-join-command`.

## Install Cilium

13. On **cp1**, install the Cilium CLI. This is the method from the Cilium documentation; it checks the download against its checksum:

    ```bash
    CILIUM_CLI_VERSION=$(curl -s https://raw.githubusercontent.com/cilium/cilium-cli/main/stable.txt)
    CLI_ARCH=amd64
    if [ "$(uname -m)" = "aarch64" ]; then CLI_ARCH=arm64; fi
    curl -L --fail --remote-name-all https://github.com/cilium/cilium-cli/releases/download/${CILIUM_CLI_VERSION}/cilium-linux-${CLI_ARCH}.tar.gz{,.sha256sum}
    sha256sum --check cilium-linux-${CLI_ARCH}.tar.gz.sha256sum
    sudo tar xzvfC cilium-linux-${CLI_ARCH}.tar.gz /usr/local/bin
    rm cilium-linux-${CLI_ARCH}.tar.gz{,.sha256sum}
    ```

    The checksum line prints `OK`.

14. Install Cilium, letting Kubernetes hand out the pod address ranges, and wait for it:

    ```bash
    cilium install --set ipam.mode=kubernetes
    cilium status --wait
    ```

    After a few minutes the status shows `OK` for Cilium, Operator and Envoy DaemonSet. Check the Cilium documentation's compatibility page if your Cilium version does not list Kubernetes v1.36.

15. Check the nodes. Both show `Ready` and a `v1.36` version within a minute or two.

    ```bash
    kubectl get nodes -o wide
    ```

## Test pod-to-pod traffic

16. Run nginx with a Service in front of it, then fetch its page from a busybox pod:

    ```bash
    kubectl run web --image=nginx --port=80 --expose
    kubectl wait --for=condition=Ready pod/web --timeout=120s
    kubectl run client --image=busybox:1.36 --rm -it --restart=Never -- wget -qO- http://web
    ```

    The last command prints the nginx welcome page HTML, including `Welcome to nginx`, then deletes the client pod.

17. Remove the test pod and Service:

    ```bash
    kubectl delete pod web
    kubectl delete service web
    ```

## Take a snapshot

18. On your **own computer** (not in a VM), stop both VMs and snapshot them. Snapshots need stopped VMs.

    ```bash
    multipass stop cp1 worker1
    multipass snapshot --name base cp1
    multipass snapshot --name base worker1
    multipass list --snapshots
    multipass start cp1 worker1
    ```

    The list shows `base` for each VM. If a later lab leaves the cluster broken, stop the VMs and run `multipass restore --destructive cp1.base` and `multipass restore --destructive worker1.base`. If your Multipass driver can't take snapshots, the command says so; check the Multipass documentation.

## Check your work

On cp1, after the VMs start again:

- `kubectl get nodes` shows `cp1` and `worker1` both `Ready` with a v1.36 version.
- `cilium status` shows `OK` for Cilium and the Operator.
- `kubectl run client --image=busybox:1.36 --rm -it --restart=Never -- wget -qO- http://web` printed the nginx page in step 16.

## Clean up

- You deleted the test pod and Service in step 17.
- **Keep the cluster**: every later lab uses it.
- When you finish for the day, stop the VMs from your own computer with `multipass stop cp1 worker1`, and start them again with `multipass start cp1 worker1`.
