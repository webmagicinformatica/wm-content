# Lab: Harden Azure Container Registry and pull images into Container Apps with a managed identity

**Goal:** create a registry with the admin user off, import an image into it with your Entra ID sign-in, have Azure Container Apps pull it with a user-assigned managed identity holding only `AcrPull`, restrict the app's ingress to your IP, and see which Defender for Containers features would scan the registry.

**Where and cost:** Azure Cloud Shell (Bash) and the Azure portal, in your lab subscription. About 40 minutes. A Basic registry costs about 17 US cents a day, prorated. Container Apps on the Consumption plan bills per second of use and scales to zero, so this lab's usage costs a fraction of a cent; its Log Analytics workspace ingests very little. Check the current pricing pages before you start. Delete everything the same day.

**Before you start:** `rg-sc500-labs` exists. You are Owner of the subscription.

## Create a registry with the admin user off

1. In Cloud Shell:

   ```bash
   RG=rg-sc500-labs
   ACR=acrsc500$RANDOM
   az acr create -g $RG -n $ACR --sku Basic --admin-enabled false
   az acr show -n $ACR --query "{admin:adminUserEnabled, anonymousPull:anonymousPullEnabled, server:loginServer}"
   ```

   Expected: `"admin": false` and `"anonymousPull": false`. The admin user is a single shared username and password with full push and pull rights; keep it off and use Entra identities.

## Import an image with your Entra identity

2. Import a small public sample image into your registry (no Docker needed; the registry copies it):

   ```bash
   az acr import -n $ACR --source mcr.microsoft.com/k8se/quickstart:latest --image quickstart:v1
   az acr repository show-tags -n $ACR --repository quickstart -o table
   ```

   You're authorized as Owner through Azure RBAC. A build pipeline would use a service principal or managed identity with **AcrPush**, and nothing more.

## Create an identity that can only pull

3. Create a user-assigned identity and give it `AcrPull` on this registry only:

   ```bash
   az identity create -g $RG -n id-sc500-pull
   ID_RES=$(az identity show -g $RG -n id-sc500-pull --query id -o tsv)
   ID_PRINCIPAL=$(az identity show -g $RG -n id-sc500-pull --query principalId -o tsv)
   ACR_ID=$(az acr show -n $ACR --query id -o tsv)
   az role assignment create --assignee-object-id $ID_PRINCIPAL --assignee-principal-type ServicePrincipal \
     --role AcrPull --scope $ACR_ID
   ```

## Deploy to Container Apps with the identity

4. Create an environment and the app, telling it to pull with the identity:

   ```bash
   az extension add --name containerapp --upgrade
   az provider register --namespace Microsoft.App
   az containerapp env create -g $RG -n cae-sc500 -l eastus
   az containerapp create -g $RG -n ca-sc500 --environment cae-sc500 \
     --image $ACR.azurecr.io/quickstart:v1 \
     --registry-server $ACR.azurecr.io --registry-identity $ID_RES \
     --user-assigned $ID_RES \
     --target-port 80 --ingress external --min-replicas 0 --max-replicas 1
   FQDN=$(az containerapp show -g $RG -n ca-sc500 --query properties.configuration.ingress.fqdn -o tsv)
   curl -s -o /dev/null -w "%{http_code}\n" https://$FQDN
   ```

   Expected: `200`. No registry password is stored in the app: `az containerapp show -g $RG -n ca-sc500 --query properties.configuration.registries` shows the identity, and `passwordSecretRef` is empty.

## Restrict the app's ingress

5. Allow only your Cloud Shell's IP:

   ```bash
   MYIP=$(curl -s https://api.ipify.org)
   az containerapp ingress access-restriction set -g $RG -n ca-sc500 \
     --rule-name allow-cloudshell --ip-address $MYIP/32 --action Allow
   curl -s -o /dev/null -w "%{http_code}\n" https://$FQDN
   ```

   Cloud Shell still gets `200`. Open the URL on your phone (mobile data): it's refused with `403`. Once any Allow rule exists, all other addresses are denied.
6. Also check the app's other security settings in the portal: **Ingress > Insecure connections** off (HTTP redirects to HTTPS), and **Authentication** for adding Entra sign-in, like App Service.

## See how the registry would be scanned

7. Open **Defender for Cloud > Environment settings >** your subscription **> Defender plans**. Container image vulnerability assessment for registries is available through **Defender for Containers** (and agentless in **Defender CSPM**). Open the **Containers** plan's **Settings** and read the components: **Agentless container vulnerability assessment**, **Defender sensor**, **Azure Policy for Kubernetes**, **Registry access**. Don't turn it on for this lab unless you want to see results: it bills per vCore of Kubernetes nodes and per image scanned.
8. Open the registry's **Networking** page: on Basic you can't restrict public access (Premium adds firewall rules and private endpoints). For production, note which tier the exam scenario needs for private access.

## Check your work

- The registry has the admin user disabled, and the app pulls with `id-sc500-pull`, which has only `AcrPull`.
- The app returns `200` from Cloud Shell and `403` from another network.

## Clean up

9. Delete the app, the environment, the identity and the registry:

   ```bash
   az containerapp delete -g $RG -n ca-sc500 --yes
   az containerapp env delete -g $RG -n cae-sc500 --yes
   az identity delete -g $RG -n id-sc500-pull
   az acr delete -n $ACR --yes
   az monitor log-analytics workspace list -g $RG --query "[?starts_with(name,'workspace-')].name" -o tsv
   ```

   Delete any `workspace-...` workspace the environment created: `az monitor log-analytics workspace delete -g $RG -n <name> --yes --force true`.

## Troubleshooting

- **The revision fails with an image pull error:** the `AcrPull` role can take a minute or two to apply. Run `az containerapp update -g $RG -n ca-sc500 --image $ACR.azurecr.io/quickstart:v1` to retry.
- **`az acr import` fails with `unauthorized`:** you need a role that can push to the registry (Owner, Contributor or AcrPush) on the registry.
- **Everything returns `403`:** Cloud Shell's outgoing IP can change between sessions. Update the rule with your current IP.
