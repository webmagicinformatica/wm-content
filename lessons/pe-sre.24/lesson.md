# TechDocs, plugins and running Backstage in production

A team installs Backstage, loads a few services into the catalog and shows it to developers. A month later, nobody visits. The docs are still in a wiki, the CI status is in another tab, and half the catalog entries are out of date. A portal is like a company intranet: it is only as good as what is on it and how current it is. This is how you make it useful, then run it safely in production.

## TechDocs: docs like code

**TechDocs** is Backstage's docs-like-code feature. Each repository keeps Markdown files in a `docs/` folder with an `mkdocs.yml`, and the docs appear in the portal on the component's page, next to its owner and APIs. The entity points to the docs with the `backstage.io/techdocs-ref` annotation.

```yaml
# mkdocs.yml
site_name: payments-service
nav:
  - Home: index.md
  - Runbook: runbook.md
plugins:
  - techdocs-core
```

TechDocs uses **MkDocs** to build HTML. There are two ways to run it:

| Setup | How it works | Use it for |
|---|---|---|
| Local builder | The Backstage backend builds docs on demand | Development and trying it out |
| Recommended (external) | CI builds the docs and publishes them to object storage; Backstage only reads them | Production |

In production, a CI job runs the TechDocs CLI on every change to the docs:

```bash
npx @techdocs/cli generate --no-docker
npx @techdocs/cli publish --publisher-type awsS3 \
  --storage-name my-techdocs-bucket --entity default/Component/payments-service
```

and Backstage is configured to read from that bucket with `techdocs.builder: external`.

## Plugins that make the portal useful

A portal earns visits when developers find the answers they need on one page. Popular plugins add tabs to a component's page:

- **Kubernetes**: the workloads, pods and errors for this component, found through the `backstage.io/kubernetes-id` annotation.
- **CI status**: recent runs from GitHub Actions or GitLab.
- **Argo CD**: sync and health status of the component's deployments.
- **Links** to Grafana dashboards and PagerDuty on-call schedules.
- **Cost and security insights**, such as cloud spend or open vulnerabilities.

Plugins come from many authors. Before adopting one, check its **maintenance status**: recent releases, open issues and whether it supports the frontend system your app uses.

**Search** covers the catalog and TechDocs out of the box. **Scorecards and tech insights**, offered by some plugins and products, check entities against standards (has an owner, has docs, uses a supported base image) and nudge teams toward them.

## Authentication

Production Backstage needs sign-in through your identity provider: GitHub, Microsoft Entra ID, Okta or Google. A **sign-in resolver** maps the signed-in identity to a User entity in the catalog, so Backstage knows which groups the person belongs to.

```yaml
auth:
  environment: production
  providers:
    github:
      production:
        clientId: ${AUTH_GITHUB_CLIENT_ID}
        clientSecret: ${AUTH_GITHUB_CLIENT_SECRET}
        signIn:
          resolvers:
            - resolver: usernameMatchingUserEntityName
```

## Permissions

The **permissions framework** decides who can see or do what. A permission policy, written in code, can hide entities, limit who can register or delete them and, most importantly, control who can **run templates and actions that create resources**, such as a template that creates a cloud account.

## AI assistants and the catalog

Backstage has an **actions registry**, and an experimental **MCP actions backend** exposes registered actions to AI assistants through the Model Context Protocol (MCP). An assistant can then ask "who owns payments-service?" or run an approved template. Treat this like any other API:

- **Read actions**, such as catalog queries, are permission-gated and can be offered widely.
- **Write actions**, such as running templates or registering entities, must be gated by permissions so an assistant can never do more than the person using it.

## Running it in production

A typical production setup:

- **PostgreSQL** as the database, managed by your cloud provider where possible.
- The app built into a **container image** and deployed to **Kubernetes** with more than one replica.
- **Configuration from environment variables and secrets**, never secrets in `app-config.yaml`.
- **Object storage** for TechDocs, written by CI.
- **Monitoring** of the portal itself, with logs, metrics and an uptime check.
- **Monthly upgrades** with `yarn backstage-cli versions:bump`, owned by a **small, named team**.

## Worked example

A developer signs in with Microsoft Entra ID; the resolver matches them to their User entity. They open `payments-service`: the Docs tab shows the runbook published by CI, the Kubernetes tab shows one pod restarting, and the CI tab shows the last GitHub Actions run failed. They find the cause in two minutes, without opening four other tools.

## Try it

1. In a local Backstage app, add a `docs/index.md` and `mkdocs.yml` to a test component's repository.
2. Add the `backstage.io/techdocs-ref: dir:.` annotation and open the Docs tab.
3. Edit the Markdown and refresh to see the change.
4. Clean up: remove the test component from the catalog.

## Common mistakes

- Building TechDocs on demand in production instead of in CI.
- Installing plugins without checking whether they are maintained.
- Running a production portal without sign-in or with guest access.
- Letting anyone run templates that create real resources.
- Exposing write actions to AI assistants without permission checks.
- Leaving the portal without an owning team, so upgrades stop.

## Key terms

- **TechDocs**: Backstage's docs-like-code feature, built with MkDocs.
- **Sign-in resolver**: maps a signed-in identity to a catalog User.
- **Permissions framework**: Backstage's system for deciding who can see and do what.
- **Actions registry**: the list of actions Backstage exposes, including to AI assistants through MCP.
- **Recommended TechDocs setup**: docs built in CI and published to object storage.
