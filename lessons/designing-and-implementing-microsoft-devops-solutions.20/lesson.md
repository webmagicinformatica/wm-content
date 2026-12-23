# Ordered dependency deployments, hotfix paths and resilient rollouts

A release deploys the new front end and API at the same moment, but the database migration they need runs two minutes later. For two minutes every request fails. Later that week a security fix has to go out within the hour, and nobody is sure which branch to fix or which pipeline to run. Both problems have the same answer: decide the order, the path and the fallback before you need them.

## Deploy in dependency order

Deploy each component after the things it depends on:

1. **Infrastructure** first: networks, databases, app services, created from infrastructure as code.
2. **Database** changes next, such as schema migrations.
3. **API** after the database it reads.
4. **Front end** last, after the API it calls.

In Azure Pipelines, express the order with stages and `dependsOn`. Stages run in order by default, but an explicit `dependsOn` keeps the dependency clear if someone reorders the file. In GitHub Actions, use jobs and `needs`. Put a **health check** between steps, so the next stage starts only when the previous component is running and healthy, not just deployed.

```yaml
stages:
- stage: database
  jobs:
  - job: migrate
    steps:
    - script: ./deploy/migrate.sh

- stage: api
  dependsOn: database
  jobs:
  - job: deploy_api
    steps:
    - script: ./deploy/api.sh
    - script: curl --fail --retry 5 --retry-delay 10 https://api.example.com/health

- stage: web
  dependsOn: api
  jobs:
  - job: deploy_web
    steps:
    - script: ./deploy/web.sh
```

If the API health check fails, the `web` stage never starts. You can also add checks, such as **Query Azure Monitor alerts**, to an environment so a deployment stage waits until there are no active alerts.

## Minimise downtime

- **Drain before you update**: take an instance out of the load balancer, let open requests finish, update it, and put it back.
- **Rolling deployments**: update a few instances at a time so the rest keep serving.
- **Slot swap with warm-up**: deploy to a staging slot in Azure App Service; the swap warms up the new code before it takes production traffic, and you can set a custom warm-up path. Mark settings that belong to one slot, such as the production database connection string, as **deployment slot settings** so a swap doesn't carry them across.
- **Backward-compatible database changes**: use expand and contract. First add the new column while the old one stays, deploy code that works with both, move the data, and remove the old column in a later release. Then the old and new code can run side by side during the rollout, and a rollback doesn't break on the schema.

## A hotfix path: upstream first

Microsoft's release flow uses short-lived topic branches, a `main` branch, and a release branch for each release, such as `releases/2026.12`. A hotfix follows the **upstream first** rule: fix `main`, then bring the fix to the release.

1. Create a topic branch from `main`, fix the bug, and open a pull request into `main`. Branch policies still apply.
2. After it merges, **cherry-pick** the commit into the release branch through a second pull request. Azure Repos has a **Cherry-pick** action on a completed pull request; in Git you can do it yourself:

```bash
git switch releases/2026.12
git pull
git switch -c hotfix/checkout-2026.12
git cherry-pick -x 1a2b3c4
git push -u origin hotfix/checkout-2026.12
```

3. Run a **shortened but still gated** pipeline from the release branch: build, unit tests, security scans, a smoke test in staging and the production approval. Skip only the long suites, such as nightly end-to-end and load tests.
4. Deploy, and tag the release, for example `v2026.12.2`.

Fixing `main` first means the bug can't come back in the next release because someone forgot to merge the fix back. If you ship from tags and have no release branch, create one from the release tag first, then cherry-pick into it.

## Resiliency

- **Health probes**: App Service health check, Container Apps probes and load balancer probes take unhealthy instances out of service.
- **Automatic rollback**: when a post-deployment check fails, redeploy the previous artifact or swap the slot back. In Azure Pipelines deployment jobs, an `on: failure` hook can run those steps.
- **Retries with backoff**: retry transient failures with increasing waits, in application code and in pipeline tasks (`retryCountOnTaskFailure` in Azure Pipelines).
- **Multiple regions**: deploy to two regions behind Azure Front Door, one region at a time.
- **Kill switches**: a feature flag that turns a new feature off without a deployment.

## Check after you deploy

Use **Azure Monitor alerts** on error rate and response time, and **Application Insights availability tests** that call your health endpoint from several locations. Watch them for a set period after each deployment before you call the release done.

## Practise the rollback

A rollback you have never run is a guess. Run it regularly in staging: redeploy the previous artifact, swap a slot back, turn a flag off. Time it, and fix what was slow or manual.

## Try it

1. In a test Azure DevOps project, create a pipeline with the three stages above, using `echo` commands in place of the scripts.
2. Make the API health step fail on purpose, for example with `exit 1`, and confirm the `web` stage is skipped.
3. Clean up: delete the test pipeline.

## Exam tips

- Deploy infrastructure, then database, then API, then front end; use `dependsOn` or `needs` with health checks between.
- Release flow hotfixes go upstream first: fix `main` by pull request, then cherry-pick into the release branch.
- Slot swaps warm up the new code; expand and contract keeps database changes backward compatible.
- Resiliency combines health probes, automatic rollback, retries, multiple regions and kill switches.
- Application Insights availability tests and Azure Monitor alerts verify a deployment.

## Key terms

- **Upstream first**: fixing `main` before bringing the fix into a release branch.
- **Cherry-pick**: applying one existing commit to another branch.
- **Expand and contract**: a pattern for database changes that old and new code can both use.
- **Kill switch**: a feature flag that disables a feature without a deployment.
- **Availability test**: a scheduled check that calls your app from outside.
