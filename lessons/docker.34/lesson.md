# Capstone review: a reference solution, common mistakes and a rubric

You have containerized a whole application: a web front end, an API, a background worker, PostgreSQL and Redis. It builds, it starts and the pages load. Is it ready for production? "It works on my machine" is not an answer. A short rubric, checked the same way every time, is. Pilots use a checklist before every flight for the same reason: memory fails under pressure, and a list does not.

## The brief in one screen

Five services, built and shipped like a real product:

- **web**: an nginx front end serving static files and passing `/api/` to the API;
- **api**: a Python web API that reads products from PostgreSQL and caches in Redis;
- **worker**: a background process that takes jobs from a Redis queue;
- **db**: PostgreSQL with a named volume;
- **cache**: Redis.

The images are built by multi-stage Dockerfiles, hardened, scanned, pushed by a CI pipeline to a registry and deployed to a server through a Docker context, with a tested backup and a practised rollback.

## A reference layout

```
.
├── api/           Dockerfile, .dockerignore, app code, tests
├── worker/        Dockerfile, .dockerignore, worker code
├── web/           Dockerfile, nginx.conf, static files
├── compose.yaml            production shape: images, healthchecks, volumes, secrets
├── compose.override.yaml   development only: build, bind mounts, watch
├── secrets/                local secret files, listed in .gitignore
└── .github/workflows/image.yml   build, test, scan, push
```

Each piece has one job. The base `compose.yaml` describes production and pulls images by tag; the override adds what only development needs; secrets never enter Git or an image.

## The rubric

| Check | How you prove it |
|---|---|
| Builds reproducibly | Pinned base image tags, a lock file or pinned dependencies, `.dockerignore`, no `latest` |
| Small images | Multi-stage builds, slim or distroless bases, no build tools or package caches in the final stage |
| Non-root and read-only | `USER` in every Dockerfile; `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges` in Compose |
| No secrets in layers | `docker history` and `docker inspect` show no passwords; secrets come from Compose secrets or `_FILE` variables |
| Health-based start order | Every service has a healthcheck; `depends_on` uses `condition: service_healthy` |
| Data survives | Named volumes; `docker compose down` and `up` keep the data; a backup restores |
| Scans are gated | CI fails on HIGH and CRITICAL findings that have a fix |
| Tags and digests | Version tags from CI; deployments name a tag or digest, never `latest` |
| Rollback works | Redeploying the previous tag brings the previous version back, and you have done it once |

Score each line as met, partly met or not met. A line you cannot prove with a command does not count as met.

## Common mistakes, before and after

**1. `latest` in production.** `image: shop-api:latest` gives a rollback nothing to name. Use `image: ghcr.io/my-org/shop-api:${API_TAG:?}` and record each deployed tag.

**2. Secrets in `ENV`.** `ENV DB_PASSWORD=...` in a Dockerfile is stored in the image forever. Use a Compose secret and `POSTGRES_PASSWORD_FILE: /run/secrets/db_password`.

**3. Package caches left in layers.** Running `apt-get update` and `apt-get install` in separate `RUN` lines, with no clean-up, leaves the package lists in the image. Combine them and remove `/var/lib/apt/lists/*` in the same `RUN`, or use `pip install --no-cache-dir`.

**4. The app bound to `127.0.0.1`.** Inside a container, `127.0.0.1` means "only this container", so nothing else can connect. Bind the server to `0.0.0.0`.

**5. No healthcheck, or `depends_on` without a condition.** The API starts before PostgreSQL accepts connections and crashes on its first query. Add a `pg_isready` healthcheck and `condition: service_healthy`.

Two more come up often: running `docker compose down -v` out of habit, which deletes the database volume, and mounting the Docker socket into a container that does not truly need it.

## Self-review commands

```bash
docker compose config                       # the final, merged configuration
docker history --no-trunc shop-api:1.0      # every layer and the command that made it
docker inspect shop-api:1.0 --format '{{.Config.User}} {{json .Config.Env}}'
docker image ls                             # sizes side by side
docker compose ps                           # state and health of every service
```

And the scan that your pipeline runs, run once by hand:

```bash
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
  ghcr.io/aquasecurity/trivy:0.77.0 image \
  --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 shop-api:1.0
```

`docker compose config` catches wrong variable values and merge surprises. `docker history` shows secrets and caches that slipped into layers. `docker inspect` shows the user and the environment. Together they take a few minutes and find most problems before a reviewer does.

## Where to go next

- **Kubernetes**: run the same images across many machines, with scheduling, self-healing and rolling updates.
- **Cloud container services**: Amazon ECS, Azure Container Apps or Google Cloud Run, when you want the scaling without running the cluster.
- **Platform engineering**: turning everything here into golden paths, templates and pipelines that other teams reuse.

## Try it

1. Pick any Compose project you have and run `docker compose config`. Read the merged result line by line.
2. For each image it builds, run `docker history --no-trunc <image>` and look for passwords, tokens or package caches.
3. Run `docker inspect <image> --format '{{.Config.User}}'`. An empty result means the image runs as root.
4. Score the project against the rubric table, and fix the first line that is not met.
5. Nothing to clean up: these commands only read.

## Common mistakes

- Treating "it starts" as "it is ready": the rubric checks how it fails, recovers and rolls back.
- Marking a rubric line as met without a command or a test that proves it.
- Fixing everything at once instead of one rubric line at a time, re-checking after each.

## Key terms

- **Rubric**: a fixed list of checks, each with a way to prove it.
- **Reproducible build**: the same inputs produce the same image, because versions are pinned.
- **Health-based start order**: services start only when their dependencies report healthy.
- **Digest**: an image's content hash; a deployment that names it can never drift.
- **Self-review**: checking your own work with `docker compose config`, `docker history`, `docker inspect` and a scan before anyone else does.
