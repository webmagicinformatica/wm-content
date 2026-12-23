# Lab: Lock down a Key Vault with Azure RBAC and read a secret with a managed identity

**Goal:** create a Key Vault that uses Azure RBAC, see why Owner isn't enough to write a secret, then let a container read the secret through a user-assigned managed identity with no stored credentials, and find the read in the audit log.

**Where and cost:** your own Azure subscription: the Azure portal and the Azure CLI in Azure Cloud Shell (Bash). About 15 minutes. The vault, identity, container run and a few log entries cost cents; everything is deleted at the end.

**Before you start:** open **Cloud Shell** (Bash). You need Owner (or User Access Administrator plus Contributor) on the practice subscription so you can create role assignments.

## 1. Create the vault

```bash
RG=rg-az305-kv
LOC=westeurope
KV=kv-az305-$RANDOM
az group create -n $RG -l $LOC
az keyvault create -n $KV -g $RG -l $LOC --enable-rbac-authorization true
KVID=$(az keyvault show -n $KV --query id -o tsv)
echo $KV
```

Purge protection stays **off** (the default) so you can purge the vault after the lab. In production you would turn it on.

## 2. Try to add a secret, then grant a data-plane role

1. Try to write a secret:

   ```bash
   az keyvault secret set --vault-name $KV -n db-password --value "Lab-only-$RANDOM"
   ```

2. It fails with **Forbidden** (code **ForbiddenByRbac**). Owner on the subscription is a **control-plane** role: it manages the vault, not its contents.
3. Give yourself the **data-plane** role on this vault only, wait a minute, and retry:

   ```bash
   az role assignment create --role "Key Vault Secrets Officer" --scope $KVID \
     --assignee "$(az ad signed-in-user show --query id -o tsv)"
   sleep 60
   az keyvault secret set --vault-name $KV -n db-password --value "Lab-only-$RANDOM"
   ```

Portal path: the vault > **Access control (IAM)** > **Add** > **Add role assignment** > **Key Vault Secrets Officer** > **Members** > your account.

## 3. Create the app's identity

```bash
az identity create -n id-az305-app -g $RG -l $LOC
IDID=$(az identity show -n id-az305-app -g $RG --query id -o tsv)
CLIENTID=$(az identity show -n id-az305-app -g $RG --query clientId -o tsv)
PRINCIPAL=$(az identity show -n id-az305-app -g $RG --query principalId -o tsv)
az role assignment create --role "Key Vault Secrets User" --scope $KVID \
  --assignee-object-id $PRINCIPAL --assignee-principal-type ServicePrincipal
```

**Key Vault Secrets User** can read secret values and nothing else, on this vault only. That's least privilege.

## 4. Turn on audit logging

Do this before the read, so the read is recorded:

```bash
az monitor log-analytics workspace create -g $RG -n law-az305-kv -l $LOC
LAWID=$(az monitor log-analytics workspace show -g $RG -n law-az305-kv --query id -o tsv)
az monitor diagnostic-settings create -n kv-audit --resource $KVID --workspace $LAWID \
  --logs '[{"category":"AuditEvent","enabled":true}]'
```

Portal path: the vault > **Monitoring** > **Diagnostic settings** > **Add diagnostic setting**, tick **Audit Logs**, choose **Send to Log Analytics workspace**.

## 5. Read the secret from a container with the identity

1. Register the provider if this is your first container instance, then run a one-off container from the Azure CLI image with the identity attached:

   ```bash
   az provider register -n Microsoft.ContainerInstance --wait
   az container create -g $RG -n ci-az305-app --image mcr.microsoft.com/azure-cli \
     --os-type Linux --cpu 1 --memory 1.5 --restart-policy Never \
     --assign-identity $IDID \
     --command-line "/bin/bash -c 'az login --identity --client-id $CLIENTID --allow-no-subscriptions >/dev/null && az keyvault secret show --vault-name $KV -n db-password --query value -o tsv'"
   ```

2. After a minute or two, read its output:

   ```bash
   az container logs -g $RG -n ci-az305-app
   ```

3. The secret's value is printed. No password, key or connection string was given to the container: it signed in as its managed identity.

## 6. Find the read in the audit log

1. Wait about 10 minutes for the logs to arrive.
2. Open the workspace **law-az305-kv** > **Logs** and run:

   ```kusto
   AzureDiagnostics
   | where ResourceProvider == "MICROSOFT.KEYVAULT" and OperationName == "SecretGet"
   | project TimeGenerated, OperationName, ResultType, CallerIPAddress, identity_claim_oid_g
   ```

3. The `identity_claim_oid_g` value matches `$PRINCIPAL`, the identity's object ID (`echo $PRINCIPAL`).

## Check your work

- The first `secret set` failed with 403 Forbidden.
- The container printed `db-password` through its managed identity, with no stored secret.
- The workspace shows the **SecretGet** audit event from the identity.

## Clean up

Nothing from this lab is needed later.

```bash
az group delete -n $RG --yes
az keyvault purge -n $KV
```

The vault stays soft-deleted until you purge it, which works here because purge protection is off.
