# Pushing and pulling safely: tokens, private images and digest pins

You need to push an image to a private registry from a shared build machine. The quick way is `docker login -u me -p MyPassword`, and it works. It also leaves your password in the shell history, in the process list while it runs, and on disk in a file anyone with access to your home folder can read. A few habits make sharing images safe: tokens instead of passwords, input that never touches the history, and pulling by an identifier that can't change.

## Log in with a token, through standard input

Registries accept **access tokens** in place of passwords. A token can be limited to what it needs (for example, only pushing packages), given an expiry date, and revoked without changing your account password.

Pass it on **standard input**, never as an argument:

```bash
echo "$CR_TOKEN" | docker login ghcr.io -u my-user --password-stdin
```

`--password-stdin` reads the secret from the pipe, so it never appears in `history` or in `ps` output. Put the token in the environment variable from a secret store or a prompt such as `read -s CR_TOKEN`, not by typing it into a command.

## Where Docker keeps credentials

After a login, Docker stores credentials per registry:

- With a **credential helper**, they go into the operating system's secure store: `osxkeychain` on macOS, `wincred` on Windows, `pass` or `secretservice` on Linux. Docker Desktop sets one up for you.
- Without a helper, they go into **`~/.docker/config.json`**, base64-encoded, which is not encryption. `docker login` warns you about this.

`docker logout ghcr.io` removes the stored credential for that registry. Log out on shared machines when you're done.

## GitHub Container Registry

For `ghcr.io`, GitHub decides who can push and pull:

- From your own machine or a Codespace, use a GitHub **personal access token (classic)** with the `write:packages` scope (it includes `read:packages`). Your GitHub user name is the login name.
- In **GitHub Actions**, use the built-in `GITHUB_TOKEN` with `permissions: packages: write` in the workflow. No personal token is stored anywhere.
- A new package pushed from your account starts **private**. You can change its visibility and connect it to a repository in the package's settings on GitHub, or connect it automatically with the label `org.opencontainers.image.source` pointing at the repository URL.

## Push and pull

```bash
docker tag inventory-api:1.4.2 ghcr.io/my-user/inventory-api:1.4.2
docker push ghcr.io/my-user/inventory-api:1.4.2
```

An image is a set of layers, and the registry stores each layer once by its hash. When you push a second tag of the same image, or a new version that shares the base image, the output shows **`Layer already exists`** for those layers and only uploads what's new. That's why the second push of a similar image is fast.

Pulling a **private** image needs a login with at least read access. Without it, the registry answers as if the image doesn't exist, with an error such as `denied` or `not found`.

## Pin by digest

A tag can move. A **digest** can't: it is the SHA-256 hash of the image's manifest, so it changes if a single byte of the image changes. Find it in the push output (`1.4.2: digest: sha256:...`) or with:

```bash
docker images --digests ghcr.io/my-user/inventory-api
docker buildx imagetools inspect ghcr.io/my-user/inventory-api:1.4.2
```

Then pull or run by digest:

```bash
docker pull ghcr.io/my-user/inventory-api@sha256:<digest>
```

You can write **tag and digest together**, `inventory-api:1.4.2@sha256:...`. The digest decides what is pulled; the tag is there for people reading it. This is how you pin images in Compose files and deployment manifests:

```yaml
services:
  api:
    image: ghcr.io/my-user/inventory-api:1.4.2@sha256:<digest>
```

If someone pushes a different image under `1.4.2`, deployments pinned by digest keep running exactly what was tested.

## Prove the image stands alone

An image that only works on the machine that built it isn't shippable. To check, remove every local copy and pull it back from the registry:

```bash
docker rmi ghcr.io/my-user/inventory-api:1.4.2 inventory-api:1.4.2
docker run --rm -p 8000:8000 ghcr.io/my-user/inventory-api@sha256:<digest>
```

If it starts, everything it needs is inside the image. In CI this happens naturally, because every run starts from a clean machine.

## Worked example: a local registry

You can practise with no account at all, using the open source registry image:

```bash
docker run -d --name registry -p 5000:5000 registry:3
docker tag inventory-api:1.4.2 localhost:5000/inventory-api:1.4.2
docker push localhost:5000/inventory-api:1.4.2
```

Push the same image under a second tag and the layers report `Layer already exists`. Docker allows plain HTTP for registries on `localhost`; any other registry must use HTTPS unless the engine is configured to trust it as an insecure registry.

## Try it

1. Start the local registry above and push an image to it.
2. Tag the same image `1.4.3` and push again; look for `Layer already exists`.
3. Run `docker images --digests localhost:5000/inventory-api` and copy the digest.
4. Remove the local copies with `docker rmi`, then run the image by digest.
5. Clean up: `docker rm -f registry` and `docker rmi` the images you tagged.

## Common mistakes

- `docker login -p` with a password, leaving it in the shell history.
- Using your account password instead of a scoped token.
- Leaving credentials in `config.json` on a shared machine without logging out.
- Pinning only a tag in production, then wondering why a restart changed behaviour.

## Key terms

- **Access token**: a revocable credential with limited scope, used in place of a password.
- **Credential helper**: a program that stores registry credentials in the operating system's secure store.
- **Digest**: the SHA-256 hash that identifies one exact image.
- **Digest pin**: referring to an image as `name@sha256:...` so it can't change.
