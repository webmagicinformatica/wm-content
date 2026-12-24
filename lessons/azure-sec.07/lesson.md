# Managing keys, secrets and certificates in Key Vault: versions, rotation policies, expiry and certificate renewal

On a Saturday morning the company website shows a certificate warning. The certificate was in Key Vault, but nobody set it to renew, and the one person who got the reminder had left. Key Vault can renew, rotate and warn on its own, if you configure each object's lifecycle.

## Objects and versions

A vault holds three object types: **keys**, **secrets** and **certificates**. Every update creates a **new version**; old versions stay and can't be deleted one by one.

Each object has two kinds of identifier:

- **Versioned**: `https://kv-app.vault.azure.net/secrets/db-password/<version-id>`, which always returns that exact version.
- **Versionless**: `https://kv-app.vault.azure.net/secrets/db-password`, which returns the current version.

Apps and Azure services that reference the **versionless** URI pick up a rotated value without a code or configuration change.

## Keys

- **Types**: RSA and EC (elliptic curve). In a Premium vault or Managed HSM, keys can be **HSM-protected**; in a Standard vault they are software-protected.
- **Operations**: encrypt, decrypt, sign, verify, wrap key and unwrap key. You can limit which operations a key allows.
- **Customer-managed keys (CMK)**: Azure Storage, managed disks and Azure SQL transparent data encryption can encrypt data with a key from your vault, through a managed identity that has the **Key Vault Crypto Service Encryption User** role or equivalent permissions.

### Key rotation policy

A **key rotation policy**, set per key, creates new key versions on a schedule:

- **Rotation**: automatically renew a set time **after creation**, or a set time **before expiry**. The minimum is seven days after creation and seven days before expiry.
- **Expiry time**: the expiry date given to each new version.
- **Notification time**: when to raise the Event Grid **near expiry** event.

Managing the policy needs the **Key Vault Crypto Officer** role. Each scheduled rotation has a small extra cost; check the pricing page. Services using a versionless key URI pick up the new version, typically within an hour to a day; check each service's documentation before disabling an old version.

## Secrets

A secret is any value up to a size limit: a password, connection string or API key. Useful attributes:

- **Content type**: a hint such as `text/plain` or `application/x-pkcs12`.
- **Activation date** (not before) and **expiration date**: the secret isn't valid outside that window.
- **Tags**: owner, application, rotation method.

Key Vault doesn't create new secret values for you, because it can't change the password in the other system. The usual **secret rotation** pattern is:

1. The secret has an expiration date.
2. About 30 days before it expires, Key Vault publishes a **SecretNearExpiry** event to **Event Grid**.
3. An Azure Functions app subscribed to the event creates a new credential in the target system (for example a new SQL password) and writes it to the vault as a new secret version.
4. Apps reading the versionless URI get the new value.

## Certificates

A Key Vault certificate is a managed bundle: a key, a secret holding the certificate and private key, and a **certificate policy** that says how to create and renew it.

- **Self-signed**: Key Vault creates and renews it itself; fine for testing and internal use.
- **Integrated CAs**: **DigiCert** and **GlobalSign**. After you connect your account with the CA, Key Vault requests and renews certificates end to end.
- **Non-integrated CAs**: Key Vault generates a certificate signing request (CSR); you send it to the CA and **merge** the signed response. Renewal means repeating that process for a new version.

The policy's **lifetime action** chooses one of:

- **Automatically renew** at a percentage of the certificate's lifetime, or a number of days before expiry.
- **Email all contacts** at a percentage of lifetime or days before expiry, for manual renewal.

Email goes to the **certificate contacts**, which are set once per vault. Use a shared mailbox or distribution list, not one person.

## Alerts on expiry

- **Event Grid** events: `Microsoft.KeyVault.SecretNearExpiry`, `SecretExpired`, `KeyNearExpiry`, `KeyExpired`, `CertificateNearExpiry`, `CertificateExpired` and `...NewVersionCreated`. Route them to Azure Functions, Azure Logic Apps or a webhook.
- **Azure Monitor**: alert on vault logs, and use Azure Policy built-ins that flag secrets, keys and certificates with no expiration date or that are close to expiry.

## Backup, restore and recovery

- **Backup** downloads one object, with all its versions, as an encrypted blob. It can be restored only to a vault in the **same subscription and Azure geography**. Microsoft suggests backups only when you have a real need, because soft delete and built-in redundancy already protect most cases.
- **Soft-deleted objects** can be listed and **recovered** during the vault's retention period.
- Restrict backup and restore permissions, and alert on backup operations in the logs, because a restored copy can't be revoked.

## Least privilege per object

Give an app **Key Vault Secrets User** on the one secret it reads, or **Key Vault Crypto User** on the one key it uses. Keep the **Officer** roles for the people or automation that manage the lifecycle.

## Worked example

Contoso's storage account uses a customer-managed key. The engineer sets a rotation policy:

```bash
cat > policy.json <<'EOF'
{
  "lifetimeActions": [
    { "trigger": { "timeAfterCreate": "P180D" }, "action": { "type": "Rotate" } },
    { "trigger": { "timeBeforeExpiry": "P30D" }, "action": { "type": "Notify" } }
  ],
  "attributes": { "expiryTime": "P1Y" }
}
EOF
az keyvault key rotation-policy update --vault-name kv-data-prod --name cmk-storage --value policy.json
```

Every 180 days a new version is created with a one-year expiry, and an Event Grid event fires 30 days before any version expires. The storage account uses the versionless key URI, so it follows each rotation. The website certificate now uses an integrated CA with auto-renew, and the certificate contacts point to the operations team's distribution list.

## Try it

1. Create a test vault without purge protection, so you can purge it later: `az group create -n rg-kv-keys -l eastus`, then `az keyvault create -n <vault> -g rg-kv-keys -l eastus --enable-rbac-authorization true --retention-days 7`. Give yourself **Key Vault Administrator** on it.
2. Create a key: `az keyvault key create --vault-name <vault> -n demo-key --kty RSA --size 2048`.
3. Save the policy above as `policy.json` and apply it to `demo-key`, then view it: `az keyvault key rotation-policy show --vault-name <vault> -n demo-key`.
4. Rotate now: `az keyvault key rotate --vault-name <vault> -n demo-key`, and list versions with `az keyvault key list-versions --vault-name <vault> -n demo-key`.
5. Create a self-signed certificate: `az keyvault certificate create --vault-name <vault> -n demo-cert -p "$(az keyvault certificate get-default-policy)"`.
6. Clean up: `az keyvault delete -n <vault>`, `az keyvault purge -n <vault>`, then `az group delete -n rg-kv-keys --yes`.

## Exam tips

- Reference the **versionless** URI so apps and CMK services follow rotation.
- Keys rotate with a **rotation policy**; secrets rotate with **SecretNearExpiry** in Event Grid plus a function; certificates renew with the **lifetime action**.
- Integrated CAs (DigiCert, GlobalSign) auto-renew end to end; others need a CSR merge.
- Backups restore only within the **same subscription and geography**.

## Key terms

- **Version**: an immutable snapshot of an object created on each update.
- **Versionless URI**: an identifier that always returns the current version.
- **Rotation policy**: per-key schedule for new versions and expiry notifications.
- **Lifetime action**: a certificate policy's auto-renew or email rule.
