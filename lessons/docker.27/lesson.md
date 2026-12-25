# The daemon and the host: the Docker socket risk, rootless mode and user namespaces

A dashboard tool's README says: "mount `/var/run/docker.sock` so it can see your containers". It is one line in a Compose file, and thousands of setups do it. That line gives the dashboard, and anyone who breaks into it, full control of the host. Understanding why is the most important security lesson about Docker itself.

## The daemon runs as root

On a standard Linux install, the Docker daemon, `dockerd`, runs as **root**, because creating namespaces, cgroups, network interfaces and mounts needs root privileges. The `docker` command is only a client: it sends API requests to the daemon over the Unix socket `/var/run/docker.sock`.

Whoever can write to that socket can ask the daemon for anything, including a container like this:

```bash
docker run --rm -it --privileged --pid=host -v /:/host alpine chroot /host
```

That gives a root shell on the host's own filesystem. This is why adding a user to the `docker` group is effectively giving them root, and why the socket must be treated like a root password.

## Mounting the socket into a container

CI agents that build images, dashboards, reverse proxies that discover containers (Traefik is a common example) and update tools often ask for the socket:

```yaml
volumes:
  - /var/run/docker.sock:/var/run/docker.sock
```

Inside that container, any process can run the command above. If the tool has a vulnerability, the attacker does not get "a container"; they get the host. Mounting it read-only (`:ro`) does not help: it stops changes to the socket file, not API calls through it.

Safer options:

- **Avoid it.** Many tools have an alternative, such as file-based configuration for a proxy, or a build service that does not need the host's daemon.
- **A socket proxy.** A small proxy container holds the socket and allows only the API calls the tool needs, for example read-only listing of containers, and refuses the rest. The tool talks to the proxy over the network, never to the socket.
- **A separate daemon.** For CI builds, a dedicated build machine or a remote BuildKit builder keeps the production host's daemon out of reach.

## The same level of risk

Some other settings give a container the same power as the socket:

| Setting | Why it is dangerous |
|---|---|
| `--privileged` | All capabilities, all devices, no seccomp or AppArmor limits |
| `-v /:/host` or other host system paths | Read and write the host's files, including `/etc` |
| `--pid=host`, `--network=host` | Share the host's process list or network stack |
| `--cap-add SYS_ADMIN` | A capability that allows mounts and much more |

Treat each of these as "this container is the host", and allow it only with a clear reason.

## Rootless Docker

**Rootless mode** runs the daemon and the containers as an ordinary user, using user namespaces. Root inside a container is that user on the host. If a container escapes, the attacker gets an unprivileged account, not root.

You install it with Docker's `dockerd-rootless-setuptool.sh` and point your client at the user's own socket. It has limits to plan for:

- ports below 1024 cannot be published without extra host configuration;
- some storage drivers and network features behave differently or are unavailable;
- resource limits need cgroup v2 with systemd delegation.

Check the current rootless documentation for the exact list on your distribution.

## User namespace remapping

**userns-remap** is a middle path: the daemon still runs as root, but containers run in a user namespace, so UID 0 inside the container maps to an unprivileged range of UIDs on the host (from `/etc/subuid`). You turn it on in `/etc/docker/daemon.json`:

```json
{ "userns-remap": "default" }
```

`default` makes Docker create a `dockremap` user and use its range. After a restart, files written by a container's root appear on the host as a high, unprivileged UID. It is a daemon-wide setting, existing images and volumes may need their ownership fixed, and some options (such as `--privileged` or sharing the host's user namespace) conflict with it.

| | Rootless Docker | userns-remap |
|---|---|---|
| Daemon runs as | An ordinary user | root |
| Container root maps to | That user | An unprivileged UID range |
| Protects against | Container escape and daemon bugs | Container escape |
| Setup | Per user | One daemon setting |

## Other options

- **Docker Desktop Enhanced Container Isolation** (for Docker Business organizations) runs containers in user namespaces inside the Desktop VM and blocks socket mounts and other escapes by policy.
- **Podman** is a daemonless, rootless-first engine with a Docker-compatible command line. Each container runs as a child process of the user who started it.

## Try it

1. See who the daemon runs as: `ps -o user= -C dockerd`. It prints `root`.
2. See what a socket mount allows. This container has only the Docker client, but it lists every container on the host:
   ```bash
   docker run --rm -v /var/run/docker.sock:/var/run/docker.sock docker:cli docker ps
   ```
3. Notice that you never gave it permission to do anything else. It could start a privileged container just as easily.
4. Clean up: `docker image rm docker:cli`.

## Common mistakes

- Mounting the socket "read-only" and believing it is safe.
- Adding developers to the `docker` group on shared servers without realising it is root access.
- Using `--privileged` to fix a permission error instead of adding the one capability or device the container needs.
- Turning on userns-remap on a busy host without planning for volume ownership.

## Key terms

- **Docker socket**: the Unix socket where the daemon receives API calls; control of it is control of the host.
- **Socket proxy**: a container that exposes only selected Docker API calls to another tool.
- **Rootless mode**: the daemon and containers run as an ordinary user.
- **userns-remap**: maps root inside containers to an unprivileged UID range on the host.
- **Enhanced Container Isolation**: a Docker Desktop feature for companies that hardens containers by policy.
