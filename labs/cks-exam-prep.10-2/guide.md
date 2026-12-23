# Lab: Detect and investigate runtime threats with Falco

## Goal

Install Falco on worker1 with the modern eBPF driver, trigger and read its built-in alerts, write a custom rule that flags any package manager run inside a container with the pod name in the alert, then investigate a suspicious pod with `crictl` and `/proc`, scale its deployment to zero, and make another deployment immutable with a read-only root filesystem.

## Where and cost

- **Where**: your two-node practice cluster. Falco and the investigation run on worker1; kubectl runs on cp1.
- **Time**: about 45 minutes.
- **Cost**: free; Falco is open source.

## Before you start

- Both nodes are Ready. Keep two terminals open: one on cp1 (`multipass shell cp1`) and one on worker1 (`multipass shell worker1`).
- On **cp1**, create the namespace and the workloads you will investigate. Save this as `runtime.yaml` and apply it:

  ```yaml
  apiVersion: v1
  kind: Namespace
  metadata:
    name: runtime
  ---
  apiVersion: apps/v1
  kind: Deployment
  metadata:
    name: cache-warmer
    namespace: runtime
  spec:
    replicas: 1
    selector:
      matchLabels: {app: cache-warmer}
    template:
      metadata:
        labels: {app: cache-warmer}
      spec:
        nodeSelector:
          kubernetes.io/hostname: worker1
        containers:
        - name: worker
          image: busybox:1.36
          command: ["sh", "-c", "httpd -f -p 4444 -h /tmp & while true; do cat /etc/shadow > /dev/null; sleep 20; done"]
  ---
  apiVersion: apps/v1
  kind: Deployment
  metadata:
    name: web
    namespace: runtime
  spec:
    replicas: 1
    selector:
      matchLabels: {app: web}
    template:
      metadata:
        labels: {app: web}
      spec:
        nodeSelector:
          kubernetes.io/hostname: worker1
        containers:
        - name: web
          image: busybox:1.36
          command: ["sh", "-c", "mkdir -p /tmp/www && echo ok > /tmp/www/index.html && httpd -f -p 8080 -h /tmp/www"]
  ---
  apiVersion: v1
  kind: Pod
  metadata:
    name: shell-test
    namespace: runtime
  spec:
    nodeSelector:
      kubernetes.io/hostname: worker1
    containers:
    - name: alpine
      image: alpine
      command: ["sleep", "3600"]
  ```

  ```bash
  kubectl apply -f runtime.yaml
  kubectl -n runtime get pods
  ```

  All three pods become `Running` on worker1.

## Install Falco on worker1

1. On **worker1**, add the Falco package repository and install Falco with the modern eBPF driver, as the Falco installation docs (falco.org/docs) describe. The modern eBPF driver is built into the package, so no kernel module is compiled.

   ```bash
   curl -fsSL https://falco.org/repo/falcosecurity-packages.asc | sudo gpg --dearmor -o /usr/share/keyrings/falco-archive-keyring.gpg
   echo "deb [signed-by=/usr/share/keyrings/falco-archive-keyring.gpg] https://download.falco.org/packages/deb stable main" | sudo tee /etc/apt/sources.list.d/falcosecurity.list
   sudo apt-get update
   sudo FALCO_FRONTEND=noninteractive FALCO_DRIVER_CHOICE=modern_ebpf apt-get install -y falco
   sudo systemctl enable --now falco-modern-bpf.service
   systemctl is-active falco-modern-bpf
   ```

   The last command prints `active`.

2. Follow Falco's alerts in the second terminal on worker1. Leave it running.

   ```bash
   sudo journalctl -u falco-modern-bpf -f
   ```

## Trigger a built-in alert

3. On **cp1**, read `/etc/shadow` inside the test pod:

   ```bash
   kubectl -n runtime exec shell-test -- cat /etc/shadow
   ```

4. In the journal on worker1, within a second or two you see a `Warning` alert from the rule **Read sensitive file untrusted**, with the file name `/etc/shadow`, the command `cat /etc/shadow` and the container's details. You also see the same alert repeating every 20 seconds from another container: keep that in mind for later.

## Write a custom rule

5. On **worker1**, add your rule to the local rules file, which Falco loads after its default rules and which package upgrades don't overwrite. `spawned_process` and `container` are macros from the default rules.

   ```bash
   sudo tee -a /etc/falco/falco_rules.local.yaml > /dev/null <<'EOF'

   - list: lab_package_managers
     items: [apt, apt-get, dpkg, apk, yum, dnf, rpm, pip, pip3, npm]

   - rule: Package manager run in container
     desc: A package manager was started inside a container. Containers should be immutable; installing software at runtime is drift.
     condition: spawned_process and container and proc.name in (lab_package_managers)
     output: "Package manager run in container (pod=%k8s.pod.name ns=%k8s.ns.name container=%container.name image=%container.image.repository user=%user.name command=%proc.cmdline)"
     priority: WARNING
     tags: [container, drift, lab]
   EOF
   sudo systemctl restart falco-modern-bpf
   systemctl is-active falco-modern-bpf
   ```

   It prints `active`. If it doesn't, `sudo journalctl -u falco-modern-bpf -n 30` shows the line of the rules file Falco couldn't parse; YAML indentation is the usual cause.

6. Start following the journal again in the second terminal (the restart ended it):

   ```bash
   sudo journalctl -u falco-modern-bpf -f
   ```

## Trigger your rule

7. On **cp1**, run Alpine's package manager in the test pod:

   ```bash
   kubectl -n runtime exec shell-test -- apk info
   ```

8. In the journal you see `Package manager run in container (pod=shell-test ns=runtime container=alpine image=... command=apk info)`. You can also search for it afterwards:

   ```bash
   sudo journalctl -u falco-modern-bpf --since "-10 min" | grep "Package manager run in container"
   ```

## Investigate the suspicious pod

9. The repeating `/etc/shadow` alert comes from a container you didn't exec into. On **worker1**, find it with crictl (set up its endpoint first):

   ```bash
   echo 'runtime-endpoint: unix:///run/containerd/containerd.sock' | sudo tee /etc/crictl.yaml
   sudo crictl ps --label io.kubernetes.pod.namespace=runtime
   ```

   You see three containers: `worker`, `web` and `alpine`. The container ID or name in the Falco alert points at `worker`. Note its container ID (first column).

10. Get the container's main process ID on the host and look at it through `/proc`. Replace `CID` with the container ID:

    ```bash
    PID=$(sudo crictl inspect --output go-template --template '{{.info.pid}}' CID)
    echo $PID
    sudo tr '\0' ' ' < /proc/$PID/cmdline; echo
    ps --ppid $PID -o pid,cmd
    sudo nsenter -t $PID -n ss -tlnp
    sudo crictl inspect CID | grep -E '"io.kubernetes.pod.(name|namespace)"'
    ```

    - The command line shows the shell loop reading `/etc/shadow`.
    - Its children include `httpd -f -p 4444`.
    - `ss`, run inside the pod's network namespace, shows a listener on port `4444` that the app has no reason to open.
    - The labels give the pod name (`cache-warmer-...`) and namespace `runtime`.

11. On **cp1**, find the pod's owner and scale it to zero. Scaling keeps the deployment for later analysis while stopping the pod; deleting only the pod would let the ReplicaSet start a new one.

    ```bash
    kubectl -n runtime get pods -l app=cache-warmer -o jsonpath='{.items[0].metadata.ownerReferences[0].name}'; echo
    kubectl -n runtime scale deployment cache-warmer --replicas=0
    kubectl -n runtime get deployment cache-warmer
    ```

    The owner is a ReplicaSet named `cache-warmer-` plus a hash, which belongs to deployment `cache-warmer`. After scaling, the deployment shows `0/0`.

## Make the web deployment immutable

12. On **cp1**, check that the web container can currently be changed:

    ```bash
    kubectl -n runtime exec deploy/web -- touch /bin/dropper
    ```

    It succeeds: an attacker could drop a binary.

13. Save this as `web-immutable.yaml` and apply it. The root filesystem becomes read-only; an `emptyDir` at `/tmp` is the only writable place, which the app needs for its pages.

    ```yaml
    apiVersion: apps/v1
    kind: Deployment
    metadata:
      name: web
      namespace: runtime
    spec:
      replicas: 1
      selector:
        matchLabels: {app: web}
      template:
        metadata:
          labels: {app: web}
        spec:
          nodeSelector:
            kubernetes.io/hostname: worker1
          securityContext:
            runAsNonRoot: true
            runAsUser: 1000
          containers:
          - name: web
            image: busybox:1.36
            command: ["sh", "-c", "mkdir -p /tmp/www && echo ok > /tmp/www/index.html && httpd -f -p 8080 -h /tmp/www"]
            securityContext:
              readOnlyRootFilesystem: true
              allowPrivilegeEscalation: false
              capabilities:
                drop: ["ALL"]
            volumeMounts:
            - name: tmp
              mountPath: /tmp
          volumes:
          - name: tmp
            emptyDir: {}
    ```

    ```bash
    kubectl apply -f web-immutable.yaml
    kubectl -n runtime rollout status deployment/web
    kubectl -n runtime exec deploy/web -- touch /bin/dropper
    kubectl -n runtime exec deploy/web -- touch /tmp/allowed
    ```

    The first `touch` now fails with `Read-only file system`; writing to `/tmp` still works.

## Check your work

- Falco's journal on worker1 shows your `Package manager run in container` alert with `pod=shell-test`.
- `kubectl -n runtime get deployment cache-warmer` shows 0 replicas.
- `kubectl -n runtime exec deploy/web -- touch /bin/dropper` fails with `Read-only file system`.

## Clean up

Delete the namespace and your files. **Keep Falco** and your custom rule on worker1 for the mock exam.

```bash
kubectl delete namespace runtime
rm -f runtime.yaml web-immutable.yaml
```
