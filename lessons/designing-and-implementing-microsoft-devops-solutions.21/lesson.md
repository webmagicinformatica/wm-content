# Deploying containers, binaries and scripts to Azure from a pipeline

Your build produces three kinds of output. The API ships as a container image. The admin site is a zip file. And a set of Azure CLI commands has to create a storage account before either of them runs. Each one reaches Azure in a different way, but the pattern is the same: build once, store the output, sign in to Azure without a stored secret, deploy, then check that it works.

## Three lanes into Azure

| What you ship | Azure Pipelines | GitHub Actions | Typical target |
|---|---|---|---|
| Container image | `Docker@2` to push, `AzureContainerApps@1`, `AzureWebAppContainer@1` or `KubernetesManifest@1` to deploy | `docker/build-push-action` or `docker build` and `docker push`, then `az containerapp update` or `azure/k8s-deploy` | Azure Container Apps, Azure App Service, Azure Kubernetes Service |
| Binary or package | `AzureWebApp@1` | `azure/webapps-deploy@v3` | Azure App Service |
| Script | `AzureCLI@2`, `AzurePowerShell@5` | `azure/cli@v2`, `azure/powershell` | A resource group or subscription |

All of them sign in the same way. In Azure Pipelines, a task names an **Azure Resource Manager service connection**, ideally one that uses workload identity federation. In GitHub Actions, `azure/login@v2` signs in with OpenID Connect (OIDC), which needs `id-token: write` in the workflow permissions. Neither stores a client secret.

## Containers

1. **Build and push** the image to a registry: **Azure Container Registry** or **GitHub Container Registry** (`ghcr.io`). In Azure Pipelines, the `Docker@2` task with `command: buildAndPush` and a Docker registry service connection does both steps. In GitHub Actions, sign in to the registry and push; for `ghcr.io` the `GITHUB_TOKEN` can push when the job has `packages: write`.
2. **Tag the image with something unique**: the commit SHA (`${{ github.sha }}`) or the build number (`$(Build.BuildId)`). Never deploy `latest` to production. It changes under you, you can't tell which code is running, and a rollback has nothing fixed to go back to.
3. **Deploy that exact tag** to the target: update the container app, the App Service container setting, or the Kubernetes deployment.

### Kubernetes from a pipeline

For Azure Kubernetes Service, keep the manifests (or a Helm chart) in the repository. `KubernetesManifest@1` applies manifests and swaps in the new image tag; `HelmDeploy` or a plain `helm upgrade --install` step deploys a chart. In GitHub Actions, `azure/aks-set-context` sets the cluster and `azure/k8s-deploy` applies the manifests.

In Azure Pipelines you can also add a **Kubernetes resource** to an environment: a namespace in a cluster. A deployment job that targets it, for example `environment: octo-prod.octo-app`, records which image went to that namespace and shows the workloads, and the environment's approvals and checks apply before the job starts.

## Binaries and packages

Build the zip once, publish it as a pipeline artifact, and deploy that same file to every stage. In Azure Pipelines, a **deployment job** downloads the current run's artifacts automatically into `$(Pipeline.Workspace)`. In GitHub Actions, a later job uses `actions/download-artifact@v4`.

```yaml
- stage: deploy
  dependsOn: build
  jobs:
  - deployment: web
    environment: octo-prod
    pool:
      vmImage: ubuntu-latest
    strategy:
      runOnce:
        deploy:
          steps:
          - task: AzureWebApp@1
            inputs:
              azureSubscription: octo-azure
              appType: webAppLinux
              appName: octo-app
              package: $(Pipeline.Workspace)/drop/*.zip
```

`AzureWebApp@1` uses zip deploy to App Service. In GitHub Actions, `azure/webapps-deploy@v3` with `app-name` and `package` does the same.

## Scripts

Sometimes the deployment is a script: create a storage account, set an app setting, run a one-off command. `AzureCLI@2` and `AzurePowerShell@5` run your script already signed in through the service connection. In GitHub Actions, run `azure/login@v2` first, then `azure/cli@v2` or a plain `run` step. Write scripts so they can run twice without harm: use commands that create or update, not commands that fail when the resource already exists.

## Worked example: a container to Azure Container Apps

```yaml
name: deploy-api
on:
  push:
    branches: [main]
permissions:
  id-token: write
  contents: read
jobs:
  deploy:
    runs-on: ubuntu-latest
    environment: production
    steps:
    - uses: actions/checkout@v4
    - uses: azure/login@v2
      with:
        client-id: ${{ vars.AZURE_CLIENT_ID }}
        tenant-id: ${{ vars.AZURE_TENANT_ID }}
        subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
    - run: |
        az acr login --name octoacr
        docker build -t octoacr.azurecr.io/octo-app:${{ github.sha }} .
        docker push octoacr.azurecr.io/octo-app:${{ github.sha }}
    - uses: azure/cli@v2
      with:
        inlineScript: |
          az containerapp update --name octo-app --resource-group rg-octo \
            --image octoacr.azurecr.io/octo-app:${{ github.sha }}
    - run: curl --fail --retry 5 --retry-delay 10 https://octo-app.example.com/health
```

The job signs in with OIDC, pushes an image tagged with the commit SHA, points the container app at that tag, and fails if the health endpoint doesn't answer. The managed identity behind `AZURE_CLIENT_ID` needs a role that can push to the registry and update the container app.

## Verify after every deploy

A green deploy step only means the upload worked. Add a **smoke test**: call a health endpoint and one or two key pages, with retries, and fail the job if they don't answer. Then watch Application Insights and Azure Monitor alerts for a while before you promote further.

## Try it

1. In your practice repository, add a workflow with `azure/login@v2` and an `azure/cli@v2` step that runs `az group show --name rg-az401-labs`.
2. Create a federated credential for the repository on an app registration or managed identity, with the Reader role on the resource group, and run the workflow.
3. Confirm the log shows the resource group details and no secret was used.
4. Clean up: delete the workflow file and the federated credential.

## Exam tips

- Match the task to the output: `Docker@2` for images, `AzureWebApp@1` for zip packages, `AzureCLI@2` for scripts.
- Tag images with the commit SHA or build number, never `latest` in production.
- Deployment jobs download the current run's pipeline artifacts automatically.
- `azure/login` with OIDC needs `id-token: write`; service connections should use workload identity federation.
- Kubernetes resources in an environment give deployment history per namespace, plus approvals and checks.

## Key terms

- **Zip deploy**: uploading a zip package that App Service unpacks and runs.
- **Image tag**: the label that picks one version of a container image.
- **Kubernetes resource**: a namespace added to an Azure Pipelines environment.
- **Smoke test**: a quick check that the deployed app answers.
- **OIDC login**: signing in to Azure with a short-lived token instead of a stored secret.
