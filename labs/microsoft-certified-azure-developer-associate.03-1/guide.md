# Lab: Run your image on App Service with a managed identity and app settings

**Goal:** run your container image on Azure App Service, pulling it from Azure Container Registry with a managed identity (no admin user), supply configuration through an app setting, and switch the app to a new image tag.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash) and the Azure portal. About 25 minutes. A Linux **B1** App Service plan is billed by the hour while it exists (check the current pricing page); delete it at the end of the lab.

**Before you start:**

- You need `rg-ai200-labs` and the registry from the ACR Tasks lab, with `hello:v1` in it. Set the variable again if Cloud Shell reconnected: `ACR=<your registry name>`.
- Choose a unique app name: `APP=web-ai200-$RANDOM; echo $APP`
- Register the provider once: `az provider register -n Microsoft.Web --wait`

## 1. Create a Linux App Service plan

```bash
az appservice plan create -g rg-ai200-labs -n plan-ai200 --is-linux --sku B1
```

## 2. Create the web app with a managed identity

```bash
az webapp create -g rg-ai200-labs -p plan-ai200 -n $APP \
  --container-image-name $ACR.azurecr.io/hello:v1 \
  --assign-identity [system]
```

The output includes `"defaultHostName": "<app>.azurewebsites.net"` and an `identity` block with a `principalId`. The first pull fails for now, because the identity has no access to the registry yet.

## 3. Let the identity pull from the registry

```bash
PRINCIPAL=$(az webapp identity show -g rg-ai200-labs -n $APP --query principalId -o tsv)
ACR_ID=$(az acr show -n $ACR --query id -o tsv)
az role assignment create --assignee-object-id $PRINCIPAL --assignee-principal-type ServicePrincipal \
  --role AcrPull --scope $ACR_ID
az webapp config set -g rg-ai200-labs -n $APP --generic-configurations '{"acrUseManagedIdentityCreds": true}'
```

`acrUseManagedIdentityCreds` tells App Service to pull with the app's managed identity, and **AcrPull** lets it read images and nothing more.

## 4. Tell App Service the port and add an app setting

The sample app listens on port 8080.

```bash
az webapp config appsettings set -g rg-ai200-labs -n $APP \
  --settings WEBSITES_PORT=8080 GREETING="Hello from App Service"
az webapp restart -g rg-ai200-labs -n $APP
```

Each app setting reaches the container as an environment variable. Wait a minute, then open `https://$APP.azurewebsites.net` (run `echo https://$APP.azurewebsites.net` to get the address). The page shows **Hello from App Service**.

If you used the fallback image in the ACR Tasks lab, the page shows the quickstart sample instead, and the port is 80: set `WEBSITES_PORT=80`.

## 5. Ship a new image tag

Change the default text, build `v2` and point the app at it:

```bash
cd ~/hello
sed -i 's/Hello from a container/Hello from v2/' app.py
az acr build --registry $ACR --image hello:v2 .
az webapp config container set -g rg-ai200-labs -n $APP \
  --container-image-name $ACR.azurecr.io/hello:v2
```

Fallback (if ACR Tasks isn't available): run `az acr import -n $ACR --source mcr.microsoft.com/k8se/quickstart:latest --image hello:v2` instead of the build, then the same `container set` command, and keep `WEBSITES_PORT=80`; the page text won't change.

The app restarts with the new image. Because `GREETING` is still set, the page still shows **Hello from App Service**: configuration stays with the app, not the image. Remove the setting to see the image's default text:

```bash
az webapp config appsettings delete -g rg-ai200-labs -n $APP --setting-names GREETING
```

The page now shows **Hello from v2**. Keep `hello:v2`: the AKS lab uses it.

## 6. Read the logs

```bash
az webapp log config -g rg-ai200-labs -n $APP --docker-container-logging filesystem
az webapp log tail -g rg-ai200-labs -n $APP
```

Refresh the page and watch the container's output and the platform's pull and start messages. Press **Ctrl+C** to stop.

## Check your work

- The site answers with the greeting from the app setting, then with **Hello from v2** after you removed it.
- In the portal, **Deployment Center** (or **Configuration**) shows the image `hello:v2` and managed identity credentials.

## Clean up

Delete the web app and the plan, which is billed by the hour:

```bash
az webapp delete -g rg-ai200-labs -n $APP
az appservice plan delete -g rg-ai200-labs -n plan-ai200 --yes
```

Keep the registry for the next labs.
