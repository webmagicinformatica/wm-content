# Secrets done right: build secrets and Compose secrets

A Dockerfile needs a token to download a private package, so it copies a `.npmrc` or `pip.conf` file in, installs the package, and deletes the file in the next line. The image looks clean, and the file is not there when you run a shell. But anyone who pulls the image can still get the token out in a minute. Secrets need different tools from ordinary settings, both at build time and at run time.

## What never goes in an image

An image is a stack of layers, and every layer is kept. Deleting a file in a later layer only hides it; the earlier layer still contains it. So all of these leak:

- `COPY .env .` or `COPY id_rsa /root/.ssh/`, even if a later `RUN rm` deletes the file;
- `ARG NPM_TOKEN` used in a `RUN` line: build arguments are recorded in the image's history;
- `ENV API_KEY=...`: baked into the image config, visible to `docker inspect` and every container.

Pushing the image to a registry shares the secret with everyone who can pull it.

## Finding leaks

`docker history --no-trunc <image>` shows every instruction, including the values of build arguments used in `RUN` lines. To look inside layers, save the image and unpack it:

```bash
docker save shop-api:leaky -o leaky.tar
mkdir leaky && tar -xf leaky.tar -C leaky
```

Each layer is a tar archive under `blobs/sha256/`; listing them with `tar -tf` shows files that were "deleted" later. **Secret scanners** such as Trivy (`trivy image --scanners secret`) and Gitleaks automate the search. If a secret ever reached an image or a registry, treat it as exposed: **rotate it**, then fix the build.

## Build secrets: RUN --mount=type=secret

BuildKit, the default builder, can lend a secret to **one `RUN` instruction** without writing it to any layer:

```dockerfile
# syntax=docker/dockerfile:1
FROM python:3.13-slim
RUN --mount=type=secret,id=pip_token \
    PIP_INDEX_URL="https://user:$(cat /run/secrets/pip_token)@pypi.example.com/simple" \
    pip install --no-cache-dir private-package
```

```bash
docker build --secret id=pip_token,src=./pip_token.txt -t shop-api .
```

During that `RUN`, the secret is a file at `/run/secrets/pip_token` (add `env=PIP_TOKEN` to the mount to get it as an environment variable instead). When the instruction finishes, it is gone: it is not in the layer, not in the history and not in the build cache key. Think of a visitor badge returned at the door: it opens one room, once, and never leaves with you.

A secret can also come from an environment variable: `--secret id=pip_token,env=PIP_TOKEN`.

## SSH mounts for private Git repositories

When a build clones a private Git repository, don't copy an SSH key in. Forward your SSH agent instead:

```dockerfile
RUN --mount=type=ssh git clone git@github.com:my-org/private-lib.git
```

```bash
docker build --ssh default .
```

The build uses your agent's key for that `RUN` only; the key never enters the image.

## Compose secrets at run time

At run time, Compose can give a container secrets as **files**:

```yaml
services:
  db:
    image: postgres:18
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    secrets:
      - db_password

secrets:
  db_password:
    file: ./secrets/db_password.txt
```

The top-level `secrets:` section says where each secret comes from: a `file:` or an `environment:` variable on the host. Each service lists the secrets it needs, and Compose mounts each one read-only at **`/run/secrets/<name>`**. A service that doesn't list a secret can't see it.

Files are safer than environment variables: they don't show up in `docker inspect`, they aren't inherited by every child process, and they are less likely to end up in logs.

## The _FILE convention

Many official images, including `postgres`, `mysql` and `mariadb`, accept a `_FILE` variant of their sensitive variables. `POSTGRES_PASSWORD_FILE=/run/secrets/db_password` tells the image's entrypoint to read the password from that file. For your own apps, do the same: read a path from an environment variable, then read the secret from the file.

Keep the secret files themselves out of Git with `.gitignore`.

## Rotation and real secret stores

On one host, Compose secrets from files are a big step up. In larger systems, secrets live in a dedicated store, such as HashiCorp Vault, a cloud secret manager or Kubernetes Secrets, which adds access control, audit logs and **rotation**: replacing a secret on a schedule or after a leak. Design apps to read secrets at start-up, so rotation is a restart, not a rebuild.

## Try it

1. Write a Dockerfile with `FROM alpine` and `RUN --mount=type=secret,id=demo cat /run/secrets/demo > /dev/null && echo used`.
2. Build it with `echo hello > demo.txt` and `docker build --secret id=demo,src=demo.txt -t secret-demo .`.
3. Run `docker history --no-trunc secret-demo` and confirm that `hello` appears nowhere.
4. Run `docker run --rm secret-demo ls /run/secrets` and see that the folder is empty or missing.
5. Clean up: `docker rmi secret-demo` and delete `demo.txt`.

## Common mistakes

- Deleting a copied secret in a later `RUN` and believing it is gone.
- Passing tokens as `--build-arg`.
- Putting database passwords in `environment:` in a committed Compose file.
- Committing the secret files that Compose reads.
- Fixing the Dockerfile but not rotating a secret that already leaked.

## Key terms

- **Build secret**: a secret lent to one `RUN` instruction with `RUN --mount=type=secret`; never stored in a layer.
- **SSH mount**: `RUN --mount=type=ssh`; uses the host's SSH agent during one instruction.
- **Compose secret**: a file mounted read-only at `/run/secrets/<name>` in the services that list it.
- **_FILE convention**: a variable such as `POSTGRES_PASSWORD_FILE` that points to a file holding the secret.
- **Rotation**: replacing a secret with a new one, on a schedule or after a leak.
