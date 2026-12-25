# Backstage architecture: the app, the backend, plugins and the new frontend system

Your developers keep twenty browser tabs open: the CI system, the cluster dashboard, the docs wiki, a spreadsheet of who owns what. A developer portal puts those in one place. Backstage is the most widely used open-source way to build one, and it helps to understand how it is put together before you run it.

## What Backstage is

Backstage is an **open-source framework for building developer portals**. It was created at Spotify and is a CNCF incubating project. The key word is *framework*: you don't install a finished product, you **build your own app** from Backstage packages, then choose which features and plugins it includes.

Think of it as a kit of building blocks for a shop front: you get shelves, tills and signs, and you choose the layout and add your own counters.

## Core features

Four features come with Backstage itself:

- **Software catalog**: every service, API, resource, team and owner in one searchable place.
- **Software templates** (the scaffolder): create new services from golden path skeletons.
- **TechDocs**: documentation written as Markdown next to the code and shown in the portal.
- **Search**: one search box across the catalog, docs and other sources.

Everything else, from Kubernetes views to CI status, is a **plugin**.

## Architecture

A Backstage app has three main parts:

| Part | What it is |
|---|---|
| Frontend | A React single-page app that runs in the browser and is made of frontend plugins |
| Backend | A Node.js server made of backend plugins and shared services (logging, database access, auth, configuration) |
| Database | SQLite in memory for local development, PostgreSQL for production |

The browser talks to the frontend app, the frontend calls backend plugins over HTTP, and backend plugins store their data in the database and call outside systems such as GitHub or Kubernetes.

## The backend system

The current backend system is built from **plugins** and **modules**, wired together with **dependency injection**. A plugin provides a feature, such as the catalog. A module extends a plugin, for example by adding a new catalog provider. Plugins ask for the services they need, such as a logger or a database, and the backend supplies them. Adding a feature is usually one line:

```ts
import { createBackend } from '@backstage/backend-defaults';

const backend = createBackend();
backend.add(import('@backstage/plugin-catalog-backend'));
backend.add(import('@backstage/plugin-scaffolder-backend'));
backend.start();
```

## The new frontend system

The frontend has a newer system too. In the **new frontend system**, an app is built from **extensions**: pages, navigation items, entity page cards and so on, which plugins provide and configuration can enable, disable or reorder. In 2026 it became the default for new apps. Older apps still run the legacy frontend system and are supported while they migrate, so you will meet both in real projects and in plugin documentation.

## Creating and running an app

You need Node.js (version 24 or 26 is recommended at the time of writing; check the Backstage docs) and Yarn 4, which you can enable with corepack. Then:

```bash
npx @backstage/create-app@latest
cd my-portal
yarn start
```

The tool asks for an app name and creates a folder. `yarn start` runs the frontend on port 3000 and the backend on port 7007. Open `http://localhost:3000` and you see the portal home page with a sample catalog.

Configuration lives in `app-config.yaml`. You add overrides per environment, such as `app-config.production.yaml`, and read secrets from environment variables:

```yaml
app:
  title: My Portal
  baseUrl: http://localhost:3000
backend:
  baseUrl: http://localhost:7007
  database:
    client: pg
    connection:
      host: ${POSTGRES_HOST}
      port: ${POSTGRES_PORT}
      user: ${POSTGRES_USER}
      password: ${POSTGRES_PASSWORD}
```

## Staying current

Backstage releases **monthly**. Upgrade regularly with:

```bash
yarn backstage-cli versions:bump
```

Skipping months makes each upgrade larger and harder, because more changes pile up. Many teams schedule the bump as routine work every month.

## Build, buy or rent

Running Backstage means owning a TypeScript codebase. If you don't want that, **managed options** run Backstage for you, such as Spotify Portal for Backstage and Roadie. **Commercial portals** such as Port and Cortex are alternatives that are not built on Backstage. Choose based on how much you want to customise and how much engineering time you can give the portal.

## Try it

1. Enable Yarn with `corepack enable`.
2. Run `npx @backstage/create-app@latest` and give the app a name.
3. Run `yarn start` in the new folder and open `http://localhost:3000`.
4. Browse the sample catalog, then open `app-config.yaml` and change `app.title`.
5. Clean up: stop the app with Ctrl+C and delete the folder.

## Common mistakes

- Expecting a finished product instead of a framework you build and own.
- Using SQLite beyond local development.
- Putting secrets directly in `app-config.yaml` instead of environment variables.
- Skipping monthly upgrades until the gap is too large to close easily.
- Following plugin instructions written for the other frontend system without noticing.

## Key terms

- **Backstage**: an open-source framework for building developer portals, created at Spotify.
- **Plugin**: a package that adds a feature to the frontend or backend.
- **Module**: a backend package that extends an existing plugin.
- **Extension**: a building block of an app in the new frontend system.
- **app-config.yaml**: the main configuration file of a Backstage app.
