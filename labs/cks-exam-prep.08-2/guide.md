# Lab: Run an untrusted pod in a gVisor sandbox with RuntimeClass

## Goal

Install gVisor's `runsc` runtime on worker1, register it with containerd, create a RuntimeClass named `gvisor`, and run one pod in the sandbox and one without. Compare what each pod sees of the kernel: the sandboxed pod talks to gVisor's own kernel, the normal pod to worker1's.

## Where and cost

- **Where**: your two-node practice cluster. The runtime is installed on worker1; kubectl runs on cp1.
- **Time**: about 35 minutes.
- **Cost**: free; it runs on your own computer.

## Before you start

- Both nodes are Ready.
- gVisor is a sandbox that intercepts a container's system calls with its own user-space kernel, so a container escape has to break gVisor before it reaches the host kernel. It costs some performance and not every program works under it.
- You edit containerd's configuration on worker1. Back it up first (step 3) and take a Multipass snapshot if you have no recent one.

## Install runsc on worker1

1. On **worker1** (`multipass shell worker1`), add the gVisor package repository and install `runsc`. This is the method in the gVisor installation docs (gvisor.dev/docs):

   ```bash
   sudo apt-get update
   sudo apt-get install -y apt-transport-https ca-certificates curl gnupg
   curl -fsSL https://gvisor.dev/archive.key | sudo gpg --dearmor -o /usr/share/keyrings/gvisor-archive-keyring.gpg
   echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/gvisor-archive-keyring.gpg] https://storage.googleapis.com/gvisor/releases release main" | sudo tee /etc/apt/sources.list.d/gvisor.list > /dev/null
   sudo apt-get update
   sudo apt-get install -y runsc
   ```

2. Check the install. The package provides `runsc` and the containerd shim `containerd-shim-runsc-v1`.

   ```bash
   runsc --version
   which containerd-shim-runsc-v1
   ```

   The first prints a runsc release; the second prints a path such as `/usr/bin/containerd-shim-runsc-v1`.

## Add the runsc handler to containerd

3. Check your containerd version and back up its config:

   ```bash
   containerd --version
   sudo cp /etc/containerd/config.toml /root/containerd-config.toml.bak
   ```

4. Add a runtime named `runsc` that uses the gVisor shim. The section name depends on the containerd major version, because containerd 2.x renamed the CRI plugin. Run **one** of these.

   For **containerd 1.7** (the version line starts with `1.`):

   ```bash
   cat <<'EOF' | sudo tee -a /etc/containerd/config.toml
   [plugins."io.containerd.grpc.v1.cri".containerd.runtimes.runsc]
     runtime_type = "io.containerd.runsc.v1"
   EOF
   ```

   For **containerd 2.x** (the version line starts with `2.`):

   ```bash
   cat <<'EOF' | sudo tee -a /etc/containerd/config.toml
   [plugins.'io.containerd.cri.v1.runtime'.containerd.runtimes.runsc]
     runtime_type = 'io.containerd.runsc.v1'
   EOF
   ```

   Appending a new table at the end of the file is valid TOML as long as the same table isn't already defined. Check the gVisor containerd quick start (gvisor.dev/docs) if your version differs.

5. Restart containerd and check it is healthy and the kubelet is still happy:

   ```bash
   sudo systemctl restart containerd
   systemctl is-active containerd
   sudo journalctl -u containerd -n 20 --no-pager | grep -i error
   ```

   `is-active` prints `active` and the `grep` prints nothing serious. If containerd fails to start, restore the backup with `sudo cp /root/containerd-config.toml.bak /etc/containerd/config.toml`, restart it, and check which section name your version needs.

## Create the RuntimeClass

6. On **cp1**, save this as `runtimeclass.yaml` and apply it. `handler` must match the runtime name in containerd's config.

   ```yaml
   apiVersion: node.k8s.io/v1
   kind: RuntimeClass
   metadata:
     name: gvisor
   handler: runsc
   ```

   ```bash
   kubectl apply -f runtimeclass.yaml
   kubectl get runtimeclass
   ```

   It lists `gvisor` with handler `runsc`.

## Run a sandboxed pod and a normal pod

7. Save this as `pods.yaml`. Both pods are pinned to worker1, the only node with runsc; only the first uses the RuntimeClass.

   ```yaml
   apiVersion: v1
   kind: Pod
   metadata:
     name: sandboxed
   spec:
     runtimeClassName: gvisor
     nodeSelector:
       kubernetes.io/hostname: worker1
     containers:
     - name: app
       image: busybox:1.36
       command: ["sleep", "3600"]
   ---
   apiVersion: v1
   kind: Pod
   metadata:
     name: normal
   spec:
     nodeSelector:
       kubernetes.io/hostname: worker1
     containers:
     - name: app
       image: busybox:1.36
       command: ["sleep", "3600"]
   ```

   ```bash
   kubectl apply -f pods.yaml
   kubectl wait --for=condition=Ready pod/sandboxed pod/normal --timeout=120s
   kubectl get pods -o wide
   ```

   Both are `Running` on worker1. If `sandboxed` shows `ContainerCreating` with an event mentioning `no runtime for "runsc"`, containerd didn't load the handler: recheck step 4.

## Compare the two pods

8. Look at the kernel messages:

   ```bash
   kubectl exec sandboxed -- dmesg
   kubectl exec normal -- dmesg
   ```

   The sandboxed pod prints a short, made-up boot log from gVisor, starting with `Starting gVisor...`. The normal pod fails with `dmesg: klogctl: Operation not permitted`: it shares the host kernel, and the runtime's defaults stop it reading the host's kernel log.

9. Compare the kernel versions with worker1's:

   ```bash
   kubectl exec sandboxed -- uname -r
   kubectl exec normal -- uname -r
   ```

   On **worker1**, run `uname -r` too. The normal pod prints exactly the same version as worker1 (an Ubuntu kernel). The sandboxed pod prints a different version: the one gVisor reports for its own kernel.

## Check your work

- `kubectl exec sandboxed -- dmesg` shows gVisor's messages, and `uname -r` in that pod differs from worker1's.
- `kubectl exec normal -- uname -r` matches `uname -r` on worker1.

## Clean up

Delete the pods and the manifest files. **Keep** the RuntimeClass `gvisor` and runsc on worker1 for the mock exam.

```bash
kubectl delete pod sandboxed normal
rm -f pods.yaml runtimeclass.yaml
```
