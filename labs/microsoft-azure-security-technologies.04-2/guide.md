# Lab: Manage a certificate lifecycle in Key Vault and see Defender for Key Vault alerts

**Goal:** issue a self-signed certificate from Key Vault with an auto-renew policy, read how the certificate, its key and its secret relate, then turn on Microsoft Defender for Key Vault and review the alerts it raises, using Defender for Cloud's sample alerts.

**Where and cost:** Azure Cloud Shell (Bash), the Azure portal and Microsoft Defender for Cloud, in your lab subscription. About 30 minutes. Certificate operations cost a fraction of a cent. Defender for Key Vault is billed per vault per month (or per transaction, depending on the plan option), prorated by the hour: turning it on for an hour costs a fraction of a US cent. Turn it off at the end.

**Before you start:** `rg-sc500-labs` exists (first lab). You did the Key Vault lab of this section, or know how a vault with Azure RBAC works. You are Owner of the subscription.

## Create a vault and give yourself the certificate role

1. In Cloud Shell:

   ```bash
   KV=kv-sc500c-$RANDOM
   az keyvault create -g rg-sc500-labs -n $KV -l eastus --enable-rbac-authorization true --retention-days 7
   KV_ID=$(az keyvault show -n $KV --query id -o tsv)
   ME=$(az ad signed-in-user show --query id -o tsv)
   az role assignment create --assignee-object-id $ME --assignee-principal-type User \
     --role "Key Vault Certificates Officer" --scope $KV_ID
   az role assignment create --assignee-object-id $ME --assignee-principal-type User \
     --role "Key Vault Secrets User" --scope $KV_ID
   echo $KV
   ```

   Purge protection is left off here so you can purge the vault at the end; keep it on for production vaults. Role assignments can take a minute or two to apply.

## Issue a certificate with an auto-renew policy

2. Start from the default policy (self-signed, RSA 2048, 12 months) and change the subject and the renewal trigger:

   ```bash
   az keyvault certificate get-default-policy > default.json
   grep -n -A3 'lifetimeActions' default.json
   jq '.x509CertificateProperties.subject = "CN=app.sc500.example"
       | .lifetimeActions[0].trigger = {"lifetimePercentage": 80}' default.json > policy.json
   grep -n 'subject\|lifetimePercentage\|actionType' policy.json
   ```

   The default policy's `lifetimeActions` entry triggers `AutoRenew` 90 days before expiry (`daysBeforeExpiry`). The `jq` edit keeps `AutoRenew` but changes the trigger to 80% of the lifetime, which suits certificates of any validity period.
3. Create the certificate:

   ```bash
   az keyvault certificate create --vault-name $KV -n web-cert -p @policy.json
   az keyvault certificate show --vault-name $KV -n web-cert \
     --query "{subject:policy.x509CertificateProperties.subject, expires:attributes.expires, kid:kid, sid:sid}"
   ```

   The output shows the subject `CN=app.sc500.example`, an expiry date a year away, and two more IDs: `kid` (a key with the same name) and `sid` (a secret with the same name).

## See the certificate's key and secret

4. A Key Vault certificate is three objects. The key holds the private key (non-exportable keys stay in the vault); the secret holds the full certificate with its private key as PFX or PEM, which is what App Service and VMs download:

   ```bash
   az keyvault secret show --vault-name $KV -n web-cert --query "{contentType:contentType, managed:managed}"
   ```

   Expected: `"contentType": "application/x-pkcs12"` and `"managed": true`. You can't edit a managed secret directly; you manage it through the certificate.
5. In the portal, open the vault > **Objects > Certificates > web-cert > Issuance Policy**. Read **Lifetime Action Type** (**Automatically renew at a given percentage lifetime**) and the certificate's **Advanced Policy Configuration** (key type, exportable private key). For a public site you'd use an integrated CA (DigiCert or GlobalSign) instead of **Self-signed**.
6. Download only the public part (CER) to see what clients get:

   ```bash
   az keyvault certificate download --vault-name $KV -n web-cert -f web-cert.cer
   openssl x509 -inform der -in web-cert.cer -noout -subject -enddate
   ```

## Turn on Defender for Key Vault

7. In the portal, open **Microsoft Defender for Cloud > Environment settings**, select your subscription, then **Defender plans**.
8. Set **Key Vault** to **On** and select **Save**. Read the plan's pricing note before you save.

   Or in Cloud Shell:

   ```bash
   az security pricing create -n KeyVaults --tier standard
   az security pricing show -n KeyVaults --query pricingTier
   ```

## Generate and read sample alerts

9. Open **Defender for Cloud > Security alerts** and select **Sample alerts**. Choose your subscription, tick **Key Vault** only and select **Create sample alerts**.
10. After a few minutes, the alert list shows alerts marked **Sample alert**, for example access from a suspicious IP address or an unusual application accessing a vault. Open one and read:
    - **Severity** and the **MITRE ATT&CK** tactic
    - **Affected resource** and the description of what triggered it
    - **Take action**: the mitigation steps (for example, review the access policy or role assignments and rotate secrets)

Defender for Key Vault watches the vault's activity for unusual access patterns. It doesn't scan secret values; to find secrets left in code or VM disks, Defender CSPM's secret scanning is used.

## Check your work

- `az keyvault certificate show` lists `web-cert` with your subject, and its secret has content type `application/x-pkcs12`.
- The issuance policy auto-renews at 80% of the lifetime.
- **Security alerts** shows sample Key Vault alerts, and you can name the mitigation for one of them.

## Clean up

11. Turn the plan off: `az security pricing create -n KeyVaults --tier free`.
12. Dismiss the sample alerts (select them > **Change status > Dismissed**).
13. Delete and purge the vault:

    ```bash
    az keyvault delete -n $KV
    az keyvault purge -n $KV
    rm -f default.json policy.json web-cert.cer
    ```

## Troubleshooting

- **`Forbidden` when creating the certificate:** the role assignment hasn't applied yet. Wait two minutes and retry.
- **The certificate stays `inProgress`:** run `az keyvault certificate pending show --vault-name $KV -n web-cert`; a self-signed certificate completes in seconds, a CA-issued one waits for the CA.
- **No Sample alerts button:** you need Security Admin or Owner on the subscription.
