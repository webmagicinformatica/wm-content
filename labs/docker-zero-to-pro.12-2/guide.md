# Lab: Deploy with a Docker context, roll out and roll back

**Goal:** start a second Docker engine to stand in for a production server, point a Docker context at it, deploy a small stack (nginx in front of the API) with the API image pinned to a GHCR tag, roll out a new version, and roll back to the previous one.

**Where and cost:** your `docker-lab` Codespace, plus the GitHub website for one pipeline run. About 35 minutes. Nothing here costs money within the free monthly Codespaces and Actions allowances.

## Before you start

- Finish the CI pipeline lab first: this lab pulls `ghcr.io/<your-user>/shop-api:1.0.0`, and the package must be **public** (step 14 of that lab), or you must be logged in to `ghcr.io` in the Codespace.
- Start your `docker-lab` Codespace and open a terminal.

## 1. Start a stand-in server

A real deployment target is a Linux server that you reach over SSH. Here a `docker:dind` container (Docker-in-Docker) plays that server: a complete, separate Docker Engine with its own containers, images and networks.

1. Create the lab folder and start the second engine. `--privileged` is needed to run an engine inside a container; do this only on machines you control. Port 2376 is the engine's API (with TLS), and port 8080 is where the deployed site will answer:

   ```bash
   mkdir -p /workspaces/docker-lab/12-deploy && cd /workspaces/docker-lab/12-deploy
   docker run -d --privileged --name engine2 \
     -p 127.0.0.1:2376:2376 -p 127.0.0.1:8080:8080 docker:dind
   ```

2. The engine creates TLS certificates on its first start. Wait for the client certificate, then copy it out:

   ```bash
   until docker exec engine2 test -f /certs/client/key.pem; do sleep 1; done
   docker cp engine2:/certs/client ./engine2-certs
   printf 'engine2-certs/\n' > .gitignore
   ```

   `engine2-certs` holds the keys that give full control of the engine, so `.gitignore` keeps them out of Git.

## 2. Create a Docker context

3. Create a context named `engine2` that uses those certificates:

   ```bash
   docker context create engine2 --docker "host=tcp://127.0.0.1:2376,ca=$PWD/engine2-certs/ca.pem,cert=$PWD/engine2-certs/cert.pem,key=$PWD/engine2-certs/key.pem"
   docker context ls
   ```

   The list shows `default *` (the current one, your Codespace's engine) and `engine2`. For a real server you would write `--docker "host=ssh://deploy@203.0.113.10"` instead, and your SSH key would do the authentication.

4. Run commands against the new engine and compare:

   ```bash
   until docker --context engine2 info > /dev/null 2>&1; do sleep 1; done
   docker --context engine2 info --format 'name={{.Name}} version={{.ServerVersion}} containers={{.Containers}}'
   docker info --format 'name={{.Name}} containers={{.Containers}}'
   ```

   The first line shows a different host name (the `engine2` container's ID) and `containers=0`: an empty server. The second is your Codespace's own engine. Every `docker` and `docker compose` command takes `--context engine2` in the same way. Passing it on each command, instead of `docker context use engine2`, means you always see where a command goes.

## 3. Deploy the stack pinned to a tag

5. Create `compose.yaml`. The API image name and tag come from variables, and `:?` makes Compose refuse to run without them. The nginx configuration is written inline with `configs:` instead of a bind mount, because a bind mount path is read on the **server**, where your files don't exist:

   ```bash
   cat > compose.yaml <<'EOF'
   name: shop-prod

   services:
     web:
       image: nginx:1.30-alpine
       ports:
         - "8080:80"
       configs:
         - source: nginx_conf
           target: /etc/nginx/conf.d/default.conf
       depends_on:
         api:
           condition: service_healthy
       restart: unless-stopped

     api:
       image: ${IMAGE:?set IMAGE in .env}:${API_TAG:?set API_TAG in .env}
       restart: unless-stopped
       read_only: true
       tmpfs:
         - /tmp
       cap_drop:
         - ALL
       security_opt:
         - no-new-privileges:true
       healthcheck:
         test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]
         interval: 5s
         timeout: 3s
         retries: 5
         start_period: 5s

   configs:
     nginx_conf:
       content: |
         server {
           listen 80;
           resolver 127.0.0.11 valid=10s;
           location / {
             set $$api_upstream http://api:8000;
             proxy_pass $$api_upstream;
           }
         }
   EOF
   ```

   The `resolver` and `set` lines make nginx look up `api` again every few seconds, so it follows the API to its new container after each rollout. `$$` is how you write a literal `$` in a Compose file.

6. Create `.env` with the image and the tag to deploy (Compose reads it on your side, before it talks to the engine):

   ```bash
   OWNER=$(git remote get-url origin | sed -E 's#.*github.com[:/]([^/]+)/.*#\1#' | tr 'A-Z' 'a-z')
   printf 'IMAGE=ghcr.io/%s/shop-api\nAPI_TAG=1.0.0\n' "$OWNER" > .env
   cat .env
   ```

7. Deploy to `engine2` and check health:

   ```bash
   docker --context engine2 compose pull
   docker --context engine2 compose up -d --wait
   docker --context engine2 compose ps
   curl -s localhost:8080/version; echo
   ```

   `pull` downloads the images onto the server first. `up -d --wait` returns when the services are running and the API is healthy. `ps` shows `api` with `(healthy)` and the image `ghcr.io/<your-user>/shop-api:1.0.0`. curl prints `{"version":"1.0.0"}`, served by nginx on the server and passed to the API.

8. Prove where it runs: `docker ps --format '{{.Names}}'` on your default context lists `engine2`, but no `shop-prod` containers. They exist only on the second engine.

## 4. Release and roll out a new version

9. Make a small change to the API and release it as `v1.1.0` through the pipeline:

   ```bash
   cd /workspaces/docker-lab
   sed -i 's/{"id": 3, "name": "Desk lamp", "price": 1299},/{"id": 3, "name": "Desk lamp", "price": 1299},\n    {"id": 4, "name": "Water bottle", "price": 399},/' 12-ci/app/main.py
   grep -n "Water bottle" 12-ci/app/main.py
   git add 12-ci/app/main.py 12-deploy/compose.yaml 12-deploy/.gitignore
   git commit -m "Add a product; deployment files"
   git push
   git tag v1.1.0 && git push origin v1.1.0
   ```

10. In the browser, open the **Actions** tab and wait until the run for `v1.1.0` shows a green check (a minute or two, thanks to the cache). The **shop-api** package page now also lists `1.1.0`.

11. Roll out: change the tag in `.env`, pull, and apply:

    ```bash
    cd /workspaces/docker-lab/12-deploy
    sed -i 's/^API_TAG=.*/API_TAG=1.1.0/' .env
    docker --context engine2 compose pull api
    docker --context engine2 compose up -d --wait
    curl -s localhost:8080/version; echo
    curl -s localhost:8080/products; echo
    ```

    Compose recreates only `api`, the service whose image changed. The version endpoint shows `{"version":"1.1.0"}`, and the products list now includes `Water bottle`.

## 5. Roll back

12. Suppose version 1.1.0 has a problem. Roll back by deploying the previous tag again:

    ```bash
    sed -i 's/^API_TAG=.*/API_TAG=1.0.0/' .env
    time docker --context engine2 compose up -d --wait
    curl -s localhost:8080/version; echo
    docker --context engine2 image ls --format '{{.Repository}}:{{.Tag}}' | grep shop-api
    ```

    The version endpoint shows `{"version":"1.0.0"}` again, and the rollback took only seconds, because the server still had the 1.0.0 image: the image list shows both `1.0.0` and `1.1.0`. This works only because every release has its own tag. With `latest`, there would be no name for "the previous version".

13. For an even stronger pin, a digest can never move. See it with:

    ```bash
    docker --context engine2 image inspect "$(grep IMAGE .env | cut -d= -f2):1.0.0" --format '{{index .RepoDigests 0}}'
    ```

    You could write that `ghcr.io/...@sha256:...` value in `.env` instead of a tag.

## 6. Switch back and clean up the context

14. Check which context is active (it should still be `default`, because you never switched), then remove the deployment and the context:

    ```bash
    docker context ls
    docker --context engine2 compose down
    docker context rm engine2
    ```

## Check your work

- `docker --context engine2 compose ps` showed `api` healthy, running `shop-api:1.0.0` from GHCR, on the second engine only.
- After the rollout, `/version` returned `1.1.0`; after the rollback, `1.0.0` again.
- `docker context ls` lists only `default` at the end.

## Clean up

```bash
docker rm -fv engine2
rm -rf engine2-certs
```

Removing the `engine2` container with `-v` also removes its anonymous volume, where the engine kept every image and container deployed inside it. Without `-v` that volume stays behind and keeps using disk space. Keep the `12-deploy` folder and the GHCR package: the capstone project uses the same approach. Stop the Codespace when you take a break; it keeps your files. Delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
