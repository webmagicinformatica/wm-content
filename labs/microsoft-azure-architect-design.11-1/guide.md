# Lab: Choose a compute service and watch Azure Container Apps scale out and back to zero

**Goal:** make a compute decision with evidence: deploy a container to Azure Container Apps with an HTTP scale rule, send it a burst of requests and watch replicas scale out, then watch it scale back to zero, and compare it with App Service, AKS, Functions and VMs.

**Where and cost:** your own Azure subscription: Azure Cloud Shell (Bash) and the Azure portal. About 35 minutes. Container Apps on the Consumption plan bills per second of vCPU and memory while replicas run, and a few minutes of a few small replicas cost a fraction of a cent; the environment's Log Analytics workspace ingests very little. Check the current pricing page, and delete everything at the end.

**Before you start:** sign in as Owner or Contributor of the practice subscription and open Cloud Shell (Bash). Watch the lessons on compute solutions in this section.

## 1. Create the environment and the app

```bash
RG=rg-az305-aca
LOC=westeurope
az group create -n $RG -l $LOC
az extension add --name containerapp --upgrade
az provider register --namespace Microsoft.App --wait
az provider register --namespace Microsoft.OperationalInsights --wait
az containerapp env create -g $RG -n cae-az305 -l $LOC
az containerapp create -g $RG -n ca-az305-web --environment cae-az305 \
  --image mcr.microsoft.com/k8se/quickstart:latest --target-port 80 --ingress external \
  --cpu 0.25 --memory 0.5Gi --min-replicas 0 --max-replicas 5 \
  --scale-rule-name http-burst --scale-rule-type http --scale-rule-http-concurrency 10
URL=https://$(az containerapp show -g $RG -n ca-az305-web --query properties.configuration.ingress.fqdn -o tsv)
curl -s -o /dev/null -w "%{http_code}\n" $URL
```

Expected: `200`. The first call can take a few seconds while a replica starts from zero (a cold start).

The scale rule says: add a replica for every 10 concurrent HTTP requests, between 0 and 5 replicas.

## 2. Send a burst and watch it scale out

In a second Cloud Shell tab (or the portal), you'll watch replicas while the first tab sends load.

1. Send 3,000 requests, 50 at a time, for a bit over a minute:

   ```bash
   seq 3000 | xargs -P 50 -I{} curl -s -o /dev/null $URL
   ```

2. While it runs (or right after), list the replicas:

   ```bash
   az containerapp replica list -g $RG -n ca-az305-web --query "[].name" -o tsv
   ```

   Expected: more than one replica, up to 5. In the portal, open the app > **Monitoring > Metrics**, metric **Replica Count**, and **Requests**, over the last 30 minutes.

## 3. Watch it scale back to zero

Stop sending requests and wait about five minutes (the scale-in cool-down), then:

```bash
az containerapp replica list -g $RG -n ca-az305-web --query "length(@)"
```

Expected: `0`. With no replicas, the app costs nothing for compute. The next request starts a replica again: that cold start is the trade-off of `--min-replicas 0`. Setting `--min-replicas 1` avoids it, at the price of an always-on replica.

## 4. Compare the compute options

Read the app's **Revisions and replicas** and **Scale** pages in the portal. Then use this table to choose compute for three workloads: a containerised web API with spiky traffic, a .NET web app with deployment slots and no containers, and a platform team running 40 microservices that needs Kubernetes APIs.

| Need | Good fit |
|---|---|
| Containers, scale to zero, event-driven scaling (KEDA), no cluster to manage | Azure Container Apps |
| Web apps and APIs from code or containers, deployment slots, built-in auth | Azure App Service |
| Short event-triggered functions, pay per execution | Azure Functions (Flex Consumption) |
| Full Kubernetes control, custom operators, service mesh | Azure Kubernetes Service |
| Full control of the OS, lift-and-shift, licensed software | Virtual Machines or scale sets |
| Large parallel or HPC jobs | Azure Batch |

Write one sentence for each of the three workloads naming the service and the reason.

## Check your work

- The app answered with `200`, scaled to more than one replica under load and back to zero afterwards.
- You chose a compute service for each of the three workloads, with a reason.

## Clean up

```bash
az group delete -n $RG --yes
```

The environment's Log Analytics workspace is in the same resource group and is deleted with it.

## Troubleshooting

- **Only one replica under load:** the burst was too short or too small. Run the `xargs` command again with `seq 6000`; each replica handles 10 concurrent requests before another is added.
- **Replicas don't drop to zero:** check `--min-replicas` is `0` (`az containerapp show -g $RG -n ca-az305-web --query properties.template.scale`), and wait the full cool-down.
- **`MissingSubscriptionRegistration`:** run the two `az provider register` commands and wait for them to finish.
