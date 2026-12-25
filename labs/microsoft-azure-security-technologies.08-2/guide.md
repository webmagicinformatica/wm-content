# Lab: Protect Azure SQL with Defender for SQL: vulnerability assessment, a baseline and TDE

**Goal:** turn on Microsoft Defender for SQL for one logical server, run a vulnerability assessment, accept one finding as a baseline and fix another, and check Transparent Data Encryption (TDE) and its key options.

**Where and cost:** Azure Cloud Shell (Bash), the Azure portal and Microsoft Defender for Cloud, in your lab subscription. About 35 minutes. The free-offer database costs nothing. Defender for SQL is billed per server per month, prorated by the hour: an hour costs a few US cents. Turn it off and delete everything at the end.

**Before you start:** `rg-sc500-labs` exists. You did the Azure SQL lab of this section (Entra-only authentication and auditing). You are Owner of the subscription.

## Create the server and a database

1. In Cloud Shell, create a server with Entra-only authentication and a free-offer database:

   ```bash
   RG=rg-sc500-labs
   SQL=sql-sc500-$RANDOM
   ME_NAME=$(az ad signed-in-user show --query userPrincipalName -o tsv)
   ME_ID=$(az ad signed-in-user show --query id -o tsv)
   az sql server create -g $RG -n $SQL -l eastus --enable-ad-only-auth \
     --external-admin-principal-type User --external-admin-name "$ME_NAME" --external-admin-sid "$ME_ID"
   az sql db create -g $RG -s $SQL -n sc500db --edition GeneralPurpose --family Gen5 --capacity 2 \
     --compute-model Serverless --use-free-limit true --free-limit-exhaustion-behavior AutoPause
   echo $SQL
   ```

   If the free offer is already used up in your subscription, drop the last two flags and add `--auto-pause-delay 60`; the serverless database then costs cents for this lab.

## Turn on Defender for SQL for this server

2. In the portal, open the logical server > **Security > Microsoft Defender for Cloud**. Select **Enable Microsoft Defender for SQL** (server level). This turns on vulnerability assessment (express configuration, no storage account needed) and threat protection for every database on the server.
3. Wait a few minutes, then open the database `sc500db` > **Security > Microsoft Defender for Cloud**. The page shows **Vulnerability assessment** and **Security alerts** sections.

## Run a vulnerability assessment

4. Select **View additional findings in Vulnerability Assessment** (or open **Vulnerability assessment** from the page) and select **Scan**. A scan of a small database takes a minute or two; scheduled scans also run weekly.
5. Read the results. Each finding has an ID (`VA` followed by a number), a severity and remediation steps. Typical findings on a new server include server-level firewall rules or principals with broad permissions.
6. Open the server's networking and add a firewall rule so the portal Query editor works:

   ```bash
   MYIP=$(curl -s https://api.ipify.org)
   az sql server firewall-rule create -g $RG -s $SQL -n ClientIP --start-ip-address $MYIP --end-ip-address $MYIP
   ```

   (Cloud Shell's outgoing IP isn't your browser's. If the Query editor still refuses, use **Allowlist IP** in the editor.) Then select **Scan** again: a finding about server-level firewall rules lists your rules.

## Accept a baseline and fix a finding

7. Pick a finding (other than the firewall one) that you've decided is expected, for example one about a principal you created on purpose. Open it and select **Add all results as baseline** (or **Approve as baseline**). The next scan reports it as passing as long as the results stay the same. Baselines are how you record accepted risk instead of ignoring the report.
8. Apply a real fix: when you've finished with the Query editor, remove the firewall rules you added (`ClientIP` and any rule **Allowlist IP** created), then select **Scan** again:

   ```bash
   az sql server firewall-rule list -g $RG -s $SQL --query "[].name" -o tsv | xargs -r -n1 az sql server firewall-rule delete -g $RG -s $SQL -n
   ```

   The finding about server-level firewall rules moves to **Passed** once no rules are left.

## Check TDE and its key

9. In Cloud Shell:

   ```bash
   az sql db tde show -g $RG -s $SQL --database sc500db --query state
   az sql server tde-key show -g $RG -s $SQL --query "{type:serverKeyType, uri:uri}"
   ```

   Expected: `"Enabled"` and `"serverKeyType": "ServiceManaged"`. TDE encrypts data files and backups at rest by default. With a customer-managed key (`AzureKeyVault`), the server's identity uses a key in your vault (with purge protection) to wrap the database encryption key, and revoking it makes the database inaccessible.
10. In the portal, open the server > **Security > Transparent data encryption** and read the **Customer-managed key** option: it needs a server identity, a Key Vault with purge protection and `Key Vault Crypto Service Encryption User` on the key.

## Check your work

- The server's **Microsoft Defender for Cloud** page shows Defender for SQL as enabled.
- A vulnerability assessment scan finished; one finding has a baseline and one fixed finding is in **Passed**.
- TDE is `Enabled` with a service-managed key.

## Clean up

11. Disable Defender for SQL on the server (the same **Microsoft Defender for Cloud** page > settings), then delete everything:

    ```bash
    az sql db delete -g $RG -s $SQL -n sc500db --yes
    az sql server delete -g $RG -n $SQL --yes
    ```

## Troubleshooting

- **No Scan button:** Defender for SQL is still starting; wait five minutes and reload the page.
- **The Query editor can't sign in:** the free database may be paused; wait a minute for it to resume. You must sign in with the Entra admin account.
- **`az sql server create` fails on `--external-admin-sid`:** in Cloud Shell, sign in again (`az login`) so `az ad signed-in-user show` works, or copy your object ID from **Microsoft Entra ID > Users**.
