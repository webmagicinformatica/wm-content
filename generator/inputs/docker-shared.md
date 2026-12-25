# Shared Docker lessons (OC5: Docker: Zero to Pro, old course rebuild, 25 Dec 2026)

Docker: Zero to Pro (`docker-zero-to-pro`, wm-lms TRACKER OC5) was rebuilt the new way on 25 Dec 2026. Its lessons are
the shared `docker.*` family so other courses (Kubernetes, DevOps, CI/CD, cloud and AI courses) can list them instead of
writing their own (one lesson, one video, many courses: README "One lesson, many courses").

**Rule:** before writing a new Docker lesson, look here and in `lessons/` on `main`. If a key fits, list it in your course
instead of writing a new one. If you need a shared Docker lesson that isn't here, take the next free number, add a row
here in the same pull request, and merge it to `main` early. Shared lessons are course-neutral: no course name, no
"in this course", no "in the lab"; exam traps go in the reading text's "Exam tips".

| Family | Owner (writes it) | Scope |
|---|---|---|
| `docker.*` | OC5 Docker: Zero to Pro | the Docker CLI and Engine, Dockerfiles and BuildKit, registries, networking and storage, Compose, configuration and secrets, data, security, production habits, CI/CD and deployment |
| `core-containers.*` | library | container concepts (reused as written: `.01`, `.02`, `.03`, `.06`, `.07`) |

`docker.32` ("Docker in CI with GitHub Actions: Build, Test, Scan, Push to GHCR + Caching") keeps the title and LMS
lesson id of the old shared lesson that GitHub Actions (GH-200), DevSecOps and CI/CD also link through `reuse_from`.

**Facts checked on 25 Dec 2026:** Docker Engine 29.10.2, Compose v5.8.1, Buildx 0.39, Docker Desktop 4.96; Docker Hub
pulls 100 per 6 h anonymous, 200 signed in (Personal); Docker Hardened Images free (DHI Community, Apache 2.0) since
Dec 2025; docker/build-push-action v7, setup-buildx-action v4, login-action v4.

| Key | Title | Status |
|---|---|---|
| `docker.01` | Installing Docker in 2026: Docker Desktop, Docker Engine or a Codespace | written |
| `docker.02` | docker run in depth: images, tags, detached mode, ports, names and environment | written |
| `docker.03` | The container lifecycle: create, start, stop, kill, restart policies and exit codes | written |
| `docker.04` | Looking inside a container: logs, exec, inspect, top and stats | written |
| `docker.05` | Limits and clean-up: memory, CPU, disk usage and prune | written |
| `docker.06` | Your first Dockerfile: FROM, WORKDIR, COPY, RUN and CMD | written |
| `docker.07` | Fast builds: layer cache, instruction order and .dockerignore | written |
| `docker.08` | CMD vs ENTRYPOINT, ARG vs ENV, EXPOSE and HEALTHCHECK | written |
| `docker.09` | Container registries: Docker Hub, GitHub Container Registry and the latest trap | written |
| `docker.10` | Pushing and pulling safely: tokens, private images and digest pins | written |
| `docker.11` | Docker networking: bridge, host and none, and publishing ports | written |
| `docker.12` | User-defined networks: container DNS and talking by name | written |
| `docker.13` | Why containers forget: the writable layer | written |
| `docker.14` | Volumes, bind mounts and tmpfs: which one when | written |
| `docker.15` | Why Docker Compose: from five docker run commands to one compose.yaml | written |
| `docker.16` | Writing compose.yaml: services, networks, volumes and healthy dependencies | written |
| `docker.17` | The Compose workflow: up, down, logs, exec, scaling and profiles | written |
| `docker.18` | Compose for development: override files, bind mounts and compose watch | written |
| `docker.19` | Configuration with environment variables: -e, env files and one image for every environment | written |
| `docker.20` | Secrets done right: build secrets and Compose secrets | written |
| `docker.21` | Multi-stage builds: build tools out, app in | written |
| `docker.22` | Choosing a base image: full, slim, Alpine, distroless, scratch and hardened images | written |
| `docker.23` | BuildKit and buildx: cache mounts, secret mounts, parallel stages and bake | written |
| `docker.24` | Databases in containers: init scripts, configuration and when not to | written |
| `docker.25` | Backups and restores: pg_dump, volume tarballs and moving data | written |
| `docker.26` | Image scanning and the supply chain: CVEs, Trivy, Docker Scout, SBOMs and signing | written |
| `docker.27` | The daemon and the host: the Docker socket risk, rootless mode and user namespaces | written |
| `docker.28` | Logging, health and restarts in production: log drivers, rotation and real health checks | written |
| `docker.29` | Resource limits in production: CPU throttling, OOM kills, PIDs and docker stats | written |
| `docker.30` | Debugging containers like a pro: docker debug, netshoot, nsenter and events | written |
| `docker.31` | Multi-platform images: amd64 and arm64 with buildx | written |
| `docker.32` | Docker in CI with GitHub Actions: Build, Test, Scan, Push to GHCR + Caching | written |
| `docker.33` | Deploying containers: Compose on a server, rollbacks and managed services | written |
| `docker.34` | Capstone review: a reference solution, common mistakes and a rubric | written |
