# Lab: Build an image in ACR, run it in ACI and in Container Apps with a scale rule

**Goal:** build a container image in Azure Container Registry without Docker on your machine, run it as a container group in Azure Container Instances, then deploy the same image to Azure Container Apps with an HTTP scale rule that scales to zero.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash) and the Azure portal. About 30 minutes. A Basic registry bills per day, an ACI container bills per second while it runs, and Container Apps has a monthly free grant; together this lab costs well under a dollar if you clean up the same day.

**Before you start:**

- You need `rg-az104-labs`. Register the resource providers once (each command waits until it's done):

```bash
az provider register -n Microsoft.ContainerRegistry --wait
az provider register -n Microsoft.ContainerInstance --wait
az provider register -n Microsoft.App --wait
az provider register -n Microsoft.OperationalInsights --wait
```

- Choose unique names (run `echo $ACR $LABEL` and note the values; if Cloud Shell reconnects, set them again to those same values):

```bash
ACR=acraz104$RANDOM        # 5 to 50 letters and numbers
LABEL=aci-hello-$RANDOM    # a DNS label
```

- ACR Tasks (`az acr build`) doesn't run on free-trial, student or credit-only subscriptions. If step 2 fails with `TasksOperationsNotAllowed`, use the import command shown there instead.

## 1. Create a Basic registry

```bash
az acr create -g rg-az104-labs -n $ACR --sku Basic
```

The output shows `"loginServer": "<name>.azurecr.io"`. Basic is the cheapest SKU and fine for learning; Premium adds features such as geo-replication and private endpoints.

## 2. Build the image in the cloud

```bash
az acr build -r $ACR -t hello:v1 https://github.com/Azure-Samples/aci-helloworld.git
az acr repository show-tags -n $ACR --repository hello -o tsv
```

ACR Tasks clones the sample, builds its Dockerfile in Azure and pushes the image. The log streams to your shell and ends with **Run ID ... was successful**. The second command prints `v1`.

If the build fails with `TasksOperationsNotAllowed` (free-trial, student or credit-only subscriptions), import the published sample image instead, then run the `show-tags` command again:

```bash
az acr import -n $ACR --source mcr.microsoft.com/azuredocs/aci-helloworld:latest --image hello:v1
```

## 3. Run it in Azure Container Instances

For this quick test, use the registry's admin user. In real work you'd use a managed identity or a service principal with the **AcrPull** role instead.

```bash
az acr update -n $ACR --admin-enabled true
ACR_USER=$(az acr credential show -n $ACR --query username -o tsv)
ACR_PASS=$(az acr credential show -n $ACR --query "passwords[0].value" -o tsv)
az container create -g rg-az104-labs -n aci-hello \
  --image $ACR.azurecr.io/hello:v1 --os-type Linux --cpu 1 --memory 1.5 \
  --ports 80 --dns-name-label $LABEL \
  --registry-login-server $ACR.azurecr.io \
  --registry-username $ACR_USER --registry-password $ACR_PASS
az container show -g rg-az104-labs -n aci-hello \
  --query "{fqdn:ipAddress.fqdn, state:instanceView.state}" -o table
```

When the state is **Running**, open `http://<fqdn>` in your browser. You see the **Welcome to Azure Container Instances** page. A container group starts in seconds and bills per second for the CPU and memory you asked for.

## 4. Deploy the same image to Container Apps

```bash
az containerapp up -n ca-hello -g rg-az104-labs \
  --image $ACR.azurecr.io/hello:v1 --ingress external --target-port 80 \
  --registry-server $ACR.azurecr.io \
  --registry-username $ACR_USER --registry-password $ACR_PASS
```

If asked to install the `containerapp` extension, answer yes. The command creates a **Container Apps environment** and a **Log Analytics workspace** for it, then the app. It ends with the app's URL, `https://ca-hello.<random>.<region>.azurecontainerapps.io`. Open it to see the same page, this time over HTTPS.

## 5. Add an HTTP scale rule

```bash
az containerapp update -n ca-hello -g rg-az104-labs \
  --min-replicas 0 --max-replicas 3 \
  --scale-rule-name http --scale-rule-type http --scale-rule-http-concurrency 20
az containerapp show -n ca-hello -g rg-az104-labs \
  --query "properties.template.scale" -o json
```

The scale section shows `minReplicas` 0, `maxReplicas` 3 and a rule named `http` with `concurrentRequests` 20. Container Apps adds a replica for every 20 concurrent requests, up to 3, and scales to **zero** when there's no traffic, so an idle app costs nothing for compute.

## 6. Look at replicas and revisions

Open the app URL again, then:

```bash
az containerapp replica list -n ca-hello -g rg-az104-labs -o table
az containerapp revision list -n ca-hello -g rg-az104-labs --all -o table
```

You see one replica while there's traffic (after a few idle minutes, the list becomes empty). The revision list (with `--all`, which includes inactive ones) shows two revisions: the update in step 5 changed the template, so it created a new revision. In the portal, **ca-hello > Application > Revisions and replicas** shows the same.

## Check your work

- The ACI FQDN and the Container Apps URL both show the hello page.
- The app's scale settings show min 0, max 3 and the `http` rule.

## Clean up

Delete the container group, the app, its environment and workspace, and the registry:

```bash
az container delete -g rg-az104-labs -n aci-hello --yes
az containerapp delete -n ca-hello -g rg-az104-labs --yes
az containerapp env list -g rg-az104-labs --query "[].name" -o tsv
az containerapp env delete -g rg-az104-labs -n <environment name> --yes
az monitor log-analytics workspace list -g rg-az104-labs --query "[].name" -o tsv
az monitor log-analytics workspace delete -g rg-az104-labs -n <workspace name> --yes --force
az acr delete -n $ACR --yes
unset ACR_USER ACR_PASS
```

Use the names the two `list` commands print. If you keep the registry, turn the admin user off first: `az acr update -n $ACR --admin-enabled false`. Keep `rg-az104-labs`.
