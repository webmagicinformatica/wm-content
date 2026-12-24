# Troubleshooting AKS and Container Apps: logs, events and end-to-end connectivity

A user reports that the orders page times out. The app runs as a Deployment on Azure Kubernetes Service (AKS), or as an app in Azure Container Apps, and it talks to a database through a private endpoint. Where do you start? Work along the path of the request: client, ingress, Service, Pod, database. At each hop, one command tells you whether that hop works. This page gives you those commands and the logs behind them.

## First look on AKS

```bash
kubectl get pods -n shop -o wide
kubectl describe pod web-7d9f8c6b5-abcde -n shop     # Events at the bottom
kubectl logs web-7d9f8c6b5-abcde -n shop --previous   # the crashed container's last run
kubectl get events -n shop --sort-by=.lastTimestamp
```

The Pod status points to the cause:

| Status | Usual cause on AKS |
|---|---|
| `ImagePullBackOff` | Wrong image name or tag, or the kubelet identity lacks **AcrPull** on the registry |
| `CrashLoopBackOff` | The app exits at start: a missing setting, a failed connection, a bad command |
| `Pending` | No node has the requested CPU or memory, or a selector or taint excludes every node |

For registry problems, `az aks check-acr --resource-group rg-aks --name aks-demo --acr myregistry.azurecr.io` checks from inside the cluster whether the nodes can reach and pull from the registry.

## Logs and metrics that outlive the Pod

`kubectl logs` only shows what the node still keeps. For history, turn on monitoring:

- **Container insights** collects container logs, events and inventory into a **Log Analytics** workspace: `az aks enable-addons --addons monitoring --resource-group rg-aks --name aks-demo`.
- **Azure Monitor managed service for Prometheus** collects metrics such as CPU, memory and restarts, often shown in **Azure Managed Grafana**: `az aks update --enable-azure-monitor-metrics ...`.

Two tables answer most questions. **ContainerLogV2** holds stdout and stderr lines with the Pod, namespace and container names. **KubeEvents** holds Kubernetes events such as failed pulls and scheduling failures.

```kusto
ContainerLogV2
| where TimeGenerated > ago(30m) and PodNamespace == "shop"
| where tostring(LogMessage) has "timeout"
| project TimeGenerated, PodName, ContainerName, LogMessage

KubeEvents
| where TimeGenerated > ago(1h) and Namespace == "shop"
| where Reason in ("Failed", "BackOff", "FailedScheduling", "Unhealthy")
| project TimeGenerated, Name, Reason, Message
```

## First look on Container Apps

Container Apps has two log streams. **Console logs** are what your container writes. **System logs** come from the platform: image pulls, revision provisioning, probe failures and scaling.

```bash
az containerapp logs show --name web --resource-group rg-aca --type console --follow
az containerapp logs show --name web --resource-group rg-aca --type system
az containerapp revision list --name web --resource-group rg-aca -o table
az containerapp exec --name web --resource-group rg-aca --command sh
```

The revision list shows each revision's provisioning state and running state. A revision that never becomes healthy usually has a failed pull, a crash at start or a failing probe; the system log says which. `az containerapp exec` opens a shell in a running replica, like the console in the portal.

In Log Analytics, the tables are **ContainerAppConsoleLogs_CL** and **ContainerAppSystemLogs_CL** when the environment sends logs straight to a workspace. With diagnostic settings, you may see **ContainerAppConsoleLogs** and **ContainerAppSystemLogs** instead, with different column names. Check which ones your workspace has before you write queries.

## End-to-end connectivity

When the app runs but requests fail, test one hop at a time.

1. **Client to ingress.** On Container Apps, ingress must be enabled, external if the client is on the internet, and the **target port** must be the port the app listens on. On AKS, check that the LoadBalancer Service or ingress controller has an external IP.
2. **Ingress to Service.** The Service's **selector** must match the Pod labels. `kubectl get endpoints web -n shop` lists the Pod addresses behind it. An empty list means the selector matches nothing, or no Pod is ready. On Kubernetes 1.33 and later, `kubectl get endpoints` prints a deprecation warning; `kubectl get endpointslices -n shop -l kubernetes.io/service-name=web` shows the same addresses.
3. **Service to Pod.** The Service `targetPort` must match the container port. `kubectl port-forward -n shop svc/web 8080:80` and `curl http://localhost:8080` test it from your machine.
4. **Pod to Pod, by name.** Cluster DNS resolves `web.shop.svc.cluster.local`. Test from a temporary Pod.
5. **Pod to database.** The database name must resolve to the **private endpoint**'s private IP address through a private DNS zone, and **network policies** in the cluster and **network security groups (NSGs)** on the subnet must allow the port.

```bash
kubectl run dbg -n shop --rm -it --image=busybox:1.36 --restart=Never -- sh
# inside the Pod:
nslookup web.shop.svc.cluster.local
wget -qO- http://web.shop.svc.cluster.local/healthz
nslookup mydb.postgres.database.azure.com
nc -zv mydb.postgres.database.azure.com 5432
```

If `nslookup` returns a public address for the database, the private DNS zone isn't linked to the cluster's virtual network. If the name resolves but `nc` times out, look at NSGs and network policies. On Container Apps, run the same tests from `az containerapp exec`.

## Try it

You need a running AKS cluster with an app in namespace `shop` and a Service named `web`.

1. Run `kubectl get pods -n shop` and `kubectl get endpoints web -n shop`.
2. Edit the Service selector to `app: wrong` and apply it. Check the endpoints again: the list is empty.
3. Start the `busybox` debug Pod above and run `wget` against the Service. It fails.
4. Restore the selector, apply it, and repeat the test. It works.
5. Clean up: exit the debug Pod (it is removed by `--rm`). If you created a cluster only for this, delete its resource group.

## Exam tips

- Read the Events in `kubectl describe pod` first; `kubectl logs --previous` shows why a restarted container failed.
- `ImagePullBackOff` on AKS with ACR: check the tag and the **AcrPull** role of the kubelet identity.
- Historical container logs from Container insights are in **ContainerLogV2**; Kubernetes events in **KubeEvents**.
- On Container Apps, use console logs for app output and system logs for pulls, probes and provisioning.
- A Service with no endpoints means a selector mismatch or no ready Pods.

## Key terms

- **Endpoints**: the Pod addresses a Service currently sends traffic to.
- **Container insights**: the Azure Monitor feature that collects AKS logs, events and inventory.
- **System logs**: platform events for a container app, separate from its console output.
- **Private endpoint**: a private IP address in your virtual network for a data service.
