# Databases in containers: init scripts, configuration and when not to

You need a PostgreSQL database for a new service. Installing it on your laptop means a package manager, a system service and a version that may not match production. With Docker, one command gives you the exact version you want, and deleting it leaves nothing behind. The hard part is not starting a database container. It is keeping its data, configuring it safely, upgrading it and knowing when a container is the wrong home for it.

## Official images and their settings

The official images on Docker Hub, such as `postgres:18`, `mysql` and `redis`, are configured through environment variables that the image's entrypoint script reads on first start.

| Variable | What it does |
|---|---|
| `POSTGRES_PASSWORD` | Password for the superuser. Required unless you choose a trust setting, which you should not. |
| `POSTGRES_USER` | Name of the superuser (default `postgres`). |
| `POSTGRES_DB` | Name of the first database (default: the user name). |
| `POSTGRES_PASSWORD_FILE` | Reads the password from a file instead, for example a Compose secret in `/run/secrets/`. |

The `_FILE` form matters. A password in an environment variable shows up in `docker inspect` and in any tool that lists the container's settings. A file mounted as a secret does not. The MySQL image follows the same pattern with `MYSQL_ROOT_PASSWORD` and `MYSQL_ROOT_PASSWORD_FILE`.

## Data belongs in a named volume

A container's writable layer disappears when the container is removed, so the database files must live in a **named volume**. For `postgres:18`, mount the volume at `/var/lib/postgresql`. The image keeps its data in a version-specific folder below it (`/var/lib/postgresql/18/docker`), which makes major upgrades easier to manage. Older guides mount `/var/lib/postgresql/data`; that path belongs to the images before version 18.

```yaml
services:
  db:
    image: postgres:18
    environment:
      POSTGRES_USER: shop
      POSTGRES_DB: shop
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    secrets: [db_password]
    volumes:
      - db-data:/var/lib/postgresql
      - ./initdb:/docker-entrypoint-initdb.d:ro
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U shop -d shop"]
      interval: 5s
      timeout: 3s
      retries: 10

volumes:
  db-data:

secrets:
  db_password:
    file: ./db_password.txt
```

The health check uses `pg_isready`, which ships in the image and answers only when the server accepts connections. Other services can then wait with `depends_on` and `condition: service_healthy` instead of guessing with a sleep.

## Init scripts run once

Files in `/docker-entrypoint-initdb.d` (`.sql`, `.sql.gz` and `.sh`) run in alphabetical order, but **only when the data directory is empty**, that is, on the very first start with a new volume. On every later start the entrypoint sees existing data and skips them.

This surprises people. You edit `01-schema.sql`, restart the stack and nothing changes, because the volume already holds a database. Init scripts are for creating the first state of a fresh database, such as a role, an extension or sample data for development. Changes to an existing database need a migration.

## Migrations as one-off containers

A **schema migration** is a versioned change to the structure of a database, such as adding a column. Run migrations as a short-lived container that starts, applies the changes and exits:

```bash
docker compose run --rm migrate
```

`run` starts the `migrate` service once (with its dependencies), and `--rm` deletes the container afterwards. The migrate service can use your application image with a migration tool, or the database image with `psql` and a folder of SQL files. Running it as its own step means a failed migration stops the deployment before the new application starts.

## Upgrades: a new major version is not just a new tag

Minor updates (`18.1` to `18.2`) only change the server binaries, so pulling the new tag and recreating the container is enough. **Major versions** (`17` to `18`) store data in an incompatible on-disk format. Pointing `postgres:18` at a volume written by version 17 does not upgrade anything: the container stops with an error and asks you to migrate the data. You need a dump from the old version restored into the new one, or `pg_upgrade`, which converts the data files and needs both versions' binaries. Test the upgrade on a copy first, and pin the major version in your tag so an upgrade only happens when you choose it.

## When not to run your own database

Running a database in a container is excellent for development, tests and small production systems you are ready to look after. A production database usually needs more: replication to a standby, automatic backups, **point-in-time recovery** (restoring to any second, not just the last dump), security patching, monitoring and storage that grows on demand. A **managed database service**, such as Amazon RDS, Azure Database for PostgreSQL or Cloud SQL, does that work for you, at a price. A sensible rule: containers for development and testing everywhere; a managed service in production unless your team has the time and skill to operate the database.

## Try it

1. Start a database with a named volume and an init script:
   ```bash
   mkdir -p initdb && echo "CREATE TABLE notes (id serial PRIMARY KEY, body text);" > initdb/01.sql
   docker run -d --name pg -e POSTGRES_PASSWORD=example -v pgdata:/var/lib/postgresql -v "$PWD/initdb":/docker-entrypoint-initdb.d:ro postgres:18
   ```
2. Wait until `docker exec pg pg_isready` prints `accepting connections`, then run `docker exec pg psql -U postgres -c '\dt'`. The `notes` table is there.
3. Add a second file, `echo "CREATE TABLE tags (id int);" > initdb/02.sql`, then `docker rm -f pg` and run the same `docker run` command again. `\dt` still shows only `notes`: the volume was not empty, so no init script ran.
4. Clean up: `docker rm -f pg && docker volume rm pgdata && rm -r initdb`.

## Common mistakes

- Editing an init script and expecting it to change an existing database. It only runs on an empty data directory.
- Mounting `/var/lib/postgresql/data` on `postgres:18`, or using no volume at all, and losing data when the container is removed.
- Changing `postgres:17` to `postgres:18` on an existing volume and expecting an upgrade.
- Putting the database password in a plain environment variable when `POSTGRES_PASSWORD_FILE` and a secret would keep it out of `docker inspect`.

## Key terms

- **Init scripts**: files in `/docker-entrypoint-initdb.d` that run once, on an empty data directory.
- **`pg_isready`**: a PostgreSQL tool that reports whether the server accepts connections; ideal for health checks.
- **Schema migration**: a versioned change to a database's structure, applied by a one-off container.
- **Major version upgrade**: a move such as 17 to 18 that needs a dump and restore or `pg_upgrade`.
- **Managed database service**: a cloud service that runs the database, its backups, replication and patching for you.
