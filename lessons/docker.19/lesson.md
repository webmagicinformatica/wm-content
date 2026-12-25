# Configuration with environment variables: -e, env files and one image for every environment

Your API talks to a local database in development, a test database in CI and the real one in production. One way to handle that is to build three images, each with its own settings inside. Then the image you tested is not the image you ship, and a settings change means a rebuild. The better way is **one image for every environment**, with the configuration supplied from outside when the container starts.

## One image, configuration from the environment

The **twelve-factor app** guidelines, a widely used set of rules for building services, say: keep configuration in the environment, separate from the code. For containers, that means:

- build the image **once**;
- promote the **same image** from development to test to production;
- pass database addresses, log levels and feature flags as **environment variables** when the container runs.

Think of it as one phone with different SIM cards: the phone doesn't change, only the card you put in.

In the code, read the variable and give a safe default:

```python
import os

APP_ENV = os.getenv("APP_ENV", "development")
LOG_LEVEL = os.getenv("LOG_LEVEL", "info")
```

Reading settings at start-up has another benefit: changing a log level or a feature flag needs only a container restart with new values, not a new build, a new scan and a new release.

## Passing variables with docker run

```bash
docker run --rm -e APP_ENV=production -e LOG_LEVEL=warning shop-api
```

With many variables, put them in a file, one `KEY=value` per line:

```text
# prod.env
APP_ENV=production
LOG_LEVEL=warning
DATABASE_HOST=db.internal.example.com
```

```bash
docker run --rm --env-file prod.env shop-api
```

`-e` wins over `--env-file` for the same key, and both win over an `ENV` default baked into the image.

## In Compose: environment and env_file

```yaml
services:
  api:
    image: shop-api
    env_file:
      - ./config/prod.env
    environment:
      LOG_LEVEL: debug
```

`env_file:` loads every line of a file into the container. `environment:` sets individual variables and wins over `env_file:` for the same key.

## .env is something else

This is the most common confusion in Compose. A file called **`.env`** in the project folder is **not** passed into containers. Compose uses it for **interpolation**: replacing `${VAR}` placeholders in `compose.yaml` before anything runs.

```text
# .env
API_TAG=1.4.2
WEB_PORT=8080
```

```yaml
services:
  api:
    image: shop-api:${API_TAG}
    ports:
      - "${WEB_PORT:-8080}:8000"
```

| | `.env` | `env_file:` |
|---|---|---|
| Read by | Compose, when it reads `compose.yaml` | Compose, then passed to the container |
| Purpose | Fill in `${VAR}` in the Compose file | Set variables **inside** the container |
| The app sees it | No, only what the file then sets | Yes |

The shell's own environment also feeds interpolation and wins over `.env`: `API_TAG=1.5.0 docker compose up -d` overrides the file.

## Precedence inside the container

When the same variable is set in several places, Compose uses this order, highest first:

1. `docker compose run -e KEY=value` on the command line;
2. `environment:` in the Compose file (its values may themselves come from the shell or `.env` through interpolation);
3. `env_file:`;
4. `ENV` in the image's Dockerfile.

## See what a container really got

Two commands settle every argument:

```bash
docker compose config                 # the file after interpolation and merging
docker compose exec api env           # the variables the running process sees
```

`docker exec <container> env` works the same way for plain containers, and `docker inspect` shows the configured environment under `Config.Env`.

## What not to put in environment variables

Environment variables are fine for settings, but they are not a safe place for secrets. They appear in `docker inspect`, they are inherited by every child process, and they often end up in logs, error reports and crash dumps. Passwords, keys and tokens should come in as **secrets**, files mounted at run time, which are covered when we look at Compose secrets and build secrets.

## Try it

1. Run `docker run --rm -e APP_ENV=test alpine env` and find `APP_ENV=test` in the output.
2. Save `APP_ENV=production` in a file called `prod.env` and run `docker run --rm --env-file prod.env alpine env`.
3. Run both together with `-e APP_ENV=override` added and see that `-e` wins.
4. In a Compose project, add `.env` with `TAG=3.20`, use `image: alpine:${TAG}`, and check the result with `docker compose config`.
5. Clean up: the `--rm` containers removed themselves; delete `prod.env` if you don't need it.

## Common mistakes

- Building one image per environment instead of configuring one image.
- Expecting variables in `.env` to appear inside the container.
- Putting passwords in `environment:` and committing the file.
- Quoting values in env files (`KEY="value"`) and getting the quotes as part of the value in some tools. Keep values plain.
- Guessing which value won instead of checking with `docker compose config` and `env`.

## Key terms

- **Twelve-factor config**: keeping configuration in the environment, separate from the code and the image.
- **-e / --env-file**: set variables for `docker run`, one at a time or from a file.
- **environment: / env_file:**: the Compose equivalents.
- **.env file**: values Compose uses to fill in `${VAR}` in the Compose file.
- **Interpolation**: replacing `${VAR}` placeholders before the configuration is used.
