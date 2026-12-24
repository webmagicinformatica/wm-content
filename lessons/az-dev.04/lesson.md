# Deploying a container to Azure App Service: image pull, app settings and secrets

Your API image sits in Azure Container Registry, and the team wants it running on Azure App Service. The registry's admin user is switched off, and the database password must not appear in the image, the repository or a plain setting. App Service can do all of this: it pulls the image with a managed identity, turns settings into environment variables, and resolves secrets from Azure Key Vault at run time.

## Web App for Containers

A container web app runs on a **Linux** App Service plan (Windows containers need a Windows Premium v3 plan; this page uses Linux). The image can come from Azure Container Registry, Docker Hub or another private registry.

- **Port:** App Service routes traffic to the port your container listens on. It detects the common ports 80 and 8080; for anything else, set the app setting `WEBSITES_PORT` (for example `WEBSITES_PORT=8000`).
- **Image:** set or change it with `az webapp config container set --container-image-name myregistry.azurecr.io/web:1.4.2`. Deploy unique tags, not `latest`, so a restart runs the image you tested.

## Pulling from Azure Container Registry with a managed identity

The registry's **admin user is disabled by default**, and it is one shared password for the whole registry. Use the web app's managed identity instead:

1. Turn on a system-assigned identity (or attach a user-assigned one).
2. Give the identity the **AcrPull** role on the registry. AcrPull can pull images and nothing more.
3. Set the site property **`acrUseManagedIdentityCreds`** to `true`, so App Service pulls with the identity instead of registry credentials. For a user-assigned identity, also set **`acrUserManagedIdentityID`** to its client ID.

```bash
PRINCIPAL=$(az webapp identity assign --resource-group rg-web --name web-demo --query principalId -o tsv)
ACR_ID=$(az acr show --name myregistry --query id -o tsv)
az role assignment create --assignee $PRINCIPAL --role AcrPull --scope $ACR_ID
az webapp config set --resource-group rg-web --name web-demo \
  --generic-configurations '{"acrUseManagedIdentityCreds": true}'
az webapp config container set --resource-group rg-web --name web-demo \
  --container-image-name myregistry.azurecr.io/web:1.4.2
```

## App settings and connection strings

App settings reach the container as **environment variables**; Python reads them with `os.environ["GREETING"]`.

```bash
az webapp config appsettings set --resource-group rg-web --name web-demo \
  --settings GREETING="Hello from App Service" WEBSITES_PORT=8000
```

| Setting type | In the container | Notes |
|---|---|---|
| App setting | `GREETING` | The usual choice |
| Connection string | A name with a type prefix, such as `CUSTOMCONNSTR_` | Kept for older apps |
| Slot setting | Like an app setting | Stays with its deployment slot on swap (`--slot-settings`) |

Changing settings restarts the app.

## Secrets with Key Vault references

A secret should live in Azure Key Vault, not in the image or a plain setting. Make the setting's value a **Key Vault reference**:

```text
@Microsoft.KeyVault(SecretUri=https://my-vault.vault.azure.net/secrets/db-password/)
@Microsoft.KeyVault(VaultName=my-vault;SecretName=db-password)
```

- App Service resolves the reference with the app's **managed identity**, which needs **Key Vault Secrets User** on the vault (with the Azure RBAC permission model).
- To use a user-assigned identity for references, set the app's `keyVaultReferenceIdentity` property to that identity.
- Your code sees only the value, in an ordinary environment variable.
- Without a version in the reference, App Service picks up a new secret version within 24 hours, or at the next restart.
- If a reference can't be resolved, the app receives the reference text itself. The portal shows each reference's status on the Environment variables page.

## Updates, sidecars and troubleshooting

- **Continuous deployment:** a pipeline builds a new unique tag and runs `az webapp config container set`. Alternatively, `az webapp deployment container config --enable-cd true` returns a webhook URL that an Azure Container Registry webhook calls on each push; this suits a stable tag.
- **Sidecars:** Linux apps can run sidecar containers next to the main one, for example an OpenTelemetry collector. Check the current documentation for the options.
- **Logs:** turn on container logging with `az webapp log config --docker-container-logging filesystem`, then stream with `az webapp log tail`. The Kudu site at `https://<app>.scm.azurewebsites.net` shows Docker logs too.
- **Slow start:** if the container needs longer to start, raise `WEBSITES_CONTAINER_START_TIME_LIMIT` (in seconds; check the documentation for the default and maximum).
- **Pull errors:** check the AcrPull assignment, `acrUseManagedIdentityCreds`, and the image name and tag.

## Try it

You need an Azure subscription and Cloud Shell (Bash). A B1 plan is billed by the hour and a Basic registry per day, so delete them at the end; check the current pricing page.

1. Create a resource group and registry, and import a sample image that listens on port 80:
   ```bash
   ACR=acrwebdemo12345
   az group create --name rg-web --location eastus
   az acr create --resource-group rg-web --name $ACR --sku Basic
   az acr import --name $ACR --source mcr.microsoft.com/k8se/quickstart:latest --image quickstart:1.0
   ```
2. Create a Linux B1 plan and a web app from the image (the first pull fails until step 3):
   ```bash
   az appservice plan create --resource-group rg-web --name plan-web --is-linux --sku B1
   az webapp create --resource-group rg-web --plan plan-web --name web-demo-12345 \
     --container-image-name $ACR.azurecr.io/quickstart:1.0
   ```
3. Run the identity, AcrPull and `acrUseManagedIdentityCreds` commands from the example above, with your names.
4. Restart with `az webapp restart --resource-group rg-web --name web-demo-12345`, then open `https://web-demo-12345.azurewebsites.net`. Role assignments can take a few minutes to apply.
5. Add a setting with `az webapp config appsettings set`, then watch the restart in `az webapp log tail`.
6. Clean up: `az group delete --name rg-web --yes`.

## Exam tips

- "Pull from the registry without the admin user or stored credentials" means managed identity + **AcrPull** + `acrUseManagedIdentityCreds`.
- A container listening on a port other than 80 or 8080 needs **`WEBSITES_PORT`**.
- In the exam, app settings are the answer to "supply environment variables to the container".
- Secrets go in Key Vault behind a reference; the identity needs **Key Vault Secrets User**. Know both reference forms.
- A setting that must not move during a slot swap is a **slot setting**.

## Key terms

- **AcrPull**: the role that allows pulling images from a registry.
- **Key Vault reference**: an app setting value that App Service resolves to a secret.
- **Slot setting**: a setting that stays with its deployment slot during a swap.
- **WEBSITES_PORT**: the app setting that tells App Service which port the container uses.
