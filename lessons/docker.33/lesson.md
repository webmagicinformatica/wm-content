# Deploying containers: Compose on a server, rollbacks and managed services

Your images are built, tested and sitting in a registry. Now they have to run somewhere real, and the first release is the easy part. The real test is the evening a new version breaks checkout and you need the old one back in under a minute. A simple, repeatable deployment with a rollback you have practised is worth more than a complicated platform you don't understand yet.

## The simplest production setup

For many small applications, production is one Linux server with Docker Engine and a Compose file:

- the server pulls **versioned images from a registry**; it never builds them;
- `compose.yaml` lists the services, with image tags (or digests) taken from environment variables;
- `docker compose up -d` starts or updates everything.

```yaml
services:
  api:
    image: ghcr.io/my-org/shop-api:${API_TAG:?set API_TAG}
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]
      interval: 10s
```

`${API_TAG:?set API_TAG}` makes Compose stop with an error if the variable is missing, so you can never deploy "whatever `latest` is today" by accident. Keep the deployed tag in a small `.env` file on the server, or in your deployment script, so you always know what is running.

## Docker contexts: one client, many engines

A **Docker context** stores where the `docker` command sends its API calls. The default context is your local engine. Create one for a server over SSH:

```bash
docker context create prod --docker "host=ssh://deploy@203.0.113.10"
docker --context prod ps
```

Now every command, including `docker compose`, can run against the server from your laptop or a CI job, using your normal SSH key. A context is a TV remote that can switch between rooms. `docker context use prod` makes it the default until you switch back with `docker context use default`; passing `--context` on each command is safer, because you can't forget which room you're in.

## Deploying and checking

```bash
export API_TAG=1.5.0
docker --context prod compose pull
docker --context prod compose up -d
docker --context prod compose ps
```

`pull` downloads the new images first, so the switch-over is short. `up -d` recreates only the services whose configuration or image changed. `ps` shows each service's state and health. Then check the application itself, for example a `/version` endpoint or a smoke test.

## Rolling back

Because the server only runs images from the registry, a rollback is a redeploy of the previous tag:

```bash
export API_TAG=1.4.2
docker --context prod compose up -d
```

The old image is usually still on the server, so this takes seconds. Two habits make it reliable:

- **Keep the previous tag** (or better, its **digest**, such as `@sha256:...`, which can never move) next to the current one, in your `.env` or deployment log.
- **Never rely on `latest`.** If production runs `latest`, "the previous version" has no name, and you cannot get back to it.

Database migrations need care: a rollback of the application must still work with the schema. Make migrations backwards-compatible (add columns before you use them, remove them a release later).

## A reverse proxy with TLS

Users should reach the server over HTTPS on ports 80 and 443, not on your application's port. A **reverse proxy** in the same Compose file receives the traffic, terminates **TLS** (the encryption behind HTTPS) and forwards requests to the right service:

- **Caddy** obtains and renews certificates automatically with a few lines of configuration.
- **Traefik** reads routing rules from container labels (be careful with its Docker socket mount).
- **nginx** is the classic choice, with certificates from Certbot or another tool.

Only the proxy publishes ports; the application services stay on an internal network.

## What the server still needs

Containers don't remove the work of running a server:

- **Updates**: operating system and Docker Engine security patches, on a schedule.
- **Backups**: database dumps copied off the host and tested.
- **Monitoring**: disk, memory, container health and restarts, with alerts.
- **Firewall rules**: only SSH (ideally from known addresses), 80 and 443 open.

## When one server is not enough

One server is a single point of failure, and it can only grow so far. When you need several machines, zero-downtime rollouts or automatic scaling, a **managed container service** runs your images for you: **Amazon ECS** on **AWS Fargate**, **Azure Container Apps** and **Google Cloud Run**. You give them an image and settings; they handle servers, scaling and rollouts. Beyond that sits an orchestrator such as **Kubernetes**, for many services across many machines.

## Try it

You need a second Docker engine. If you don't have a server, start one in a container. It needs `--privileged`, so do this only on a machine you control, such as a Codespace:

1. Start the engine and copy out the client certificates it generates:
   ```bash
   docker run -d --privileged --name engine2 -p 127.0.0.1:2376:2376 docker:dind
   until docker exec engine2 test -f /certs/client/key.pem; do sleep 1; done
   docker cp engine2:/certs/client ./engine2-certs
   ```
2. Create a context for it and ask who it is:
   ```bash
   docker context create engine2 --docker "host=tcp://127.0.0.1:2376,ca=$PWD/engine2-certs/ca.pem,cert=$PWD/engine2-certs/cert.pem,key=$PWD/engine2-certs/key.pem"
   docker --context engine2 info --format '{{.Name}}'
   ```
   It prints the container's short ID as the host name, not your machine's name.
3. Run `docker --context engine2 run -d --name hello nginx:alpine`, then compare `docker ps` with `docker --context engine2 ps`: the container exists only on the second engine.
4. Clean up: `docker context rm engine2 && docker rm -fv engine2 && rm -r engine2-certs`. The `-v` also removes the engine's anonymous volume, which holds everything it pulled.

A real server would use `ssh://` instead of a TCP port and certificates.

## Common mistakes

- Building images on the production server instead of pulling tested images from a registry.
- Deploying `latest`, which makes a rollback impossible to name.
- Forgetting which context is active after `docker context use prod`, and running a destructive command on the server.
- Publishing application ports to the internet instead of putting a reverse proxy with TLS in front.

## Key terms

- **Docker context**: a named target engine for the `docker` command, local or remote over SSH.
- **Rollback**: redeploying the previous known-good tag or digest.
- **Digest**: an image's content hash (`sha256:...`); unlike a tag, it can never point at something else.
- **Reverse proxy**: a server in front of your services that handles TLS and routes requests.
- **Managed container service**: a cloud service that runs your images without you managing servers.
