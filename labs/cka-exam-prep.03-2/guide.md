# Lab: Static Pods and the kubelet's configuration

**Goal**

Run a Pod that no controller manages: a static Pod, started by the kubelet on `w1` from a file. Watch its mirror Pod in the API server ignore `kubectl delete`, change it by editing the file, and remove it the only way that works. Along the way, read the kubelet's own configuration.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 20 minutes.
- **Cost:** free.

**Before you start**

- The cluster from the previous lab is running: on `cp1`, `kubectl get nodes` shows three `Ready` nodes.
- Open two terminals: `multipass shell cp1` and `multipass shell w1`.

## Find the static Pod folder on w1

1. On `w1`, read the kubelet's configuration file:

   ```bash
   sudo grep -E 'staticPodPath|cgroupDriver|clusterDNS' -A1 /var/lib/kubelet/config.yaml
   ```

   You see `staticPodPath: /etc/kubernetes/manifests`, the cluster DNS address (usually `10.96.0.10`) and, depending on the version, a `cgroupDriver` line. Since v1.34 the kubelet takes its cgroup driver from containerd, so don't worry if it's absent.

2. Look at how systemd starts the kubelet, and at the extra flags kubeadm wrote for this node:

   ```bash
   systemctl cat kubelet
   sudo cat /var/lib/kubelet/kubeadm-flags.env
   ```

   The drop-in `10-kubeadm.conf` points the kubelet at `/var/lib/kubelet/config.yaml` and at its kubeconfig, `/etc/kubernetes/kubelet.conf`.

3. List the static Pod folder on `w1`:

   ```bash
   ls /etc/kubernetes/manifests
   ```

   It's empty on a worker. On `cp1` the same folder holds `etcd.yaml`, `kube-apiserver.yaml`, `kube-controller-manager.yaml` and `kube-scheduler.yaml`; check with `ls` on `cp1` if you like.

## Create a static Pod

1. On `cp1`, generate the manifest so you don't type YAML by hand:

   ```bash
   kubectl run static-web --image=busybox:1.36 --dry-run=client -o yaml -- sleep 3600
   ```

   Copy the output.

2. On `w1`, write it into the static Pod folder. This is the same manifest, ready to paste:

   ```bash
   sudo tee /etc/kubernetes/manifests/static-web.yaml <<'EOF'
   apiVersion: v1
   kind: Pod
   metadata:
     name: static-web
     labels:
       run: static-web
   spec:
     containers:
     - name: static-web
       image: busybox:1.36
       args: ["sleep", "3600"]
   EOF
   ```

3. On `cp1`, look for its mirror Pod:

   ```bash
   kubectl get pods -o wide
   ```

   Within a few seconds you see `static-web-w1`, `Running` on `w1`. The kubelet added the node name to the Pod name.

4. Look at who owns it:

   ```bash
   kubectl get pod static-web-w1 -o jsonpath='{.metadata.ownerReferences[0].kind}{"\n"}'
   ```

   It prints `Node`: the mirror Pod belongs to the node, not to a ReplicaSet.

## Try to delete it

1. On `cp1`:

   ```bash
   kubectl delete pod static-web-w1
   kubectl get pods -w
   ```

   The delete succeeds, then `static-web-w1` appears again a few seconds later. Press Ctrl+C. Deleting a mirror Pod doesn't touch the container on `w1`; the kubelet simply recreates the mirror.

2. On `w1`, confirm the container kept running the whole time:

   ```bash
   sudo crictl ps --name static-web
   ```

   The CREATED column shows the original start time, not a few seconds ago.

## Change it through the file

1. On `w1`, change the image tag:

   ```bash
   sudo sed -i 's/busybox:1.36/busybox:1.37/' /etc/kubernetes/manifests/static-web.yaml
   ```

2. On `cp1`, check the image:

   ```bash
   kubectl get pod static-web-w1 -o jsonpath='{.spec.containers[0].image}{"\n"}'
   ```

   Within about a minute it prints `busybox:1.37`: the old container gets 30 seconds to stop. Run the command again if it still shows `1.36`. The kubelet noticed the file changed and replaced the Pod.

## Remove it

1. On `w1`, move the file out of the folder (moving keeps a copy; deleting works too):

   ```bash
   sudo mv /etc/kubernetes/manifests/static-web.yaml /root/static-web.yaml
   ```

2. On `cp1`:

   ```bash
   kubectl get pods
   ```

   Within a minute `static-web-w1` is gone, and it doesn't come back.

**Check your work**

- While the file was in `/etc/kubernetes/manifests` on `w1`, `kubectl get pod static-web-w1` showed `Running` and came back after `kubectl delete`.
- Changing the image in the file changed the Pod's image.
- After the file was moved out, `kubectl get pods` no longer lists `static-web-w1`.

**Clean up**

Make sure no manifest is left in the folder on `w1`:

```bash
ls /etc/kubernetes/manifests
sudo rm -f /root/static-web.yaml
```

`ls` prints nothing. Keep the cluster for the next section.
