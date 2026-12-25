"""The planned outline of Docker: Zero to Pro, rebuilt the new way (wm-lms TRACKER OC5, old course rebuild).

The old course (13 sections, 39 lessons that played YouTube videos) is rebuilt in place: same topic, audience and
roughly the same section and lesson order, written fresh in a Claude session (owner, 24 Dec: "Yeah, do it as quickly
as possible"; no API key) in the generator's formats and saved with tools/ingest_answers.py. Run once to write
courses/<slug>.yaml and the lesson and lab meta files (re-running keeps keys by title; written work is never retitled):

    python3 generator/inputs/outlines/docker-zero-to-pro.py

The docker.* lessons are shared library lessons (registry: generator/inputs/docker-shared.md), written
course-neutral so other courses can reuse them. core-containers.01/.02/.03/.06/.07 are reused as written.

docker.32 keeps the EXACT title, section title ("CI/CD with Docker") and lesson id of the old shared lesson that
GH-200, DevSecOps and CI/CD also link (reuse_from docker-zero-to-pro): the importer matches it by title, so those
courses keep their link and play its new video (renderer job written by hand for that lesson id, OC5-02).
Every other lesson title differs from the old ones, so the rebuild_published replace removes the old YouTube lessons.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "docker-zero-to-pro"

WHERE = ("a GitHub Codespace on your own private repository (docker-lab) with Docker Engine 29 and Docker Compose v5 "
         "(Docker-in-Docker), so every command runs for real with nothing to install on your computer")


def L(title, minutes, after, covers, show, *, kind="course", ref=None, analogy=""):
    item = {"ref": ref, "kind": kind, "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": []}
    if analogy:
        item["analogy"] = analogy
    return item


def N(ref, title, minutes, after, covers, show, analogy=""):
    """A new shared library lesson, written course-neutral so other courses can reuse it."""
    return L(title, minutes, after, covers, show, kind="new", ref=ref, analogy=analogy)


def R(ref, title):
    """A shared library lesson reused as written (it keeps its video, whose job must name no course: P10-41)."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": []}
    item.setdefault("after", meta["title"])
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=WHERE, ui="5%", env="codespaces"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


KEEP = ("Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing "
        "here costs money within the free monthly Codespaces allowance.")
CLEAN = "Remove the lab's containers, networks and volumes with the commands at the end of the guide. " + KEEP

S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Getting started",
    "lessons": [
        R("core-containers.01", "Why containers: 'works on my machine', containers vs VMs"),
        R("core-containers.02", "How containers work inside: images, namespaces and cgroups"),
        N("docker.01", "Installing Docker in 2026: Docker Desktop, Docker Engine or a Codespace", 7,
          "Choose and install the right Docker for your machine, check it works, and know the licence rules for Docker Desktop at work.",
          ["the parts you get: the docker CLI, the Docker Engine daemon (dockerd), containerd underneath, BuildKit with buildx, and the Compose plugin (docker compose, Compose v5)",
           "Docker Desktop for Windows and macOS: a small Linux VM (WSL 2 on Windows), a GUI, Docker Scout, docker debug, Kubernetes and extensions; free for personal use, education, open source and small businesses (fewer than 250 employees AND less than US$10 million revenue); larger companies need a paid subscription",
           "Docker Engine on Linux: install from Docker's apt or dnf repository (the get.docker.com script is for test machines), add yourself to the docker group or use rootless mode, and know that the docker group is root-equivalent",
           "the current versions in December 2026: Docker Engine 29.10, Compose v5.8, Buildx 0.39, Docker Desktop 4.96; Engine 29 uses the containerd image store by default",
           "a GitHub Codespace with the Docker-in-Docker dev container feature: Docker in the browser, nothing to install, a free monthly allowance on personal accounts",
           "checking the install: docker version (client and server), docker info, docker run hello-world and what each line of its output means",
           "alternatives in one line: Podman, Rancher Desktop, Colima and OrbStack run the same images"],
          "three install paths side by side (Desktop on a laptop, Engine on a Linux server, a Codespace in a browser); a terminal running docker version with Client and Server parts highlighted; hello-world's steps as a numbered flow.",
          analogy="Docker Desktop is a furnished flat; Docker Engine is the same building's bare rooms; a Codespace is a hotel room: ready when you walk in."),
    ],
    "labs": [
        LAB("Lab: Set up the Docker lab in a Codespace and run your first containers", 3, 25,
            ["Create your own private repository `docker-lab` with the dev container file the guide gives (Ubuntu with the Docker-in-Docker feature) and open it in a GitHub Codespace.",
             "Check `docker version`, `docker info` and `docker compose version`, and read the client and server versions.",
             "Run `docker run hello-world` and match each line of its output to what the engine did.",
             "Run nginx in the background with a published port, open it in the browser from the Ports tab, and read `docker ps`.",
             "Stop and remove the container, list images, and commit a `README.md` note of what you ran."],
            "`docker version` shows a Server section with Engine 29.x, hello-world printed its greeting, the nginx welcome page opened through the forwarded port, and `docker ps -a` is empty after clean-up.",
            CLEAN, ui="25%"),
    ],
    "quiz": {"focus": [
        "The works-on-my-machine problem containers solve",
        "Containers vs virtual machines: kernel and isolation",
        "Image vs container",
        "Namespaces vs cgroups",
        "The runtime chain: docker CLI, dockerd, containerd, runc",
        "Docker Desktop vs Docker Engine",
        "Docker Desktop licence for larger companies",
        "Why the docker group is root-equivalent",
        "What docker version's Server section proves",
        "What hello-world does step by step",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Containers in practice",
    "lessons": [
        N("docker.02", "docker run in depth: images, tags, detached mode, ports, names and environment", 8,
          "Start containers with docker run using the right options, and read what each option does.",
          ["docker run = pull if missing + create + start; the image reference: registry/namespace/name:tag, Docker Hub and library/ as defaults, latest when no tag",
           "foreground vs detached (-d); interactive shells with -it; --rm to delete on exit",
           "publishing ports: -p 8080:80 (host:container), -p 127.0.0.1:8080:80 to bind only locally, -P for random ports, docker port",
           "--name for a readable name (otherwise a random adjective_name), --hostname",
           "environment variables with -e KEY=value and --env-file; overriding the command after the image name",
           "useful extras: -w working directory, --user, --platform, --pull always",
           "docker ps vs docker ps -a, docker images, and short ids"],
          "a docker run command split into labelled parts; a diagram of host port 8080 forwarding to container port 80; docker ps output with columns explained.",
          analogy="An image is a recipe; docker run is cooking one dish from it, with your own choice of plate (port) and label (name)."),
        N("docker.03", "The container lifecycle: create, start, stop, kill, restart policies and exit codes", 7,
          "Move containers through their lifecycle, read exit codes, and pick a restart policy.",
          ["states: created, running, paused, restarting, exited, dead; docker create and docker start",
           "docker stop sends SIGTERM, waits 10 seconds (-t), then SIGKILL; docker kill sends SIGKILL (or --signal)",
           "PID 1 and signals: shell-form commands may not forward SIGTERM; --init adds a tiny init (tini) that forwards signals and reaps zombies",
           "exit codes: 0 success, 1 application error, 125 docker run itself failed, 126 not executable, 127 not found, 137 = 128+9 killed (often out of memory), 143 = 128+15 terminated",
           "restart policies: no, on-failure[:N], always, unless-stopped; what happens after a daemon restart; restart is not a fix for a crash loop",
           "docker rm, docker rm -f, docker container prune, and --rm"],
          "a state diagram of the lifecycle; a timeline of docker stop (SIGTERM, 10 s, SIGKILL); a table of exit codes.",
          analogy="docker stop is asking someone to leave the room; docker kill is carrying them out."),
        N("docker.04", "Looking inside a container: logs, exec, inspect, top and stats", 7,
          "Inspect a running or failed container to find out what it is doing and why.",
          ["docker logs with -f, --tail, --since and -t; logs come from the process's stdout and stderr",
           "docker exec -it name sh to run a second process inside; exec only works on a running container",
           "docker inspect and --format with Go templates: state, exit code, OOMKilled, IP address, mounts, environment",
           "docker top for processes, docker stats for live CPU, memory, network and block I/O, docker diff for changed files",
           "docker cp to copy files in and out",
           "a quick triage routine: ps -a, logs, inspect State, then exec"],
          "four panels: logs streaming, an exec shell, inspect JSON with State highlighted, stats table; a triage checklist.",
          analogy="logs is the flight recorder, exec is climbing into the cockpit, inspect is the aircraft's spec sheet."),
        N("docker.05", "Limits and clean-up: memory, CPU, disk usage and prune", 7,
          "Limit a container's memory and CPU, and keep a Docker host's disk under control.",
          ["without limits a container can use all the host's memory and CPU",
           "--memory (and --memory-swap): over the limit the kernel's OOM killer ends the process, exit 137, State.OOMKilled true",
           "--cpus=1.5 as a hard quota (throttling) vs --cpu-shares as a relative weight; --pids-limit",
           "docker update to change limits on a running container",
           "docker system df shows images, containers, volumes and build cache; dangling images (<none>)",
           "docker container/image/volume/builder prune and docker system prune -a --volumes: what each deletes and why volumes need care"],
          "a container hitting a memory ceiling and being killed (exit 137); a docker system df table; a prune command with a warning about volumes.",
          analogy="Limits are the fuse box of a flat: one tenant can't black out the whole building."),
    ],
    "labs": [
        LAB("Lab: Container lifecycle and three broken containers to fix", 4, 35,
            ["Run, stop, kill and restart containers and record each exit code with `docker inspect --format`.",
             "Compare `docker stop` on a shell-form command with and without `--init` and time it.",
             "Debug container 1: a crash loop with a restart policy; find the cause in `docker logs` and fix it.",
             "Debug container 2: a web server published on the wrong port; find it with `docker port` and `docker inspect` and fix it.",
             "Debug container 3: a memory hog with a 64 MB limit; prove the OOM kill with exit 137 and `OOMKilled`, then raise the limit; finish with `docker system df` and a prune."],
            "each of the three containers runs correctly after your fix, you recorded exit codes 0, 137 and 143 from your own runs, and `docker ps -a` is clean.",
            CLEAN),
    ],
    "quiz": {"focus": [
        "What docker run does when the image is missing",
        "-p host:container port order",
        "Detached mode and --rm",
        "docker stop vs docker kill signals and timeout",
        "Exit code 137 and OOMKilled",
        "Restart policies: always vs unless-stopped vs on-failure",
        "docker logs comes from stdout and stderr",
        "docker exec needs a running container",
        "--cpus vs --cpu-shares",
        "What docker system prune -a --volumes removes",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Building images with Dockerfiles",
    "lessons": [
        R("core-containers.03", "Images, layers, tags and digests"),
        N("docker.06", "Your first Dockerfile: FROM, WORKDIR, COPY, RUN and CMD", 8,
          "Write a Dockerfile for a small Python web API, build it and run it.",
          ["a Dockerfile is a recipe; docker build -t name:tag . and the build context",
           "FROM picks the base image (python:3.13-slim); WORKDIR sets the folder; COPY brings files in; RUN runs commands at build time; CMD is the default command at run time",
           "exec form CMD [\"uvicorn\", ...] vs shell form, and why exec form handles signals",
           "each instruction makes a layer; docker history shows them",
           "a FastAPI example: requirements.txt, pip install --no-cache-dir, uvicorn listening on 0.0.0.0 (not 127.0.0.1) so the port can be published",
           "docker build output: steps, CACHED, the final image id; docker images",
           "naming and tagging at build time with -t, more than one -t"],
          "a Dockerfile with each instruction highlighted and the layer it creates; build output with steps; the API answering in a browser.",
          analogy="A Dockerfile is a recipe card; docker build is cooking it once and freezing the result for everyone."),
        N("docker.07", "Fast builds: layer cache, instruction order and .dockerignore", 7,
          "Order a Dockerfile so rebuilds take seconds, and keep the build context small and clean.",
          ["the cache rule: a layer is reused if its instruction and inputs are unchanged; one change rebuilds that layer and every one after it",
           "copy the dependency file first, install, then copy the source: code edits no longer reinstall packages",
           "the build context is sent to the builder; .dockerignore keeps .git, virtual environments, node_modules, secrets and logs out",
           "combine apt-get update and install in one RUN with --no-install-recommends and clean the lists",
           "--no-cache and --pull to force fresh layers; why a cached apt-get update can be stale",
           "reading CACHED lines and timing builds"],
          "two Dockerfiles side by side, bad and good order, with rebuild times; a .dockerignore file; the context size before and after.",
          analogy="Packing a suitcase: put what never changes at the bottom so you only repack the top."),
        N("docker.08", "CMD vs ENTRYPOINT, ARG vs ENV, EXPOSE and HEALTHCHECK", 8,
          "Choose between CMD and ENTRYPOINT, ARG and ENV, and add a meaningful health check.",
          ["ENTRYPOINT is the executable, CMD the default arguments; docker run arguments replace CMD; --entrypoint replaces ENTRYPOINT",
           "the wrapper-script pattern: an entrypoint script that prepares and then exec \"$@\"",
           "ARG exists only at build time (--build-arg), ENV is baked into the image and seen at run time; neither is for secrets (both show in history or inspect)",
           "EXPOSE documents a port; it does not publish it",
           "HEALTHCHECK with --interval, --timeout, --start-period and --retries; states starting, healthy, unhealthy; docker ps shows them",
           "USER to run as a non-root user, LABEL with org.opencontainers.image.* metadata"],
          "a table of CMD/ENTRYPOINT combinations and the command that runs; ARG vs ENV lifetimes on a timeline; docker ps showing (healthy).",
          analogy="ENTRYPOINT is the kettle; CMD is the default water level, which you can change each time."),
    ],
    "labs": [
        LAB("Lab: Containerize a Python API with your first Dockerfile", 2, 30,
            ["Create a small FastAPI product API in `03-dockerfile/` from the guide.",
             "Write a Dockerfile with FROM, WORKDIR, COPY, RUN and CMD, build it with a tag and run it with a published port.",
             "Call the API from the terminal and the browser.",
             "Read `docker history` and match layers to instructions.",
             "Break it on purpose (bind to 127.0.0.1) and see why the port stops answering, then fix it."],
            "`curl localhost:8000/products` returns the JSON list from your container, and you can name the instruction behind each layer in `docker history`.",
            CLEAN),
        LAB("Lab: Fast rebuilds, ENTRYPOINT and a HEALTHCHECK", 4, 30,
            ["Time a rebuild after a one-line code change with the naive Dockerfile.",
             "Reorder the Dockerfile (dependencies first), add a `.dockerignore`, and time the same change again.",
             "Add an entrypoint script with `exec \"$@\"` and show how run arguments replace CMD.",
             "Add a HEALTHCHECK and watch the status go from starting to healthy, then make it unhealthy.",
             "Commit the final Dockerfile."],
            "the reordered build reuses the dependency layer (CACHED) and rebuilds in seconds, and `docker ps` shows (healthy) then (unhealthy) when you break the endpoint.",
            CLEAN),
    ],
    "quiz": {"focus": [
        "Tags vs digests",
        "Layers and docker history",
        "The build context",
        "Exec form vs shell form CMD",
        "Why the app must listen on 0.0.0.0",
        "Instruction order and the cache",
        "What .dockerignore keeps out",
        "CMD vs ENTRYPOINT override rules",
        "ARG vs ENV lifetime and secrets",
        "EXPOSE vs publishing, and HEALTHCHECK states",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Registries: share your images",
    "lessons": [
        N("docker.09", "Container registries: Docker Hub, GitHub Container Registry and the latest trap", 7,
          "Choose a registry, name and tag images for it, and version them safely.",
          ["a registry stores images in repositories; registries speak the OCI distribution spec",
           "Docker Hub (docker.io, official images, Docker Official and Verified Publisher badges), GitHub Container Registry (ghcr.io), cloud registries (Amazon ECR, Azure Container Registry, Google Artifact Registry), self-hosted (Harbor, the registry image)",
           "full names: registry/namespace/repository:tag; docker tag adds a name to an existing image",
           "the latest trap: latest is just a default tag, not the newest; it moves, so deployments become unrepeatable",
           "tagging strategies: semantic versions (1.4.2, 1.4, 1), the Git commit SHA, never re-use a version tag",
           "Docker Hub pull limits in December 2026: 100 pulls per 6 hours unauthenticated (per IP), 200 for a signed-in Personal account; sign in and use a mirror or cache in CI"],
          "an image name split into registry, namespace, repository and tag; a timeline where latest moves under a running deployment; a table of registries.",
          analogy="latest is a sticky note saying 'newest' that someone forgot to move."),
        N("docker.10", "Pushing and pulling safely: tokens, private images and digest pins", 7,
          "Log in to registries with tokens, push and pull private images, and pin images by digest.",
          ["docker login with a personal access token, not a password; --password-stdin so the token never lands in shell history",
           "where credentials go: ~/.docker/config.json and credential helpers (osxkeychain, wincred, pass); docker logout",
           "GHCR: a GitHub token with write:packages (or GITHUB_TOKEN in Actions), visibility and linking a package to a repository",
           "docker push and pull; layers already in the registry are not uploaded again",
           "pinning by digest: image@sha256:...; docker buildx imagetools inspect and docker images --digests; tag + digest together",
           "running from a clean machine to prove the image is self-contained; private image pulls need login"],
          "a login with --password-stdin; a push showing 'Layer already exists'; a compose line pinned by digest.",
          analogy="A digest is a fingerprint; a tag is a name badge anyone can swap."),
    ],
    "labs": [
        LAB("Lab: Tag, push and pull: a local registry and GitHub Container Registry", 2, 30,
            ["Run a local registry container on port 5000, tag your API image for it and push it.",
             "Delete the local copy and pull it back by tag, then by digest.",
             "Create a GitHub token with `write:packages` and log in to ghcr.io with `--password-stdin`.",
             "Push the image to `ghcr.io/<you>/shop-api` with a version tag and the commit SHA tag.",
             "Pull and run it by digest after removing every local copy; log out."],
            "the image runs after being pulled by digest from the local registry and from ghcr.io, and the package appears on your GitHub profile.",
            CLEAN + " Delete the GHCR package and the token if you don't need them.", ui="20%"),
    ],
    "quiz": {"focus": [
        "Parts of a full image name",
        "Default registry and namespace",
        "What the latest tag really means",
        "Good tagging strategies",
        "Docker Hub pull limits for anonymous vs signed-in users",
        "--password-stdin and tokens",
        "Where Docker stores credentials",
        "GHCR permissions",
        "Digest pinning",
        "Why pushes skip existing layers",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Networking and storage",
    "lessons": [
        N("docker.11", "Docker networking: bridge, host and none, and publishing ports", 7,
          "Explain Docker's network drivers and how published ports reach a container.",
          ["each container gets its own network namespace; the default bridge network (docker0) and a private IP",
           "publishing a port maps a host port to a container port; without -p the container is unreachable from outside the host",
           "host network: no isolation, no port mapping (Linux); none: no network at all",
           "other drivers in one line: overlay (Swarm), macvlan and ipvlan",
           "docker network ls and inspect; outbound traffic is NATed through the host",
           "security: -p 8080:80 listens on all host addresses by default; bind to 127.0.0.1 when only local access is needed"],
          "a host with docker0 and two containers with private IPs; a packet from the browser through the published port; three drivers compared.",
          analogy="The bridge network is an office switchboard: inside lines talk freely, and only published extensions take outside calls."),
        N("docker.12", "User-defined networks: container DNS and talking by name", 7,
          "Connect containers on a user-defined network so they find each other by name.",
          ["the default bridge has no name resolution between containers (the old --link is legacy)",
           "docker network create shopnet; containers on it resolve each other by name through Docker's embedded DNS at 127.0.0.11",
           "network aliases; connecting one container to several networks to separate front end and back end",
           "docker network connect and disconnect on running containers",
           "testing from inside: getent hosts, curl or wget from a throwaway container on the same network",
           "service ports vs published ports: containers on the same network use the container port directly"],
          "two containers, api and db, on a user-defined network with a DNS lookup arrow to 127.0.0.11; front-end and back-end networks.",
          analogy="A user-defined network is a team chat where you mention people by name instead of their phone number."),
        N("docker.13", "Why containers forget: the writable layer", 6,
          "Explain where a container's file changes go and why they disappear with the container.",
          ["the image's layers are read-only; each container adds a thin writable layer (copy-on-write)",
           "changes survive stop and start, but docker rm deletes the writable layer",
           "docker diff shows what changed",
           "why writing data in the container is wrong: lost on replace, slower copy-on-write, image size if committed",
           "docker commit exists but is not a build process; Dockerfiles are",
           "the fix: put state in volumes or external services"],
          "a stack of read-only layers with a writable layer on top; a database file disappearing when a container is replaced.",
          analogy="A container's writable layer is a whiteboard in a meeting room: wiped when the room is handed back."),
        N("docker.14", "Volumes, bind mounts and tmpfs: which one when", 8,
          "Choose between named volumes, bind mounts and tmpfs mounts, and use them correctly.",
          ["named volumes are managed by Docker (docker volume create, ls, inspect); best for databases and app data",
           "bind mounts map a host path into the container; best for source code in development; host permissions and paths matter",
           "tmpfs mounts live in memory; for scratch and sensitive temporary files",
           "the --mount syntax (type=volume,src=...,dst=...) vs -v; readonly mounts",
           "a new named volume is filled from the image's files at that path; a bind mount hides them",
           "volume clean-up: docker volume rm and prune, anonymous volumes and --rm"],
          "three containers side by side with a volume, a bind mount and tmpfs; a decision table; --mount syntax highlighted.",
          analogy="A volume is a locker Docker looks after; a bind mount is your own desk drawer lent to the container; tmpfs is a sticky note."),
    ],
    "labs": [
        LAB("Lab: An API and PostgreSQL that find each other by name and keep their data", 4, 35,
            ["Show that two containers on the default bridge cannot resolve each other by name.",
             "Create a user-defined network, run PostgreSQL with a named volume on it, and connect the API by the name `db`.",
             "Check DNS from inside with `getent hosts db` and see 127.0.0.11 in `/etc/resolv.conf`.",
             "Add products through the API, remove and recreate the database container, and prove the data survived in the volume.",
             "Repeat with no volume and watch the data disappear; then try a bind mount and a tmpfs mount."],
            "the API reaches PostgreSQL by the name `db`, the products survive a database container replacement with the named volume, and they are lost without it.",
            CLEAN),
    ],
    "quiz": {"focus": [
        "Default bridge vs user-defined network name resolution",
        "What publishing a port does",
        "Host and none network drivers",
        "Binding a published port to 127.0.0.1",
        "Docker's embedded DNS at 127.0.0.11",
        "Container port vs published port between containers",
        "The writable layer and docker rm",
        "Named volumes vs bind mounts",
        "tmpfs use cases",
        "A new volume filled from image content",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "The full stack with Docker Compose",
    "lessons": [
        N("docker.15", "Why Docker Compose: from five docker run commands to one compose.yaml", 6,
          "Explain what Docker Compose does and why a multi-container app needs it.",
          ["a real app is several containers: web, API, database, cache, each with ports, networks, volumes and environment",
           "Compose describes them in one compose.yaml and runs them with docker compose up",
           "Compose v5 is the docker compose plugin (December 2026: v5.8); the old Python docker-compose v1 is long gone; the version: key is obsolete",
           "the project name, the default network per project and service names as DNS names",
           "the Compose Specification is open; other tools read the same files",
           "when Compose is enough (one host, dev, CI, small production) and when you need an orchestrator"],
          "five long docker run commands collapsing into one compose.yaml; a project with four services on its default network.",
          analogy="Compose is the conductor's score: every musician's part on one sheet, started with one wave."),
        N("docker.16", "Writing compose.yaml: services, networks, volumes and healthy dependencies", 8,
          "Write a compose.yaml for a web, API, database and cache stack with health-based start order.",
          ["services with image or build, ports, environment, volumes, networks and command",
           "top-level volumes and networks; a named volume for PostgreSQL data",
           "depends_on with condition: service_healthy and a healthcheck on the database; service_started and service_completed_successfully",
           "restart policies in Compose; init: true",
           "variable interpolation from .env with defaults ${VAR:-default}",
           "docker compose config to see the final, merged file and catch mistakes"],
          "a compose.yaml for web, api, db and redis with each block highlighted; a start-order diagram waiting for db to be healthy.",
          analogy="depends_on with service_healthy is waiting for the oven to reach temperature before putting the bread in."),
        N("docker.17", "The Compose workflow: up, down, logs, exec, scaling and profiles", 7,
          "Run and manage a Compose project day to day.",
          ["docker compose up -d, ps, logs -f service, exec service sh, run --rm for one-off tasks",
           "docker compose down vs down -v (volumes deleted), stop and start",
           "rebuilding with up --build and pulling with pull; recreating only changed services",
           "scaling a stateless service with --scale api=3 and why fixed host ports conflict",
           "profiles to start optional services (debug tools, admin UIs) only when asked",
           "the project name (-p or name:) and running two copies side by side"],
          "a terminal session running up, ps, logs and down; three api replicas behind one service name; a profile turning on an admin UI.",
          analogy="Profiles are the optional extras on a menu: only served when you order them."),
        N("docker.18", "Compose for development: override files, bind mounts and compose watch", 7,
          "Set up a fast development loop with Compose override files, bind mounts and docker compose watch.",
          ["compose.override.yaml is merged automatically; -f to choose files for production or CI",
           "development settings: bind-mount source code, debug ports, a reload server",
           "docker compose watch with develop.watch actions: sync, rebuild and sync+restart; ignore paths",
           "include and extends to share configuration between files",
           "keeping production and development close: same images, different overrides",
           "docker compose config to check the merge"],
          "a base file plus an override merged into one result; a code edit syncing into the container and the API reloading.",
          analogy="An override file is a transparent sheet laid over a map: the base stays, your notes sit on top."),
    ],
    "labs": [
        LAB("Lab: The whole shop stack in one compose.yaml", 2, 40,
            ["Write a compose.yaml for an nginx web front end, the API, PostgreSQL and Redis.",
             "Add a named volume for the database, a healthcheck on PostgreSQL and `depends_on: condition: service_healthy` on the API.",
             "Start it with `docker compose up -d --build`, check `ps`, `logs` and the site in the browser.",
             "Use `exec` to open psql and `run --rm` for a one-off command.",
             "Stop with `down`, start again and show the data is kept; then `down -v` and show it is gone."],
            "the web page shows products from the API, which reads PostgreSQL and counts visits in Redis; the data survives `down` and `up` but not `down -v`.",
            CLEAN),
        LAB("Lab: Scaling, profiles, dev overrides and compose watch", 4, 35,
            ["Scale the API to three replicas behind nginx and see requests spread across them.",
             "Add an admin UI service under a `debug` profile and start it only with `--profile debug`.",
             "Write `compose.override.yaml` with a bind mount and a reload server for development.",
             "Replace the bind mount with a `develop.watch` block and run `docker compose watch`; edit code and watch it sync.",
             "Run the production view with `-f compose.yaml` only and compare `docker compose config` output."],
            "three API replicas answer in turn, the admin UI appears only with the profile, and a code edit is live within seconds under compose watch.",
            CLEAN),
    ],
    "quiz": {"focus": [
        "What Compose adds over docker run",
        "docker compose vs the old docker-compose",
        "Service names as DNS names",
        "depends_on with service_healthy",
        "down vs down -v",
        "run --rm vs exec",
        "Scaling and host port conflicts",
        "Profiles",
        "Override file merging and -f",
        "compose watch actions",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Configuration and secrets",
    "lessons": [
        N("docker.19", "Configuration with environment variables: -e, env files and one image for every environment", 7,
          "Configure one image for development, test and production with environment variables and env files.",
          ["twelve-factor config: the same image everywhere, configuration from the environment",
           "docker run -e and --env-file; Compose environment: and env_file:",
           "the .env file is for Compose interpolation (${VAR}); env_file passes variables into the container: two different things",
           "precedence in Compose: CLI and shell, environment:, env_file, image ENV",
           "docker compose config and docker exec env to see what a container really got",
           "what not to put in environment variables: they show in inspect, logs and crash dumps"],
          "one image feeding three environments with different env files; a diagram separating .env interpolation from env_file injection.",
          analogy="One image, many environments is one phone with different SIM cards."),
        N("docker.20", "Secrets done right: build secrets and Compose secrets", 8,
          "Keep secrets out of images and environment variables with BuildKit secret mounts and Compose secrets.",
          ["what never goes in an image: ARG and ENV values, COPYed .env files and keys stay in layers and history even if deleted later",
           "finding leaks: docker history and inspecting layers; secret scanners",
           "build secrets: RUN --mount=type=secret,id=... with docker build --secret; available only to that RUN, never stored in a layer",
           "SSH mounts for private Git dependencies: RUN --mount=type=ssh",
           "Compose secrets: top-level secrets from files or the environment, mounted at /run/secrets/<name>; the *_FILE convention in official images",
           "rotation and the real stores in production: Vault, cloud secret managers, Kubernetes Secrets"],
          "a layer stack with a leaked key still inside a lower layer; a RUN --mount=type=secret flow with nothing left behind; /run/secrets in a container.",
          analogy="A build secret is a visitor badge returned at the door: it opens one room once and never leaves with you."),
    ],
    "labs": [
        LAB("Lab: One image, three environments, and a leaked secret fixed", 2, 35,
            ["Run the same API image with dev, test and prod env files and show the different settings.",
             "Show the difference between `.env` interpolation and `env_file` with `docker compose config`.",
             "Build an image that copies a secret file and deletes it, then find the secret in an earlier layer.",
             "Rebuild with `RUN --mount=type=secret` and prove nothing is left in the image.",
             "Give the database its password through a Compose secret and `POSTGRES_PASSWORD_FILE`."],
            "the same image shows three configurations, the leaked secret is found in the old image but not in the new one, and PostgreSQL starts with its password read from /run/secrets.",
            CLEAN),
    ],
    "quiz": {"focus": [
        "One image for every environment",
        "-e vs --env-file",
        ".env interpolation vs env_file",
        "Compose environment precedence",
        "Why deleting a secret in a later layer doesn't remove it",
        "Finding leaks with docker history",
        "RUN --mount=type=secret",
        "SSH mounts for private dependencies",
        "Compose secrets at /run/secrets",
        "The *_FILE convention",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Smaller, faster images",
    "lessons": [
        N("docker.21", "Multi-stage builds: build tools out, app in", 7,
          "Use multi-stage builds to ship only what the app needs at run time.",
          ["the problem: compilers, build tools and caches in the final image make it big and widen the attack surface",
           "several FROM ... AS name stages; COPY --from=builder copies only the results",
           "Python example: build wheels or a virtual environment in a full image, copy it into a slim runtime image",
           "Go or Rust example: a static binary copied into scratch or distroless",
           "--target to build one stage (for tests or a dev image); unused stages are skipped by BuildKit",
           "measuring: docker images sizes and docker history before and after"],
          "two stages side by side with an arrow carrying only the app; a size bar from about a gigabyte to under 150 MB.",
          analogy="A multi-stage build is cooking in the kitchen and serving only the plate, not the pots."),
        N("docker.22", "Choosing a base image: full, slim, Alpine, distroless, scratch and hardened images", 7,
          "Choose a base image by size, compatibility, security and debuggability.",
          ["full Debian-based images (python:3.13) vs slim (python:3.13-slim) vs Alpine (musl libc: smaller, but some wheels and DNS behaviour differ)",
           "distroless: no shell, no package manager; smaller attack surface, harder to debug",
           "scratch: empty, for static binaries",
           "Docker Hardened Images: minimal, near-zero CVE images; free under Apache 2.0 as DHI Community since December 2025, pulled from dhi.io after signing in",
           "pin the base by version and digest, rebuild regularly to pick up patches",
           "debugging images without a shell: docker debug (Docker Desktop) or a sidecar container sharing the namespaces"],
          "a size ladder of base images; a table of trade-offs; a pinned FROM line with a digest.",
          analogy="Base images are moving boxes: a wardrobe box fits everything, a small box forces you to pack only what you need."),
        N("docker.23", "BuildKit and buildx: cache mounts, secret mounts, parallel stages and bake", 7,
          "Use BuildKit features and buildx to make builds faster and repeatable.",
          ["BuildKit is the default builder; docker buildx is its CLI; builders and drivers (docker, docker-container)",
           "cache mounts: RUN --mount=type=cache,target=/root/.cache/pip keeps package caches between builds without putting them in layers",
           "parallel and skipped stages in multi-stage builds",
           "external cache: --cache-to and --cache-from with type=registry or type=gha for CI",
           "the # syntax=docker/dockerfile:1 line and Dockerfile checks (docker build --check)",
           "docker buildx bake with a docker-bake.hcl file to build several targets with one command"],
          "a builder diagram with cache mounts on the side; two stages running in parallel; a bake file building api and web together.",
          analogy="A cache mount is a pantry shelf the chef keeps between shifts: ingredients stay, but they never go out on the plate."),
    ],
    "labs": [
        LAB("Lab: Shrink an image from over a gigabyte to under 150 MB", 3, 40,
            ["Build the API on the full `python:3.13` image and record its size and build time.",
             "Switch to `python:3.13-slim` and a multi-stage build that copies only a virtual environment.",
             "Add a pip cache mount and time a rebuild after changing `requirements.txt`.",
             "Try a distroless or hardened runtime image if available and compare size and debuggability.",
             "Run `docker build --check` and fix any warnings; record all sizes in your README."],
            "the final image is under 150 MB and runs the API, and your README table shows each step's size and rebuild time.",
            CLEAN),
    ],
    "quiz": {"focus": [
        "Why multi-stage builds shrink images",
        "COPY --from",
        "--target",
        "Alpine and musl trade-offs",
        "Distroless pros and cons",
        "scratch for static binaries",
        "Docker Hardened Images",
        "Cache mounts vs layer cache",
        "External cache for CI",
        "docker buildx bake",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Data: back up, restore, migrate",
    "lessons": [
        N("docker.24", "Databases in containers: init scripts, configuration and when not to", 7,
          "Run a database container safely for development and small production, and know when to use a managed service.",
          ["official images: postgres:18, mysql, redis; POSTGRES_PASSWORD (or _FILE), POSTGRES_USER, POSTGRES_DB",
           "initialisation: files in /docker-entrypoint-initdb.d run only when the data directory is empty",
           "data in a named volume; healthchecks with pg_isready",
           "upgrades: major PostgreSQL versions need dump and restore or pg_upgrade, not just a new tag",
           "schema migrations as a one-off container (docker compose run --rm migrate)",
           "when not to: production databases that need replication, backups, point-in-time recovery and patching are often better as managed services"],
          "a postgres container with its volume and init scripts; a flow showing init scripts skipped on the second start; a managed-service comparison.",
          analogy="Running your own database is keeping chickens: fresh eggs, but someone has to feed them every day."),
        N("docker.25", "Backups and restores: pg_dump, volume tarballs and moving data", 7,
          "Back up and restore container data with logical dumps and volume archives, and move data between hosts.",
          ["logical backups with docker exec db pg_dump (or pg_dumpall) to a file; restoring with psql or pg_restore",
           "volume backups: a throwaway container mounting the volume and tar-ing it to a bind-mounted folder; stop the database first for consistency",
           "restoring a tarball into a new volume",
           "moving data between hosts: dump and restore, or copy the archive; docker save and load for images",
           "testing restores: a backup that has never been restored is a hope",
           "keeping backups off the host and on a schedule"],
          "pg_dump flowing to a file; a helper container tar-ing a volume; a restore into a fresh volume with a green check.",
          analogy="A backup you never restored is a parachute you never unpacked."),
    ],
    "labs": [
        LAB("Lab: Back up, wipe and restore a PostgreSQL container", 2, 35,
            ["Load sample products into PostgreSQL running in Compose with a named volume.",
             "Take a logical backup with `pg_dump` and a volume tarball with a helper container.",
             "Wipe everything with `docker compose down -v`.",
             "Restore from the dump into a fresh database and check the rows; restore the tarball into a new volume and check again.",
             "Run a schema migration as a one-off container with `docker compose run --rm`."],
            "after the wipe, both restore methods bring back the same product rows, and the migration added the new column.",
            CLEAN),
    ],
    "quiz": {"focus": [
        "POSTGRES_* variables and _FILE",
        "When init scripts run",
        "Database data in named volumes",
        "Major version upgrades",
        "Migrations as one-off containers",
        "When a managed database is better",
        "pg_dump vs volume tarballs",
        "Consistency when archiving a volume",
        "docker save and load",
        "Testing restores",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Security: scan and harden",
    "lessons": [
        R("core-containers.06", "Container security basics"),
        N("docker.26", "Image scanning and the supply chain: CVEs, Trivy, Docker Scout, SBOMs and signing", 8,
          "Scan images for known vulnerabilities, generate an SBOM and attestations, and sign images.",
          ["CVEs in OS packages and language dependencies; severity and fixed versions; most come from the base image",
           "Trivy (open source, Aqua Security): trivy image, --severity, --ignore-unfixed, --exit-code to fail a build",
           "Docker Scout: docker scout quickview, cves and recommendations for a better base image",
           "SBOMs (SPDX, CycloneDX) with docker buildx build --sbom=true or Syft; provenance attestations with --provenance",
           "signing with Sigstore cosign (keyless in CI) and verifying before deploy",
           "fixing: update the base, rebuild, pin, scan again; pin third-party CI actions to a commit SHA"],
          "a scan report table by severity; a base image swap dropping the count; an SBOM and a signature attached to an image in a registry.",
          analogy="A scanner is a food-safety inspection; an SBOM is the ingredients label; a signature is the tamper-proof seal."),
        N("docker.27", "The daemon and the host: the Docker socket risk, rootless mode and user namespaces", 7,
          "Explain why the Docker socket is root on the host, and reduce that risk with rootless Docker or user namespace remapping.",
          ["dockerd runs as root; anyone who can talk to /var/run/docker.sock can start a privileged container and own the host",
           "mounting the socket into containers (CI agents, dashboards, Traefik): real risk; use a socket proxy with limited API calls or avoid it",
           "--privileged and host mounts are the same level of risk",
           "rootless Docker: the daemon and containers run as an ordinary user; limits (ports below 1024, some storage and network features)",
           "userns-remap: root in the container maps to an unprivileged range on the host",
           "Docker Desktop Enhanced Container Isolation for companies; Podman as a rootless-first alternative"],
          "a container with the socket mounted reaching up to the host's root; rootless mode mapping root inside to a normal user outside.",
          analogy="Mounting the Docker socket is handing a guest the master key to the building, not just their room."),
    ],
    "labs": [
        LAB("Lab: Scan an image, fix it in two lines, and gate it", 2, 35,
            ["Run Trivy in a container against an image built on an old base and count CVEs by severity.",
             "Change the base image and rebuild; scan again and compare.",
             "Make the scan fail on HIGH and CRITICAL with `--exit-code 1 --ignore-unfixed`.",
             "Generate an SBOM with Trivy or `docker buildx build --sbom=true` and read a few entries.",
             "Write down which findings remain and why."],
            "the new base image removes most findings, the gated scan returns a non-zero exit code on the old image and zero on the fixed one, and you have an SBOM file.",
            CLEAN),
        LAB("Lab: Harden a Compose service and prove it", 3, 35,
            ["Run the API as a non-root user and prove it with `id` inside the container.",
             "Add `read_only: true` with a tmpfs for `/tmp`, `cap_drop: [ALL]` and `security_opt: [no-new-privileges:true]`.",
             "Prove each setting: writing to the filesystem fails, `capsh` or `/proc/self/status` shows no capabilities.",
             "Show the socket risk safely: a container with the Docker socket mounted can list and start containers on the host.",
             "Remove the socket mount and commit the hardened compose file."],
            "the hardened API still serves requests, a write to `/` fails, the container has no capabilities, and you have shown why the socket mount was dangerous.",
            CLEAN),
    ],
    "quiz": {"focus": [
        "Running as non-root",
        "Read-only filesystems with tmpfs",
        "cap_drop ALL and no-new-privileges",
        "Where most CVEs come from",
        "Trivy flags for a CI gate",
        "Docker Scout recommendations",
        "SBOMs and provenance attestations",
        "Signing and verifying with cosign",
        "Why the Docker socket is root on the host",
        "Rootless Docker vs userns-remap",
    ]},
})

# ------------------------------------------------------------------------------------------------ 11
S.append({
    "title": "Production habits",
    "lessons": [
        N("docker.28", "Logging, health and restarts in production: log drivers, rotation and real health checks", 7,
          "Configure container logs, rotation, health checks and restarts for a production host.",
          ["the json-file default and why logs fill disks; the local driver; max-size and max-file in daemon.json or per container",
           "shipping logs: journald, syslog, fluentd, awslogs, gcplogs and agents reading files; docker logs works with local, json-file and journald (and dual logging)",
           "log to stdout and stderr in the app, in a structured format",
           "health checks that test the app's real dependencies without being too expensive; liveness vs readiness thinking",
           "restart policies with health: Docker restarts on exit, not on unhealthy (Swarm and Kubernetes act on health)",
           "a small production checklist for a single host"],
          "a disk filling with JSON logs, then a rotation config; log arrows to a central system; a health check timeline.",
          analogy="Log rotation is emptying the office bins every day so the building doesn't fill with paper."),
        N("docker.29", "Resource limits in production: CPU throttling, OOM kills, PIDs and docker stats", 7,
          "Size containers with limits, read docker stats, and diagnose throttling and OOM kills.",
          ["memory limits and reservations; the app must fit its limit (JVM and Node heap settings, Python workers)",
           "CPU quota and throttling: a container capped at 0.5 CPU slows under load; nr_throttled in cpu.stat",
           "PIDs limits stop fork bombs",
           "docker stats columns: CPU %, MEM USAGE / LIMIT, MEM %, NET I/O, BLOCK I/O, PIDS",
           "spotting a leak: memory climbing steadily until exit 137 and OOMKilled true",
           "Compose deploy.resources limits and reservations"],
          "a docker stats table with a climbing memory line; a CPU graph flat at the quota; an OOM event in docker events.",
          analogy="A CPU quota is a speed limiter on a hire van: it never breaks down, it just can't go faster."),
        N("docker.30", "Debugging containers like a pro: docker debug, netshoot, nsenter and events", 8,
          "Debug containers without a shell, trace network problems, and follow Docker's own events.",
          ["docker debug (Docker Desktop) attaches a toolbox shell to any container or image, even distroless",
           "the sidecar trick: docker run --rm -it --network container:<name> --pid container:<name> nicolaka/netshoot",
           "nsenter on the host with the container's PID from docker inspect",
           "network checks: DNS with dig, ports with ss, HTTP with curl, packets with tcpdump",
           "docker events to watch starts, deaths, OOMs and health changes live",
           "a debugging flow: reproduce, logs, inspect state, events, enter the namespaces, fix, prove"],
          "a distroless container with a toolbox attached beside it; netshoot sharing the network namespace; a live docker events stream.",
          analogy="The netshoot sidecar is a mechanic sliding under the car without taking it off the road."),
        N("docker.31", "Multi-platform images: amd64 and arm64 with buildx", 7,
          "Build and push one image that runs on both amd64 and arm64.",
          ["why: Apple silicon laptops, AWS Graviton and other Arm servers, Raspberry Pi",
           "an image index (manifest list) points to one image per platform; the client pulls its own",
           "docker buildx build --platform linux/amd64,linux/arm64 --push with a docker-container builder or the containerd image store",
           "QEMU emulation is easy but slow; native nodes or cross-compilation with TARGETPLATFORM, BUILDPLATFORM and TARGETARCH are faster",
           "checking with docker buildx imagetools inspect; exec format error when a platform is missing",
           "CI: setup-qemu and setup-buildx actions, or Arm runners"],
          "one tag pointing to two images, amd64 and arm64; a build graph with QEMU vs cross-compilation; imagetools output.",
          analogy="A multi-platform tag is a bilingual menu: one name, and each customer reads their own language."),
    ],
    "labs": [
        LAB("Lab: Find a slow container and a memory leak", 4, 40,
            ["Run the stack with a CPU quota and memory limit on a deliberately leaky service from the guide.",
             "Load it with a simple loop of requests and watch `docker stats`; read throttling in `cpu.stat`.",
             "Watch memory climb until the OOM kill, and catch it in `docker events` and `docker inspect`.",
             "Attach a netshoot sidecar to the API's network namespace and diagnose a DNS mistake.",
             "Fix the leak and the limits, set log rotation, and prove the service stays stable."],
            "you captured a throttled CPU, an OOM kill (exit 137) and a DNS failure with the tools from the lessons, and after your fixes the service runs steadily under load.",
            CLEAN),
    ],
    "quiz": {"focus": [
        "The json-file driver and log rotation",
        "Logging to stdout and stderr",
        "Docker restarts on exit, not on unhealthy",
        "CPU throttling under a quota",
        "Reading docker stats",
        "PIDs limits",
        "docker debug and distroless images",
        "Sharing a container's network namespace",
        "docker events",
        "Image indexes and exec format error",
    ]},
})

# ------------------------------------------------------------------------------------------------ 12
S.append({
    "title": "CI/CD with Docker",
    "lessons": [
        N("docker.32", "Docker in CI with GitHub Actions: Build, Test, Scan, Push to GHCR + Caching", 8,
          "Build, test, scan and push a container image from a GitHub Actions workflow with layer caching.",
          ["the pipeline shape: on a pull request build and test; on main build, scan, push; on a version tag push the release tags",
           "the official actions: docker/setup-buildx-action, docker/login-action, docker/metadata-action for tags and labels, docker/build-push-action",
           "logging in to GHCR with GITHUB_TOKEN and permissions: packages: write; never a personal token in the workflow",
           "layer caching with cache-from and cache-to type=gha (mode=max), or a registry cache",
           "testing the image before pushing: load it, run the tests inside, or a --target test stage",
           "a Trivy scan step that fails on HIGH and CRITICAL; SBOM and provenance attestations",
           "pin third-party actions to a full commit SHA and keep them updated with Dependabot"],
          "a workflow diagram: checkout, buildx, login, metadata, build and test, scan, push; a second run with cache hits; the GHCR package page with tags.",
          analogy="CI is a factory line: every image is built the same way, checked by an inspector, then stamped and shipped."),
        N("docker.33", "Deploying containers: Compose on a server, rollbacks and managed services", 8,
          "Deploy a Compose app to a server, roll it back safely, and know when to move to a managed container service.",
          ["the simplest production: one Linux server with Docker Engine and docker compose up -d of images from a registry",
           "Docker contexts: docker context create --docker host=ssh://user@server, then the same commands run remotely",
           "pull, up -d, check health; roll back by redeploying the previous tag or digest kept in the environment",
           "a reverse proxy with TLS (Caddy, Traefik or nginx) in front",
           "managed services when one server is not enough: Amazon ECS on Fargate, Azure Container Apps, Google Cloud Run (AWS App Runner is closed to new customers since 30 April 2026)",
           "what the server still needs: updates, backups, monitoring and firewall rules"],
          "a laptop running docker --context prod compose up; a rollback switching the image tag back; a map of managed services.",
          analogy="A Docker context is a TV remote that can switch between rooms."),
        R("core-containers.07", "Beyond Docker: OCI, containerd, Podman and orchestration"),
    ],
    "labs": [
        LAB("Lab: A GitHub Actions pipeline that builds, tests, scans and pushes to GHCR", 1, 40,
            ["Add a workflow to `docker-lab` with checkout, setup-buildx, login to GHCR with `GITHUB_TOKEN`, metadata and build-push.",
             "Add a test step that runs the tests inside the built image before pushing.",
             "Add a Trivy scan that fails the job on HIGH or CRITICAL findings.",
             "Turn on the GitHub Actions cache and compare the second run's build time.",
             "Push a version tag and check the tags on the GHCR package page."],
            "a run on main builds, tests, scans and pushes to ghcr.io, a second run shows cache hits, and a version tag produces the matching image tags.",
            "Delete the GHCR package and old workflow runs if you don't need them. " + KEEP, ui="30%"),
        LAB("Lab: Deploy with a Docker context, roll out and roll back", 2, 35,
            ["Start a second Docker engine as a stand-in server (a `docker:dind` container) inside the Codespace.",
             "Create a Docker context for it and run `docker --context` commands against it.",
             "Deploy the stack with images pinned to a tag from GHCR, and check health.",
             "Roll out a new version, then roll back to the previous tag and confirm the version endpoint.",
             "Switch back to the default context and clean up."],
            "the stack runs on the second engine through the context, the version endpoint shows the new version after the rollout and the old one after the rollback.",
            CLEAN),
    ],
    "quiz": {"focus": [
        "The official Docker GitHub Actions",
        "GITHUB_TOKEN and packages: write",
        "metadata-action tags",
        "cache type=gha mode=max",
        "Testing before pushing",
        "A scan gate in CI",
        "Pinning actions by commit SHA",
        "Docker contexts over SSH",
        "Rolling back with a previous tag",
        "OCI, containerd and when to move to an orchestrator",
    ]},
})

# ------------------------------------------------------------------------------------------------ 13
S.append({
    "title": "Capstone: containerize and ship a full app",
    "lessons": [
        N("docker.34", "Capstone review: a reference solution, common mistakes and a rubric", 8,
          "Check a containerized multi-service app against a production rubric and fix the most common mistakes.",
          ["the capstone brief in one screen: web, API, worker, PostgreSQL and Redis; built, hardened, scanned, shipped through CI and deployed",
           "a reference layout: multi-stage Dockerfiles, compose.yaml plus overrides, .dockerignore, healthchecks, named volumes, secrets, a CI workflow",
           "the rubric: builds reproducibly, small images, non-root and read-only, no secrets in layers, health-based start order, data survives, scans gated, tags and digests, rollback works",
           "common mistakes: latest in production, secrets in ENV, apt caches left in layers, the app bound to 127.0.0.1, no healthcheck, depends_on without a condition, down -v by accident, the socket mounted",
           "how to self-review with docker history, docker inspect, docker compose config and a Trivy scan",
           "where to go next: Kubernetes, cloud container services and platform engineering"],
          "a rubric table with ticks and crosses; before-and-after snippets for five common mistakes; a final architecture diagram of the five services.",
          analogy="A rubric is a pilot's checklist: the same short list every time, because memory fails under pressure."),
    ],
    "labs": [
        LAB("Capstone project: containerize, harden and ship a five-service app", 1, 120,
            ["Write multi-stage Dockerfiles for the web front end, API and worker from the guide's starter code.",
             "Write compose.yaml with PostgreSQL and Redis, named volumes, healthchecks, depends_on conditions and Compose secrets, plus a development override with compose watch.",
             "Harden every service (non-root, read-only, cap_drop, no-new-privileges) and scan the images with a gate.",
             "Add a GitHub Actions workflow that builds, tests, scans and pushes all images to GHCR with caching.",
             "Deploy to the stand-in server with a Docker context, back up the database, roll out a change and roll it back; score yourself with the rubric."],
            "the five services run healthy on the stand-in server from GHCR images, every rubric line is met, a backup restores, and a rollback returns the previous version.",
            CLEAN + " Delete the GHCR packages if you don't need them.", ui="20%"),
    ],
    "quiz": {"focus": [
        "Reproducible builds",
        "Image size habits",
        "Running hardened by default",
        "Secrets never in layers",
        "Health-based start order",
        "Persistent data and backups",
        "Scan gates",
        "Tags and digests in deployments",
        "Rollbacks",
        "Self-review commands",
    ]},
})


OUTLINE = {
    "slug": SLUG,
    "title": "Docker: Zero to Pro",
    "subtitle": "From your first docker run to hardened, multi-container apps shipped through CI, on Docker Engine 29 and Compose v5, with hands-on labs",
    "level": "beginner",
    "project": ("A small online shop stack (an nginx web front end, a FastAPI product API, a worker, PostgreSQL and Redis) "
                "containerized step by step in the learner's own GitHub repository and Codespace: a first Dockerfile, "
                "fast and small images, registries, networks and volumes, Docker Compose, configuration and secrets, "
                "backups, scanning and hardening, production limits and debugging, a GitHub Actions pipeline to GHCR "
                "and a deployment with rollback through a Docker context."),
    "prerequisites": [],
    "page": {
        "description": (
            "<p>Containers are how modern software is built, shipped and run. <strong>Docker: Zero to Pro</strong> takes "
            "you from your first <code>docker run</code> to shipping hardened, multi-container apps through CI, on the "
            "current Docker Engine 29 and Docker Compose v5 (December 2026): running and debugging containers, "
            "Dockerfiles and fast builds, registries, networking and volumes, Docker Compose, configuration and "
            "secrets, multi-stage builds and BuildKit, backups, image scanning and hardening, production limits and "
            "debugging, multi-platform images, GitHub Actions and deployments with rollback.</p><p>Each section has "
            "short video lessons, a 10-question quiz with explained answers and guided labs. The labs run in a GitHub "
            "Codespace with Docker ready to use, so you practise every command with nothing to install. A capstone "
            "project brings it all together: a five-service app built, hardened, scanned, shipped and deployed.</p>"
        ),
        "highlights": [
            "Current Docker Engine 29, Compose v5, BuildKit and buildx (December 2026)",
            "17 hands-on labs in a GitHub Codespace: nothing to install",
            "Dockerfiles that build fast and ship small: multi-stage builds, cache mounts and hardened base images",
            "Docker Compose for the full stack: healthy start order, profiles, overrides and compose watch",
            "Security done properly: secrets out of layers, Trivy and Docker Scout scans, non-root and read-only containers",
            "A GitHub Actions pipeline to GHCR and a deployment with rollback, plus a capstone project",
        ],
        "who_this_is_for": [
            "Developers, testers and sysadmins who are new to containers",
            "Cloud, DevOps and AI learners who need Docker before Kubernetes or cloud container services",
            "Anyone who uses Docker by copying commands and wants to understand and do it properly",
        ],
        "prerequisites": [
            "Comfortable with the command line (cd, ls, editing a file)",
            "Helpful: basic Git and GitHub; no Docker or cloud experience needed",
            "A free GitHub account; the labs run in a GitHub Codespace within the free monthly allowance",
        ],
        "learning_outcomes": [
            "Explain containers, images and how Docker works inside",
            "Run, inspect, limit and debug containers with confidence",
            "Write Dockerfiles that build fast, run safely and produce small images",
            "Share images through registries with good tags and digest pins",
            "Connect containers with networks and keep data with volumes",
            "Run a full stack with Docker Compose for development and production",
            "Keep configuration and secrets out of images, and scan and harden containers",
            "Build, test, scan and push images in GitHub Actions, then deploy and roll back",
        ],
        "seo_title": "Docker Course: Zero to Pro with Hands-On Labs (Docker Engine 29, Compose v5)",
        "seo_description": "Learn Docker from scratch: containers, Dockerfiles, Compose, networking, volumes, secrets, security, CI/CD with GitHub Actions and deployment, with 17 hands-on labs.",
        "tools": ["Docker", "Docker Compose", "BuildKit", "GitHub Actions", "GitHub Container Registry", "GitHub Codespaces", "Trivy", "Docker Scout", "PostgreSQL", "Redis", "Nginx", "Python"],
    },
    "sections": S,
    "notes": [
        "Beginner-to-practitioner course. Explain each term the first time it appears. Name products as examples, never as endorsements. Don't invent version numbers, dates, prices or limits beyond the facts below. Never mention video platforms, calls to action, the old brand or free-course wording (owner rules for the old-course rebuilds).",
        "Facts checked on 25 Dec 2026 (docs.docker.com release notes, GitHub releases, and a live Docker install): Docker Engine 29.10.2 is current (29.10.0 on 16 Nov 2026); Engine 29 uses the containerd image store by default for new installs. Docker Compose v5.8.1 (27 Nov 2026), the docker compose plugin; the top-level version: key is obsolete; Compose v1 (docker-compose, Python) is long retired. Docker Buildx 0.39; BuildKit is the default builder. Docker Desktop 4.96 (Oct 2026); free for personal use, education, non-commercial open source and small businesses (fewer than 250 employees and less than US$10 million annual revenue); larger organizations need a paid subscription. Docker Hub pull limits: 100 pulls per 6 hours unauthenticated (per IPv4 address or IPv6 /64), 200 per 6 hours for signed-in Personal accounts. Docker Hardened Images: free under Apache 2.0 since Dec 2025 (DHI Community), pulled from dhi.io after a free sign-in. GitHub Actions: docker/build-push-action v7, docker/setup-buildx-action v4, docker/login-action v4, docker/metadata-action, docker/setup-qemu-action; cache type=gha. Python base image examples use python:3.13-slim; PostgreSQL examples use postgres:18.",
        "Labs: the learner's own private repository `docker-lab`, opened in a GitHub Codespace from a dev container (mcr.microsoft.com/devcontainers/base:ubuntu-24.04 with the docker-in-docker feature). Each lab works in its own folder (01-first, 02-lifecycle, 03-dockerfile, ...). The guides give every file in full (no template repository): a small FastAPI product API, an nginx web front end, PostgreSQL and Redis. Use only commands and flags that exist in Docker Engine 29 and Compose v5, and run them before writing them down. docker debug needs Docker Desktop: in the Codespace use the netshoot sidecar instead.",
        "docker.* lessons are shared library lessons (registry generator/inputs/docker-shared.md): write them course-neutral (no course name, no 'in this course', no 'in the lab'; 'next' only by topic). Reused lessons (core-containers.01/.02/.03/.06/.07) keep their videos. docker.32 keeps the old shared lesson's exact title because GH-200, DevSecOps and CI/CD also link it.",
    ],
    "source": "planned in a Claude session; content written in the session (owner, 24 Dec: no API key)",
}


def main() -> int:
    for s in S:
        s["lessons"] = [x for x in s["lessons"] if x is not None]
        for lab in s.get("labs", []):
            lab["after_lesson"] = min(lab["after_lesson"], len(s["lessons"]))
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
