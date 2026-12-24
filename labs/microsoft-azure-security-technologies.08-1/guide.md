# Lab: An Azure SQL database with Microsoft Entra-only authentication and auditing to Log Analytics

**Goal:** deploy an Azure SQL server that accepts only Microsoft Entra identities, allow just your own IP, and send server audit logs to Log Analytics, where you can find your own session.

**Where and cost:** Azure Cloud Shell (Bash) and the Azure portal, in your lab subscription. About 30 minutes. A serverless database that pauses itself after an hour of no use costs cents for this lab, and Log Analytics charges by the gigabyte ingested (very little here). Check the current pricing pages, and delete everything the same day.

**Before you start:** `rg-sc500-labs` exists, `Microsoft.OperationalInsights` is registered, and you are Owner of the subscription. Your account must be a user in the tenant (not a guest account) to be the server's Microsoft Entra admin.

## Create the workspace

1. Open Cloud Shell in Bash:

   ```bash
   az monitor log-analytics workspace create -g rg-sc500-labs -n law-sc500 -l eastus
   LAW_ID=$(az monitor log-analytics workspace show -g rg-sc500-labs -n law-sc500 --query id -o tsv)
   ```

## Create an Entra-only server

2. Get your user principal name and object ID, then create the server. With `--enable-ad-only-auth`, no SQL login or password is created:

   ```bash
   UPN=$(az ad signed-in-user show --query userPrincipalName -o tsv)
   OID=$(az ad signed-in-user show --query id -o tsv)
   SQL=sql-sc500-$RANDOM
   az sql server create -g rg-sc500-labs -n $SQL -l eastus \
     --enable-ad-only-auth \
     --external-admin-principal-type User \
     --external-admin-name $UPN \
     --external-admin-sid $OID \
     --enable-public-network true
   ```

   In the output, `administrators.azureAdOnlyAuthentication` is `true`. Firewall rules can't be added while public network access is disabled, so `--enable-public-network true` turns it on. This lab turns it on so that the portal's query editor can connect from your browser's IP address only; in production you would use a private endpoint and keep public access disabled.

## Create a small serverless database

3. Create the database:

   ```bash
   az sql db create -g rg-sc500-labs -s $SQL -n sc500db \
     --edition GeneralPurpose --family Gen5 --capacity 1 \
     --compute-model Serverless --auto-pause-delay 60
   ```

   It pauses after 60 minutes without connections, so compute stops billing.

## Allow only your IP

4. Find your browser's public IP address from a site such as `https://whatismyip.com`, and add a rule for that address only:

   ```bash
   az sql server firewall-rule create -g rg-sc500-labs -s $SQL -n allow-my-ip \
     --start-ip-address <your IP> --end-ip-address <your IP>
   ```

5. Do not turn on **Allow Azure services and resources to access this server**. That setting admits connections from any Azure IP address, including other customers' resources. In the portal, the server's **Security > Networking** page shows it unticked.

## Turn on auditing to Log Analytics

6. Enable server-level auditing, which covers every database on the server:

   ```bash
   az sql server audit-policy update -g rg-sc500-labs -n $SQL \
     --state Enabled --lats Enabled --lawri $LAW_ID
   ```

   `--lats` turns on the Log Analytics target and `--lawri` names the workspace. The output shows `"state": "Enabled"`.

## Connect with Entra ID

7. In the portal, open **SQL databases > sc500db > Query editor (preview)**.
8. Under **Microsoft Entra authentication**, select **Continue as** your account. (There is no SQL login option to use: the server has none.)
9. Run:

   ```sql
   SELECT SUSER_SNAME();
   ```

   The result shows your user principal name. If the database was paused, the first connection takes up to a minute to resume it.

## Find your session in the audit log

10. Wait about 10 minutes for the audit records to arrive. Then open **Log Analytics workspaces > law-sc500 > Logs**, switch to **KQL mode** and run:

    ```kusto
    AzureDiagnostics
    | where Category == "SQLSecurityAuditEvents"
    | where TimeGenerated > ago(1h)
    | project TimeGenerated, server_principal_name_s, action_name_s, statement_s
    | take 10
    ```

    SQL audit records sent to Log Analytics land in the `AzureDiagnostics` table with the category `SQLSecurityAuditEvents`. You see rows with your user principal name and a statement containing `SUSER_SNAME`. If nothing comes back yet, wait a few more minutes.

## Check your work

- The server's **Settings > Microsoft Entra ID** page shows **Support only Microsoft Entra authentication for this server** ticked.
- The query editor connected as you, and `SELECT SUSER_SNAME();` returned your UPN.
- `AzureDiagnostics` (category `SQLSecurityAuditEvents`) shows your session.

## Clean up

Delete the database, the server and the workspace the same day:

```bash
az sql db delete -g rg-sc500-labs -s $SQL -n sc500db --yes
az sql server delete -g rg-sc500-labs -n $SQL --yes
az monitor log-analytics workspace delete -g rg-sc500-labs -n law-sc500 --yes --force true
```
