# Lab: Upgrade the cluster from v1.36 to v1.37

## Goal

Upgrade your kubeadm cluster by one minor version, from v1.36 to v1.37, the version the exam runs: first the control plane on cp1, then worker1, draining each node so workloads move safely. You finish with both nodes Ready on v1.37 and a test deployment still running.

## Where and cost

- **Where**: your two-node practice cluster. Each step says whether it runs on cp1 or worker1.
- **Time**: about 45 minutes.
- **Cost**: free; it runs on your own computer.

## Before you start

- Both nodes are Ready on v1.36.
- kubeadm upgrades one minor version at a time. Never skip a version, and upgrade the control plane before the workers.
- Take a snapshot before you start, from your own computer:

  ```bash
  multipass stop cp1 worker1
  multipass snapshot --name pre-upgrade cp1
  multipass snapshot --name pre-upgrade worker1
  multipass start cp1 worker1
  ```

- Check the Cilium documentation's compatibility page lists Kubernetes v1.37 for your Cilium version. If it doesn't, upgrade Cilium first as that page describes.
- On cp1, create a test deployment to watch during the upgrade:

  ```bash
  kubectl create deployment upgrade-test --image=nginx --replicas=2
  kubectl rollout status deployment/upgrade-test
  ```

## Check the current versions

1. On **cp1**, record where you start:

   ```bash
   kubectl get nodes
   kubeadm version -o short
   kubectl version
   ```

   Both nodes show a v1.36 version, and so do kubeadm and the API server.

2. Read the upgrade plan. With the v1.36 kubeadm it can only show patch releases inside v1.36; you need the v1.37 kubeadm to plan the minor upgrade, which comes next.

   ```bash
   sudo kubeadm upgrade plan
   ```

## Upgrade kubeadm on cp1 and apply the upgrade

3. On **cp1**, switch the package repository from v1.36 to v1.37. pkgs.k8s.io has one repository per minor version.

   ```bash
   sudo sed -i 's#/v1.36/#/v1.37/#' /etc/apt/sources.list.d/kubernetes.list
   cat /etc/apt/sources.list.d/kubernetes.list
   curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.37/deb/Release.key | sudo gpg --dearmor --yes -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg
   sudo apt-get update
   apt-cache madison kubeadm
   ```

   The file now points at `https://pkgs.k8s.io/core:/stable:/v1.37/deb/`, and `madison` lists v1.37 package versions, newest first.

4. Install the newest v1.37 kubeadm. The packages are held, so release the hold for the install and set it again:

   ```bash
   KVER=$(apt-cache madison kubeadm | awk 'NR==1{print $3}')
   echo $KVER
   sudo apt-mark unhold kubeadm
   sudo apt-get install -y kubeadm="$KVER"
   sudo apt-mark hold kubeadm
   kubeadm version -o short
   ```

   kubeadm now reports a v1.37 version.

5. Plan and apply the upgrade:

   ```bash
   sudo kubeadm upgrade plan
   sudo kubeadm upgrade apply -y $(kubeadm version -o short)
   ```

   The plan lists the control plane components moving from v1.36 to v1.37. The apply takes several minutes: it renews certificates, replaces the static pod manifests one by one and ends with `SUCCESS! Your cluster was upgraded` and a reminder to upgrade the kubelets. The API server restarts during this, so other kubectl commands may briefly fail.

## Drain cp1 and upgrade its kubelet and kubectl

6. Drain cp1 so nothing new is scheduled there and its pods (here, CoreDNS and other system pods) move away. DaemonSet pods such as Cilium stay.

   ```bash
   kubectl drain cp1 --ignore-daemonsets --delete-emptydir-data
   ```

   It ends with `node/cp1 drained`.

7. Upgrade the kubelet and kubectl to the same version and restart the kubelet:

   ```bash
   sudo apt-mark unhold kubelet kubectl
   sudo apt-get install -y kubelet="$KVER" kubectl="$KVER"
   sudo apt-mark hold kubelet kubectl
   sudo systemctl daemon-reload
   sudo systemctl restart kubelet
   ```

8. Uncordon cp1 and check it:

   ```bash
   kubectl uncordon cp1
   kubectl get nodes
   ```

   cp1 is `Ready` on v1.37 (give it a minute). worker1 still shows v1.36; one minor version of difference between the kubelet and the API server is supported.

## Upgrade worker1

9. On **worker1** (`multipass shell worker1`), switch the repository, install the v1.37 kubeadm and upgrade the node's configuration:

   ```bash
   sudo sed -i 's#/v1.36/#/v1.37/#' /etc/apt/sources.list.d/kubernetes.list
   curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.37/deb/Release.key | sudo gpg --dearmor --yes -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg
   sudo apt-get update
   KVER=$(apt-cache madison kubeadm | awk 'NR==1{print $3}')
   sudo apt-mark unhold kubeadm
   sudo apt-get install -y kubeadm="$KVER"
   sudo apt-mark hold kubeadm
   sudo kubeadm upgrade node
   ```

   `kubeadm upgrade node` ends with a message that the configuration for this node was upgraded. Keep this shell open: step 11 uses `$KVER` again.

10. On **cp1**, drain worker1. The test pods have nowhere else to go (cp1 has the control plane taint), so they show `Pending` until worker1 is back. In a real cluster you would have more workers.

    ```bash
    kubectl drain worker1 --ignore-daemonsets --delete-emptydir-data
    ```

11. On **worker1**, in the same shell, upgrade the kubelet and kubectl:

    ```bash
    sudo apt-mark unhold kubelet kubectl
    sudo apt-get install -y kubelet="$KVER" kubectl="$KVER"
    sudo apt-mark hold kubelet kubectl
    sudo systemctl daemon-reload
    sudo systemctl restart kubelet
    ```

    `systemctl status kubelet` shows it active again.

12. On **cp1**, uncordon worker1:

    ```bash
    kubectl uncordon worker1
    ```

## Check every node and workload

13. On **cp1**:

    ```bash
    kubectl get nodes
    kubectl get deployment upgrade-test
    kubectl get pods -A | grep -v Running
    cilium status
    ```

    Both nodes are `Ready` with a v1.37 version. `upgrade-test` shows `2/2` ready. The `grep` shows only the header line (and completed job pods, if any). `cilium status` is OK.

## Check your work

- `kubectl get nodes` shows cp1 and worker1 `Ready` on v1.37.
- The `upgrade-test` deployment's pods are `Running`.

## Clean up

Delete the test deployment, then take a fresh snapshot of the upgraded cluster from your own computer. Keep the `pre-upgrade` snapshot only if you want to repeat the upgrade; otherwise delete it to save disk space.

```bash
kubectl delete deployment upgrade-test
```

```bash
multipass stop cp1 worker1
multipass snapshot --name v137 cp1
multipass snapshot --name v137 worker1
multipass delete --purge cp1.pre-upgrade worker1.pre-upgrade
multipass start cp1 worker1
```
