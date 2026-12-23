# Lab: Run kube-bench and fix the control plane and kubelet findings

## Goal

Run the CIS Kubernetes Benchmark checks with kube-bench on both nodes, break two settings on purpose (the kubelet's anonymous authentication and the API server's profiling), find them as FAIL lines, fix each one in the right file, and confirm they pass while the cluster stays healthy.

## Where and cost

- **Where**: your two-node practice cluster. kubectl commands run on cp1; one change is made on worker1.
- **Time**: about 40 minutes.
- **Cost**: free; it runs on your own computer.

## Before you start

- The cluster is running and both nodes are Ready.
- You edit a static pod manifest. A typo stops the API server, so take a Multipass snapshot first if you have not got a recent one (stop both VMs, `multipass snapshot --name pre-bench cp1`, the same for worker1, then start them).
- Always back up a file before editing it, and keep the backup **outside** `/etc/kubernetes/manifests`: the kubelet runs every manifest in that folder.
- On **both nodes**, point `crictl` at containerd once, so you can watch containers restart:

  ```bash
  echo 'runtime-endpoint: unix:///run/containerd/containerd.sock' | sudo tee /etc/crictl.yaml
  ```

## Run kube-bench on both nodes

1. On cp1, run the kube-bench jobs from the project's repository. The master job runs on the control plane node; the node job runs on worker1.

   ```bash
   kubectl apply -f https://raw.githubusercontent.com/aquasecurity/kube-bench/main/job-master.yaml
   kubectl apply -f https://raw.githubusercontent.com/aquasecurity/kube-bench/main/job-node.yaml
   kubectl wait --for=condition=Complete job/kube-bench-master job/kube-bench-node --timeout=180s
   ```

2. Save the reports and look at the summaries at the end of each:

   ```bash
   kubectl logs job/kube-bench-master > master-before.txt
   kubectl logs job/kube-bench-node > node-before.txt
   tail -8 master-before.txt
   tail -8 node-before.txt
   ```

   Each report lists checks as `[PASS]`, `[FAIL]`, `[WARN]` or `[INFO]`, followed by remediation text and a count of each. A fresh kubeadm cluster already has some FAIL and WARN lines; that is normal. If kube-bench says it cannot map your Kubernetes version to a benchmark, check the kube-bench documentation for the `--benchmark` option.

3. Find the two checks this lab is about:

   ```bash
   grep -i "profiling" master-before.txt
   grep -i "anonymous-auth" node-before.txt
   ```

   The profiling check under the API server section probably already says `FAIL`: the API server's default is profiling on, and kubeadm doesn't change it. The kubelet's anonymous-auth check says `PASS`, because kubeadm turns anonymous access off in the kubelet's config file. You may also see profiling checks for the controller manager and scheduler; they are separate findings in their own manifests.

## Break two settings on purpose

4. On **worker1** (`multipass shell worker1`), back up the kubelet config and turn anonymous access on:

   ```bash
   sudo cp /var/lib/kubelet/config.yaml /root/kubelet-config.yaml.bak
   sudo sed -i '/anonymous:/{n;s/enabled: false/enabled: true/}' /var/lib/kubelet/config.yaml
   sudo grep -A1 "anonymous:" /var/lib/kubelet/config.yaml
   sudo systemctl restart kubelet
   ```

   The `grep` shows `enabled: true` under `anonymous:`.

5. On **cp1**, back up the API server manifest and make profiling explicit, so you can see exactly what changes:

   ```bash
   sudo cp /etc/kubernetes/manifests/kube-apiserver.yaml /root/kube-apiserver.yaml.bak
   sudo sed -i '/--profiling=/d' /etc/kubernetes/manifests/kube-apiserver.yaml
   sudo sed -i 's/^\(\s*\)- kube-apiserver$/&\n\1- --profiling=true/' /etc/kubernetes/manifests/kube-apiserver.yaml
   sudo grep -n -- "--profiling" /etc/kubernetes/manifests/kube-apiserver.yaml
   ```

   The `grep` shows one line, `- --profiling=true`, just under `- kube-apiserver`. The kubelet restarts the API server within a minute; kubectl may fail with `connection refused` while it does.

## Find the FAIL lines

6. Run kube-bench again. Jobs run once, so delete them and apply them again:

   ```bash
   kubectl delete job kube-bench-master kube-bench-node
   kubectl apply -f https://raw.githubusercontent.com/aquasecurity/kube-bench/main/job-master.yaml
   kubectl apply -f https://raw.githubusercontent.com/aquasecurity/kube-bench/main/job-node.yaml
   kubectl wait --for=condition=Complete job/kube-bench-master job/kube-bench-node --timeout=180s
   kubectl logs job/kube-bench-master > master-broken.txt
   kubectl logs job/kube-bench-node > node-broken.txt
   grep -i "FAIL.*profiling" master-broken.txt
   grep -i "FAIL.*anonymous-auth" node-broken.txt
   ```

   Both `grep` commands print a FAIL line. Read the matching remediation text further down each report: it names the file and the setting to change.

## Fix each finding

7. On **cp1**, set API server profiling to false and watch the static pod restart:

   ```bash
   sudo sed -i 's/--profiling=true/--profiling=false/' /etc/kubernetes/manifests/kube-apiserver.yaml
   sudo grep -n -- "--profiling" /etc/kubernetes/manifests/kube-apiserver.yaml
   watch -n 2 sudo crictl ps --name kube-apiserver
   ```

   Within a minute the container's age resets to a few seconds and its state is `Running`. Press Ctrl+C to leave `watch`. If it doesn't come back, compare the manifest with your backup (`sudo diff /root/kube-apiserver.yaml.bak /etc/kubernetes/manifests/kube-apiserver.yaml`) and look at `sudo crictl ps -a --name kube-apiserver` and `sudo journalctl -u kubelet -n 50`.

8. On **worker1**, turn the kubelet's anonymous access off and restart the kubelet. The kubelet is not a static pod; it reads this file only when it starts.

   ```bash
   sudo sed -i '/anonymous:/{n;s/enabled: true/enabled: false/}' /var/lib/kubelet/config.yaml
   sudo grep -A1 "anonymous:" /var/lib/kubelet/config.yaml
   sudo systemctl restart kubelet
   systemctl is-active kubelet
   ```

   The `grep` shows `enabled: false` and the last command prints `active`.

## Re-run the checks

9. On cp1, run kube-bench a third time and check the two findings:

   ```bash
   kubectl delete job kube-bench-master kube-bench-node
   kubectl apply -f https://raw.githubusercontent.com/aquasecurity/kube-bench/main/job-master.yaml
   kubectl apply -f https://raw.githubusercontent.com/aquasecurity/kube-bench/main/job-node.yaml
   kubectl wait --for=condition=Complete job/kube-bench-master job/kube-bench-node --timeout=180s
   kubectl logs job/kube-bench-master | grep -i "profiling"
   kubectl logs job/kube-bench-node | grep -i "anonymous-auth"
   ```

   The API server's profiling line and the kubelet's anonymous-auth line both show `[PASS]`. The controller manager and scheduler profiling lines still fail; fixing them is the same change in their own manifests, if you want the practice.

10. Check the cluster is healthy:

    ```bash
    kubectl get nodes
    kubectl get --raw='/readyz?verbose' | tail -1
    ```

    Both nodes are `Ready`, and the last line is `readyz check passed`.

## Check your work

- kube-bench shows `[PASS]` for the API server's profiling check and the kubelet's anonymous-auth check.
- `kubectl get nodes` shows both nodes `Ready`.
- `kubectl get --raw='/readyz?verbose'` ends with `readyz check passed`.

## Clean up

Delete the jobs and the saved reports. Keep the fixed settings and the backups in `/root` on each node.

```bash
kubectl delete job kube-bench-master kube-bench-node
rm -f master-before.txt node-before.txt master-broken.txt node-broken.txt
```
