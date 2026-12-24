# Lab: Read a rotated secret and labelled settings from Python

**Goal:** store a secret with two versions in Azure Key Vault, put labelled settings, a sentinel key and a Key Vault reference in Azure App Configuration, and read them all from Python with your Microsoft Entra identity, refreshing a changed setting without restarting.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash, Python 3). About 25 minutes. Key Vault Standard bills per operation (cents for this lab); the App Configuration **Free** tier costs nothing (one Free store per subscription). Delete both at the end.

**Before you start:**

- You need `rg-ai200-labs`, an open Cloud Shell and the virtual environment (`source ~/ai200/bin/activate`).
- Register the providers once:

```bash
az provider register -n Microsoft.KeyVault --wait
az provider register -n Microsoft.AppConfiguration --wait
```

- Choose unique names: `KV=kv-ai200-$RANDOM; APPCS=appcs-ai200-$RANDOM; echo $KV $APPCS`

## 1. Create a Key Vault with Azure RBAC and a secret with two versions

```bash
az keyvault create -g rg-ai200-labs -n $KV -l eastus --enable-rbac-authorization true
ME=$(az ad signed-in-user show --query id -o tsv)
az role assignment create --assignee-object-id $ME --assignee-principal-type User \
  --role "Key Vault Secrets Officer" --scope $(az keyvault show -n $KV --query id -o tsv)
```

Wait a minute for the role to apply, then:

```bash
az keyvault secret set --vault-name $KV -n db-password --value "first-Example-1" -o none
az keyvault secret set --vault-name $KV -n db-password --value "second-Example-2" -o none
az keyvault secret list-versions --vault-name $KV -n db-password --query "[].{id:id, created:attributes.created}" -o table
```

The list shows two versions. Without a version, a read returns the newest one.

## 2. Create an App Configuration store with labelled settings

```bash
az appconfig create -g rg-ai200-labs -n $APPCS -l eastus --sku Free
APPCS_ID=$(az appconfig show -g rg-ai200-labs -n $APPCS --query id -o tsv)
az role assignment create --assignee-object-id $ME --assignee-principal-type User \
  --role "App Configuration Data Owner" --scope $APPCS_ID
export APPCS_ENDPOINT=$(az appconfig show -g rg-ai200-labs -n $APPCS --query endpoint -o tsv)
```

After a minute, add the settings with your Entra identity (`--auth-mode login`):

```bash
az appconfig kv set --endpoint $APPCS_ENDPOINT --auth-mode login --key app:color --value blue --label dev --yes
az appconfig kv set --endpoint $APPCS_ENDPOINT --auth-mode login --key app:color --value green --label prod --yes
az appconfig kv set --endpoint $APPCS_ENDPOINT --auth-mode login --key app:sentinel --value 1 --label prod --yes
az appconfig kv set-keyvault --endpoint $APPCS_ENDPOINT --auth-mode login --key app:db-password --label prod \
  --secret-identifier https://$KV.vault.azure.net/secrets/db-password --yes
```

The Key Vault reference stores only the secret's address, not its value. Because it names no version, it resolves to the newest version.

## 3. Load the prod settings from Python

```bash
pip install --quiet azure-appconfiguration-provider azure-keyvault-secrets
cat > config.py <<'PY'
import os
import time
from azure.appconfiguration.provider import load, SettingSelector, WatchKey
from azure.identity import DefaultAzureCredential

credential = DefaultAzureCredential()
config = load(
    endpoint=os.environ["APPCS_ENDPOINT"],
    credential=credential,
    selects=[SettingSelector(key_filter="app:*", label_filter="prod")],
    trim_prefixes=["app:"],
    keyvault_credential=credential,          # resolves Key Vault references
    refresh_on=[WatchKey("app:sentinel", label="prod")],
    refresh_interval=10,                     # seconds between checks of the sentinel
)
print("color:", config["color"], "| db-password:", config["db-password"])

for _ in range(30):                          # about five minutes
    time.sleep(10)
    config.refresh()
    print("color:", config["color"])
PY
echo "export APPCS_ENDPOINT=$APPCS_ENDPOINT"
python config.py
```

The first line shows `color: green` (the `prod` label, not `dev`) and `db-password: second-Example-2`, the newest secret version. The script then checks for changes every 10 seconds.

## 4. Change a setting and the sentinel

While `config.py` is running, open a second Cloud Shell tab (or use the portal's **Configuration explorer**). A new tab is a new shell: first paste the `export APPCS_ENDPOINT=...` line that the `echo` printed before the script started, then run:

```bash
az appconfig kv set --endpoint $APPCS_ENDPOINT --auth-mode login --key app:color --value orange --label prod --yes
az appconfig kv set --endpoint $APPCS_ENDPOINT --auth-mode login --key app:sentinel --value 2 --label prod --yes
```

Within about 10 seconds the running script prints `color: orange`. Changing `app:color` alone wouldn't reload anything; the change of the watched sentinel key tells the provider to reload all selected settings, so related changes arrive together.

## Check your work

- `config.py` printed the `prod` colour and `second-Example-2`.
- After you changed the sentinel, it printed `orange` without a restart.

## Clean up

```bash
az appconfig delete -g rg-ai200-labs -n $APPCS --yes
az keyvault delete -g rg-ai200-labs -n $KV
az keyvault purge -n $KV
```

A deleted vault stays in a soft-deleted state; purging frees its name. The App Configuration store may also be soft-deleted; purge it with `az appconfig purge -n $APPCS --yes` if you want the name back.
