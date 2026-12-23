# Progressive exposure: rings, canary releases and A/B tests

A new checkout page goes live for every customer at once. Ten minutes later, payments from one bank start failing, and every customer who uses that bank is affected. If the release had reached a few hundred people first, the team would have seen the problem with a fraction of the damage. Progressive exposure means releasing to a small, controlled group first and widening only when the evidence says it is safe.

## Ring deployment

A ring is a group of users that gets a release at the same time. A common pattern:

- **Ring 0**: internal users, such as your own team or company.
- **Ring 1**: early adopters who opted in to try new versions.
- **Ring 2**: everyone else, sometimes split further by region.

Each ring has **health criteria** that must hold before the release is promoted to the next one: error rate, response time, crash reports, support tickets. You promote by deploying to the next ring's environment, often after an approval.

## Canary releases

A canary sends a small share of real traffic to the new version, watches it, and then increases the share in steps until it reaches 100 percent. Unlike rings, the users are not chosen by group; they are a random slice of traffic. Azure gives you several ways to split traffic:

- **Azure App Service**: route a percentage of production traffic to a deployment slot.
- **Azure Container Apps**: in multiple-revision mode, set traffic weights between revisions.
- **Azure Front Door**: set weights on origins in an origin group, for example two regions or two app versions.

```bash
# Azure App Service: send 10% of traffic to the staging slot
az webapp traffic-routing set --name octo-app \
  --resource-group rg-octo-app --distribution staging=10

# Azure Container Apps: 90% old revision, 10% new revision
az containerapp ingress traffic set --name octo-app \
  --resource-group rg-octo-app \
  --revision-weight octo-app--v1=90 octo-app--v2=10
```

If the canary's error rate or latency gets worse, set the weight back to zero. Only a small share of users saw the problem.

## A/B testing

A/B testing compares two versions on a **business metric**, such as sign-ups or completed orders, not on technical health. Users are split between variant A and variant B, often with **feature flags** that assign each user a variant, and **telemetry**, for example from Application Insights, records what each group does. When you have enough data, you keep the winner. A/B testing answers "which idea works better?", while a canary answers "is this build safe?".

## Blue-green deployment

Blue-green keeps two full production environments. Blue serves users; you deploy to green, test it, then switch traffic, for example with an App Service slot swap or a load balancer change. Rollback is fast: switch back. The cost is running two full environments, at least during the release.

## Choosing a strategy

| Question | Points toward |
|---|---|
| Is it a risky technical change, such as a new runtime? | Canary or rings |
| Do you need instant rollback and can afford duplicate infrastructure? | Blue-green |
| Do you want trusted users to find problems first? | Rings |
| Are you testing a product idea, not a build? | A/B test with feature flags |

Weigh four things: the risk of the change, the cost of duplicate infrastructure, how fast you must roll back, and whether you are testing a technical change or a product idea.

## In the pipeline

**Azure Pipelines** deployment jobs have three strategies:

- `runOnce`: run the deployment steps once. The default choice.
- `rolling`: replace the app on a few virtual machines at a time, for VM resources in an environment.
- `canary`: deploy to a growing percentage, commonly used with Kubernetes resources.

```yaml
jobs:
- deployment: deploy_web
  environment: production.octo-ns
  strategy:
    canary:
      increments: [10, 25]
      deploy:
        steps:
        - checkout: self
        - task: KubernetesManifest@1
          inputs:
            action: $(strategy.action)
            strategy: $(strategy.name)
            percentage: $(strategy.increment)
            namespace: octo-ns
            manifests: manifests/deployment.yml
      postRouteTraffic:
        steps:
        - script: curl --fail https://octo-app.example.com/health
```

The canary goes to 10 percent, then 25 percent, then everyone, and the health check runs after each traffic change. Lifecycle hooks such as `on: failure` let you add rollback steps.

**GitHub Actions** has no built-in canary strategy. Model each ring as an **environment** (`ring0`, `ring1`, `production`) with its own protection rules, and chain the jobs with `needs`, so each ring waits for the previous one and its approval.

## Try it

1. In a test subscription, create an Azure Container Apps app in resource group `rg-octo-app`, then switch it to multiple-revision mode with `az containerapp revision set-mode --name octo-app --resource-group rg-octo-app --mode multiple`.
2. Deploy a second revision, then send 10 percent of traffic to it with `az containerapp ingress traffic set`.
3. Refresh the app several times and notice both versions.
4. Clean up: delete the resource group with `az group delete --name rg-octo-app`. Check the current pricing page before you start, because Azure resources can cost money.

## Exam tips

- Rings expose releases to chosen groups in order; canaries expose a percentage of traffic.
- A/B tests compare variants on a business metric; canaries check technical health.
- Blue-green gives the fastest rollback at the cost of duplicate environments.
- Azure Pipelines deployment strategies are `runOnce`, `rolling` and `canary`.
- In GitHub Actions, use one environment per ring with protection rules.

## Key terms

- **Progressive exposure**: releasing to a growing audience in controlled steps.
- **Ring**: a group of users that receives a release together.
- **Canary**: a small share of traffic sent to a new version.
- **A/B test**: an experiment comparing two variants on a business metric.
- **Blue-green**: two full environments with a traffic switch between them.
