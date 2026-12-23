# Containers with Podman and Docker: run, ports, volumes and restart policies

A task says: "On node2, run an nginx container named `web` that serves the files in `/srv/site` on port 8080, and make sure it is running after a reboot." Starting the container takes one command. Getting the port, the folder and the reboot right is where marks are won or lost.

Think of an **image** as a recipe, a **container** as a dish cooked from it, and a **volume** as the plate you keep after the dish is gone: delete the container and the data in a mounted folder stays.

## Two engines, one command style

| | Docker | Podman |
|---|---|---|
| How it runs | a background daemon (`dockerd`) starts every container | no daemon; each container is a normal process |
| Root | usually through the daemon, which runs as root | root or **rootless** (as an ordinary user) |
| Install on Ubuntu | `sudo apt install docker.io` | `sudo apt install podman` |
| Install on RHEL family | Docker's own repository | `sudo dnf install podman` (in the distribution) |
| Boot behaviour | the daemon restarts containers by restart policy | systemd starts containers, with Quadlet files |

The commands are the same for both: `podman run` and `docker run` take the same main options. On RHEL-family systems, Podman is the engine the distribution supports.

## Images and registries

```bash
sudo podman pull docker.io/library/nginx:latest
sudo podman images
sudo podman rmi docker.io/library/nginx:latest
```

An image name has a **registry** (`docker.io`, `quay.io`), a path and a **tag** after the colon (`latest` if you leave it out). Docker assumes `docker.io` for a short name like `nginx`. Podman looks up short names in `/etc/containers/registries.conf`, and depending on that file it may ask which registry to use or fail. Always give Podman the fully qualified name.

## Running a container

```bash
sudo mkdir -p /srv/site
echo 'Hello from node2' | sudo tee /srv/site/index.html
sudo podman run -d --name web -p 8080:80 \
  -v /srv/site:/usr/share/nginx/html:ro,Z \
  -e TZ=UTC docker.io/library/nginx:latest
curl http://localhost:8080
```

- `-d` runs it in the background; `--name web` gives it a name you can use instead of its ID.
- `-p 8080:80` publishes a port: **host port first**, container port second. Traffic to port 8080 on the host reaches nginx on port 80 inside.
- `-v /srv/site:/usr/share/nginx/html` mounts a host folder into the container, again host first. `ro` makes it read-only inside.
- `Z` matters on SELinux hosts: it relabels the folder so the container may read it. Without it, nginx gets "permission denied" on RHEL-family systems even though the file permissions look fine. Use lower-case `z` for a folder that several containers share. On Ubuntu, which uses AppArmor, the option is harmless.
- `-e NAME=value` sets an environment variable inside the container.

## Managing containers

| Command | What it does |
|---|---|
| `podman ps -a` | lists all containers, including stopped ones |
| `podman logs -f web` | shows the container's output and follows it |
| `podman exec -it web sh` | opens a shell inside the running container |
| `podman stop web`, `podman start web` | stops and starts it again |
| `podman rm -f web` | removes it (stopping it first) |
| `podman inspect web` | prints every detail as JSON: mounts, ports, state |

To build your own image, write a `Containerfile` (Docker calls it a `Dockerfile`; both tools read either name):

```dockerfile
FROM docker.io/library/nginx:latest
COPY index.html /usr/share/nginx/html/index.html
```

Then run `sudo podman build -t mysite:1.0 .` in that folder and start it with `podman run ... mysite:1.0`.

## Surviving a reboot

**Docker:** start the container with `--restart=always` (or `unless-stopped`) and make sure the daemon starts at boot with `sudo systemctl enable --now docker`. At boot, the daemon starts the containers again.

**Podman:** there is no daemon, so let systemd run the container. The current way is a **Quadlet** file. For a root container, create `/etc/containers/systemd/web.container`:

```ini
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
```

Then remove any container you started by hand with the same name (`sudo podman rm -f web`), run `sudo systemctl daemon-reload`, and `sudo systemctl start web`. systemd generates `web.service` from the file at every boot, and the `[Install]` section makes it start at boot, so you don't run `systemctl enable`; `systemctl is-enabled web` reports `generated`. The format is in `man podman-systemd.unit`.

The older way, `podman generate systemd --new --name web --files`, writes a normal unit file that you copy to `/etc/systemd/system/` and enable. It is deprecated in favour of Quadlet but still found on older systems.

## Rootless containers and lingering

An ordinary user can run containers too. Their Quadlet files go in `~/.config/containers/systemd/`, with `WantedBy=default.target`, and they are managed with `systemctl --user`. A user's services only run while that user is logged in, unless you turn on **lingering**: `sudo loginctl enable-linger alice`. Without it, alice's containers stop when she logs out and don't start at boot. Rootless containers also cannot publish ports below 1024 by default.

## Try it

On an Ubuntu server:

1. `sudo apt install -y podman`, then `sudo podman pull docker.io/library/nginx:latest`.
2. Create `/srv/try/index.html` with any text.
3. `sudo podman run -d --name try -p 8090:80 -v /srv/try:/usr/share/nginx/html:ro,Z docker.io/library/nginx:latest`.
4. `curl http://localhost:8090`, then `sudo podman logs try` to see the request.
5. `sudo podman exec -it try sh -c 'ls /usr/share/nginx/html'`.
6. Clean up: `sudo podman rm -f try` and `sudo rm -r /srv/try`.

## Exam tips

- **[OD]** `-p` and `-v` are always host first, container second; check with `curl` on the host port.
- **[OD]** On an SELinux host, add `:Z` to bind mounts, or the container cannot read the folder.
- **[OD]** "Start at boot" with Podman means a Quadlet file (or a generated unit) and a check after `daemon-reload`; with Docker, `--restart=always` and an enabled `docker` service.
- **[OD]** For a rootless container that must survive a reboot, run `loginctl enable-linger USER`.
- **[OD]** `man podman-run` and `man podman-systemd.unit` hold the options you need.

## Key terms

- **Image**: a read-only template for containers, named registry/path:tag.
- **Container**: a running (or stopped) instance of an image.
- **Published port**: a host port forwarded to a port inside the container.
- **Quadlet**: Podman's way of describing a container in a systemd-style file that systemd turns into a service.
- **Lingering**: a setting that keeps a user's systemd services running without a login.
