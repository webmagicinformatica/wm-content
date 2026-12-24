# Lab: Deploy a container app, split traffic between revisions and scale on HTTP

**Goal:** deploy a container app, run two revisions side by side with a 50/50 traffic split, add an HTTP scale rule and watch the replica count rise under load and return to zero.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash). About 25 minutes. The Consumption profile bills per second of use and has a monthly free grant; the environment's Log Analytics workspace bills for ingested logs. Delete the environment at the end of the lab.

**Before you start:**

- You need `rg-ai200-labs` and an open Cloud Shell (Bash).
- Add the extension and register the providers once:

```bash
az extension add --name containerapp --upgrade
az provider register -n Microsoft.App --wait
az provider register -n Microsoft.OperationalInsights --wait
```

## 1. Create an environment

```bash
az containerapp env create -g rg-ai200-labs -n cae-ai200 --location eastus
```

This takes a few minutes and also creates a Log Analytics workspace for the environment's logs.

## 2. Create the container app

```bash
az containerapp create -g rg-ai200-labs -n hello-ca --environment cae-ai200 \
  --image mcr.microsoft.com/k8se/quickstart:latest \
  --ingress external --target-port 80 \
  --min-replicas 0 --max-replicas 3 \
  --query properties.configuration.ingress.fqdn -o tsv
```

The command prints the app's address. Open `https://<address>` in a new browser tab: the quickstart page appears.

## 3. Run two revisions and split traffic

```bash
az containerapp revision set-mode -g rg-ai200-labs -n hello-ca --mode multiple
az containerapp update -g rg-ai200-labs -n hello-ca \
  --revision-suffix v2 --set-env-vars RELEASE=v2
az containerapp revision list -g rg-ai200-labs -n hello-ca \
  --query "[].{name:name, active:properties.active, traffic:properties.trafficWeight}" -o table
```

Changing an environment variable is a revision-scope change, so a new revision `hello-ca--v2` is created. In multiple revision mode the old one stays active. Now split the traffic:

```bash
OLD=$(az containerapp revision list -g rg-ai200-labs -n hello-ca --query "[?!contains(name,'--v2')].name | [0]" -o tsv)
az containerapp ingress traffic set -g rg-ai200-labs -n hello-ca \
  --revision-weight $OLD=50 hello-ca--v2=50
```

Run the list command again: each revision shows a traffic weight of 50.

## 4. Add an HTTP scale rule

```bash
az containerapp update -g rg-ai200-labs -n hello-ca \
  --scale-rule-name http-rule --scale-rule-type http \
  --scale-rule-http-concurrency 10
```

The rule adds a replica for about every 10 concurrent requests, up to the maximum of 3. This update creates another revision; send all traffic to it so the load goes to one place:

```bash
LATEST=$(az containerapp show -g rg-ai200-labs -n hello-ca --query properties.latestRevisionName -o tsv)
az containerapp ingress traffic set -g rg-ai200-labs -n hello-ca --revision-weight $LATEST=100
```

## 5. Send a burst of requests

```bash
FQDN=$(az containerapp show -g rg-ai200-labs -n hello-ca --query properties.configuration.ingress.fqdn -o tsv)
for i in $(seq 1 600); do curl -s -o /dev/null https://$FQDN & done; wait
az containerapp replica list -g rg-ai200-labs -n hello-ca --revision $LATEST -o table
```

The replica list shows more than one replica while the burst is fresh. After a few quiet minutes (the cool-down period), run the replica list again: it is empty, because the app scaled to zero.

## Check your work

- `az containerapp revision list` showed two active revisions sharing traffic 50/50.
- The replica count rose above one under load and dropped to zero when idle.

## Clean up

Delete the app and the environment, which also stops the Log Analytics charges for it:

```bash
az containerapp delete -g rg-ai200-labs -n hello-ca --yes
az containerapp env delete -g rg-ai200-labs -n cae-ai200 --yes
```

Then delete the Log Analytics workspace that was created with it (its name starts with `workspace-`):

```bash
az monitor log-analytics workspace list -g rg-ai200-labs --query "[].name" -o tsv
az monitor log-analytics workspace delete -g rg-ai200-labs -n <workspace-name> --yes --force
```
