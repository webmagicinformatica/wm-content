# Lab: Fix five broken applications

**Goal**

Apply five workloads that each fail in a different way, find every cause with the standard troubleshooting order (get, describe, events, logs), write each cause down as the exam would ask, and fix them all. Then read a container's log file directly on its node, and find the Pod using the most memory.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 35 minutes.
- **Cost:** free.

**Before you start**

- All three nodes are `Ready` and metrics-server is installed (`kubectl top nodes` works).
- Work in a folder on `cp1`: `mkdir -p ~/lab12 && cd ~/lab12`.
- Try to find each cause yourself before reading the hints in the "Find the causes" part.

## Apply the broken workloads

Create the namespace first, so that replacing the workloads later never touches it:

```bash
kubectl create namespace broken
```

Save this as `broken.yaml`, then apply it:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: one-image
  namespace: broken
spec:
  replicas: 1
  selector:
    matchLabels: {app: one-image}
  template:
    metadata:
      labels: {app: one-image}
    spec:
      containers:
      - name: web
        image: nginx:1.27-doesnotexist
---
apiVersion: v1
kind: Pod
metadata:
  name: two-big
  namespace: broken
spec:
  containers:
  - name: app
    image: busybox:1.36
    args: ["sleep", "3600"]
    resources:
      requests:
        memory: 64Gi
---
apiVersion: v1
kind: Pod
metadata:
  name: three-exit
  namespace: broken
spec:
  containers:
  - name: app
    image: busybox:1.36
    command: ["sh", "-c", "echo reading /config/app.conf; cat /config/app.conf"]
---
apiVersion: v1
kind: Pod
metadata:
  name: four-memory
  namespace: broken
spec:
  containers:
  - name: stress
    image: python:3.13-alpine
    command: ["python3", "-c"]
    args: ["import time; data = b'x' * 150 * 1024 * 1024; time.sleep(86400)"]
    resources:
      requests:
        memory: 50Mi
      limits:
        memory: 100Mi
---
apiVersion: v1
kind: Pod
metadata:
  name: five-node
  namespace: broken
spec:
  nodeSelector:
    disktype: nvme
  containers:
  - name: app
    image: busybox:1.36
    args: ["sleep", "3600"]
```

```bash
kubectl apply -f broken.yaml
sleep 60
kubectl -n broken get pods
```

You see five problems: `ErrImagePull` or `ImagePullBackOff`, two `Pending`, `CrashLoopBackOff` (or `Error`), and `OOMKilled` (or `CrashLoopBackOff` after an OOM).

## Find the causes

Work through each with the same order: `get`, then `describe` and its Events, then logs.

1. **one-image:**

   ```bash
   kubectl -n broken describe pod -l app=one-image | tail -8
   ```

   The events say `Failed to pull image "nginx:1.27-doesnotexist"` and `not found`: the tag doesn't exist.

2. **two-big:**

   ```bash
   kubectl -n broken describe pod two-big | tail -4
   ```

   `FailedScheduling ... 0/3 nodes are available: ... Insufficient memory`: no node has 64Gi to offer the request.

3. **three-exit:** the container keeps restarting, so read the output of the run that crashed:

   ```bash
   kubectl -n broken logs three-exit --previous
   kubectl -n broken get pod three-exit -o jsonpath='{.status.containerStatuses[0].lastState.terminated.exitCode}{"\n"}'
   ```

   The log shows `cat: can't open '/config/app.conf': No such file or directory`, and the exit code is `1`. The container expects a file nobody provided. If `--previous` says `unable to retrieve container logs`, the latest run has only just exited: leave out `--previous` to read it.

4. **four-memory:**

   ```bash
   kubectl -n broken describe pod four-memory | grep -A5 'Last State'
   ```

   `Reason: OOMKilled` and `Exit Code: 137`: the process used more memory (150M) than its limit (100Mi), so the kernel killed it.

5. **five-node:**

   ```bash
   kubectl -n broken describe pod five-node | tail -4
   ```

   `0/3 nodes are available: ... didn't match Pod's node affinity/selector`: no node has the label `disktype=nvme`.

## Write the causes down

Exam tasks often ask you to write an answer to a file. Do the same:

```bash
sudo tee /root/answers.txt <<'EOF'
one-image: image tag nginx:1.27-doesnotexist does not exist
two-big: requests 64Gi memory, more than any node can offer
three-exit: container exits with code 1, /config/app.conf does not exist
four-memory: OOMKilled, uses 150M with a 100Mi memory limit
five-node: nodeSelector disktype=nvme matches no node
EOF
sudo cat /root/answers.txt
```

## Fix them

Most Pod fields can't be changed in place, so fix the manifest and replace the object. Edit `broken.yaml`:

- `one-image`: change the image to `nginx:1.27`.
- `two-big`: change the request to `memory: 64Mi`.
- `three-exit`: change the command to `["sh", "-c", "echo started; sleep 3600"]`.
- `four-memory`: raise the limit to `memory: 200Mi`.
- `five-node`: delete the two `nodeSelector` lines.

Then replace everything:

```bash
kubectl replace --force -f broken.yaml
sleep 30
kubectl -n broken get pods -o wide
```

`replace --force` deletes and recreates each object. All five are `Running` now. (The Deployment could also have been fixed with `kubectl set image`, which needs no recreate.)

## Read a log file on the node

1. Note the node that runs `three-exit` from the `-o wide` output, for example `w1`, and open a shell there (`multipass shell w1`).

2. Find its log file and read it:

   ```bash
   sudo ls /var/log/pods | grep three-exit
   sudo cat /var/log/pods/broken_three-exit_*/app/*.log
   ```

   Each line starts with a timestamp and `stdout F`, then the text `started`. The runtime wrote it there from the container's standard output.

3. Read the same output through the runtime:

   ```bash
   sudo crictl ps --name app
   sudo crictl logs <container-id>
   ```

   Use the CONTAINER ID of the row whose POD is `three-exit`. You see `started`. This is how you read logs when the API server is down.

## Find the heaviest Pod

Back on `cp1`:

```bash
kubectl top pods -A --sort-by=memory | head -3
kubectl top pods -A --sort-by=memory --no-headers | head -1 | awk '{print $2}' | sudo tee /root/top-pod.txt
```

The file holds one Pod name, the same as the first row of the first command. It's often `four-memory` (now using 150M) or a control plane Pod such as `kube-apiserver-cp1`.

**Check your work**

- `kubectl -n broken get pods` shows all five `Running`.
- `/root/answers.txt` names each cause.
- `/root/top-pod.txt` holds one Pod name that matches the first line of `kubectl top pods -A --sort-by=memory`.

**Clean up**

```bash
kubectl delete namespace broken
sudo rm -f /root/answers.txt /root/top-pod.txt
cd ~ && rm -rf ~/lab12
```
