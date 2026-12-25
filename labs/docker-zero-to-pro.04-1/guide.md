# Lab: Tag, push and pull: a local registry and GitHub Container Registry

**Goal:** push your API image to a registry you run yourself, pull it back by tag and by digest, then log in to GitHub Container Registry (GHCR) with a token, push the same image with a version tag and a commit tag, and run it by digest after removing every local copy.

**Where and cost:** your `docker-lab` Codespace, with the `shop-api:0.3` image from the previous lab, and your GitHub account for GHCR. Private packages on GHCR use your account's free storage and transfer allowance; one small image fits easily, but check the current GitHub Packages billing page, and delete the package at the end if you don't need it. About 30 minutes.

## Before you start

- Open your `docker-lab` Codespace and a terminal, and create this lab's folder:

  ```bash
  mkdir -p /workspaces/docker-lab/04-registry && cd /workspaces/docker-lab/04-registry
  docker images shop-api
  ```

  `shop-api:0.3` is listed. If it isn't, rebuild it: `docker build -t shop-api:0.3 /workspaces/docker-lab/03-dockerfile`.

## 1. Push to a local registry

1. Start the open source registry in a container on port 5000:

   ```bash
   docker run -d --name registry -p 5000:5000 registry:3
   ```

2. Give your image a name that includes the registry, and push it:

   ```bash
   docker tag shop-api:0.3 localhost:5000/shop-api:0.3
   docker push localhost:5000/shop-api:0.3
   ```

   Each layer reports `Pushed`, and the last line is `0.3: digest: sha256:...`. Docker allows plain HTTP only for registries on `localhost`.
3. Ask the registry what it holds, through its HTTP API:

   ```bash
   curl -s localhost:5000/v2/_catalog
   curl -s localhost:5000/v2/shop-api/tags/list
   ```

   You get `{"repositories":["shop-api"]}` and `{"name":"shop-api","tags":["0.3"]}`.
4. Push a second tag of the same image:

   ```bash
   docker tag shop-api:0.3 localhost:5000/shop-api:0.3.0
   docker push localhost:5000/shop-api:0.3.0
   ```

   The layers report `Layer already exists` (a few lines say just `Already exists`) instead of `Pushed`, and the digest is the same as before: same content, same digest.

## 2. Pull back by tag, then by digest

5. Save the digest in a variable and in a file:

   ```bash
   DIGEST=$(docker buildx imagetools inspect localhost:5000/shop-api:0.3 --format '{{.Manifest.Digest}}')
   echo "$DIGEST" | tee local-digest.txt
   ```

   It prints `sha256:` followed by 64 hexadecimal characters, the same value the push printed.
6. Remove the local registry names, then pull by tag:

   ```bash
   docker rmi localhost:5000/shop-api:0.3 localhost:5000/shop-api:0.3.0
   docker pull localhost:5000/shop-api:0.3
   ```

   `rmi` prints `Untagged: ...` for each name. The pull ends with `Digest: sha256:...` (the same digest) and `localhost:5000/shop-api:0.3`.
7. Remove it again and pull by digest:

   ```bash
   docker rmi localhost:5000/shop-api:0.3
   docker pull "localhost:5000/shop-api@$DIGEST"
   docker images --digests localhost:5000/shop-api
   ```

   The image is listed with the TAG `<none>` and your digest: a digest pull names exactly one image, not a tag.
8. Run it by digest to prove the pulled image works, then remove the container:

   ```bash
   docker run -d --name api-local -p 8000:8000 "localhost:5000/shop-api@$DIGEST"
   sleep 5; curl -s localhost:8000/health; echo
   docker rm -f api-local
   ```

   `curl` prints `{"status":"ok"}`.

## 3. Create a GitHub token and log in to GHCR

9. On github.com, select your profile picture (top right), then **Settings > Developer settings > Personal access tokens > Tokens (classic)**.
10. Select **Generate new token > Generate new token (classic)** and fill in:
   - **Note:** `docker-lab ghcr`
   - **Expiration:** **7 days**
   - **Select scopes:** tick **write:packages** (this also ticks **read:packages**). Leave everything else unticked.
11. Select **Generate token** at the bottom and copy the token now: GitHub shows it only once.
12. In the Codespace terminal, read the token without echoing it, then log in through standard input:

    ```bash
    read -s CR_TOKEN
    ```

    Paste the token and press **Enter** (nothing is shown). Then:

    ```bash
    OWNER=$(echo "$GITHUB_USER" | tr '[:upper:]' '[:lower:]')
    echo "$OWNER"
    echo "$CR_TOKEN" | docker login ghcr.io -u "$GITHUB_USER" --password-stdin
    ```

    `GITHUB_USER` is set automatically in a Codespace; `OWNER` is the same name in lower case, because image names must be lower case. The login prints `Login Succeeded`, after a warning that credentials are stored unencrypted in your home folder's `.docker/config.json`. That is why you log out at the end.

## 4. Push to GHCR with a version tag and a commit tag

13. Tag the image with a version and with the current commit's short SHA, and push both:

    ```bash
    SHA=$(git rev-parse --short HEAD)
    docker tag shop-api:0.3 "ghcr.io/$OWNER/shop-api:0.3.0"
    docker tag shop-api:0.3 "ghcr.io/$OWNER/shop-api:sha-$SHA"
    docker push "ghcr.io/$OWNER/shop-api:0.3.0"
    docker push "ghcr.io/$OWNER/shop-api:sha-$SHA"
    ```

    The first push uploads every layer (`Pushed`). The second reports `Layer already exists` (or `Already exists`) for every layer: the registry already has them.
14. Compare the digests:

    ```bash
    GHCR_DIGEST=$(docker buildx imagetools inspect "ghcr.io/$OWNER/shop-api:0.3.0" --format '{{.Manifest.Digest}}')
    echo "$GHCR_DIGEST"; cat local-digest.txt
    ```

    Both lines are identical: the digest depends only on the image's content, not on the registry.
15. Find the package on GitHub: select your profile picture, **Your profile**, then the **Packages** tab. `shop-api` is listed, marked **Private**. Open it to see both tags. Optionally, connect it to your repository: on the package page select **Connect Repository** and choose `docker-lab`.

## 5. Run by digest from a clean machine, then log out

16. Remove every local copy of the image, then run it by digest from GHCR:

    ```bash
    IMAGE_ID=$(docker image inspect --format '{{.Id}}' shop-api:0.3)
    docker rmi -f "$IMAGE_ID"
    docker images | grep shop-api
    docker run -d --name api -p 8000:8000 "ghcr.io/$OWNER/shop-api@$GHCR_DIGEST"
    sleep 5; curl -s localhost:8000/products
    ```

    `docker rmi -f` with the image ID removes every name the image has (`Untagged: ...` for each, then `Deleted: sha256:...`), so `docker images | grep shop-api` prints nothing. The run pulls the image from `ghcr.io`, and `curl` returns the product list: the image contains everything it needs.
17. Write the digest into a note, log out and forget the token:

    ```bash
    echo "ghcr.io/$OWNER/shop-api:0.3.0@$GHCR_DIGEST" > pinned-image.txt
    docker logout ghcr.io
    unset CR_TOKEN
    ```

    `docker logout` prints `Removing login credentials for ghcr.io`.
18. Commit the notes:

    ```bash
    cd /workspaces/docker-lab
    git add 04-registry
    git commit -m "Docker lab: local registry and GHCR, pinned by digest"
    git push
    ```

## Check your work

- The image ran after being pulled by digest from the local registry (step 8) and from `ghcr.io` (step 16).
- `shop-api` appears under **Packages** on your GitHub profile with the tags `0.3.0` and `sha-...`.
- `pinned-image.txt` holds a tag-and-digest reference, and the local and GHCR digests matched.

## Clean up

- Remove this lab's containers:

  ```bash
  docker rm -f -v api registry
  docker ps -a
  ```

  `docker ps -a` is empty. The registry keeps its images in an anonymous volume, and `-v` removes that volume together with the container.
- If you don't need the package: on its page on GitHub, open **Package settings**, scroll to **Danger Zone**, select **Delete this package** and confirm with its name.
- Delete the token: **Settings > Developer settings > Personal access tokens > Tokens (classic)**, select **Delete** next to `docker-lab ghcr` and confirm. It also expires by itself after 7 days.
- Stop the Codespace when you take a break (it keeps your files); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
