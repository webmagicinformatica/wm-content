# Least privilege on the node and less network exposure: users, sudo, ufw and cloud firewalls

An investigation after an incident finds that all six administrators log in to nodes as the same `ubuntu` user with one shared SSH key, that the key is also on a build server, and that every node's cloud role can read every storage bucket in the account. The attacker didn't need anything clever. The node's identity and access were simply far wider than its job.

## Least-privilege identity on the node

People who log in to nodes:

- Give each person a **named account**, so logs show who did what. No shared logins.
- Use **SSH keys**, not passwords: in `/etc/ssh/sshd_config` set `PasswordAuthentication no` and `PermitRootLogin no`, then `systemctl reload ssh` (the unit is `sshd` on some distributions).
- Grant root access through **sudo rules** in `/etc/sudoers.d/`, edited with `visudo -f`, for the people who need it. Prefer specific commands over `ALL` where practical, and avoid `NOPASSWD` for people.
- Remove accounts when people leave, and review `getent group sudo` (or `wheel`) regularly.
- Better still, reduce logins altogether: most node work can be done through Kubernetes, and debug access through `kubectl debug node/...` is audited by the API server.

Processes on the node:

- System services should run as their own users with `nologin` shells.
- Containers should not run as root, and should not mount the host's files (that is Pod Security's job).

## The node's cloud identity

On a cloud provider, each node has an identity: an AWS instance profile role, an Azure managed identity, or a Google Cloud service account. The kubelet and some add-ons (the CNI, storage drivers, the cloud controller) use it. Give it **only** the permissions those components need, typically pulling images from the registry and attaching volumes or network interfaces. Application permissions belong to the pods' own workload identities, not to the node. Combine this with blocking the metadata endpoint from pods, so pods can't borrow the node's identity at all.

## Minimizing network access

A node should accept connections only from the sources that need them:

| Port | Purpose | Allow from |
|---|---|---|
| 22 | SSH | Admin network or bastion only |
| 6443 | API server (control plane) | Admins, nodes, CI |
| 2379-2380 | etcd (control plane) | Control plane nodes only |
| 10250 | kubelet | Control plane nodes |
| 30000-32767 | NodePort Services | Only if you use them, from the load balancer |
| CNI ports | Pod networking between nodes | Other nodes |

On the host, `ufw` (Ubuntu) makes the rules readable:

```bash
ufw default deny incoming
ufw default allow outgoing
ufw allow from 10.0.0.0/24 to any port 22 proto tcp
ufw allow from 10.0.0.0/24 to any port 10250 proto tcp
ufw enable
ufw status numbered
```

Add rules before `ufw enable` so you don't lock yourself out of SSH, and check your CNI plugin's documentation for the ports it needs between nodes (for Cilium, health checks and VXLAN or Geneve tunnelling). In the cloud, use security groups or network firewall rules as the outer layer, and keep the API server off the public internet where you can.

## Workloads that open node ports

Some pod settings open ports on the node itself:

- `hostNetwork: true` puts the pod in the node's network namespace; everything it listens on is a node port.
- `hostPort` maps a container port straight onto the node.
- `NodePort` Services open a port on every node.

The baseline Pod Security profile forbids `hostNetwork` and restricts `hostPort`; keep both for system components that truly need them.

## A worked example

On `worker1`, `ufw status` shows `inactive` and `ss -tlnp` shows SSH, the kubelet and a NodePort. You add allow rules for SSH from the admin subnet, the kubelet from the control plane's address, and the CNI's ports from the node subnet, set `default deny incoming`, enable ufw, and test: SSH still works from the admin subnet, `kubectl logs` and `kubectl exec` still work (they reach the kubelet from the API server), and a scan from elsewhere finds nothing open.

## Try it

1. On a test node, read `/etc/ssh/sshd_config` and check `PermitRootLogin` and `PasswordAuthentication`.
2. List members of the sudo group with `getent group sudo`.
3. With a second terminal still logged in, add a ufw rule for SSH from your address, set default deny incoming, enable ufw and confirm you can still log in.
4. Clean up: `ufw disable` and `ufw reset` if this was only practice.

## Exam tips

- Read exactly which users, groups or ports a task names; change only those.
- `ufw` rules are evaluated in order; `ufw status numbered` and `ufw delete <n>` let you fix mistakes.
- Keep a second session open when you change SSH or firewall settings.
- Check pods for `hostNetwork`, `hostPort` and `hostPID` when a task asks what exposes a node.

## Key terms

- **Least privilege**: giving each identity only the access its job needs.
- **sudoers**: the rules for who may run what as root, in `/etc/sudoers` and `/etc/sudoers.d/`.
- **ufw**: Uncomplicated Firewall, a front end for the Linux firewall.
- **Node identity**: the cloud identity attached to a node VM.
