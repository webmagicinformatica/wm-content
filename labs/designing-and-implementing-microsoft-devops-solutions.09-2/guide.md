# Lab: Build a container image in GitHub Actions and roll it out to Azure Container Apps as a canary, then roll back

## Goal

Build and push a container image with GitHub Actions, run it in Azure Container Apps, then use revisions and traffic weights to send 20% of users to a new version, promote it to 100%, and roll back in one command.

## Where and cost

- Your `az401-app` repository on GitHub, and Azure Cloud Shell (Bash) in your subscription.
- About 35 minutes.
- Container Apps on the Consumption plan has a monthly free grant (vCPU-seconds, memory and requests) and scales to zero; this lab stays inside it. The environment creates a Log Analytics workspace whose small ingestion costs a few cents at most. The image lives in GitHub Container Registry, free for public images. Delete everything at the end.

## Before you start

- Lab 01-1 is done: resource group `rg-az401-labs` exists.
- Working alone? Lab 04-1's `protect-main` ruleset needs an approval you can't give yourself: add **Repository admin** to its **Bypass list** and merge with **Merge without waiting for requirements to be met**.
- Watch the lessons on deployment strategies and on deploying containers in this section.

Replace `your-account` with your GitHub username **in lowercase** (container image names must be lowercase).

## Step 1: Add the container app's code

In `az401-app`, on a branch, create `canary/server.js`:

```javascript
const http = require('http');
const version = process.env.APP_VERSION || 'v0';

http
  .createServer((req, res) => {
    res.writeHead(200, { 'Content-Type': 'text/plain' });
    res.end(`az401-canary ${version}\n`);
  })
  .listen(8080, () => console.log(`listening on 8080 as ${version}`));
```

and `canary/Dockerfile`:

```dockerfile
FROM node:22-alpine
WORKDIR /app
COPY server.js .
USER node
EXPOSE 8080
CMD ["node", "server.js"]
```

The version comes from an environment variable, so one image can show two versions. In a real rollout each version would be its own image tag.

## Step 2: Build and push the image with GitHub Actions

Create `.github/workflows/container.yml`:

```yaml
name: container

on:
  workflow_dispatch:
  push:
    branches: [main]
    paths: ['canary/**']

permissions:
  contents: read
  packages: write

jobs:
  image:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v6
        with:
          context: canary
          push: true
          tags: |
            ghcr.io/your-account/az401-canary:${{ github.sha }}
            ghcr.io/your-account/az401-canary:latest
```

Merge the pull request. The **container** workflow runs and pushes the image. Then make the image public so Azure can pull it without credentials: open your GitHub profile > **Packages > az401-canary > Package settings > Change visibility > Public**.

Note the full commit SHA of the run (shown in the run summary), or use the `latest` tag below.

## Step 3: Create the Container Apps environment and the first revision

In Cloud Shell (replace the region with your resource group's):

```bash
az extension add --name containerapp --upgrade
az provider register --namespace Microsoft.App
az provider register --namespace Microsoft.OperationalInsights

RG=rg-az401-labs
LOC=centralindia
APP=az401-canary
IMAGE=ghcr.io/your-account/az401-canary:latest

az containerapp env create --name az401-cae --resource-group $RG --location $LOC

az containerapp create --name $APP --resource-group $RG --environment az401-cae \
  --image $IMAGE --target-port 8080 --ingress external \
  --min-replicas 0 --max-replicas 1 \
  --revision-suffix v1 --env-vars APP_VERSION=v1
```

The last command prints the app's URL. Save it:

```bash
URL=https://$(az containerapp show -n $APP -g $RG --query properties.configuration.ingress.fqdn -o tsv)
curl -s $URL
```

Expected: `az401-canary v1` (the first request can take a few seconds while a replica starts from zero).

## Step 4: Switch to multiple revisions and pin traffic

By default a new revision takes all traffic. For a canary you keep several revisions active and set the weights yourself:

```bash
az containerapp revision set-mode --name $APP --resource-group $RG --mode multiple
az containerapp ingress traffic set --name $APP --resource-group $RG --revision-weight $APP--v1=100
```

Revision names are the app name, two hyphens and the suffix: `az401-canary--v1`.

## Step 5: Deploy v2 as a 20% canary

```bash
az containerapp update --name $APP --resource-group $RG \
  --revision-suffix v2 --set-env-vars APP_VERSION=v2

az containerapp revision list --name $APP --resource-group $RG \
  --query "[].{name:name, active:properties.active, traffic:properties.trafficWeight}" -o table
```

Both revisions are active; `v1` has 100 and `v2` has 0. Now send 20% to the canary and sample it:

```bash
az containerapp ingress traffic set --name $APP --resource-group $RG \
  --revision-weight $APP--v1=80 $APP--v2=20

for i in $(seq 1 30); do curl -s $URL; done | sort | uniq -c
```

Expected: most responses say `v1` and roughly a fifth say `v2` (the split is per request, so it varies).

## Step 6: Promote, then roll back

Promote the canary to everyone (this is also what a blue-green switch looks like):

```bash
az containerapp ingress traffic set --name $APP --resource-group $RG --revision-weight $APP--v2=100
for i in $(seq 1 10); do curl -s $URL; done | sort | uniq -c
```

All ten say `v2`. Now pretend `v2` is broken and roll back in one command, with no rebuild:

```bash
az containerapp ingress traffic set --name $APP --resource-group $RG --revision-weight $APP--v1=100
for i in $(seq 1 10); do curl -s $URL; done | sort | uniq -c
```

All ten say `v1` again. Rollback is quick because `v1` was never removed.

## Check your work

- `az containerapp ingress traffic show -n $APP -g $RG -o table` shows `az401-canary--v1` at 100.
- The 80/20 sample returned both versions; the promote and rollback samples returned only one each.
- The image `ghcr.io/your-account/az401-canary` was built by the **container** workflow.

## Clean up

Delete the app, the environment and the workspace the environment created:

```bash
az containerapp delete --name $APP --resource-group $RG --yes
az containerapp env delete --name az401-cae --resource-group $RG --yes
az monitor log-analytics workspace list --resource-group $RG --query "[].name" -o tsv
```

If the last command lists a workspace that was created with the environment (its name starts with `workspace-`), delete it:

```bash
az monitor log-analytics workspace delete --resource-group $RG --workspace-name <name> --yes --force true
```

Keep the image and workflow; lab 13-2 scans this image. Keep the resource group.

## Troubleshooting

- **`MissingSubscriptionRegistration`:** the provider registration is still running. Check with `az provider show -n Microsoft.App --query registrationState` and retry when it says `Registered`.
- **The revision fails with an image pull error:** the package is still private, or the image name has uppercase letters. Make the package public and use your username in lowercase.
- **`curl` hangs or returns 404:** check `--target-port 8080` and `--ingress external`; the app must listen on the target port.
- **The update replaced v1 instead of adding v2:** the app was still in single-revision mode. Run step 4, re-activate v1 with `az containerapp revision activate --revision $APP--v1 -g $RG`, then set the weights.
