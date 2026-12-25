# Why Docker Compose: from five docker run commands to one compose.yaml

A small web shop needs a web front end, an API, a database and a cache. With plain Docker, that means creating a network, creating a volume, and typing four long `docker run` commands in the right order, each with its own ports, environment variables and mounts. Tomorrow a teammate has to type them again, and one of them will get a flag wrong. **Docker Compose** replaces all of that with one file and one command.

## The problem: a real app is several containers

Each part of an application usually runs in its own container:

- a **web** server such as Nginx, with a published port;
- an **API**, built from your own Dockerfile, with environment variables;
- a **database** such as PostgreSQL, with a volume for its data;
- a **cache** such as Redis.

By hand, it looks like this:

```bash
docker network create shop
docker volume create dbdata
docker run -d --name db --network shop -v dbdata:/var/lib/postgresql \
  -e POSTGRES_PASSWORD=example postgres:18
docker run -d --name cache --network shop redis:8
docker build -t shop-api ./api
docker run -d --name api --network shop -e DATABASE_HOST=db shop-api
docker run -d --name web --network shop -p 8080:80 nginx
```

Every flag matters, the order matters, and nothing records what you ran. Stopping and removing it all is another list of commands.

## The answer: describe it once in compose.yaml

Compose reads a YAML file, usually called `compose.yaml`, that describes every container as a **service**:

```yaml
services:
  web:
    image: nginx
    ports:
      - "8080:80"
  api:
    build: ./api
    environment:
      DATABASE_HOST: db
  db:
    image: postgres:18
    environment:
      POSTGRES_PASSWORD: example
    volumes:
      - dbdata:/var/lib/postgresql
  cache:
    image: redis:8

volumes:
  dbdata:
```

Then one command starts everything:

```bash
docker compose up -d
```

Compose builds the API image, creates the network and the volume, and starts the four containers. `docker compose down` stops and removes the containers and the network again. The file lives in Git next to your code, so everyone runs exactly the same thing.

Think of Compose as a conductor's score: every musician's part on one sheet, started with one wave.

## What Compose sets up for you

- **A project.** Everything Compose creates belongs to a project. The project name defaults to the folder name, and Compose prefixes resource names with it, such as `shop-api-1` for the API container and `shop_default` for the network.
- **A default network.** Every service joins one network for the project, so you don't need to create it.
- **Service names as DNS names.** On that network, each service is reachable by its service name. The API connects to the database as `db`, on PostgreSQL's own port 5432.
- **Volumes and builds.** Named volumes are created when needed, and `build:` builds images from your Dockerfiles.

## Compose today: the docker compose plugin

Compose is a plugin of the Docker CLI, and you run it as `docker compose`, with a space. In December 2026 the current release is **Compose v5.8**. The old Python tool, `docker-compose` with a hyphen (Compose v1), was retired long ago; if a tutorial uses it, translate it to `docker compose`.

Old files often start with a `version:` line such as `version: "3.8"`. That key is **obsolete**: current Compose ignores it and prints a warning. Leave it out of new files.

The file format follows the open **Compose Specification**, so other tools can read the same files too.

## When Compose is enough

Compose runs containers on **one Docker host**. That covers a lot:

- development on your laptop or in a Codespace;
- integration tests in CI, where a pipeline starts the app and its database;
- small production apps on a single server.

When you need containers spread across several machines, automatic rescheduling when a machine fails, or rolling updates across a fleet, you need an **orchestrator** such as Kubernetes or a managed container service. Compose files are still a good place to start, because they describe the same services, images, ports and volumes.

## Try it

1. Make a folder called `hello-compose` and save this as `compose.yaml` in it:

   ```yaml
   services:
     web:
       image: nginx
       ports:
         - "8080:80"
     cache:
       image: redis:8
   ```

2. Run `docker compose up -d`, then `docker compose ps`. You see two containers, `hello-compose-web-1` and `hello-compose-cache-1`.
3. Open `http://localhost:8080` and see the nginx page.
4. Run `docker compose exec web getent hosts cache` to see the cache resolve by its service name.
5. Clean up with `docker compose down`.

## Common mistakes

- Typing `docker-compose` from an old tutorial. The command is `docker compose`.
- Copying a `version:` line into a new file.
- Using `localhost` to reach another service. Inside a container, `localhost` is that container; use the service name.
- Expecting Compose to spread containers across several servers. It manages one host.

## Key terms

- **Docker Compose**: a tool that runs a multi-container app from one YAML file.
- **compose.yaml**: the file that describes the app's services, networks and volumes.
- **Service**: one part of the app in Compose, run as one or more containers from the same image.
- **Project**: the group of containers, networks and volumes Compose manages together; named after the folder by default.
- **Compose Specification**: the open standard for the file format.
