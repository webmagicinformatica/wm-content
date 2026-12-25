# Writing compose.yaml: services, networks, volumes and healthy dependencies

You run `docker compose up`, and the API crashes with "connection refused" on its first try. A second later the database is ready, but the API has already given up. Compose did start the database first. It just didn't wait for it to be **ready**. A well-written `compose.yaml` fixes that, and much more. This page walks through a complete file for a web front end, an API, PostgreSQL and Redis.

## A complete example

```yaml
name: shop

services:
  web:
    image: nginx:1.30
    ports:
      - "${WEB_PORT:-8080}:80"
    depends_on:
      - api
    networks: [front]

  api:
    build: ./api
    environment:
      DATABASE_URL: postgresql://shop:${DB_PASSWORD:-example}@db:5432/shop
      REDIS_HOST: cache
    depends_on:
      db:
        condition: service_healthy
      cache:
        condition: service_started
    restart: unless-stopped
    init: true
    networks: [front, back]

  db:
    image: postgres:18
    environment:
      POSTGRES_USER: shop
      POSTGRES_PASSWORD: ${DB_PASSWORD:-example}
      POSTGRES_DB: shop
    volumes:
      - dbdata:/var/lib/postgresql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -h localhost -U shop -d shop"]
      interval: 5s
      timeout: 3s
      retries: 5
      start_period: 10s
    networks: [back]

  cache:
    image: redis:8
    networks: [back]

volumes:
  dbdata:

networks:
  front:
  back:
```

## Services

Each entry under `services:` becomes one or more containers. The common keys mirror `docker run` flags:

| Key | Like | What it does |
|---|---|---|
| `image` | the image name | Which image to run |
| `build` | `docker build` | Build the image from a folder with a Dockerfile |
| `ports` | `-p` | Publish `host:container` ports |
| `environment` | `-e` | Set environment variables |
| `volumes` | `-v` | Mount volumes or bind mounts |
| `networks` | `--network` | Which networks to join |
| `command` | arguments after the image | Override the image's default command |

A service can have both `image` and `build`: Compose builds the image and tags it with that name.

Quote port mappings (`"8080:80"`). YAML can read some unquoted `number:number` values as other types, and quotes avoid the surprise.

## Top-level volumes and networks

Named volumes and custom networks are declared once at the top level, then used by name in services. `dbdata` keeps the database's files across `docker compose down` and `up`. Compose prefixes names with the project, so the volume is really `shop_dbdata`.

If you declare no networks, every service joins one `default` network. Declaring `front` and `back` separates tiers: `web` shares only `front` with `api`, so it can't even resolve `db`.

## depends_on and health

Plain `depends_on: [api]` only controls **start order**: Compose starts `api` before `web`, and doesn't check whether it is ready. The long form adds a **condition**:

| Condition | Compose waits until the dependency... |
|---|---|
| `service_started` | has started (the default) |
| `service_healthy` | reports **healthy** from its healthcheck |
| `service_completed_successfully` | has run and exited with code 0, such as a migration job |

`service_healthy` needs a **healthcheck** on the dependency. For PostgreSQL, `pg_isready` checks that the server accepts connections. `-h localhost` makes it test over TCP, the way other containers connect: on its first start the image runs a temporary setup server that listens only on a local socket, and a check without `-h` can pass too early. `start_period` gives the database time to initialise before failures count, `interval` sets how often to test, and `retries` how many failures in a row mark it unhealthy. Think of it as waiting for the oven to reach temperature before putting the bread in.

`depends_on` matters only at start-up. If the database restarts later, your app should still retry connections on its own.

## Restart and init

- `restart:` takes the same policies as `docker run`: `no`, `always`, `on-failure` and `unless-stopped`.
- `init: true` runs a tiny init process as PID 1 that forwards stop signals and cleans up finished child processes, like `docker run --init`.

## Variables from .env

Compose reads a file called `.env` in the project folder and substitutes `${VAR}` in `compose.yaml`. `${DB_PASSWORD:-example}` uses `example` when the variable is unset or empty. Shell environment variables take priority over `.env`. This is called **interpolation**: it changes the file before anything runs. Keep `.env` out of Git when it holds real passwords.

## Check the result with docker compose config

```bash
docker compose config
```

This prints the final file after interpolation and merging, with defaults filled in. It is the quickest way to catch a typo, an unset variable or a wrong indent before anything starts. Add `--quiet` to only validate.

## Try it

1. Save the example as `compose.yaml` in a folder, with a minimal `api/Dockerfile` (or replace `build: ./api` with `image: nginx:1.30` for this test).
2. Run `docker compose config` and find the database password filled in from the default.
3. Run `docker compose up -d` and watch `db` reach **Healthy** before `api` starts.
4. Run `docker compose ps` and see `(healthy)` in the status column for `db`.
5. Clean up with `docker compose down`.

## Common mistakes

- `depends_on` with no condition, then a race at start-up.
- `condition: service_healthy` on a service with no healthcheck, which fails because the service can never become healthy.
- Unquoted port mappings, or tabs in YAML. Use spaces only.
- Using `localhost` for the database host instead of the service name.
- Committing a `.env` file with real passwords.

## Key terms

- **Service**: one part of the app; one or more containers from the same image.
- **Healthcheck**: a command Docker runs inside a container to decide if it is healthy.
- **depends_on condition**: what Compose waits for before starting a service.
- **Interpolation**: replacing `${VAR}` in the Compose file with values from the shell or `.env`.
- **docker compose config**: prints the final, merged and interpolated configuration.
