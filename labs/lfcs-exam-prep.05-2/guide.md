# Lab: Run a web container that survives a reboot

**Goal**

On node2 you will install Podman, run an nginx container named `web` that serves your own page from `/srv/site` on host port 8080, and hand it to systemd with a Quadlet file so that it starts at every boot. Then you reboot node2 and reach the page from node1.

**Where and cost**

- **Environment:** your lab servers node1 and node2 (Ubuntu, Multipass on your computer).
- **Time:** about 15 minutes, most of it the image download.
- **Cost:** free. The nginx image comes from Docker Hub (`docker.io`) without an account.

**Before you start**

- node1 and node2 are running, and node1 can reach node2 by name (`ping -c1 node2` on node1 works), from the lab that built them.
- Open a root shell on node2:

  ```bash
  multipass shell node2
  sudo -i
  ```

## Install Podman and pull the image

1. Install Podman from Ubuntu's own repository:

   ```bash
   apt update
   apt install -y podman
   podman --version
   ```

   The last command prints `podman version` and a number.

2. Pull nginx by its fully qualified name, registry included:

   ```bash
   podman pull docker.io/library/nginx:latest
   podman images
   ```

   `podman images` lists `docker.io/library/nginx` with the tag `latest`. A short name such as `nginx` may make Podman ask which registry to use, so always give the full name.

## Run the container by hand

1. Create the web root and a page:

   ```bash
   mkdir -p /srv/site
   echo '<h1>Hello from node2</h1>' > /srv/site/index.html
   ```

2. Run the container. `-p 8080:80` publishes host port 8080 to port 80 in the container, and `-v` mounts `/srv/site` over nginx's web root, read-only. `:Z` relabels the folder on an SELinux host; on Ubuntu it does nothing, but keeping it makes the command work on Rocky Linux too:

   ```bash
   podman run -d --name web -p 8080:80 \
     -v /srv/site:/usr/share/nginx/html:ro,Z \
     docker.io/library/nginx:latest
   ```

   Podman prints the new container's long ID.

3. Check it:

   ```bash
   podman ps
   curl http://localhost:8080
   ```

   `podman ps` shows `web` with `0.0.0.0:8080->80/tcp`, and `curl` prints `<h1>Hello from node2</h1>`.

4. This container would not come back after a reboot: Podman has no daemon to restart it. Remove it so systemd can own a container with the same name:

   ```bash
   podman rm -f web
   ```

## Make it start at boot with Quadlet

1. Create the Quadlet file. systemd reads files in `/etc/containers/systemd/` and generates a service from each one, named after the file:

   ```bash
   mkdir -p /etc/containers/systemd
   cat > /etc/containers/systemd/web.container <<'EOF'
   [Unit]
   Description=nginx web container

   [Container]
   ContainerName=web
   Image=docker.io/library/nginx:latest
   PublishPort=8080:80
   Volume=/srv/site:/usr/share/nginx/html:ro,Z

   [Service]
   Restart=always

   [Install]
   WantedBy=multi-user.target
   EOF
   ```

2. Generate the service and start it:

   ```bash
   systemctl daemon-reload
   systemctl start web
   systemctl status web --no-pager
   ```

   `status` shows `Active: active (running)` and a `Loaded:` line pointing at `/run/systemd/generator/web.service`. If `web.service` is not found, check the file name and contents, then run `/usr/libexec/podman/quadlet -dryrun`, which prints the unit it would generate or the error in your file.

3. Check how it starts at boot:

   ```bash
   systemctl is-enabled web
   ```

   It prints `generated`. That is the boot-enabled state for a Quadlet unit: systemd rebuilds `web.service` from your file at every boot, and the `[Install]` section adds it to `multi-user.target`. Don't run `systemctl enable web`; it is refused for a generated unit. The file format is in `man podman-systemd.unit`.

4. Check the page again: `curl http://localhost:8080` prints your heading.

**Older method, for reference:** before Quadlet, you ran the container, then `podman generate systemd --new --name web --files`, copied the resulting `container-web.service` to `/etc/systemd/system/` and ran `systemctl enable --now container-web`. That command still works but is deprecated in favour of Quadlet; use it only on systems whose Podman has no Quadlet support.

## Reboot and test from node1

1. Reboot node2:

   ```bash
   reboot
   ```

2. Wait about a minute, then open a shell on node1 from your computer:

   ```bash
   multipass shell node1
   curl http://node2:8080
   ```

   It prints `<h1>Hello from node2</h1>`. If you get `Connection refused`, wait 30 seconds and try again; the container starts a few seconds after the network.

**Check your work**

- On node1: `curl http://node2:8080` returns your page after node2's reboot.
- On node2, as root: `systemctl is-enabled web` prints `generated` (the Quadlet form of enabled), `systemctl is-active web` prints `active`, and `podman ps` lists `web` with `0.0.0.0:8080->80/tcp`.

**Clean up**

**Keep the container**: the nftables lab and the load balancer lab reach this page on node2 port 8080. Type `exit` to leave each shell.

When you no longer need it, remove it on node2 as root. Stopping the service removes the container, because the generated unit runs it with `--rm`; deleting the Quadlet file is how you disable it:

```bash
systemctl stop web
rm /etc/containers/systemd/web.container
systemctl daemon-reload
podman rm -f web
podman rmi docker.io/library/nginx:latest
```

`podman rm -f web` may report that no such container exists, which is fine. Delete `/srv/site` too if you want.
