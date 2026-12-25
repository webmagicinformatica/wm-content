# Compose for development: override files, bind mounts and compose watch

You change one line of your API, then rebuild the image, recreate the container and refresh the browser. Thirty seconds later you see the result, and you've lost your train of thought. In development you want an edit to show up in seconds. In production you want the exact image you tested, with no source folders mounted and no debug ports open. Compose lets one project do both: a shared base file, plus development settings layered on top.

## compose.override.yaml is merged automatically

When you run `docker compose up` with no `-f` option, Compose reads **two** files if they exist:

1. `compose.yaml`, the base;
2. `compose.override.yaml`, merged on top.

So the base file holds what every environment shares, and the override holds what only development needs. Think of the override as a transparent sheet laid over a map: the base stays as it is, and your notes sit on top.

```yaml
# compose.yaml (base)
services:
  api:
    build: ./api
    environment:
      LOG_LEVEL: info
```

```yaml
# compose.override.yaml (development only)
services:
  api:
    command: ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
    environment:
      LOG_LEVEL: debug
    ports:
      - "8000:8000"
    volumes:
      - ./api/app:/app/app
```

How merging works, in short: single values such as `image` or `command` are **replaced** by the override; maps such as `environment` are **merged** key by key, with the override winning; lists such as `ports` are **combined**, and `volumes` are merged by their target path.

## Choosing files with -f

`-f` replaces the automatic choice. Then only the files you name are read, in order, each merged on top of the one before:

```bash
docker compose -f compose.yaml up -d                          # production: base only
docker compose -f compose.yaml -f compose.ci.yaml up -d       # CI: base plus CI settings
```

Production and CI usually run with `-f compose.yaml` and no override, so none of the development mounts and ports leak in.

## Development settings

Typical things that belong in the override:

- a **bind mount** of the source folder, so the container sees each edit;
- a **reload server**, such as `uvicorn --reload`, that restarts the app when files change;
- **debug ports** and verbose logging;
- optional tools such as an admin UI.

Bind mounts work well, but they have costs: host permissions apply, the whole folder is visible to the container, and on some platforms file events or performance can be poor.

## docker compose watch

**Compose watch** is the alternative to bind mounts for development. You add a `develop.watch` section to a service, and Compose watches your files and acts when they change:

```yaml
services:
  api:
    build: ./api
    develop:
      watch:
        - action: sync
          path: ./api/app
          target: /app/app
          ignore:
            - __pycache__/
        - action: rebuild
          path: ./api/requirements.txt
```

```bash
docker compose watch
```

| Action | What happens on a change | Good for |
|---|---|---|
| `sync` | Copies the changed files into the running container | Source code with a reload server |
| `rebuild` | Builds a new image and replaces the container | Dependency files such as `requirements.txt` |
| `sync+restart` | Copies the files, then restarts the container | Config files the app reads at start-up |

`ignore` skips paths you don't want synced, such as caches. Unlike a bind mount, `sync` copies only the paths you list, and the container keeps the image's files everywhere else. You can also start it with `docker compose up --watch`.

## Sharing configuration: include and extends

- **include** pulls whole other Compose files into a project, for example a `db.compose.yaml` that several projects share:

  ```yaml
  include:
    - db.compose.yaml
  ```

- **extends** lets one service start from another service's definition, in the same or another file, and change only what differs.

## Keep development and production close

The goal is not two different stacks. Use the **same Dockerfile and images** everywhere, and keep the differences small and visible in the override files. Bugs that only appear in production often come from a development setup that drifted far away from it.

## Check the merge

`docker compose config` prints the final, merged result. Run it with and without the override to see exactly what each environment gets:

```bash
docker compose config
docker compose -f compose.yaml config
```

## Try it

1. Write a `compose.yaml` with one service, and a `compose.override.yaml` that sets an extra environment variable.
2. Run `docker compose config` and find the variable in the output.
3. Run `docker compose -f compose.yaml config` and see that it is gone.
4. Add a `develop.watch` block with a `sync` action, run `docker compose watch`, edit a file and watch the "Syncing" lines.
5. Clean up: press Ctrl+C to stop watching, then run `docker compose down`.

## Common mistakes

- Putting bind mounts and debug ports in `compose.yaml`, so they reach production.
- Forgetting that the override is merged automatically, and testing a production-like run that still has it.
- Expecting `sync` to install new dependencies. Use `rebuild` for dependency files.
- Watching a folder full of caches or `node_modules` without `ignore`.
- Letting development images drift from production images.

## Key terms

- **Override file**: `compose.override.yaml`, merged on top of `compose.yaml` automatically.
- **-f**: chooses exactly which Compose files to read, in order.
- **Compose watch**: `docker compose watch`; syncs files or rebuilds when they change, using `develop.watch` rules.
- **sync, rebuild, sync+restart**: the watch actions.
- **include / extends**: ways to reuse Compose configuration across files and services.
