# Lab: Deploy a serverless Azure SQL Database with Entra-only authentication and a failover group

**Goal:** create a serverless General Purpose database on a server that accepts only Microsoft Entra sign-ins, add a failover group with a second server in the paired region, and prove that the same connection name works after a planned failover.

**Where and cost:** your own Azure subscription: the Azure portal and the Azure CLI in Azure Cloud Shell (Bash). About 15 minutes of work, plus waiting for the geo-secondary to seed. Serverless databases bill per second for compute and for storage. A database in a failover group never auto-pauses, so both databases bill at least their minimum vCores (about US$0.50 an hour together) until you delete them: finish and clean up in one sitting.

**Before you start:** open **Cloud Shell** (Bash). Pick a lab region and its pair, for example `westeurope` and `northeurope`.

## 1. Create the server and the serverless database

```bash
RG=rg-az305-sql
LOC=westeurope; LOC2=northeurope
SRV=sql-az305-$RANDOM; SRV2=${SRV}-dr; FOG=fog-$SRV
ME_UPN=$(az ad signed-in-user show --query userPrincipalName -o tsv)
ME_ID=$(az ad signed-in-user show --query id -o tsv)
az group create -n $RG -l $LOC
az sql server create -n $SRV -g $RG -l $LOC --enable-ad-only-auth \
  --external-admin-principal-type User --external-admin-name "$ME_UPN" --external-admin-sid $ME_ID
az sql db create -g $RG -s $SRV -n db-az305 --edition GeneralPurpose --compute-model Serverless \
  --family Gen5 --capacity 2 --min-capacity 0.5 --auto-pause-delay -1 --backup-storage-redundancy Local
```

`--auto-pause-delay -1` turns auto-pause off, because geo-replication and failover groups prevent it anyway. The server has no SQL admin password at all: **Microsoft Entra-only authentication** is on, with you as the Entra admin. Portal check: the server > **Settings** > **Microsoft Entra ID**.

## 2. Allow your connection and write some rows

1. Add a firewall rule for Cloud Shell's current outbound address:

   ```bash
   MYIP=$(curl -s https://api.ipify.org)
   az sql server firewall-rule create -g $RG -s $SRV -n cloudshell --start-ip-address $MYIP --end-ip-address $MYIP
   ```

2. Connect with your Entra identity and create a table:

   ```bash
   sqlcmd -S tcp:$SRV.database.windows.net -d db-az305 -G -Q "CREATE TABLE Orders (Id int IDENTITY PRIMARY KEY, Item nvarchar(50)); INSERT INTO Orders (Item) VALUES ('bike'), ('helmet'); SELECT * FROM Orders;"
   ```

If `-G` can't find a credential, add `--authentication-method ActiveDirectoryAzCli`, or use the portal: the database > **Query editor** > **Continue as** your account. If Cloud Shell's address changes later, update the rule.

## 3. Add a secondary server and a failover group

```bash
az sql server create -n $SRV2 -g $RG -l $LOC2 --enable-ad-only-auth \
  --external-admin-principal-type User --external-admin-name "$ME_UPN" --external-admin-sid $ME_ID
az sql server firewall-rule create -g $RG -s $SRV2 -n cloudshell --start-ip-address $MYIP --end-ip-address $MYIP
az sql failover-group create -n $FOG -g $RG -s $SRV --partner-server $SRV2 \
  --failover-policy Automatic --grace-period 1 --add-db db-az305
```

`--grace-period 1` is one hour (60 minutes): with an automatic policy, Azure waits that long during an outage before failing over, accepting possible data loss only after it. Portal view: the primary server > **Data management** > **Failover groups** > `fog-...`. Wait until the database shows as **Seeded** on the secondary.

## 4. Use the listener and fail over

1. Connect through the failover group's **read-write listener**, not the server name:

   ```bash
   sqlcmd -S tcp:$FOG.database.windows.net -d db-az305 -G -Q "INSERT INTO Orders (Item) VALUES ('lock'); SELECT @@SERVERNAME AS ServerName, COUNT(*) AS Rows FROM Orders;"
   ```

2. Start a planned (no data loss) failover. In the portal, open the failover group and select **Failover**, or run:

   ```bash
   az sql failover-group set-primary -g $RG -s $SRV2 -n $FOG
   az sql failover-group show -g $RG -s $SRV -n $FOG --query replicationRole -o tsv
   ```

3. The original server now reports **Secondary**. Run the same `sqlcmd` command against `$FOG.database.windows.net` again: it works, and `@@SERVERNAME` now shows the secondary server. The application's connection string never changed.

## 5. Look at the protection settings

On the primary server, open **Security** > **Microsoft Defender for Cloud** and **Security** > **Auditing**. Note what you would turn on in production: Defender for SQL (vulnerability assessment and threat protection) and server-level auditing to Log Analytics. Don't enable paid plans in this lab.

## Check your work

- Rows were written through the read-write listener.
- After the planned failover, the failover group shows the former secondary as primary.
- The same listener name still connected and returned your rows.

## Clean up

Nothing from this lab is needed later. Delete the failover group first, then the resource group with both servers and databases:

```bash
az sql failover-group delete -g $RG -s $SRV2 -n $FOG
az group delete -n $RG --yes
```
