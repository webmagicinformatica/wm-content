# The Compose workflow: up, down, logs, exec, scaling and profiles

Writing a `compose.yaml` is the first half of the job. The second half is living with it every day: starting the stack, reading one service's logs, opening a shell in the database, running a one-off command, scaling a service, and stopping it all without losing data by accident. This page covers the commands you'll type most often, and the two that can surprise you.

## Start, check and follow

```bash
docker compose up -d
docker compose ps
docker compose logs -f api
```

- `up -d` creates and starts everything in the background. Run it again after editing the file, and Compose **recreates only the services whose configuration changed**; the rest keep running.
- `ps` lists the project's containers with their state, health and ports.
- `logs -f api` follows one service's logs. Without a service name, you get every service, interleaved and coloured by service. Add `--tail 50` to start with the last 50 lines.

## Rebuild and pull

- `docker compose up -d --build` rebuilds images for services with a `build:` key before starting. Without `--build`, Compose builds an image only if it doesn't exist yet, so code changes can be silently ignored.
- `docker compose pull` downloads newer versions of the images the file names; follow it with `up -d` to recreate the containers on the new images.

## exec and run: inside a service

The two commands look alike but do different things:

| | `docker compose exec` | `docker compose run --rm` |
|---|---|---|
| Container | An **existing, running** service container | A **new, one-off** container for the service |
| Typical use | Look inside, open a shell or a database client | Migrations, tests, scripts, admin tasks |
| Example | `docker compose exec db psql -U shop shop` | `docker compose run --rm api python manage.py migrate` |
| Afterwards | The service keeps running | With `--rm`, the one-off container is removed |

A `run` container gets the service's image, environment, volumes and networks, but **not its published ports** (add `--service-ports` if you need them). Without `--rm`, one-off containers pile up.

## Stop, start and down

| Command | Containers | Networks | Named volumes |
|---|---|---|---|
| `docker compose stop` | Stopped, kept | Kept | Kept |
| `docker compose start` | Started again | | |
| `docker compose down` | **Removed** | Removed | **Kept** |
| `docker compose down -v` | Removed | Removed | **Deleted** |

`down` is the normal way to tidy up; your database's named volume survives, so the next `up` finds the data. `down -v` also deletes the project's volumes, and with them every row in the database. Use it on purpose, when you really want a clean slate, and never out of habit on a machine with data you need.

## Scaling a service

A stateless service, one that keeps no data of its own, can run as several containers:

```bash
docker compose up -d --scale api=3
```

Compose starts `api-1`, `api-2` and `api-3`. All three answer to the service name `api` on the project network, and Docker's DNS returns all their addresses, so callers such as an Nginx proxy spread requests across them.

The catch is **fixed host ports**. If `api` publishes `"8000:8000"`, only one container can bind host port 8000. The second fails with "port is already allocated". Scale services that are reached through the network or a proxy, and publish only the proxy's port. Don't scale a database this way: each copy would have its own data.

## Profiles: optional services

Some services are only useful sometimes: an admin UI, a debugging toolbox, a load generator. Give them a **profile**:

```yaml
services:
  adminer:
    image: adminer
    ports:
      - "8081:8080"
    profiles: [debug]
```

`docker compose up -d` skips `adminer`. `docker compose --profile debug up -d` starts it with everything else. Services without a `profiles:` key always start. Think of profiles as the optional extras on a menu: served only when you order them.

## Project names: two copies side by side

Everything Compose creates is named after the **project**, which defaults to the folder name. You can set it in the file with a top-level `name:` or on the command line with `-p`:

```bash
docker compose -p shop-test up -d
```

Two projects from the same file get separate containers, networks and volumes, so you can run a test copy next to your development copy. Only their published host ports can clash. Remember to use the same `-p` for `ps`, `logs` and `down`.

## Try it

1. In a folder with a `compose.yaml`, run `docker compose up -d` and `docker compose ps`.
2. Follow one service with `docker compose logs -f <service>`, then press Ctrl+C.
3. Open a shell with `docker compose exec <service> sh`, look around and type `exit`.
4. Run `docker compose run --rm <service> env` and note that the one-off container is gone afterwards.
5. Clean up with `docker compose down`. Add `-v` only if you want to delete the volumes too.

## Common mistakes

- Running `down -v` out of habit and losing a database.
- Editing code and running `up -d` without `--build`, then wondering why nothing changed.
- `run` without `--rm`, leaving one-off containers behind.
- Scaling a service that publishes a fixed host port.
- Forgetting `-p` on `down` and leaving a second project running.

## Key terms

- **docker compose exec**: runs a command in an existing, running service container.
- **docker compose run**: starts a new one-off container for a service; `--rm` removes it afterwards.
- **down -v**: removes the project's containers, networks and volumes.
- **Scaling**: running several containers for one service with `--scale`.
- **Profile**: a label that keeps a service off until it is asked for with `--profile`.
- **Project name**: the prefix for everything Compose creates; set with `name:` or `-p`.
