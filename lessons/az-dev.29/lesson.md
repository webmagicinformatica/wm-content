# Azure App Configuration from code: keys, labels, Key Vault references and dynamic refresh

Three Python services share a set of settings: the model deployment name, a request timeout and the database password. Today each service has its own copy in environment variables, and changing the timeout means three redeployments. With **Azure App Configuration**, the settings live in one store, each environment gets its own values through **labels**, the password stays in **Azure Key Vault**, and the services pick up changes without restarting.

## Key-values, labels and snapshots

- A **key** is a name, usually hierarchical with `:` as the separator: `app:settings:timeout`, `app:openai:deployment`.
- A **label** gives the same key different values: `prod`, `dev`, or no label at all for the default.
- A **content type** describes the value, for example `application/json`. Key Vault references have their own content type.
- A **snapshot** is a named, read-only copy of a set of key-values, useful for releasing a known configuration and rolling back to it.

```bash
az appconfig kv set --name appcs-demo --auth-mode login --yes \
  --key app:settings:timeout --value 30 --label prod
az appconfig kv set-keyvault --name appcs-demo --auth-mode login --yes \
  --key app:db:password --label prod \
  --secret-identifier https://kv-demo.vault.azure.net/secrets/db-password
```

## Loading settings in Python

The `azure-appconfiguration-provider` package loads selected key-values into a dictionary-like object:

```python
from azure.identity import DefaultAzureCredential
from azure.appconfiguration.provider import load, SettingSelector, WatchKey

credential = DefaultAzureCredential()
config = load(
    endpoint="https://appcs-demo.azconfig.io",
    credential=credential,
    selects=[SettingSelector(key_filter="app:*", label_filter="\0"),
             SettingSelector(key_filter="app:*", label_filter="prod")],
    trim_prefixes=["app:"],
    keyvault_credential=credential,
    refresh_on=[WatchKey("app:sentinel")],
    refresh_interval=60)

timeout = int(config["settings:timeout"])
password = config["db:password"]
```

- `selects` chooses which keys and labels to load. Here the unlabelled defaults load first (`"\0"` means no label), then `prod` values, which **override** them because later selectors win.
- `trim_prefixes` removes `app:` so code reads `settings:timeout`.
- `keyvault_credential` lets the provider resolve **Key Vault references**: it reads the secret from Key Vault and returns the secret's value.
- A selector can also load a snapshot by name (`SettingSelector(snapshot_name=...)`); check the current documentation for snapshot support in your package version.

## Access

The app's identity needs two roles:

| Role | On | Why |
|---|---|---|
| **App Configuration Data Reader** | The App Configuration store | Read key-values |
| **Key Vault Secrets User** | The key vault | Resolve Key Vault references |

Tools that write settings need **App Configuration Data Owner**. Turn off access keys on the store if every client uses Microsoft Entra ID.

## Dynamic refresh with a sentinel key

Changing many keys one by one could leave an app with half old, half new values. Instead, watch one **sentinel key**:

1. Update the real keys (timeout, deployment name).
2. Change the value of `app:sentinel` last.
3. Each app calls `config.refresh()` regularly, for example at the start of each request or in a background loop. After `refresh_interval` seconds have passed, `refresh()` checks the sentinel; if it changed, the provider reloads **all** selected settings at once.

```python
@app.before_request          # Flask example
def update_config():
    config.refresh()
```

`refresh()` is cheap when the interval hasn't passed, because it makes no call. No restart or redeployment is needed.

## Feature flags, locks and protection in brief

- **Feature flags** are a special kind of key-value. Load them with `feature_flag_enabled=True`, and check them with the `featuremanagement` package (`FeatureManager(config).is_enabled("Beta")`).
- A key-value can be made **read-only** (locked) to stop accidental changes.
- **Soft delete** and purge protection can recover a deleted store.
- **Private endpoints** keep traffic to the store on your virtual network.

## What belongs where

| Store | Put here |
|---|---|
| App Configuration | Shared, non-secret settings; per-environment values; feature flags |
| Key Vault | Secrets, keys and certificates, referenced from App Configuration |
| App settings / environment variables | Values for one app only, such as the App Configuration endpoint itself |

## Try it

1. Create a Free tier App Configuration store and give yourself **App Configuration Data Owner**.
2. Add `app:settings:timeout` with no label and with label `prod`, and add `app:sentinel`.
3. Run the `load` code and print the timeout; it should be the `prod` value.
4. Change the timeout, then the sentinel, wait for the interval, call `refresh()` and print again.
5. Clean up: delete the store (and purge it if soft delete keeps the name).

## Exam tips

- Per-environment values: the same key with different **labels**, selected with `label_filter`.
- Key Vault references need `keyvault_credential` and **Key Vault Secrets User** for the app's identity.
- Refresh without restarts: `refresh_on=[WatchKey(...)]`, `refresh_interval`, and call `refresh()`.
- Secrets go to Key Vault, not App Configuration values.

## Key terms

- **Label**: a tag that gives a key a variant value, often per environment.
- **Sentinel key**: one key whose change signals a reload of all settings.
- **Key Vault reference**: an App Configuration value that points to a Key Vault secret.
