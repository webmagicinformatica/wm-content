# Lab: Least privilege on a node: sudo, unused accounts and a ufw firewall that keeps the cluster working

## Goal

Harden worker1 the way the System Hardening tasks ask. Find and remove an account that someone left with password-free sudo. Then close every inbound port on the node except the ones the cluster needs, with ufw. Check that the node stays Ready, and see what breaks when you block the kubelet's port.

## Where and cost

- **Where**: your two-node practice cluster. The hardening is on worker1; kubectl runs on cp1.
- **Time**: about 35 minutes.
- **Cost**: free; it runs on your own computer.

## Before you start

- Both nodes are Ready, and `cilium status` on cp1 shows `OK`.
- A firewall mistake can cut you off from the VM. Take a snapshot first, on your **own computer** (snapshots need a stopped VM):

  ```bash
  multipass stop worker1
  multipass snapshot --name pre-hardening worker1
  multipass start worker1
  ```

  If you lose access later, stop worker1 and run `multipass restore --destructive worker1.pre-hardening`.
- On **worker1** (`multipass shell worker1`), plant the account you'll look for. It plays a contractor who left months ago:

  ```bash
  sudo useradd -m -s /bin/bash olddev
  sudo usermod -aG sudo olddev
  echo 'olddev ALL=(ALL) NOPASSWD:ALL' | sudo tee /etc/sudoers.d/olddev > /dev/null
  sudo chmod 440 /etc/sudoers.d/olddev
  ```

- Watch the lesson "Least privilege on the node and less network exposure: users, sudo, ufw and cloud firewalls" first.

## Find who can become root

1. On **worker1**, list the accounts that can log in with a shell, and the members of the `sudo` group:

   ```bash
   awk -F: '$7 ~ /(bash|sh)$/ {print $1, $3, $7}' /etc/passwd
   getent group sudo
   ```

   You see `root`, `ubuntu` (the account Multipass logs you in as) and `olddev`. The `sudo` group lists `ubuntu,olddev`.

2. Find every rule that gives sudo without a password:

   ```bash
   sudo grep -rn 'NOPASSWD' /etc/sudoers /etc/sudoers.d/
   ```

   Two files match: `/etc/sudoers.d/90-cloud-init-users` for `ubuntu` (Multipass needs it, so leave it) and `/etc/sudoers.d/olddev`.

3. Check what `olddev` may do:

   ```bash
   sudo -l -U olddev
   ```

   The output lists `(ALL : ALL) ALL` (from the sudo group) and `(ALL) NOPASSWD: ALL` (from `/etc/sudoers.d/olddev`): anyone who gets this account is root, without even knowing its password.

## Remove the access

4. Take away sudo, lock the account and remove it. In a real incident you'd lock first, collect what you need, and delete later:

   ```bash
   sudo rm /etc/sudoers.d/olddev
   sudo gpasswd -d olddev sudo
   sudo usermod -L -s /usr/sbin/nologin olddev
   sudo -l -U olddev
   ```

   `gpasswd` prints `Removing user olddev from group sudo`. The last command says `User olddev is not allowed to run sudo on worker1.`

5. Delete the account and its home folder, then check:

   ```bash
   sudo userdel -r olddev
   getent passwd olddev || echo "olddev is gone"
   sudo visudo -c
   ```

   `userdel` may warn that the mail spool wasn't found; that's fine. `visudo -c` checks every sudoers file and reports `parsed OK` for each one.

## Firewall the node

6. List what listens on worker1 from outside, so you know what the firewall has to allow:

   ```bash
   sudo ss -tulpn | grep -v '127.0.0.1\|::1\|127.0.0.5[34]'
   ```

   Among the lines are `sshd` on 22, `kubelet` on 10250, `cilium-agent` on 4240 (its health checks) and the UDP port 8472 for Cilium's VXLAN tunnel. Some kubelet and Cilium ports listen only on 127.0.0.1 and don't need rules, and kube-proxy's 10256 is only for load-balancer health checks.

7. Set the defaults and the rules. Allow SSH **before** you enable ufw, or you'll lock yourself out of `multipass shell`. `default allow routed` keeps traffic to and from pods flowing through the node, because this firewall is about connections to the node itself:

   ```bash
   sudo ufw default deny incoming
   sudo ufw default allow outgoing
   sudo ufw default allow routed
   sudo ufw allow 22/tcp comment 'ssh'
   sudo ufw allow 10250/tcp comment 'kubelet API, from the control plane'
   sudo ufw allow 8472/udp comment 'Cilium VXLAN'
   sudo ufw allow 4240/tcp comment 'Cilium health'
   sudo ufw allow 30000:32767/tcp comment 'NodePort services'
   sudo ufw --force enable
   sudo ufw status numbered
   ```

   The status shows `Status: active` and the five rules, each for IPv4 and for `(v6)`. On this cluster the NodePort rule documents intent rather than filtering anything: Cilium's eBPF NodePort handling (turned on in the TLS and Ingress lab) answers NodePort traffic before ufw sees it. To filter NodePorts you'd use a Cilium host policy or a cloud firewall. In a production cluster you'd also limit the source, for example `sudo ufw allow from <cp1-ip> to any port 10250 proto tcp`, so only the control plane can reach the kubelet.

8. On **cp1**, check the cluster still works through the firewall:

   ```bash
   kubectl get nodes
   kubectl run fw-test --image=nginx:1.27 --overrides='{"spec":{"nodeName":"worker1"}}'
   kubectl wait --for=condition=Ready pod/fw-test --timeout=120s
   kubectl logs fw-test | tail -2
   kubectl exec fw-test -- nginx -v
   kubectl run fw-client --image=curlimages/curl:8.11.1 --rm -i --restart=Never --overrides='{"spec":{"nodeName":"cp1"}}' -- curl -s -o /dev/null -w '%{http_code}\n' http://$(kubectl get pod fw-test -o jsonpath='{.status.podIP}')
   cilium status | head -12
   ```

   Both nodes are `Ready`. `logs` and `exec` work, and so does the curl from a pod on cp1 to the pod on worker1, which prints `200`. `cilium status` still shows `OK`.

## Break it on purpose

9. On **worker1**, remove the kubelet rule:

   ```bash
   sudo ufw delete allow 10250/tcp
   ```

10. On **cp1**:

    ```bash
    kubectl logs fw-test --request-timeout=15s
    kubectl get nodes
    ```

    `kubectl logs` fails with an error that it couldn't reach `<worker1-ip>:10250` (a timeout, or `dial tcp ... i/o timeout`): the API server fetches logs, `exec` and `port-forward` straight from the kubelet. The node stays `Ready`, because the kubelet reports its status by connecting **out** to the API server. A node can look healthy while `kubectl logs` and `exec` fail, which is worth remembering in the exam.

11. Put the rule back on **worker1** and check again from cp1:

    ```bash
    sudo ufw allow 10250/tcp comment 'kubelet API, from the control plane'
    ```

    ```bash
    kubectl logs fw-test | tail -1
    ```

    The logs come back.

## Check your work

- `olddev` no longer exists, no sudoers file mentions it, and `visudo -c` passes.
- `sudo ufw status verbose` on worker1 shows `Status: active`, `Default: deny (incoming), allow (outgoing), allow (routed)` and rules for 22, 10250, 8472/udp, 4240 and 30000:32767.
- With the firewall on, the node was Ready and `logs`, `exec` and pod-to-pod traffic worked. Without the 10250 rule, `kubectl logs` failed while the node stayed Ready.

## Clean up

1. On **cp1**: `kubectl delete pod fw-test`.
2. On **worker1**, turn the firewall off so the later labs and the mock exam start from the cluster they expect:

   ```bash
   sudo ufw --force reset
   sudo ufw status
   ```

   `reset` disables ufw and deletes its rules (it keeps backup copies in `/etc/ufw`); the status shows `Status: inactive`.
3. On your own computer, delete the snapshot if you no longer need it: `multipass delete --purge worker1.pre-hardening`.

## Troubleshooting

- **`multipass shell worker1` hangs after `ufw enable`.** Port 22 isn't allowed. Stop worker1 and restore the snapshot (`multipass restore --destructive worker1.pre-hardening`), then repeat step 7 with the SSH rule first.
- **worker1 turns `NotReady` or pods on it can't reach cp1's pods.** Check `sudo ufw status verbose` shows `allow (routed)` and the 8472/udp rule. Run `sudo ufw disable` to get back to a working cluster, then compare your rules with step 7.
- **`cilium status` shows an error for health checks.** The 4240/tcp rule is missing.
- **`kubectl logs` still works after step 9.** ufw lets established connections continue, and the API server reuses its connection to the kubelet. Wait two minutes without running `logs` or `exec` against worker1, then try again.
