# Lab: Apply AppArmor and seccomp to pods and trim a node

## Goal

Load an AppArmor profile that denies file writes on worker1 and apply it to a pod with `securityContext.appArmorProfile`. Add a custom seccomp profile that blocks a system call, run a pod with it, and check a `RuntimeDefault` pod's seccomp mode. Finish by finding and disabling an unneeded service that listens on a port on worker1.

## Where and cost

- **Where**: your two-node practice cluster. Profiles and the service are on worker1; kubectl runs on cp1.
- **Time**: about 40 minutes.
- **Cost**: free; it runs on your own computer.

## Before you start

- Both nodes are Ready. Ubuntu 24.04 has AppArmor turned on by default; check on worker1 with `sudo aa-status | head -3` (it reports the profiles loaded).
- Profiles live on the node that runs the pod, so every pod here is pinned to worker1 with a `nodeSelector`.
- On **worker1**, plant the service you will look for at the end. It pretends to be an old debug web server someone left running:

  ```bash
  sudo tee /etc/systemd/system/legacy-web.service > /dev/null <<'EOF'
  [Unit]
  Description=Legacy debug web server

  [Service]
  ExecStart=/usr/bin/python3 -m http.server 8888 --directory /tmp
  Restart=always

  [Install]
  WantedBy=multi-user.target
  EOF
  sudo systemctl daemon-reload
  sudo systemctl enable --now legacy-web
  ```

## Load an AppArmor profile on worker1

1. On **worker1**, write the profile. It allows file access in general but denies every write:

   ```bash
   sudo tee /etc/apparmor.d/k8s-deny-write > /dev/null <<'EOF'
   #include <tunables/global>

   profile k8s-deny-write flags=(attach_disconnected) {
     #include <abstractions/base>

     file,

     # Deny all file writes.
     deny /** w,
   }
   EOF
   ```

2. Load it and check it is in enforce mode. Keeping the file in `/etc/apparmor.d` means it loads again after a reboot.

   ```bash
   sudo apparmor_parser -r /etc/apparmor.d/k8s-deny-write
   sudo aa-status | grep k8s-deny-write
   ```

   The `grep` prints `k8s-deny-write` in the list of profiles in enforce mode.

## Run a pod with the AppArmor profile

3. On **cp1**, save this as `aa-pod.yaml` and apply it. The profile name in `localhostProfile` must match the name inside the profile, not the file name.

   ```yaml
   apiVersion: v1
   kind: Pod
   metadata:
     name: aa-pod
   spec:
     nodeSelector:
       kubernetes.io/hostname: worker1
     securityContext:
       appArmorProfile:
         type: Localhost
         localhostProfile: k8s-deny-write
     containers:
     - name: app
       image: busybox:1.36
       command: ["sleep", "3600"]
   ```

   ```bash
   kubectl apply -f aa-pod.yaml
   kubectl wait --for=condition=Ready pod/aa-pod --timeout=90s
   ```

   If the pod stays in `CreateContainerError`, the profile isn't loaded on the node it landed on; check step 2.

4. Check the profile and try to write:

   ```bash
   kubectl exec aa-pod -- cat /proc/1/attr/current
   kubectl exec aa-pod -- touch /tmp/test
   ```

   The first prints `k8s-deny-write (enforce)`. The second fails with `touch: /tmp/test: Permission denied`.

## Run a pod with a custom seccomp profile

5. On **worker1**, create the profile in the kubelet's seccomp folder. It allows every system call except `mkdir` and `mkdirat`, which return an error.

   ```bash
   sudo mkdir -p /var/lib/kubelet/seccomp/profiles
   sudo tee /var/lib/kubelet/seccomp/profiles/deny-mkdir.json > /dev/null <<'EOF'
   {
     "defaultAction": "SCMP_ACT_ALLOW",
     "syscalls": [
       {
         "names": ["mkdir", "mkdirat"],
         "action": "SCMP_ACT_ERRNO"
       }
     ]
   }
   EOF
   ```

   A real profile does the opposite (deny by default, allow a list), but a small block list makes the effect easy to see.

6. On **cp1**, save this as `sc-pod.yaml` and apply it. `localhostProfile` is a path relative to `/var/lib/kubelet/seccomp`.

   ```yaml
   apiVersion: v1
   kind: Pod
   metadata:
     name: sc-pod
   spec:
     nodeSelector:
       kubernetes.io/hostname: worker1
     securityContext:
       seccompProfile:
         type: Localhost
         localhostProfile: profiles/deny-mkdir.json
     containers:
     - name: app
       image: busybox:1.36
       command: ["sleep", "3600"]
   ```

   ```bash
   kubectl apply -f sc-pod.yaml
   kubectl wait --for=condition=Ready pod/sc-pod --timeout=90s
   kubectl exec sc-pod -- mkdir /tmp/newdir
   kubectl exec sc-pod -- touch /tmp/file
   ```

   `mkdir` fails with `Operation not permitted`; `touch` works, because only the two blocked calls are refused.

## Check RuntimeDefault

7. Save this as `rd-pod.yaml` and apply it. `RuntimeDefault` uses containerd's default seccomp profile, which blocks dangerous calls while letting normal programs run.

   ```yaml
   apiVersion: v1
   kind: Pod
   metadata:
     name: rd-pod
   spec:
     nodeSelector:
       kubernetes.io/hostname: worker1
     securityContext:
       seccompProfile:
         type: RuntimeDefault
     containers:
     - name: app
       image: busybox:1.36
       command: ["sleep", "3600"]
   ```

   ```bash
   kubectl apply -f rd-pod.yaml
   kubectl wait --for=condition=Ready pod/rd-pod --timeout=90s
   kubectl exec rd-pod -- grep Seccomp /proc/1/status
   ```

   It prints `Seccomp: 2`: mode 2 means a seccomp filter is applied. A pod with no seccomp setting shows `0` (unconfined) unless the kubelet's default is turned on.

## Find and disable the planted service

8. On **worker1**, list listening TCP ports with the program behind each:

   ```bash
   sudo ss -tlnp
   ```

   Among the expected ports (the kubelet on 10250, SSH on 22, Cilium's own ports) is `0.0.0.0:8888`, owned by `python3`.

9. Find which systemd unit runs that process. Replace `PID` with the pid from the `ss` output:

   ```bash
   ps -o pid,unit,cmd -p PID
   ```

   The unit column shows `legacy-web.service`. `systemctl status PID` gives the same answer.

10. Stop and disable it, then check the port is closed:

    ```bash
    sudo systemctl disable --now legacy-web
    systemctl is-enabled legacy-web
    sudo ss -tlnp | grep 8888
    ```

    `is-enabled` prints `disabled`, and the last command prints nothing. Disabling stops it coming back after a reboot; stopping alone would not.

## Check your work

- `kubectl exec aa-pod -- touch /tmp/test` fails with `Permission denied`.
- `kubectl exec sc-pod -- mkdir /tmp/newdir` fails with `Operation not permitted`.
- `kubectl exec rd-pod -- grep Seccomp /proc/1/status` shows `Seccomp: 2`.
- On worker1, `sudo ss -tlnp | grep 8888` prints nothing.

## Clean up

1. On cp1, delete the pods and files:

   ```bash
   kubectl delete pod aa-pod sc-pod rd-pod
   rm -f aa-pod.yaml sc-pod.yaml rd-pod.yaml
   ```

2. On worker1, remove the planted unit file:

   ```bash
   sudo rm /etc/systemd/system/legacy-web.service
   sudo systemctl daemon-reload
   ```

3. **Keep** the AppArmor profile and the seccomp profile on worker1; they are used again later.
