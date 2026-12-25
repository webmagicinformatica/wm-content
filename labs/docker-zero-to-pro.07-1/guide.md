# Lab: One image, three environments, and a leaked secret fixed

**Goal:** run one API image as development, test and production with env files; see the difference between `.env` interpolation and `env_file`; find a "deleted" secret in an image layer and fix the build with a secret mount; and give PostgreSQL its password through a Compose secret.

**Where and cost:** your `docker-lab` Codespace (Docker Engine 29, Docker Compose v5). About 35 minutes, within the free monthly Codespaces allowance.

## Before you start

- Open your `docker-lab` Codespace (**Code > Codespaces** on the repository page).
- Check that ports 8000 to 8003 are free: `docker ps` should list no containers from earlier labs.

## 1. One image with settings from the environment

1. Create the lab folder and a small API whose `/config` endpoint shows three settings read from environment variables:

   ```bash
   mkdir -p /workspaces/docker-lab/07-config/api/app
   cd /workspaces/docker-lab/07-config
   cat > api/app/main.py <<'EOF'
   import os

   from fastapi import FastAPI

   app = FastAPI(title="Shop API")


   @app.get("/config")
   def config():
       # Settings come from the environment, with safe defaults.
       return {
           "app_env": os.getenv("APP_ENV", "development"),
           "log_level": os.getenv("LOG_LEVEL", "info"),
           "discounts": os.getenv("FEATURE_DISCOUNTS", "off"),
       }
   EOF
   touch api/app/__init__.py
   printf 'fastapi==0.168.4\nuvicorn==0.58.0\n' > api/requirements.txt
   cat > api/Dockerfile <<'EOF'
   FROM python:3.13-slim
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   COPY app/ app/
   ENV APP_ENV=development
   EXPOSE 8000
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
   EOF
   docker build -t shop-api:07 api
   ```

   `ENV APP_ENV=development` is only a default baked into the image. Everything else comes from outside.
2. Write one env file per environment, one `KEY=value` per line:

   ```bash
   printf 'APP_ENV=development\nLOG_LEVEL=debug\nFEATURE_DISCOUNTS=on\n' > dev.env
   printf 'APP_ENV=test\nLOG_LEVEL=info\nFEATURE_DISCOUNTS=on\n' > test.env
   printf 'APP_ENV=production\nLOG_LEVEL=warning\nFEATURE_DISCOUNTS=off\n' > prod.env
   ```

3. Run the **same image** three times, once per file, and ask each for its settings:

   ```bash
   docker run -d --name api-dev --env-file dev.env -p 8001:8000 shop-api:07
   docker run -d --name api-test --env-file test.env -p 8002:8000 shop-api:07
   docker run -d --name api-prod --env-file prod.env -p 8003:8000 shop-api:07
   sleep 3
   for p in 8001 8002 8003; do curl -s localhost:$p/config; echo; done
   ```

   Three different answers from one image: `development`/`debug`/`on`, `test`/`info`/`on` and `production`/`warning`/`off`.
4. See which value wins when a variable is set twice:

   ```bash
   docker run --rm --env-file prod.env -e LOG_LEVEL=debug shop-api:07 env | grep -E 'APP_ENV|LOG_LEVEL'
   docker run --rm shop-api:07 env | grep APP_ENV
   docker rm -f api-dev api-test api-prod
   ```

   The first prints `APP_ENV=production` and `LOG_LEVEL=debug`: `-e` beats `--env-file`. The second prints `APP_ENV=development`, the image's `ENV` default, used only because nothing else set it.

## 2. .env interpolation versus env_file

5. Create a `.env` file and a `compose.yaml` that uses it:

   ```bash
   cat > .env <<'EOF'
   # Read by Compose to fill in ${...} in compose.yaml. Not passed into containers.
   API_TAG=07
   API_PORT=8000
   APP_ENV=from-dot-env
   EOF
   cat > compose.yaml <<'EOF'
   services:
     api:
       image: shop-api:${API_TAG}
       ports:
         - "${API_PORT:-8000}:8000"
       env_file:
         - prod.env
       environment:
         LOG_LEVEL: error
   EOF
   docker compose config
   ```

   Read the output: `image: shop-api:07` and `published: "8000"` were filled in from `.env`. Under `environment:` you see `APP_ENV: production` and `FEATURE_DISCOUNTS: "off"` from `prod.env`, and `LOG_LEVEL: error`, because `environment:` wins over `env_file:`. The `APP_ENV=from-dot-env` line from `.env` appears nowhere: `.env` only fills in `${...}` placeholders.
6. Start it and check what the container really got:

   ```bash
   docker compose up -d
   sleep 3
   docker compose exec api env | grep -E 'APP_ENV|LOG_LEVEL|FEATURE|API_'
   curl -s localhost:8000/config; echo
   ```

   `env` shows `APP_ENV=production`, `FEATURE_DISCOUNTS=off` and `LOG_LEVEL=error`, and no `API_TAG` or `API_PORT`. The API answers with the same values.
7. Shell variables beat `.env` for interpolation:

   ```bash
   API_PORT=8009 docker compose config | grep published
   docker compose down
   ```

   It prints `published: "8009"`.

## 3. Find a leaked secret

8. Make a fake token and a Dockerfile that copies it in, uses it and deletes it:

   ```bash
   mkdir -p leak && cd leak
   echo "tok_live_EXAMPLE123456" > api-token.txt
   cat > Dockerfile.leaky <<'EOF'
   FROM alpine:3.25
   COPY api-token.txt /tmp/api-token.txt
   RUN echo "calling the private API with $(cat /tmp/api-token.txt | cut -c1-4)..." \
       && rm /tmp/api-token.txt
   EOF
   docker build -f Dockerfile.leaky -t leaky .
   docker run --rm leaky ls /tmp
   docker history leaky
   ```

   `ls /tmp` prints nothing: the file looks gone. But `docker history` lists a `COPY api-token.txt /tmp/api-token.txt` layer of a few kilobytes.
9. Save the image and look inside its layers:

   ```bash
   docker save leaky -o leaky.tar
   mkdir -p leaky && tar -xf leaky.tar -C leaky
   for b in leaky/blobs/sha256/*; do
     if tar -tf "$b" 2>/dev/null | grep -q 'tmp/api-token.txt'; then
       echo "found in $b"
       tar -xOf "$b" tmp/api-token.txt
     fi
   done
   ```

   It prints `found in leaky/blobs/sha256/...` and then `tok_live_EXAMPLE123456`. Anyone who can pull the image can do this. With a real token, you would now **rotate** it (revoke it and create a new one), then fix the build.

## 4. Fix it with a build secret

10. Use a secret mount instead. The token is a file at `/run/secrets/api_token` during that one `RUN`, and nowhere else:

    ```bash
    cat > Dockerfile.fixed <<'EOF'
    # syntax=docker/dockerfile:1
    FROM alpine:3.25
    RUN --mount=type=secret,id=api_token \
        echo "calling the private API with $(cut -c1-4 /run/secrets/api_token)..."
    EOF
    docker build --no-cache --progress=plain -f Dockerfile.fixed \
      --secret id=api_token,src=api-token.txt -t fixed . 2>&1 | grep calling
    ```

    The build log shows `calling the private API with tok_...`: the secret was there during the build.
11. Prove nothing is left:

    ```bash
    docker history --no-trunc fixed
    docker save fixed -o fixed.tar
    mkdir -p fixed && tar -xf fixed.tar -C fixed
    for b in fixed/blobs/sha256/*; do tar -tf "$b" 2>/dev/null | grep -E 'api-token|run/secrets'; done
    echo "search finished"
    cd ..
    ```

    The history shows the `RUN` line (recorded as `RUN /bin/sh -c echo ...`) without any token value, and the layer search prints nothing before `search finished`.

## 5. A Compose secret for PostgreSQL

12. Generate a random database password into a file, and keep secret files out of Git:

    ```bash
    mkdir -p secrets
    openssl rand -hex 16 > secrets/db_password.txt
    printf 'secrets/\nleak/api-token.txt\nleak/*.tar\nleak/leaky/\nleak/fixed/\n' > .gitignore
    ```

13. Replace `compose.yaml` with a version that adds PostgreSQL. Its password comes from a Compose secret through `POSTGRES_PASSWORD_FILE`:

    ```bash
    cat > compose.yaml <<'EOF'
    services:
      api:
        image: shop-api:${API_TAG}
        ports:
          - "${API_PORT:-8000}:8000"
        env_file:
          - prod.env
        environment:
          LOG_LEVEL: error

      db:
        image: postgres:18
        environment:
          POSTGRES_USER: shop
          POSTGRES_DB: shop
          POSTGRES_PASSWORD_FILE: /run/secrets/db_password
        secrets:
          - db_password
        healthcheck:
          test: ["CMD-SHELL", "pg_isready -h localhost -U shop -d shop"]
          interval: 5s
          timeout: 3s
          retries: 5
          start_period: 10s

    secrets:
      db_password:
        file: ./secrets/db_password.txt
    EOF
    docker compose up -d --wait
    ```

    `--wait` returns when both services are running and `db` is healthy.
14. Look at where the password is, and where it is not:

    ```bash
    docker compose exec db ls -l /run/secrets
    docker compose exec db env | grep POSTGRES
    docker compose exec api ls /run/secrets
    ```

    `db` has a `db_password` file in `/run/secrets`. Its environment has only `POSTGRES_PASSWORD_FILE=/run/secrets/db_password`, never the password itself. `api` didn't list the secret, so it gets `No such file or directory`.
15. Prove PostgreSQL really uses that password, from a one-off container on the project network:

    ```bash
    docker compose run --rm --no-deps -e PGPASSWORD="$(cat secrets/db_password.txt)" db \
      psql -h db -U shop -d shop -c 'SELECT current_user;'
    docker compose run --rm --no-deps -e PGPASSWORD=wrong db \
      psql -h db -U shop -d shop -c 'SELECT 1;'
    ```

    The first prints `shop` and `(1 row)`. The second fails with `password authentication failed for user "shop"`.
16. Commit your work (the `.gitignore` keeps the secret files out):

    ```bash
    cd /workspaces/docker-lab
    git add 07-config
    git status --short 07-config
    git commit -m "Lab 07: configuration and secrets"
    git push
    ```

    `git status` lists the Dockerfiles, env files, `compose.yaml` and `.gitignore`, but not `secrets/db_password.txt` or `leak/api-token.txt`.

## Check your work

- The same `shop-api:07` image answered with three different configurations.
- `docker compose config` showed `.env` filling in `${...}` while `env_file` set the container's variables.
- The token was found in a layer of `leaky` and nowhere in `fixed`.
- PostgreSQL accepted the password from `/run/secrets/db_password` and rejected a wrong one.

## Clean up

```bash
cd /workspaces/docker-lab/07-config
docker compose down -v
docker image rm shop-api:07 leaky fixed
rm -f leak/*.tar && rm -rf leak/leaky leak/fixed
docker ps -a
```

`docker ps -a` shows no containers from this lab. Keep the `07-config` folder. Stop the Codespace when you take a break (**Code > Codespaces > ... > Stop codespace**); it keeps your files. Delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
