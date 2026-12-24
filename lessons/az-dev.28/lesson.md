# Azure Key Vault from code: retrieving secrets, caching and rotation

An API reads a partner's API key from **Azure Key Vault** on every request. On a busy day, Key Vault starts throttling the calls and the API fails. Months later, the partner key expires over a weekend and nobody notices until customers complain. Both problems come from how the code uses Key Vault, not from Key Vault itself. Read secrets once and cache them, and rotate them on a schedule that the app can follow without downtime.

## Reading secrets in Python

```python
from datetime import datetime, timedelta, timezone
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

client = SecretClient(vault_url="https://kv-demo.vault.azure.net",
                      credential=DefaultAzureCredential())

secret = client.get_secret("partner-api-key")          # latest version
print(secret.properties.version, secret.properties.expires_on)
old = client.get_secret("partner-api-key", "<version-id>")   # a specific version

client.set_secret("partner-api-key", "new-value",
                  expires_on=datetime.now(timezone.utc) + timedelta(days=60))
for p in client.list_properties_of_secrets():
    print(p.name, p.enabled, p.expires_on)                # no values returned
```

Every `set_secret` creates a **new version**. Versions can have an **activation date** (`not_before`) and an **expiry date** (`expires_on`). Listing returns properties only, never values.

**Soft delete** is always on: a deleted secret can be recovered during the retention period (`begin_recover_deleted_secret`) or purged (`purge_deleted_secret`). **Purge protection**, once enabled, blocks purging until the retention period ends, even for administrators. Turn it on for production vaults.

## Access: Azure RBAC

| Role | Can |
|---|---|
| **Key Vault Secrets User** | Read secret values. Give this to apps. |
| **Key Vault Secrets Officer** | Create, update and delete secrets. Give this to rotation code and admins. |

Use the **Azure RBAC** permission model for new vaults. **Access policies** are the legacy model: they are set per vault, can't be scoped to one secret, and are managed separately from other Azure access. A vault uses one model at a time.

## Cache, don't call per request

Key Vault has service limits per vault, and each call adds latency. Read a secret at start-up or on first use, keep it in memory, and refresh it on an interval:

```python
import time
_cache: dict[str, tuple[str, float]] = {}

def get_cached(name: str, ttl: float = 300) -> str:
    hit = _cache.get(name)
    if hit and time.monotonic() - hit[1] < ttl:
        return hit[0]
    value = client.get_secret(name).value
    _cache[name] = (value, time.monotonic())
    return value
```

If the target service rejects a cached credential, refresh it once immediately before failing, because it may have just been rotated.

## Rotating secrets

1. Set an **expiry date** on each secret version.
2. Key Vault publishes **Azure Event Grid** events: `Microsoft.KeyVault.SecretNearExpiry` before the expiry date, plus `SecretExpired` and `SecretNewVersionCreated`.
3. An event subscription sends `SecretNearExpiry` to a function that creates a new credential on the target service and stores it as a new version:

```python
@app.event_grid_trigger(arg_name="event")
def rotate(event: func.EventGridEvent) -> None:
    if event.event_type != "Microsoft.KeyVault.SecretNearExpiry":
        return
    name = event.get_json()["ObjectName"]
    new_value = create_credential_on_target(name)     # your code
    client.set_secret(name, new_value,
                      expires_on=datetime.now(timezone.utc) + timedelta(days=60))
```

The function's identity needs **Key Vault Secrets Officer** on the vault and rights on the target service.

### The two-credential pattern

If you replace the only valid credential, apps holding the cached old value fail until they refresh. Avoid that with **two credentials** on the target, such as a storage account's two keys or two database users. Each rotation regenerates the credential that is **not** currently in the vault, then stores it as the new version. Apps move to it as their caches refresh, while the previous one keeps working until the next rotation.

## Keys and certificates

- **Keys** can rotate automatically with a **key rotation policy**: rotate a set time after creation or before expiry, with no code. Encryption that refers to the key without a version picks up the new one.
- **Certificates** can **auto-renew** through an integrated issuer, or as self-signed certificates, using a lifetime action in the certificate policy.

## Key Vault references

App Service and Azure Functions app settings can hold `@Microsoft.KeyVault(SecretUri=https://kv-demo.vault.azure.net/secrets/partner-api-key/)`. With **no version** in the URI, the platform picks up a new version within **24 hours**, or sooner on a restart or configuration change. A **versioned** URI stays pinned to that version. Azure Container Apps can also reference Key Vault secrets; check the current documentation for its refresh behaviour.

## Try it

1. Create a vault with the RBAC permission model and give yourself **Key Vault Secrets Officer**.
2. Run `set_secret` twice with different values and list the versions with `list_properties_of_secret_versions`.
3. Call `get_secret` with and without the first version id and compare.
4. Clean up: delete the resource group. With purge protection off, you can also purge the vault so its name is free.

## Exam tips

- Apps read with **Key Vault Secrets User**; rotation code needs **Secrets Officer**.
- `get_secret(name)` returns the latest version; pass a version to pin one.
- Automated rotation: `SecretNearExpiry` through Event Grid to a function; two credentials for zero downtime.
- Unversioned Key Vault references refresh within 24 hours or on restart.

## Key terms

- **Secret version**: an immutable value of a secret, with its own dates.
- **Purge protection**: blocks permanent deletion during retention.
- **Two-credential rotation**: alternating between two valid credentials.
