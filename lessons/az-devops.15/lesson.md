# Environments, deployment jobs, checks and approvals

A pipeline deploys to production at three in the morning, from a feature branch, while an alert is already firing. Nobody approved it, and nothing stopped it. In Azure Pipelines, the fix isn't more YAML in every pipeline. It is to put the rules on the production **environment** itself, so every pipeline that targets it has to pass them.

## Environments

An **environment** (**Pipelines > Environments**) represents a deployment target, such as `staging` or `production`. It gives you:

- a **deployment history**: which run deployed which commits and work items, and when;
- a place to attach **checks and approvals** that apply to every pipeline using it;
- optional **resources**: Kubernetes namespaces and virtual machines that deployment jobs can target directly.

A pipeline refers to an environment by name. If the name doesn't exist yet, Azure Pipelines creates an empty environment the first time a run uses it.

## Deployment jobs

A **deployment job** is a special job that records its runs against an environment and follows a **strategy**:

```yaml
stages:
- stage: DeployProduction
  jobs:
  - deployment: DeployWeb
    environment: production
    pool:
      vmImage: ubuntu-latest
    strategy:
      runOnce:
        deploy:
          steps:
          - task: AzureWebApp@1
            inputs:
              azureSubscription: my-service-connection
              appType: webAppLinux
              appName: octo-app
              package: $(Pipeline.Workspace)/drop/**/*.zip
```

Deployment jobs don't check out the repository by default, and in the `runOnce` strategy they download the current run's pipeline artifacts automatically.

### Strategies and lifecycle hooks

| Strategy | What it does |
|---|---|
| `runOnce` | Runs each hook once; the simplest and most common |
| `rolling` | Updates virtual machine resources a few at a time |
| `canary` | Deploys to a small increment first, then to the rest |

Each strategy runs **lifecycle hooks** in order: `preDeploy` (prepare, for example run migrations), `deploy`, `routeTraffic` (send traffic to the new version), `postRouteTraffic` (watch health), and `on: failure` or `on: success` (roll back or notify). Only the hooks you write are run.

## Checks

**Checks** are rules attached to an environment or other protected resource. When a stage that uses the resource is about to start, the stage **waits** until every check passes.

| Check | What it verifies |
|---|---|
| **Approvals** | Named people or groups approve the run |
| **Branch control** | The run comes from an allowed branch, such as `refs/heads/main` |
| **Business hours** | The deployment starts inside a set time window |
| **Required template** | The pipeline extends an approved template |
| **Invoke Azure Function** / **Invoke REST API** | An external system answers yes |
| **Query Azure Monitor alerts** | No matching alerts are active |
| **Exclusive lock** | Only one run uses the resource at a time |

Checks can re-run on an interval until they pass or time out, which suits Azure Monitor alerts and REST calls.

### Approvals in detail

- **Approvers**: users or groups, and optionally a **minimum number** that must approve.
- **Timeout**: how long the run waits before the check fails.
- Whether the person who **requested** the run may approve it. Turning that off enforces a second pair of eyes.
- Approvers can add a comment, and both approvals and rejections are kept in the run's history.

## Other protected resources

Checks aren't only for environments. **Service connections**, **agent pools**, **variable groups**, **secure files** and repositories can have checks too. A Branch control check on the production service connection, for example, stops any pipeline from a feature branch using it, even if it never mentions an environment.

## Worked example

The `production` environment has three checks: an **Approvals** check with the release managers group, a minimum of one approver and the requester not allowed to approve; a **Branch control** check that allows only `refs/heads/main`; and a **Query Azure Monitor alerts** check for the app's severity 0 and 1 alerts. A run from `main` reaches the DeployProduction stage and pauses. The alert query comes back clear, the branch matches, and a release manager approves. Only then does the deployment job run its hooks: `preDeploy`, `deploy`, `routeTraffic` and `postRouteTraffic`.

## The same idea in GitHub Actions

GitHub Actions has **environments** too. A job with `environment: production` waits for its **deployment protection rules**: **required reviewers**, a **wait timer**, and **deployment branches and tags** that limit which refs can deploy. Environment secrets are only given to jobs that pass those rules.

## Try it

1. Create an environment named `demo-prod` in **Pipelines > Environments**.
2. Under **Approvals and checks**, add an Approvals check with yourself as approver, and a Branch control check for `refs/heads/main`.
3. Run a pipeline with a deployment job that targets `demo-prod`, approve it, and look at the environment's deployment history.
4. Run it from another branch and watch the branch control check fail.
5. Clean up: delete the environment and the test pipeline.

## Exam tips

- Put approvals and gates on the environment or resource, not in each pipeline.
- Branch control limits which branches can deploy; Required template enforces an extends template.
- Query Azure Monitor alerts and Invoke REST API are the automated gates.
- `deployment` jobs with `environment:` give deployment history and lifecycle hooks.
- In GitHub Actions, the equivalents are required reviewers, wait timers and deployment branches.

## Key terms

- **Environment**: a named deployment target with history and checks.
- **Deployment job**: a job that targets an environment with a strategy.
- **Lifecycle hook**: a step in a deployment strategy, such as `preDeploy`.
- **Check**: a condition a protected resource requires before a stage starts.
